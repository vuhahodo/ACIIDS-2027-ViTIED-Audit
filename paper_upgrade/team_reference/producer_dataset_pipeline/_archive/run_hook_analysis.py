"""Script phan tich hook 5 giay dau video TikTok theo prompt_template.py.

Tu dong doi chieu video trong thu muc videos voi snapshot va results:
- Bo qua cac video da co trong snapshot (hoac da co ket qua JSON neu khong bat --overwrite).
- Chi xu ly cac video chua co hook.
- Su dung prompt chuan trong prompt_template.py.
- Luu ket qua JSON vao D:/NCKH/DataSetNCKH/1_hook/results/<category>/<video_id>.json
"""

import argparse
import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from typing import Dict, List, Optional, Set, Tuple

from dotenv import load_dotenv
import pandas as pd
import requests

# Base paths
CURRENT_DIR = Path(__file__).resolve().parent
SNAPSHOT_DIR = CURRENT_DIR / "snapshot"
RESULTS_DIR = CURRENT_DIR / "results"
VIDEOS_DIR = Path(r"D:\NCKH\TIDES-TikTok-Influencer-dataset\TikTok\data-vitied\videos")

# Load .env tu thu muc hien tai hoac thu muc hook cu
load_dotenv(CURRENT_DIR / ".env")
if not os.getenv("ARK_API_KEY"):
    load_dotenv(Path(r"D:\NCKH\TIDES-TikTok-Influencer-dataset\TikTok\data-vitied\hook\.env"))

ARK_API_KEY = os.getenv("ARK_API_KEY", "")
ARK_BASE_URL = os.getenv("ARK_BASE_URL", "https://ark.ap-southeast.bytepluses.com/api/v3/responses")
ARK_MODEL = os.getenv("ARK_MODEL", "seed-2-0-mini-260428")
HOOK_SECONDS = float(os.getenv("HOOK_SECONDS", "5.0"))
VIDEO_SAMPLE_FPS = float(os.getenv("VIDEO_SAMPLE_FPS", "2.0"))
VIDEO_MAX_HEIGHT = int(os.getenv("VIDEO_MAX_HEIGHT", "480"))
ARK_TIMEOUT = float(os.getenv("ARK_TIMEOUT", "300"))
ARK_MAX_RETRIES = int(os.getenv("ARK_MAX_RETRIES", "2"))
REQUEST_DELAY = float(os.getenv("REQUEST_DELAY", "2.0"))

from prompt_template import build_prompt


def get_snapshot_video_ids() -> Set[str]:
    """Lay danh sach tat ca video_id da co hook trong thu muc snapshot/."""
    snapshot_ids: Set[str] = set()

    for csv_name in ["training_data.csv", "streaming_data.csv"]:
        csv_path = SNAPSHOT_DIR / csv_name
        if not csv_path.exists():
            continue
        try:
            df = pd.read_csv(csv_path, dtype=str, usecols=lambda c: c in ["vid_id", "vid_url", "hook"])
            # Chi lay nhung row thuc su co hook khong rong
            if "hook" in df.columns:
                valid_mask = df["hook"].notna() & (df["hook"].str.strip() != "")
                df = df[valid_mask]

            for _, row in df.iterrows():
                # Uu tien rut ID tu vid_url de tranh loi sai lech do float64 o vid_id
                url = row.get("vid_url")
                if pd.notna(url) and "/video/" in str(url):
                    vid_id = str(url).strip().rstrip("/").split("/")[-1]
                    snapshot_ids.add(vid_id)
                elif pd.notna(row.get("vid_id")):
                    snapshot_ids.add(str(row["vid_id"]).strip())
        except Exception as e:
            print(f"[canh-bao] Khong doc duoc {csv_path}: {e}")

    return snapshot_ids


def get_existing_result_ids() -> Set[str]:
    """Lay danh sach cac video_id da co file ket qua JSON trong results/."""
    if not RESULTS_DIR.exists():
        return set()
    return {f.stem for f in RESULTS_DIR.rglob("*.json") if f.parent.name != "outputs"}


def resolve_category(video_path: Path) -> str:
    """Xac dinh category tu thu muc cha cua video."""
    try:
        rel = video_path.resolve().relative_to(VIDEOS_DIR.resolve())
        if len(rel.parts) > 1:
            return rel.parts[0]
    except ValueError:
        pass
    return video_path.parent.name or "unclassified"


def encode_hook_video(video_path: Path, hook_seconds: float = HOOK_SECONDS) -> bytes:
    """Dung FFmpeg cat hook_seconds dau tien cua video, giu audio va gioi han 480p."""
    with tempfile.TemporaryDirectory(prefix="hook_clip_") as tmp_dir:
        out_path = Path(tmp_dir) / "hook.mp4"
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
            "-y",
            "-i", str(video_path),
            "-t", f"{hook_seconds:g}",
            "-map", "0:v:0",
            "-map", "0:a:0?",
            "-vf", f"scale=-2:min({VIDEO_MAX_HEIGHT}\\,ih)",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            str(out_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not out_path.is_file():
            raise RuntimeError(f"FFmpeg loi khi cat clip {video_path.name}: {res.stderr.strip()}")
        return out_path.read_bytes()


def call_ark_api(prompt_text: str, video_bytes: bytes, api_key: str) -> Tuple[str, Dict]:
    """Goi BytePlus Ark Responses API."""
    data_uri = f"data:video/mp4;base64,{base64.b64encode(video_bytes).decode('utf-8')}"
    payload = {
        "model": ARK_MODEL,
        "stream": True,
        "input": [
            {
                "role": "user",
                "content": [
                    {"type": "input_video", "video_url": data_uri, "fps": VIDEO_SAMPLE_FPS},
                    {"type": "input_text", "text": prompt_text},
                ],
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    attempt = 0
    while True:
        attempt += 1
        text_chunks: List[str] = []
        usage: Dict = {}
        try:
            with requests.post(ARK_BASE_URL, headers=headers, json=payload, stream=True, timeout=ARK_TIMEOUT) as resp:
                if not resp.ok:
                    err_msg = resp.text
                    try:
                        err_json = resp.json()
                        err_msg = err_json.get("error", {}).get("message", resp.text)
                    except Exception:
                        pass
                    raise requests.exceptions.HTTPError(f"HTTP {resp.status_code}: {err_msg}", response=resp)

                resp.encoding = "utf-8"
                for raw_line in resp.iter_lines(decode_unicode=True):
                    if not raw_line or not raw_line.startswith("data:"):
                        continue
                    data_str = raw_line[len("data:"):].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        event = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue

                    event_type = event.get("type", "")
                    if event_type == "response.output_text.delta" and "delta" in event:
                        text_chunks.append(event["delta"])
                    elif event_type == "response.completed":
                        response = event.get("response", {})
                        usage = response.get("usage") or {}

            full_text = "".join(text_chunks).strip()
            return full_text, usage

        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            retryable = status == 429 or (status is not None and 500 <= status < 600)
            if not retryable or attempt > ARK_MAX_RETRIES:
                raise
            time.sleep(5 * attempt)


def parse_clean_json(text: str) -> dict:
    """Chuan hoa va parse JSON tu response cua model."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].strip().lower() in ("```", "```json"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return json.loads(text)


def analyze_single_video(
    video_path: Path,
    api_key: str,
    overwrite: bool = False,
) -> Optional[dict]:
    video_id = video_path.stem
    category = resolve_category(video_path)
    cat_dir = RESULTS_DIR / category
    out_file = cat_dir / f"{video_id}.json"

    if out_file.exists() and not overwrite:
        print(f"[da-co] {category}/{video_id}.json da ton tai, bo qua.")
        return json.loads(out_file.read_text(encoding="utf-8"))

    print(f"[xu-ly] Cat hook 5s cho {category}/{video_id} ...")
    video_bytes = encode_hook_video(video_path, HOOK_SECONDS)

    print(f"[goi-api] Gui request phan tich den {ARK_MODEL} ...")
    prompt = build_prompt(video_id=video_id, hook_seconds=HOOK_SECONDS)
    raw_text, usage = call_ark_api(prompt, video_bytes, api_key)

    result_json = parse_clean_json(raw_text)

    cat_dir.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(result_json, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[thanh-cong] Da luu ket qua: {out_file}")
    return result_json


def main():
    parser = argparse.ArgumentParser(description="Phan tich hook cho cac video chua co trong snapshot")
    parser.add_argument("--api-key", type=str, default=ARK_API_KEY, help="Ark API Key")
    parser.add_argument("--category", type=str, default=None, help="Loc theo category (vd: food, beauty)")
    parser.add_argument("--limit", type=int, default=None, help="Gioi han so video xu ly")
    parser.add_argument("--overwrite", action="store_true", help="Ghi de ket qua JSON da co trong results")
    parser.add_argument("--dry-run", action="store_true", help="Chi liet ke danh sach video can chay ma khong goi API")
    args = parser.parse_args()

    print("=== DANG KIEM TRA DANH SACH VIDEO ===")
    snapshot_ids = get_snapshot_video_ids()
    existing_result_ids = get_existing_result_ids()
    print(f"- So video da co trong snapshot: {len(snapshot_ids)}")
    print(f"- So video da co trong results: {len(existing_result_ids)}")

    # Tim tat ca cac video tren dia
    all_videos = sorted(VIDEOS_DIR.rglob("*.mp4"))
    all_videos = [v for v in all_videos if not any(p.startswith("_") for p in v.parts)]
    print(f"- Tong so video tim thay tren dia: {len(all_videos)}")

    # Loc video chua co trong snapshot
    target_videos: List[Path] = []
    seen_ids: Set[str] = set()

    for v in all_videos:
        vid_id = v.stem
        if vid_id in seen_ids:
            continue
        seen_ids.add(vid_id)

        # Kiem tra xem da co trong snapshot chua
        if vid_id in snapshot_ids:
            continue

        # Kiem tra category neu co filter
        cat = resolve_category(v)
        if args.category and cat.lower() != args.category.lower():
            continue

        # Neu khong bat overwrite, bo qua nhung video da co trong results/
        if not args.overwrite and vid_id in existing_result_ids:
            continue

        target_videos.append(v)

    if args.limit:
        target_videos = target_videos[: args.limit]

    print(f"\n=> TONG SO VIDEO CAN PHAN TICH: {len(target_videos)}")

    # Thong ke theo category
    cat_counts: Dict[str, int] = {}
    for v in target_videos:
        c = resolve_category(v)
        cat_counts[c] = cat_counts.get(c, 0) + 1
    for c, cnt in sorted(cat_counts.items()):
        print(f"   + {c}: {cnt} video")

    if args.dry_run:
        print("\n[dry-run] Ket thuc che do kiem tra danh sach.")
        return

    if not target_videos:
        print("\nTat ca video phu hop deu da duoc phan tich!")
        return

    api_key = args.api_key.strip()
    if not api_key:
        print("\n[LOI] Chua co ARK_API_KEY. Hay truyen --api-key <KEY> hoac them vao file .env")
        sys.exit(1)

    print(f"\nBat dau phan tich {len(target_videos)} video bang model {ARK_MODEL} ...")
    success_cnt = 0
    fail_cnt = 0

    for i, v in enumerate(target_videos, start=1):
        print(f"\n[{i}/{len(target_videos)}] Video: {v.name}")
        try:
            analyze_single_video(v, api_key=api_key, overwrite=args.overwrite)
            success_cnt += 1
        except Exception as exc:
            print(f"[THAT BAI] {v.name}: {exc}")
            fail_cnt += 1

        if REQUEST_DELAY > 0 and i < len(target_videos):
            time.sleep(REQUEST_DELAY)

    print(f"\n=== HOAN TAT ===")
    print(f"- Thanh cong: {success_cnt}")
    print(f"- That bai: {fail_cnt}")


if __name__ == "__main__":
    main()
