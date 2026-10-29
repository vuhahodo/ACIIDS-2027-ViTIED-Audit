#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_evaluate_and_benchmark.py
----------------------------
Đánh giá hiệu năng xếp hạng trên tập Test hoàn toàn mới (54 Unseen Creators):
1. Macro Within-Creator Spearman Correlation (rho_macro)
2. Kendall's Tau (tau)
3. Precision@Top10%
4. NDCG@5
5. Xuất báo cáo Markdown và JSON vào thư mục results/.
"""

import sys
import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def compute_ndcg_at_k(y_true, y_pred, k=5):
    """Tính Normalized Discounted Cumulative Gain tại Top K."""
    if len(y_true) < k:
        k = len(y_true)
    if k == 0:
        return 0.0

    # Thứ tự theo dự đoán
    order_pred = np.argsort(y_pred)[::-1][:k]
    # Thứ tự lý tưởng theo nhãn thật
    order_ideal = np.argsort(y_true)[::-1][:k]

    # Điểm liên quan (min-max scale về [0, 1] nếu có âm)
    y_min, y_max = np.min(y_true), np.max(y_true)
    if y_max > y_min:
        rel = (y_true - y_min) / (y_max - y_min)
    else:
        rel = np.ones_like(y_true)

    dcg = np.sum((2.0 ** rel[order_pred] - 1.0) / np.log2(np.arange(2, k + 2)))
    idcg = np.sum((2.0 ** rel[order_ideal] - 1.0) / np.log2(np.arange(2, k + 2)))

    return float(dcg / idcg) if idcg > 0 else 0.0

def main():
    print("=" * 75)
    print(" [STAGE 4] ĐÁNH GIÁ CHỈ SỐ XẾP HẠNG HỌC THUẬT TRÊN TẬP TEST ĐỘC LẬP")
    print("=" * 75)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_path = os.path.join(base_dir, "data", "processed", "splits", "test_split_with_predictions.csv")
    res_dir = os.path.join(base_dir, "results")

    if not os.path.exists(test_path):
        print(f"[!] Chưa tìm thấy {test_path}. Đang chạy stage 3...")
        import subprocess
        subprocess.run([sys.executable, os.path.join(base_dir, "src", "03_two_stage_train_shap.py")], check=True)

    df_test = pd.read_csv(test_path, low_memory=False)
    print(f"[*] Đang đánh giá trên {len(df_test):,} video của {df_test['user_name'].nunique()} Creators chưa từng thấy...")

    y_true = df_test['target_normalized_gaussian'].values
    y_pred = df_test['final_predicted_score'].values

    # 1. Macro Within-Creator Spearman
    creator_col = 'user_name'
    spearman_per_creator = []
    eligible_creators = 0

    for c_id, group in df_test.groupby(creator_col):
        if len(group) >= 5:  # Tiêu chuẩn học thuật: creator có >= 5 video
            yt = group['target_normalized_gaussian'].values
            yp = group['final_predicted_score'].values
            if np.std(yt) > 1e-6 and np.std(yp) > 1e-6:
                corr, _ = stats.spearmanr(yt, yp)
                if not np.isnan(corr):
                    spearman_per_creator.append(corr)
                    eligible_creators += 1

    macro_spearman = float(np.mean(spearman_per_creator)) if spearman_per_creator else 0.0
    macro_spearman_std = float(np.std(spearman_per_creator)) if spearman_per_creator else 0.0

    # 2. Kendall's Tau toàn cục trên Test
    kendall_tau, _ = stats.kendalltau(y_true, y_pred)
    kendall_tau = float(kendall_tau) if not np.isnan(kendall_tau) else 0.0

    # 3. Precision@Top10%
    n = len(df_test)
    k10 = max(1, int(n * 0.10))
    top_true = set(np.argsort(y_true)[-k10:])
    top_pred = set(np.argsort(y_pred)[-k10:])
    precision_10 = float(len(top_true.intersection(top_pred)) / k10)

    # 4. NDCG@5
    ndcg_5_list = []
    for c_id, group in df_test.groupby(creator_col):
        if len(group) >= 5:
            yt = group['target_normalized_gaussian'].values
            yp = group['final_predicted_score'].values
            ndcg_5_list.append(compute_ndcg_at_k(yt, yp, k=5))
    macro_ndcg5 = float(np.mean(ndcg_5_list)) if ndcg_5_list else 0.0

    # 5. MAE
    mae = float(np.mean(np.abs(y_true - y_pred)))

    # In kết quả
    print("\n" + "=" * 75)
    print("      KẾT QUẢ ĐỐI CHUẨN THỰC NGHIỆM TRÊN TẬP TEST (CREATOR-DISJOINT)")
    print("=" * 75)
    print(f"  * Macro Within-Creator Spearman (rho_macro) : {macro_spearman:+.4f} ± {macro_spearman_std:.4f} (trên {eligible_creators} Creators)")
    print(f"  * Kendall's Tau (tau)                        : {kendall_tau:+.4f}")
    print(f"  * Macro NDCG@5                               : {macro_ndcg5:.4f}")
    print(f"  * Precision@Top10%                           : {precision_10:.4f} ({precision_10*100:.1f}% trúng video viral)")
    print(f"  * Mean Absolute Error (MAE)                  : {mae:.4f}")
    print("=" * 75)

    # Lưu file JSON & Markdown
    eval_report = {
        "dataset": "TikTok ViTIED-Hook 7,001 Cleaned",
        "evaluation_protocol": "Creator-Disjoint (54 Unseen Test Creators)",
        "metrics": {
            "Macro_Spearman_rho": round(macro_spearman, 4),
            "Macro_Spearman_std": round(macro_spearman_std, 4),
            "Kendall_tau": round(kendall_tau, 4),
            "Macro_NDCG@5": round(macro_ndcg5, 4),
            "Precision@Top10%": round(precision_10, 4),
            "MAE": round(mae, 4)
        }
    }

    report_json_path = os.path.join(res_dir, "test_evaluation_report.json")
    with open(report_json_path, 'w', encoding='utf-8') as f:
        json.dump(eval_report, f, indent=4)

    # Markdown Table
    md_content = f"""# Benchmark Evaluation Report (Creator-Disjoint Test Set)

| Metric | Score (Mean ± Std) | Meaning |
| :--- | :---: | :--- |
| **Macro Within-Creator Spearman ($\rho$)** | **{macro_spearman:+.4f} ± {macro_spearman_std:.4f}** | Khả năng xếp hạng trong nội bộ từng tác giả unseen |
| **Kendall's Tau ($\tau$)** | **{kendall_tau:+.4f}** | Độ đồng thuận cặp đôi thứ bậc |
| **Macro NDCG@5** | **{macro_ndcg5:.4f}** | Năng lực đề xuất trúng video bứt phá Top 5 |
| **Precision@Top10%** | **{precision_10:.4f}** | Tỷ lệ nhặt trúng 10% video viral nhất |
| **Mean Absolute Error (MAE)** | **{mae:.4f}** | Sai số chuẩn hóa trên thang điểm Gaussian |
"""
    with open(os.path.join(res_dir, "benchmark_table.md"), 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f"\n[✓] Đã xuất báo cáo tại:")
    print(f"    - {report_json_path}")
    print(f"    - {os.path.join(res_dir, 'benchmark_table.md')}")
    print("=" * 75)

if __name__ == '__main__':
    main()
