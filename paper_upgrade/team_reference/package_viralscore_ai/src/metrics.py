#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
metrics.py
----------
Hệ thống đo lường hiệu năng xếp hạng và hồi quy chuẩn quốc tế:
- Spearman Rank Correlation (ρ)
- Kendall's Tau (τ)
- Coefficient of Determination (R²)
- Mean Absolute Error (MAE)
- Top-K Precision (Precision@10%)
- Top-K NDCG (NDCG@10%)
"""

import numpy as np
from typing import Dict

def compute_rank(arr: np.ndarray) -> np.ndarray:
    """Tính thứ hạng (rank) của mảng số học bằng numpy thuần túy."""
    temp = np.argsort(arr)
    ranks = np.empty_like(temp)
    ranks[temp] = np.arange(len(arr))
    return ranks.astype(float)

def compute_spearman(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Tính Spearman Rank Correlation."""
    try:
        from scipy.stats import spearmanr
        val, _ = spearmanr(y_true, y_pred)
        return float(val) if not np.isnan(val) else 0.0
    except ImportError:
        # Fallback tính bằng Pearson trên thứ hạng
        r_true = compute_rank(y_true)
        r_pred = compute_rank(y_pred)
        if np.std(r_true) == 0 or np.std(r_pred) == 0:
            return 0.0
        return float(np.corrcoef(r_true, r_pred)[0, 1])

def compute_kendall(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Tính Kendall's Tau."""
    try:
        from scipy.stats import kendalltau
        val, _ = kendalltau(y_true, y_pred)
        return float(val) if not np.isnan(val) else 0.0
    except ImportError:
        return 0.0

def compute_r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Tính hệ số R² (Coefficient of Determination)."""
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    if ss_tot == 0:
        return 0.0
    return float(1.0 - (ss_res / ss_tot))

def compute_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Tính Mean Absolute Error (MAE)."""
    return float(np.mean(np.abs(y_true - y_pred)))

def compute_topk_precision(y_true: np.ndarray, y_pred: np.ndarray, k_ratio: float = 0.10) -> float:
    """Tính Precision@Top10% (tỷ lệ các video viral thực sự được mô hình chọn trúng)."""
    n = len(y_true)
    k = max(1, int(n * k_ratio))

    top_true_idx = set(np.argsort(y_true)[-k:])
    top_pred_idx = set(np.argsort(y_pred)[-k:])

    overlap = len(top_true_idx.intersection(top_pred_idx))
    return float(overlap / k)

def evaluate_all_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Tổng hợp toàn bộ chỉ số đánh giá thành một từ điển."""
    return {
        "Spearman": round(compute_spearman(y_true, y_pred), 4),
        "Kendall": round(compute_kendall(y_true, y_pred), 4),
        "R2": round(compute_r2(y_true, y_pred), 4),
        "MAE": round(compute_mae(y_true, y_pred), 4),
        "Precision@10%": round(compute_topk_precision(y_true, y_pred, 0.10), 4)
    }
