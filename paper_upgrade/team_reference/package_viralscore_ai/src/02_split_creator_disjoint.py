#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_split_creator_disjoint.py
----------------------------
1. Áp dụng GroupShuffleSplit theo creator (user_name) chia 70/15/15.
2. Đảm bảo triệt để: U_train ∩ U_val ∩ U_test = ∅ (Chống rò rỉ sinh trắc học).
3. Xuất 3 file chỉ mục:
   - data/processed/splits/train_split.csv
   - data/processed/splits/val_split.csv
   - data/processed/splits/test_split.csv
"""

import sys
import os
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def main():
    print("=" * 75)
    print(" [STAGE 2] PHÂN CHIA DỮ LIỆU CREATOR-DISJOINT 70 / 15 / 15 CHỐNG RÒ RỈ")
    print("=" * 75)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    in_parquet = os.path.join(base_dir, "data", "processed", "dataset_with_breakout_labels.parquet")
    if not os.path.exists(in_parquet):
        in_parquet = r"D:\DataGoc\dataset_with_breakout_labels.parquet"

    print(f"[*] Đang tải dữ liệu từ: {in_parquet}")
    df = pd.read_parquet(in_parquet)
    creator_col = 'user_name'

    # Bước 1: Chia 70% Train, 30% Còn lại (Val + Test)
    gss_train = GroupShuffleSplit(n_splits=1, train_size=0.70, random_state=42)
    train_idx, rem_idx = next(gss_train.split(df, groups=df[creator_col]))

    df_train = df.iloc[train_idx].copy()
    df_rem = df.iloc[rem_idx].copy()

    # Bước 2: Chia 30% còn lại thành 50/50 (15% Val và 15% Test)
    gss_val = GroupShuffleSplit(n_splits=1, train_size=0.50, random_state=43)
    val_idx_rel, test_idx_rel = next(gss_val.split(df_rem, groups=df_rem[creator_col]))

    df_val = df_rem.iloc[val_idx_rel].copy()
    df_test = df_rem.iloc[test_idx_rel].copy()

    # Gán nhãn split
    df_train['split'] = 'train'
    df_val['split'] = 'val'
    df_test['split'] = 'test'

    # Kiểm định rò rỉ (Assertion Check)
    u_train = set(df_train[creator_col].dropna().unique())
    u_val = set(df_val[creator_col].dropna().unique())
    u_test = set(df_test[creator_col].dropna().unique())

    assert len(u_train.intersection(u_val)) == 0, "LỖI: Trùng lặp creator giữa Train và Val!"
    assert len(u_train.intersection(u_test)) == 0, "LỖI: Trùng lặp creator giữa Train và Test!"
    assert len(u_val.intersection(u_test)) == 0, "LỖI: Trùng lặp creator giữa Val và Test!"

    print("\n[✓] KIỂM ĐỊNH THÀNH CÔNG: KHÔNG CÓ RÒ RỈ SINH TRẮC HỌC TÁC GIẢ!")
    print(f"    - Tập Train: {len(df_train):,} video ({len(u_train)} Creators, {len(u_train)/df[creator_col].nunique()*100:.1f}%)")
    print(f"    - Tập Val:   {len(df_val):,} video ({len(u_val)} Creators, {len(u_val)/df[creator_col].nunique()*100:.1f}%)")
    print(f"    - Tập Test:  {len(df_test):,} video ({len(u_test)} Creators, {len(u_test)/df[creator_col].nunique()*100:.1f}%)")

    # Xuất các file split
    split_dir = os.path.join(base_dir, "data", "processed", "splits")
    os.makedirs(split_dir, exist_ok=True)
    goc_split_dir = r"D:\DataGoc\splits"
    os.makedirs(goc_split_dir, exist_ok=True)

    p_train = os.path.join(split_dir, "train_split.csv")
    p_val = os.path.join(split_dir, "val_split.csv")
    p_test = os.path.join(split_dir, "test_split.csv")

    df_train.to_csv(p_train, index=False, encoding='utf-8-sig')
    df_val.to_csv(p_val, index=False, encoding='utf-8-sig')
    df_test.to_csv(p_test, index=False, encoding='utf-8-sig')

    df_train.to_csv(os.path.join(goc_split_dir, "train_split.csv"), index=False, encoding='utf-8-sig')
    df_val.to_csv(os.path.join(goc_split_dir, "val_split.csv"), index=False, encoding='utf-8-sig')
    df_test.to_csv(os.path.join(goc_split_dir, "test_split.csv"), index=False, encoding='utf-8-sig')

    print(f"\n[✓] Đã xuất 3 file splits tại: {split_dir}")
    print("=" * 75)

if __name__ == '__main__':
    main()
