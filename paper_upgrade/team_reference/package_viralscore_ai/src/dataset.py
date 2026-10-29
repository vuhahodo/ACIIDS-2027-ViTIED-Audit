#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dataset.py
----------
Module tải dữ liệu, xây dựng biến mục tiêu (Viral Score & Breakout Score)
và phân chia dữ liệu theo phương thức chống rò rỉ tác giả (Creator-Disjoint Split).
"""

import os
import sys
import numpy as np
import pandas as pd
from typing import Tuple, List, Generator

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def load_dataset(file_path: str = None) -> pd.DataFrame:
    """
    Tự động tìm và nạp tập dữ liệu (hỗ trợ cả .parquet và .csv).
    Nếu không truyền đường dẫn, sẽ tự động tìm trong thư mục data/.
    """
    if file_path is None or not os.path.exists(file_path):
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", "data", "processed", "dataset_with_breakout_labels.parquet"),
            os.path.join(os.path.dirname(__file__), "..", "data", "processed", "dataset_7046_full_unfiltered.parquet"),
            os.path.join(os.path.dirname(__file__), "..", "data", "merged_7046_multimodal.parquet"),
            os.path.join(os.path.dirname(__file__), "..", "data", "sample_data.parquet"),
            r"D:\DataGoc\merged_7046_multimodal.parquet",
            r"D:\DataGoc\all_data_goc_clean.parquet",
        ]
        for c in candidates:
            if os.path.exists(c):
                file_path = c
                break

    if file_path is None or not os.path.exists(file_path):
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu tại: {file_path}. Vui lòng kiểm tra thư mục data/.")

    print(f"[*] Đang nạp dữ liệu từ: {os.path.abspath(file_path)}")
    if file_path.endswith(".parquet"):
        df = pd.read_parquet(file_path)
    else:
        df = pd.read_csv(file_path, low_memory=False)

    print(f"[✓] Nạp thành công: {df.shape[0]:,} dòng x {df.shape[1]} cột.")
    return df


def compute_viral_score(
    df: pd.DataFrame, 
    lower_q: float = 0.00, 
    upper_q: float = 0.99
) -> pd.Series:
    """
    Tính chỉ số Viral Score (VS) chuẩn hóa theo công thức công bố:
    1. Engagement Rate: ER = (likes + comments + shares + saves) / max(views, 1) * 100
    2. Winsorization: Cắt phân vị tại lower_q và upper_q để khử nhiễu ngoại lai.
    3. Min-Max Scaling: Đưa về thang điểm [0, 100].
    """
    views = pd.to_numeric(df['vid_nview'], errors='coerce').fillna(0).values
    likes = pd.to_numeric(df['vid_nlike'], errors='coerce').fillna(0).values
    comments = pd.to_numeric(df['vid_ncomment'], errors='coerce').fillna(0).values
    shares = pd.to_numeric(df['vid_nshare'], errors='coerce').fillna(0).values
    saves = pd.to_numeric(df['vid_nsave'], errors='coerce').fillna(0).values

    # Tính Engagement Rate (%)
    total_interactions = likes + comments + shares + saves
    denominator = np.maximum(views, 1.0)
    er = (total_interactions / denominator) * 100.0

    # Winsorization
    q_low = float(np.quantile(er, lower_q))
    q_high = float(np.quantile(er, upper_q))

    er_clipped = np.clip(er, q_low, q_high)

    # Min-Max Scaling về [0, 100]
    if q_high > q_low:
        viral_score = 100.0 * (er_clipped - q_low) / (q_high - q_low)
    else:
        viral_score = np.zeros_like(er_clipped)

    return pd.Series(viral_score, index=df.index, name="viral_score")


def get_creator_disjoint_splits(
    df: pd.DataFrame, 
    creator_col: str = "user_name", 
    n_splits: int = 5, 
    seed: int = 42
) -> List[Tuple[np.ndarray, np.ndarray]]:
    """
    Phân chia dữ liệu theo phương thức Creator-Disjoint:
    Đảm bảo 100% video của cùng một creator sẽ NẰM TRONG CÙNG MỘT TẬP (train hoặc val),
    hoàn toàn KHÔNG CÓ sự trùng lặp tác giả giữa tập train và validation (Chống rò rỉ dữ liệu).
    """
    creators = np.array(df[creator_col].astype(str).unique())
    rng = np.random.RandomState(seed)
    rng.shuffle(creators)

    # Chia các nhóm creators thành k folds
    folds = np.array_split(creators, n_splits)

    splits = []
    indices = np.arange(len(df))
    df_creators = df[creator_col].astype(str).values

    for i in range(n_splits):
        val_creators = set(folds[i])
        val_mask = np.isin(df_creators, list(val_creators))
        train_mask = ~val_mask

        train_idx = indices[train_mask]
        val_idx = indices[val_mask]
        splits.append((train_idx, val_idx))

    return splits
