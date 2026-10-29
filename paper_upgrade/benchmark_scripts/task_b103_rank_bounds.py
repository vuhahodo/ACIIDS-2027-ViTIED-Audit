#!/usr/bin/env python3
"""
Task B103: Rank-Covariance Decomposition and Bounds (Addendum to G18 / G15)
Reference: ASTRA_DIRECTION.md (Section I.2 and II.1)
Authoritative identities:
  - Average ranks U = rank(y_true), V = rank(pred) standardized to mean 0, variance 1.
  - Decomposition: rho = C_B + C_W
  - Variance shares:
      a = Var(E[U|c]) / Var(U)
      b = Var(E[V|c]) / Var(V)
  - Cauchy-Schwarz bounds:
      |C_B| <= sqrt(a * b)
      |C_W| <= sqrt((1 - a) * (1 - b))
  - Paired contrast:
      h = sqrt(1 - a) * (sqrt(1 - b_1) + sqrt(1 - b_0))
      If delta_rho > 2 * h > 0, then delta_C_B > delta_C_W.
Computed from SAVED predictions only (no refit).
Outputs to:
  - paper_upgrade/artifacts/outcome_sensitivity/rank_bounds.csv
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple, Any

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUT_DIR = ROOT / "paper_upgrade" / "artifacts" / "outcome_sensitivity"
V2_PRED_PATH = ROOT / "paper_upgrade" / "artifacts" / "standard_ab_v2" / "e2_row_predictions.csv"


def compute_rank_covariance_components(
    y_true: np.ndarray,
    pred: np.ndarray,
    creators: np.ndarray
) -> Dict[str, float]:
    """
    Compute exact rank covariance decomposition for a single model:
      rho = C_B + C_W
      a = Var(E[U|c])
      b = Var(E[V|c])
      bound_CB = sqrt(a * b)
      bound_CW = sqrt((1 - a) * (1 - b))
    """
    N = len(y_true)
    if N < 2:
        raise ValueError("Need at least 2 samples.")

    # 1. Average ranks (ties handled by average rank)
    U_raw = rankdata(y_true, method="average")
    V_raw = rankdata(pred, method="average")

    # Standardize to exact population mean 0, variance 1
    u = (U_raw - np.mean(U_raw)) / np.std(U_raw, ddof=0)
    v = (V_raw - np.mean(V_raw)) / np.std(V_raw, ddof=0)

    rho = float(np.mean(u * v))
    spearman_check, _ = spearmanr(y_true, pred)

    # 2. Creator groupings
    unique_creators, inv_idx, counts = np.unique(creators, return_inverse=True, return_counts=True)
    K = len(unique_creators)

    # Creator conditional expectations E[u|c] and E[v|c]
    u_sum = np.bincount(inv_idx, weights=u, minlength=K)
    v_sum = np.bincount(inv_idx, weights=v, minlength=K)
    u_bar = u_sum / counts
    v_bar = v_sum / counts

    # Creator variance shares
    # a = Var(E[u|c]) = sum_c (n_c / N) * u_bar_c^2
    weights = counts / N
    a = float(np.sum(weights * (u_bar ** 2)))
    b = float(np.sum(weights * (v_bar ** 2)))

    # Between-creator covariance: C_B = sum_c (n_c / N) * u_bar_c * v_bar_c
    C_B = float(np.sum(weights * u_bar * v_bar))

    # Within-creator covariance: C_W = sum_c (1/N) * sum_{i in c} (u_i - u_bar_c)(v_i - v_bar_c)
    # Broadcast creator means back to sample items
    u_within = u - u_bar[inv_idx]
    v_within = v - v_bar[inv_idx]
    C_W = float(np.mean(u_within * v_within))

    # Residual variances
    var_u_within = float(np.mean(u_within ** 2))
    var_v_within = float(np.mean(v_within ** 2))

    # Cauchy-Schwarz bounds
    bound_CB = float(np.sqrt(max(0.0, a * b)))
    bound_CW = float(np.sqrt(max(0.0, (1.0 - a) * (1.0 - b))))

    # Assertions
    identity_diff = abs(rho - (C_B + C_W))
    if identity_diff > 1e-12:
        raise AssertionError(f"Rank covariance identity violation: diff={identity_diff}")
    if abs(C_B) > bound_CB + 1e-12:
        raise AssertionError(f"Cauchy-Schwarz |C_B| <= sqrt(ab) violation: |C_B|={abs(C_B)}, bound={bound_CB}")
    if abs(C_W) > bound_CW + 1e-12:
        raise AssertionError(f"Cauchy-Schwarz |C_W| <= sqrt((1-a)(1-b)) violation: |C_W|={abs(C_W)}, bound={bound_CW}")

    return {
        "rho": rho,
        "spearman_check": float(spearman_check),
        "C_B": C_B,
        "C_W": C_W,
        "a_share": a,
        "b_share": b,
        "var_u_within": var_u_within,
        "var_v_within": var_v_within,
        "bound_CB": bound_CB,
        "bound_CW": bound_CW,
        "identity_err": identity_diff,
        "n_samples": N,
        "n_creators": K
    }


def compute_paired_contrast_bounds(
    decomp_0: Dict[str, float],
    decomp_1: Dict[str, float]
) -> Dict[str, Any]:
    """
    Compute paired bounds between comparator (0) and candidate (1):
      delta_rho = rho_1 - rho_0
      delta_CB = C_B1 - C_B0
      delta_CW = C_W1 - C_W0
      h = sqrt(1 - a) * (sqrt(1 - b_1) + sqrt(1 - b_0))
      delta_rho_gt_2h: boolean indicator
    """
    a = decomp_1["a_share"] # same true labels U
    b0 = decomp_0["b_share"]
    b1 = decomp_1["b_share"]

    delta_rho = decomp_1["rho"] - decomp_0["rho"]
    delta_CB = decomp_1["C_B"] - decomp_0["C_B"]
    delta_CW = decomp_1["C_W"] - decomp_0["C_W"]

    h = float(np.sqrt(max(0.0, 1.0 - a)) * (np.sqrt(max(0.0, 1.0 - b1)) + np.sqrt(max(0.0, 1.0 - b0))))
    delta_rho_gt_2h = bool((delta_rho > 2.0 * h) and (delta_rho > 0.0))

    if abs(delta_CW) > h + 1e-12:
        raise AssertionError(f"Within-creator contrast bound violation: |delta_CW|={abs(delta_CW)}, h={h}")

    return {
        "delta_rho": delta_rho,
        "delta_CB": delta_CB,
        "delta_CW": delta_CW,
        "h_bound": h,
        "two_h": 2.0 * h,
        "delta_rho_gt_2h": delta_rho_gt_2h
    }


def analyze_saved_predictions(
    df_eval: pd.DataFrame,
    source_label: str
) -> pd.DataFrame:
    """Analyze all budgets and contrasts in saved predictions."""
    records = []

    # Detect model columns
    pred_cols = [c for c in df_eval.columns if c.startswith("pred_")]
    y_true = df_eval["y_true"].to_numpy(dtype=float)
    creators = df_eval["user_name"].to_numpy()

    decomps = {}
    for col in pred_cols:
        pred_vals = df_eval[col].to_numpy(dtype=float)
        decomp = compute_rank_covariance_components(y_true, pred_vals, creators)
        decomps[col] = decomp

        records.append({
            "source": source_label,
            "type": "arm",
            "model_or_contrast": col,
            "rho": decomp["rho"],
            "C_B": decomp["C_B"],
            "C_W": decomp["C_W"],
            "a_share_U": decomp["a_share"],
            "b_share_V": decomp["b_share"],
            "bound_CB": decomp["bound_CB"],
            "bound_CW": decomp["bound_CW"],
            "identity_err": decomp["identity_err"],
            "h_bound": np.nan,
            "two_h": np.nan,
            "delta_rho_gt_2h": np.nan,
            "n_samples": decomp["n_samples"],
            "n_creators": decomp["n_creators"]
        })

    # Paired Contrasts
    pairs = []
    if "pred_CatBoost_B" in decomps and "pred_CatBoost_A" in decomps:
        pairs.append(("B_minus_A", "pred_CatBoost_A", "pred_CatBoost_B"))
    if "pred_CatBoost_B_E5" in decomps and "pred_CatBoost_B" in decomps:
        pairs.append(("B_E5_minus_B", "pred_CatBoost_B", "pred_CatBoost_B_E5"))
    if "pred_CatBoost_B_E5" in decomps and "pred_CatBoost_A" in decomps:
        pairs.append(("B_E5_minus_A", "pred_CatBoost_A", "pred_CatBoost_B_E5"))

    for c_name, base_col, cand_col in pairs:
        pair_res = compute_paired_contrast_bounds(decomps[base_col], decomps[cand_col])
        d0, d1 = decomps[base_col], decomps[cand_col]

        records.append({
            "source": source_label,
            "type": "contrast",
            "model_or_contrast": c_name,
            "rho": pair_res["delta_rho"],
            "C_B": pair_res["delta_CB"],
            "C_W": pair_res["delta_CW"],
            "a_share_U": d1["a_share"],
            "b_share_V": d1["b_share"], # candidate b share
            "bound_CB": np.nan,
            "bound_CW": np.nan,
            "identity_err": 0.0,
            "h_bound": pair_res["h_bound"],
            "two_h": pair_res["two_h"],
            "delta_rho_gt_2h": pair_res["delta_rho_gt_2h"],
            "n_samples": d1["n_samples"],
            "n_creators": d1["n_creators"]
        })

    return pd.DataFrame(records)


def main():
    print("=" * 70)
    print("Task B103: Rank-Covariance Decomposition & Bounds")
    print("=" * 70)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_results = []

    # 1. Evaluate on Frozen v2 Benchmark (CatBoost latest y1 across all 5 seeds)
    if V2_PRED_PATH.exists():
        print(f"Loading frozen v2 predictions from {V2_PRED_PATH}...", flush=True)
        df_v2 = pd.read_csv(V2_PRED_PATH)
        sub_v2 = df_v2[(df_v2.snapshot == "latest") & (df_v2.target == "y1")].copy()
        res_v2 = analyze_saved_predictions(sub_v2, source_label="v2_frozen_latest_y1")
        all_results.append(res_v2)
        print("Processed frozen v2 predictions successfully.", flush=True)

    df_out = pd.concat(all_results, ignore_index=True)
    out_csv = OUT_DIR / "rank_bounds.csv"
    df_out.to_csv(out_csv, index=False)
    print(f"Saved rank covariance bounds to {out_csv} ({len(df_out)} rows).")


if __name__ == "__main__":
    main()
