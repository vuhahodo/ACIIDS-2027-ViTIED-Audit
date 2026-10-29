#!/usr/bin/env python3
"""
Kiểm toán độ đồng thuận (Inter-Rater Reliability) & Chốt nhãn cuối cùng (Adjudication).
- So sánh nhãn mới độc lập (Gemini hoặc Người) với nhãn đối chứng.
- Tính Cohen's Kappa, Observed Agreement cho các biến phân loại/nhị phân.
- Tính Spearman Rank Correlation rho, MAE cho các biến đếm/tần suất.
- Xuất danh sách các ca bất đồng (disagreements) để hội đồng chuyên gia chốt Gold Standard.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

# Đảm bảo in tiếng Việt trên console Windows không bị lỗi cp1252
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score, confusion_matrix

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = ROOT / "paper_upgrade" / "artifacts"
DEFAULT_NEW_LABELS = ARTIFACTS_DIR / "independent_gemini_hook_labels.csv"
DEFAULT_REF_LABELS = ARTIFACTS_DIR / "precomputed_hook_features.csv"

BINARY_FEATS = [
    "hook_has_speech",
    "hook_has_onscreen_text",
    "hook_has_music",
    "hook_has_sfx",
    "hook_has_ambient",
    "hook_has_voice",
]

COUNT_FEATS = [
    "hook_n_scene_changes",
    "hook_n_camera_moves",
    "hook_n_speech_segments",
    "hook_n_text_segments",
    "hook_speech_word_count",
    "hook_text_char_count",
    "hook_scene_change_rate",
    "hook_avg_words_per_speech_seg",
]


def kappa_interpretation(k: float) -> str:
    if k < 0.0:
        return "Poor (< 0.0)"
    elif k <= 0.20:
        return "Slight (0.00 - 0.20)"
    elif k <= 0.40:
        return "Fair (0.21 - 0.40)"
    elif k <= 0.60:
        return "Moderate (0.41 - 0.60)"
    elif k <= 0.80:
        return "Substantial (0.61 - 0.80)"
    else:
        return "Almost Perfect (0.81 - 1.00)"


def run_audit(new_csv: Path, ref_csv: Path, out_dir: Path) -> None:
    if not new_csv.exists():
        print(f"[LỖI] File nhãn mới không tồn tại: {new_csv}")
        return
    if not ref_csv.exists():
        print(f"[LỖI] File nhãn đối chứng không tồn tại: {ref_csv}")
        return

    df_new = pd.read_csv(new_csv)
    df_ref = pd.read_csv(ref_csv)

    # Đảm bảo vid_id ở dạng chuỗi đồng nhất
    df_new["vid_id"] = df_new["vid_id"].astype(str)
    df_ref["vid_id"] = df_ref["vid_id"].astype(str)

    # Merge theo vid_id
    merged = pd.merge(df_new, df_ref, on="vid_id", suffixes=("_rater2", "_rater1"))
    n_common = len(merged)
    print(f"[AUDIT] Số video chung được so sánh: {n_common}")

    if n_common == 0:
        print("[CẢNH BÁO] Không tìm thấy video nào trùng vid_id giữa hai file!")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    report_rows = []
    disagreements = []

    print("\n--- 1. KẾT QUẢ ĐỘ ĐỒNG THUẬN BIẾN NHỊ PHÂN (COHEN'S KAPPA) ---")
    for feat in BINARY_FEATS:
        col_new = f"{feat}_rater2"
        col_ref = f"{feat}_rater1"
        if col_new not in merged.columns or col_ref not in merged.columns:
            continue

        y_true = merged[col_ref].astype(int)
        y_pred = merged[col_new].astype(int)

        kappa = cohen_kappa_score(y_true, y_pred)
        obs_agree = (y_true == y_pred).mean() * 100.0
        cm = confusion_matrix(y_true, y_pred, labels=[0, 1])

        interp = kappa_interpretation(kappa)
        print(f"  * {feat:25s}: Kappa = {kappa:+.4f} ({interp:16s}) | Agreement = {obs_agree:5.1f}%")

        report_rows.append({
            "feature": feat,
            "type": "binary",
            "cohen_kappa": round(kappa, 4),
            "observed_agreement_pct": round(obs_agree, 2),
            "interpretation": interp,
            "spearman_rho": np.nan,
            "mae": round(np.abs(y_true - y_pred).mean(), 4),
            "confusion_matrix_TN_FP_FN_TP": f"{cm[0,0]}_{cm[0,1]}_{cm[1,0]}_{cm[1,1]}",
        })

        # Lưu các bản ghi bị lệch nhãn để phân xử
        diff_idx = merged[y_true != y_pred].index
        for idx in diff_idx:
            row = merged.loc[idx]
            disagreements.append({
                "vid_id": row["vid_id"],
                "feature": feat,
                "rater1_reference": row[col_ref],
                "rater2_independent": row[col_new],
                "final_adjudicated_label": "",  # Cột để chuyên gia điền chốt
                "adjudicator_notes": "",
            })

    print("\n--- 2. KẾT QUẢ TƯƠNG QUAN BIẾN ĐẾM/TỐC ĐỘ (SPEARMAN RHO & MAE) ---")
    for feat in COUNT_FEATS:
        col_new = f"{feat}_rater2"
        col_ref = f"{feat}_rater1"
        if col_new not in merged.columns or col_ref not in merged.columns:
            continue

        y_ref = merged[col_ref].astype(float)
        y_new = merged[col_new].astype(float)

        rho, pval = spearmanr(y_ref, y_new)
        mae = np.abs(y_ref - y_new).mean()
        obs_agree = (y_ref == y_new).mean() * 100.0

        print(f"  * {feat:28s}: Spearman rho = {rho:+.4f} (p={pval:.2e}) | MAE = {mae:.3f}")

        report_rows.append({
            "feature": feat,
            "type": "count/continuous",
            "cohen_kappa": np.nan,
            "observed_agreement_pct": round(obs_agree, 2),
            "interpretation": f"Spearman rho {rho:+.4f}",
            "spearman_rho": round(rho, 4),
            "mae": round(mae, 4),
            "confusion_matrix_TN_FP_FN_TP": "",
        })

    # Lưu bảng tổng kết
    df_report = pd.DataFrame(report_rows)
    report_csv = out_dir / "cohen_kappa_audit_summary.csv"
    df_report.to_csv(report_csv, index=False, encoding="utf-8")
    print(f"\n[LƯU KẾT QUẢ] Bảng tổng kết độ đồng thuận: {report_csv}")

    # Lưu danh sách bất đồng để phân xử
    df_disagree = pd.DataFrame(disagreements)
    disagree_csv = out_dir / "hook_disagreements_for_adjudication.csv"
    df_disagree.to_csv(disagree_csv, index=False, encoding="utf-8")
    print(f"[PHÂN XỬ] Đã lưu {len(df_disagree)} trường hợp bất đồng vào: {disagree_csv}")
    print("  -> Bạn chỉ cần mở file này trong Excel để chốt nhãn 'final_adjudicated_label'!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm toán Cohen's Kappa giữa 2 nguồn gán nhãn.")
    parser.add_argument("--new-csv", type=Path, default=DEFAULT_NEW_LABELS, help="File nhãn mới độc lập")
    parser.add_argument("--ref-csv", type=Path, default=DEFAULT_REF_LABELS, help="File nhãn đối chứng cũ")
    parser.add_argument("--out-dir", type=Path, default=ARTIFACTS_DIR, help="Thư mục lưu báo cáo")
    args = parser.parse_args()

    run_audit(args.new_csv, args.ref_csv, args.out_dir)


if __name__ == "__main__":
    main()
