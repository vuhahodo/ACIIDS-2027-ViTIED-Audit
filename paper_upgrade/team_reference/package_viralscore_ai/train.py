#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
train.py
--------
Điểm khởi chạy duy nhất (One-click Entrypoint) để huấn luyện AI dự đoán TikTok Viral Score.
Hỗ trợ:
- Phân chia Creator-Disjoint 5-Fold (chống rò rỉ tác giả 100%).
- 4 Bộ đặc trưng tiến trình: Set A (Metadata), Set B (Text), Set C (Creator History), Set D (Multimodal AI).
- 5 Thuật toán: LightGBM, XGBoost, CatBoost, Random Forest, Linear Regression.
- Báo cáo kết quả chuẩn học thuật: Spearman (Mean ± Std), Kendall, R2, MAE, Precision@10%.
"""

import os
import sys
import argparse
import time
import numpy as np
import pandas as pd

# Thiết lập hiển thị tiếng Việt trên Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Thêm thư mục gốc vào PYTHONPATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from src.dataset import load_dataset, compute_viral_score, get_creator_disjoint_splits
from src.features import FeatureExtractor
from src.models import get_model
from src.metrics import evaluate_all_metrics

def run_single_experiment(
    df: pd.DataFrame, 
    viral_scores: pd.Series, 
    splits: list, 
    model_name: str, 
    feature_set: str, 
    seed: int = 42
) -> dict:
    """Chạy thực nghiệm 5-fold Creator-Disjoint cho một cặp (Model, FeatureSet)."""
    print(f"\n>> Đang huấn luyện: [{model_name.upper()}] với [{feature_set}] (5 Folds Creator-Disjoint)...")
    
    fold_metrics = []
    start_time = time.time()

    for fold_idx, (train_idx, val_idx) in enumerate(splits, 1):
        df_train = df.iloc[train_idx]
        df_val = df.iloc[val_idx]

        y_train = viral_scores.iloc[train_idx].values
        y_val = viral_scores.iloc[val_idx].values

        # 1. Trích xuất đặc trưng (Fit trên train, transform trên val)
        fe = FeatureExtractor(feature_set=feature_set)
        X_train = fe.fit_transform(df_train)
        X_val = fe.transform(df_val)

        # 2. Khởi tạo và huấn luyện mô hình
        model = get_model(model_name, random_state=seed + fold_idx)
        model.fit(X_train, y_train)

        # 3. Dự đoán và đo lường
        y_pred = model.predict(X_val)
        metrics = evaluate_all_metrics(y_val, y_pred)
        fold_metrics.append(metrics)

    elapsed = time.time() - start_time

    # Tổng hợp Mean ± Std qua 5 Folds
    summary = {
        "Model": model_name.upper(),
        "FeatureSet": feature_set,
        "Time (s)": round(elapsed, 1)
    }

    metric_keys = ["Spearman", "Kendall", "R2", "MAE", "Precision@10%"]
    for k in metric_keys:
        vals = [m[k] for m in fold_metrics]
        mean_val = np.mean(vals)
        std_val = np.std(vals)
        summary[f"{k} (mean)"] = round(mean_val, 4)
        summary[f"{k} (std)"] = round(std_val, 4)
        summary[k] = f"{mean_val:.4f} ± {std_val:.4f}"

    return summary

def main():
    parser = argparse.ArgumentParser(description="Hệ thống Huấn luyện AI Dự đoán TikTok Viral Score")
    parser.add_argument("--data", type=str, default=None, help="Đường dẫn tới file parquet hoặc csv")
    parser.add_argument("--model", type=str, default="lightgbm", choices=["lightgbm", "xgboost", "catboost", "random_forest", "linear_regression", "all"], help="Thuật toán huấn luyện")
    parser.add_argument("--feature_set", type=str, default="SetD", choices=["SetA", "SetB", "SetC", "SetD", "all"], help="Bộ đặc trưng")
    parser.add_argument("--n_splits", type=int, default=5, help="Số folds phân chia Creator-Disjoint")
    parser.add_argument("--seed", type=int, default=42, help="Random seed tái lập kết quả")
    parser.add_argument("--out_csv", type=str, default="benchmark_results.csv", help="Tên file lưu kết quả so sánh")
    args = parser.parse_args()

    print("=" * 75)
    print("      TIKTOK VIRAL SCORE AI - END-TO-END TRAINING PIPELINE")
    print("=" * 75)

    # 1. Nạp dữ liệu
    df = load_dataset(args.data)

    # 2. Xây dựng Target Viral Score
    print("[*] Đang xây dựng mục tiêu học (Viral Score winsorized 99th percentile)...")
    viral_scores = compute_viral_score(df)

    # 3. Phân chia Creator-Disjoint
    print(f"[*] Phân chia {args.n_splits}-Fold Creator-Disjoint chống rò rỉ tác giả...")
    splits = get_creator_disjoint_splits(df, creator_col="user_name", n_splits=args.n_splits, seed=args.seed)

    # 4. Xác định danh sách models và feature sets cần chạy
    models_to_run = [args.model] if args.model != "all" else ["linear_regression", "random_forest", "lightgbm", "xgboost", "catboost"]
    sets_to_run = [args.feature_set] if args.feature_set != "all" else ["SetA", "SetB", "SetC", "SetD"]

    results = []

    for f_set in sets_to_run:
        for m_name in models_to_run:
            try:
                res = run_single_experiment(df, viral_scores, splits, m_name, f_set, args.seed)
                results.append(res)
                print(f"  [✓] Hoàn thành: Spearman = {res['Spearman']} | R2 = {res['R2']} | Precision@10% = {res['Precision@10%']}")
            except Exception as e:
                print(f"  [!] Bỏ qua ({m_name} + {f_set}): {e}")

    if not results:
        print("[!] Không có thực nghiệm nào hoàn tất thành công.")
        return

    # 5. Xuất bảng kết quả tổng hợp
    df_res = pd.DataFrame(results)
    out_cols = ["FeatureSet", "Model", "Spearman", "Kendall", "R2", "MAE", "Precision@10%", "Time (s)"]
    display_df = df_res[[c for c in out_cols if c in df_res.columns]]

    print("\n" + "=" * 75)
    print("                    BẢNG KẾT QUẢ THỰC NGHIỆM TỔNG HỢP")
    print("=" * 75)
    print(display_df.to_string(index=False))
    print("=" * 75)

    # Lưu kết quả
    out_path = os.path.join(BASE_DIR, args.out_csv)
    df_res.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n[✓] Đã lưu toàn bộ kết quả benchmark vào: {out_path}")

if __name__ == "__main__":
    main()
