#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_pipeline.py
---------------
Master Pipeline Runner: Chạy tuần tự toàn bộ 4 giai đoạn chuẩn học thuật:
1. Tiền xử lý Target (Bayesian Smoothing + Blom INT) & Gán nhãn Breakout
2. Phân chia Creator-Disjoint 70/15/15 chống rò rỉ tác giả
3. Huấn luyện Mô hình 2 Tầng & Phân tích SHAP sạch không đa cộng tuyến
4. Đánh giá Chỉ số Xếp hạng (Macro Spearman, Kendall, NDCG@5) & Báo cáo
"""

import sys
import os
import subprocess
import time

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def main():
    start_total = time.time()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(base_dir, "src")

    scripts = [
        ("01_preprocess_and_label.py", "Giai đoạn 1: Tiền xử lý Target & Gán nhãn Breakout"),
        ("02_split_creator_disjoint.py", "Giai đoạn 2: Phân chia Creator-Disjoint 70/15/15"),
        ("03_two_stage_train_shap.py", "Giai đoạn 3: Huấn luyện Hai Tầng & Chạy SHAP Sạch"),
        ("04_evaluate_and_benchmark.py", "Giai đoạn 4: Đánh giá Xếp hạng (Macro Spearman, NDCG@5)")
    ]

    print("=" * 80)
    print("      TIKTOK MULTIMODAL VIRAL SCORE AI - TOÀN TRÌNH HUẤN LUYỆN CHUẨN NEURIPS")
    print("=" * 80)

    for script_name, desc in scripts:
        script_path = os.path.join(src_dir, script_name)
        print(f"\n>>> ĐANG THỰC THI: {desc} ({script_name})...")
        t0 = time.time()
        res = subprocess.run([sys.executable, script_path], cwd=base_dir)
        if res.returncode != 0:
            print(f"[!] LỖI trong quá trình chạy {script_name}. Mã lỗi: {res.returncode}")
            sys.exit(res.returncode)
        print(f"    [✓] Hoàn tất sau {time.time() - t0:.1f} giây.")

    print("\n" + "=" * 80)
    print(f"      HOÀN TẤT TOÀN BỘ PIPELINE THÀNH CÔNG RỰC RỠ TRONG {time.time() - start_total:.1f} GIÂY!")
    print("=" * 80)
    print("Các kết quả đã được lưu tại:")
    print("  - data/processed/ (Dữ liệu đã chuẩn hóa)")
    print("  - data/processed/splits/ (Tập chia Train/Val/Test chống rò rỉ)")
    print("  - results/ (Mô hình, Biểu đồ SHAP, và Báo cáo Benchmark)")
    print("=" * 80)

if __name__ == '__main__':
    main()
