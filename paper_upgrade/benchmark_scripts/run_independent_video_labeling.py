#!/usr/bin/env python3
"""
Độc lập gán nhãn 14 Hook Descriptors từ Video bằng Gemini Multimodal API.
- KHÔNG đọc hoặc tham chiếu cột 'hook' cũ trong training_data.csv / streaming_data.csv.
- Phân tích trực tiếp 5 giây đầu (00:00 - 00:05) của từng video MP4.
- Xuất kết quả độc lập ra: paper_upgrade/artifacts/independent_gemini_hook_labels.csv
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict

# Đảm bảo in tiếng Việt trên console Windows không bị lỗi cp1252
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import pandas as pd

try:
    import google.generativeai as genai
except ImportError:
    genai = None

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = ROOT / "paper_upgrade" / "artifacts"
OUT_CSV_DEFAULT = ARTIFACTS_DIR / "independent_gemini_hook_labels.csv"

AUDIO_KEY_MAP = {
    "music": "hook_has_music",
    "has_music": "hook_has_music",
    "sfx": "hook_has_sfx",
    "has_sfx": "hook_has_sfx",
    "ambient": "hook_has_ambient",
    "has_ambient": "hook_has_ambient",
    "voice": "hook_has_voice",
    "has_voice": "hook_has_voice",
}

SYSTEM_INSTRUCTION = """Bạn là một chuyên gia phân tích video ngắn độc lập, khách quan.
Nhiệm vụ: Xem và thẩm định chính xác 5 GIÂY ĐẦU TIÊN (từ 00:00 đến 00:05) của video.
Tuyệt đối không phán đoán nội dung sau giây thứ 5.

Xuất ra duy nhất một đối tượng JSON hợp lệ theo đúng cấu trúc sau (không kèm giải thích markdown ngoài JSON):
{
  "0-1": {
    "visual": {
      "camera": "tinh | zoom | pan | tilt | handheld",
      "change": null hoặc "mô tả đổi cảnh nếu có",
      "shot_size": "cận | trung | toàn | đặc tả"
    },
    "on_screen_text": [
      {"content": "chữ tiếng Việt hiển thị trên video"}
    ],
    "speech": {
      "content": "lời thoại tiếng Việt trong giây này, hoặc null nếu không có"
    },
    "audio": {
      "music": false,
      "sfx": false,
      "ambient": false,
      "voice": false
    }
  },
  "1-2": { ... },
  "2-3": { ... },
  "3-4": { ... },
  "4-5": { ... }
}
"""


def extract_14_features(parsed_json: Dict[str, Any]) -> Dict[str, Any]:
    """Tổng hợp luật trích xuất 14 đặc trưng từ cấu trúc 5 khoảng giây."""
    feats = {
        "hook_has_speech": 0,
        "hook_has_onscreen_text": 0,
        "hook_has_music": 0,
        "hook_has_sfx": 0,
        "hook_has_ambient": 0,
        "hook_has_voice": 0,
        "hook_n_scene_changes": 0,
        "hook_n_camera_moves": 0,
        "hook_n_speech_segments": 0,
        "hook_n_text_segments": 0,
        "hook_speech_word_count": 0,
        "hook_text_char_count": 0,
        "hook_scene_change_rate": 0.0,
        "hook_avg_words_per_speech_seg": 0.0,
    }
    if not isinstance(parsed_json, dict):
        return feats

    for sec in ["0-1", "1-2", "2-3", "3-4", "4-5"]:
        seg = parsed_json.get(sec)
        if not isinstance(seg, dict):
            continue

        # Audio flags
        audio = seg.get("audio")
        if isinstance(audio, dict):
            for k, feat_name in AUDIO_KEY_MAP.items():
                val = audio.get(k)
                if val is True or (
                    isinstance(val, str)
                    and val.strip().lower() not in ("", "none", "null", "false")
                ):
                    feats[feat_name] = 1

        # Visual changes & camera moves
        visual = seg.get("visual")
        if isinstance(visual, dict):
            chg = visual.get("change") or visual.get("change_from_previous_second")
            if chg and str(chg).strip().lower() not in (
                "",
                "none",
                "null",
                "không có thay đổi",
                "khong",
            ):
                feats["hook_n_scene_changes"] += 1

            cam = visual.get("camera") or visual.get("camera_movement")
            if cam and str(cam).strip().lower() not in (
                "",
                "tinh",
                "static",
                "none",
                "null",
            ):
                feats["hook_n_camera_moves"] += 1

        # Spoken words
        speech = seg.get("speech")
        if isinstance(speech, dict) and speech.get("content"):
            content = str(speech["content"]).strip()
            if content and content.lower() not in ("none", "null"):
                feats["hook_has_speech"] = 1
                feats["hook_n_speech_segments"] += 1
                feats["hook_speech_word_count"] += len(content.split())

        # On-screen text
        ost = seg.get("on_screen_text")
        if isinstance(ost, list) and len(ost) > 0:
            feats["hook_has_onscreen_text"] = 1
            feats["hook_n_text_segments"] += len(ost)
            for item in ost:
                if isinstance(item, dict) and item.get("content"):
                    feats["hook_text_char_count"] += len(str(item["content"]))

    feats["hook_scene_change_rate"] = feats["hook_n_scene_changes"] / 5.0
    if feats["hook_n_speech_segments"] > 0:
        feats["hook_avg_words_per_speech_seg"] = (
            feats["hook_speech_word_count"] / feats["hook_n_speech_segments"]
        )
    return feats


def parse_response_to_json(text: str) -> Dict[str, Any]:
    text_clean = text.strip()
    if text_clean.startswith("```json"):
        text_clean = text_clean[7:]
    elif text_clean.startswith("```"):
        text_clean = text_clean[3:]
    if text_clean.endswith("```"):
        text_clean = text_clean[:-3]
    return json.loads(text_clean.strip())


def run_labeling(
    video_dir: Path,
    output_csv: Path,
    api_key: str,
    model_name: str = "gemini-1.5-flash",
    limit: int | None = None,
) -> None:
    if genai is None:
        raise RuntimeError("Vui lòng cài đặt google-generativeai: pip install google-generativeai")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=SYSTEM_INSTRUCTION,
        generation_config={"response_mime_type": "application/json"},
    )

    video_files = sorted(
        [
            p
            for p in video_dir.iterdir()
            if p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
        ]
    )
    if limit:
        video_files = video_files[:limit]

    print(f"[LABELING] Tìm thấy {len(video_files)} video tại: {video_dir}")
    records = []
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    for i, vpath in enumerate(video_files, 1):
        vid_id = vpath.stem
        print(f"[{i}/{len(video_files)}] Đang upload & phân tích: {vpath.name}...")
        try:
            uploaded = genai.upload_file(str(vpath))
            while uploaded.state.name == "PROCESSING":
                time.sleep(1)
                uploaded = genai.get_file(uploaded.name)

            prompt = (
                "Phân tích chính xác 5 giây đầu (00:00 - 00:05) của video này "
                "và xuất cấu trúc JSON 5 khoảng giây."
            )
            response = model.generate_content([uploaded, prompt])
            parsed = parse_response_to_json(response.text)
            feats = extract_14_features(parsed)
            feats["vid_id"] = vid_id
            feats["video_file"] = vpath.name
            feats["raw_gemini_json"] = response.text
            records.append(feats)

            # Cleanup file trên Gemini để tránh đầy dung lượng quota
            try:
                genai.delete_file(uploaded.name)
            except Exception:
                pass

        except Exception as exc:
            print(f"  [LỖI] {vpath.name}: {exc}")

    df_out = pd.DataFrame(records)
    df_out.to_csv(output_csv, index=False, encoding="utf-8")
    print(f"[HOÀN TẤT] Đã lưu {len(df_out)} bản ghi vào: {output_csv}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Độc lập gán nhãn 14 hook descriptors từ video.")
    parser.add_argument("--video-dir", type=Path, default=ROOT / "data" / "videos", help="Thư mục chứa video MP4")
    parser.add_argument("--output-csv", type=Path, default=OUT_CSV_DEFAULT, help="File CSV kết quả gán nhãn")
    parser.add_argument("--api-key", type=str, default=os.getenv("GEMINI_API_KEY", ""), help="Gemini API Key")
    parser.add_argument("--model", type=str, default="gemini-1.5-flash", help="Tên model Gemini")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số video gán nhãn (ví dụ 100)")
    args = parser.parse_args()

    if not args.api_key:
        print("[LỖI] Chưa cung cấp GEMINI_API_KEY. Vui lòng truyền qua tham số --api-key hoặc biến môi trường.")
        sys.exit(1)

    if not args.video_dir.exists():
        print(f"[LỖI] Thư mục video không tồn tại: {args.video_dir}")
        sys.exit(1)

    run_labeling(args.video_dir, args.output_csv, args.api_key, args.model, args.limit)


if __name__ == "__main__":
    main()
