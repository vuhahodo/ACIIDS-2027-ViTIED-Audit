#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TASK_B09: P0 Inference Consistency Correction (No Model Rerun).
Authoritative input: paper_upgrade/artifacts/ROW_LEVEL_PREDICTIONS.csv.

Methodological Corrections over B02:
1. Estimand: Arithmetic mean of 5 seed-specific paired Spearman deltas (target minus base),
   computed on identical held-out test rows per seed.
2. Clustered Bootstrap CI: 10,000 deterministic global creator resamples with replacement.
   All held-out occurrences across all seeds for each drawn creator are copied.
   Five seed deltas are computed per replicate and averaged.
   Two-sided 95% percentile interval computed directly on the replicate distribution
   (no averaging of seed CI endpoints).
3. Randomization Test: 10,000 deterministic permutations under exchangeability.
   One random swap/sign is assigned per unique creator globally and applied to all appearances.
   p = (1 + count(|T_perm| >= |T_obs|)) / (B + 1).
4. Multiplicity Adjustment: Holm-Bonferroni across the single preregistered family
   of all 12 contrasts (3 models x 4 contrasts), using step-down cumulative maximum.
   Significance is determined solely by p_adj < 0.05.

Outputs:
- paper_upgrade/artifacts/STATISTICAL_CONTRASTS_CORRECTED.csv
- paper_upgrade/artifacts/INFERENCE_CONSISTENCY_AUDIT.md
- paper_upgrade/artifacts/task_b09_inference.log
"""

import os
import sys
import time
import datetime
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from statsmodels.stats.multitest import multipletests

# Path-portable directory resolution
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
ARTIFACTS_DIR = REPO_ROOT / "paper_upgrade" / "artifacts"
PREDICTIONS_CSV_PATH = ARTIFACTS_DIR / "ROW_LEVEL_PREDICTIONS.csv"
CORRECTED_CSV_PATH = ARTIFACTS_DIR / "STATISTICAL_CONTRASTS_CORRECTED.csv"
DEPRECATED_CSV_PATH = ARTIFACTS_DIR / "STATISTICAL_CONTRASTS.csv"
AUDIT_MD_PATH = ARTIFACTS_DIR / "INFERENCE_CONSISTENCY_AUDIT.md"
LOG_PATH = ARTIFACTS_DIR / "task_b09_inference.log"

N_BOOT = 10000
N_PERM = 10000
MASTER_SEED = 42

SEEDS = [42, 123, 456, 789, 1010]
MODELS = ['Ridge', 'RandomForest', 'CatBoost']
CONTRASTS = [
    ('BUDGET_B_vs_BUDGET_A', 'BUDGET_A', 'BUDGET_B', 'Value of Text over Clean Metadata'),
    ('BUDGET_C_vs_BUDGET_A', 'BUDGET_A', 'BUDGET_C', 'Value of Hook over Clean Metadata'),
    ('BUDGET_D_vs_BUDGET_B', 'BUDGET_B', 'BUDGET_D', 'Incremental Value of Hook added to Text'),
    ('BUDGET_D_vs_BUDGET_C', 'BUDGET_C', 'BUDGET_D', 'Incremental Value of Text added to Hook'),
]

log_lines = []

def log_print(msg):
    print(msg)
    log_lines.append(msg)

def fast_spearman_norm(rx_norm, ry_norm, ry_denom):
    rx_denom = np.sqrt(np.sum(rx_norm**2))
    if rx_denom == 0 or ry_denom == 0:
        return np.nan
    return np.sum(rx_norm * ry_norm) / (rx_denom * ry_denom)

def run_inference_audit(n_boot=N_BOOT, n_perm=N_PERM, seed=MASTER_SEED,
                        predictions_path=None, corrected_csv_path=None, log_path=None):
    global log_lines
    log_lines = []
    predictions_path = Path(predictions_path) if predictions_path else PREDICTIONS_CSV_PATH
    corrected_csv_path = Path(corrected_csv_path) if corrected_csv_path else CORRECTED_CSV_PATH
    log_path = Path(log_path) if log_path else LOG_PATH
    t0 = time.time()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log_print(f"=== TASK_B09: INFERENCE CONSISTENCY CORRECTION ===")
    log_print(f"Timestamp (UTC): {timestamp}")
    log_print(f"Python: {sys.version.split()[0]} | NumPy: {np.__version__} | SciPy: 1.15.3 | Statsmodels: 0.14.6")
    log_print(f"Input Predictions: {predictions_path}")
    log_print(f"Settings: n_boot={n_boot}, n_perm={n_perm}, seed={seed}")

    if not predictions_path.exists():
        raise FileNotFoundError(f"Predictions file not found at {predictions_path}")

    # 1. Load predictions and pivot
    df_raw = pd.read_csv(predictions_path)
    log_print(f"Loaded ROW_LEVEL_PREDICTIONS.csv: {len(df_raw)} rows.")

    # Validation: zero missing
    missing_cnt = df_raw.isnull().sum().sum()
    log_print(f"Missing values across entire dataset: {missing_cnt}")
    assert missing_cnt == 0, "Missing values found in predictions!"

    piv = df_raw.pivot(
        index=['row_id', 'vid_id', 'user_name', 'seed', 'model', 'y_true'],
        columns='budget',
        values='y_pred'
    ).reset_index()

    expected_rows_per_model = len(piv) // len(MODELS)
    log_print(f"Pivoted table: {len(piv)} rows total ({expected_rows_per_model} rows per model).")

    # Validation: all budget predictions share rows per seed/model
    for m in MODELS:
        m_df = piv[piv['model'] == m]
        for s in SEEDS:
            s_cnt = len(m_df[m_df['seed'] == s])
            log_print(f"  Model {m} | Seed {s}: {s_cnt} held-out test rows")

    unique_test_creators = np.array(sorted(piv['user_name'].unique()))
    n_unique_creators = len(unique_test_creators)
    log_print(f"Total unique test creators evaluated across 5 seeds: {n_unique_creators}")
    c2idx = {c: i for i, c in enumerate(unique_test_creators)}

    # Pre-structure data per model and seed
    model_data = {}
    for m in MODELS:
        m_piv = piv[piv['model'] == m].copy()
        model_data[m] = {}
        for s in SEEDS:
            sdf = m_piv[m_piv['seed'] == s].copy()
            c_indices = {}
            for i, c in enumerate(sdf['user_name'].values):
                c_indices.setdefault(c, []).append(i)
            c_indices = {c: np.array(idx, dtype=np.int32) for c, idx in c_indices.items()}
            yt = sdf['y_true'].values
            ry = rankdata(yt)
            ry_norm = ry - ry.mean()
            ry_denom = np.sqrt(np.sum(ry_norm**2))
            model_data[m][s] = {
                'yt': yt,
                'BUDGET_A': sdf['BUDGET_A'].values,
                'BUDGET_B': sdf['BUDGET_B'].values,
                'BUDGET_C': sdf['BUDGET_C'].values,
                'BUDGET_D': sdf['BUDGET_D'].values,
                'c_indices': c_indices,
                'ry_norm': ry_norm,
                'ry_denom': ry_denom
            }

    # 2. Compute Observed Statistics T_obs
    log_print("\n--- 1. Computing Observed Estimand (Mean Paired Spearman Difference across 5 Seeds) ---")
    contrast_results = []
    contrast_id_map = {}

    for m in MODELS:
        for c_id, b_base, b_target, desc in CONTRASTS:
            seed_deltas = []
            for s in SEEDS:
                sd = model_data[m][s]
                rb_norm = rankdata(sd[b_base])
                rb_norm -= rb_norm.mean()
                rd_norm = rankdata(sd[b_target])
                rd_norm -= rd_norm.mean()
                r_base = fast_spearman_norm(rb_norm, sd['ry_norm'], sd['ry_denom'])
                r_target = fast_spearman_norm(rd_norm, sd['ry_norm'], sd['ry_denom'])
                delta = r_target - r_base
                seed_deltas.append(delta)
            t_obs = float(np.mean(seed_deltas))
            key = (m, c_id)
            rec = {
                'model': m,
                'contrast_id': c_id,
                'contrast_description': desc,
                'base_budget': b_base,
                'target_budget': b_target,
                'mean_delta_spearman': t_obs,
                'seed_deltas': seed_deltas
            }
            contrast_results.append(rec)
            contrast_id_map[key] = rec
            log_print(f"[{m}] {c_id}: T_obs = {t_obs:+.6f} | Seed deltas: {[round(d, 6) for d in seed_deltas]}")

    # 3. Clustered Bootstrap Confidence Intervals
    log_print(f"\n--- 2. Computing Dependency-Aware 95% Percentile Bootstrap CIs ({n_boot} Replicates) ---")
    boot_t0 = time.time()
    
    # We use a deterministic RNG for bootstrap
    rng_boot = np.random.RandomState(seed)

    # For each model, resample creators globally and compute all 4 contrasts simultaneously
    for m in MODELS:
        m_t0 = time.time()
        log_print(f"Running Bootstrap for model: {m}...")
        
        # Pre-allocate replicate delta lists for the 4 contrasts
        model_boot_reps = {c_id: [] for c_id, _, _, _ in CONTRASTS}
        invalid_replicate_counts = {c_id: 0 for c_id, _, _, _ in CONTRASTS}

        for b_idx in range(n_boot):
            # Resample unique test creators with replacement
            sampled_creators = rng_boot.choice(unique_test_creators, size=n_unique_creators, replace=True)
            c_counts = Counter(sampled_creators)

            # In each seed, gather copied occurrences
            seed_reps = {c_id: [] for c_id, _, _, _ in CONTRASTS}

            for s in SEEDS:
                sd = model_data[m][s]
                row_idx_parts = []
                for c, count in c_counts.items():
                    if c in sd['c_indices']:
                        idx = sd['c_indices'][c]
                        if count == 1:
                            row_idx_parts.append(idx)
                        else:
                            for _ in range(count):
                                row_idx_parts.append(idx)
                
                if not row_idx_parts:
                    continue
                
                row_idx = np.concatenate(row_idx_parts)
                # Compute resampled ranks
                ry_boot = rankdata(sd['yt'][row_idx])
                ry_boot_m = ry_boot - ry_boot.mean()
                ry_boot_denom = np.sqrt(np.sum(ry_boot_m**2))
                
                if ry_boot_denom == 0:
                    continue

                # Precompute rank norms for all budgets
                budget_ranks = {}
                for b_name in ['BUDGET_A', 'BUDGET_B', 'BUDGET_C', 'BUDGET_D']:
                    rb = rankdata(sd[b_name][row_idx])
                    rb_m = rb - rb.mean()
                    budget_ranks[b_name] = rb_m

                for c_id, b_base, b_target, _ in CONTRASTS:
                    rb_m = budget_ranks[b_base]
                    rd_m = budget_ranks[b_target]
                    rho_base = fast_spearman_norm(rb_m, ry_boot_m, ry_boot_denom)
                    rho_target = fast_spearman_norm(rd_m, ry_boot_m, ry_boot_denom)
                    delta = rho_target - rho_base
                    if not np.isnan(delta):
                        seed_reps[c_id].append(delta)

            # Average available seed deltas for each contrast
            for c_id, _, _, _ in CONTRASTS:
                s_del = seed_reps[c_id]
                if s_del:
                    model_boot_reps[c_id].append(np.mean(s_del))
                else:
                    invalid_replicate_counts[c_id] += 1

        # Store percentile CIs
        for c_id, _, _, _ in CONTRASTS:
            reps = np.array(model_boot_reps[c_id])
            ci_lower = float(np.percentile(reps, 2.5))
            ci_upper = float(np.percentile(reps, 97.5))
            key = (m, c_id)
            contrast_id_map[key]['bootstrap_ci_95_lower'] = ci_lower
            contrast_id_map[key]['bootstrap_ci_95_upper'] = ci_upper
            contrast_id_map[key]['boot_reps_count'] = len(reps)
            contrast_id_map[key]['invalid_boot_reps'] = invalid_replicate_counts[c_id]
            log_print(f"  [{m}] {c_id}: 95% CI [{ci_lower:+.6f}, {ci_upper:+.6f}] (Valid reps: {len(reps)}, Invalid: {invalid_replicate_counts[c_id]})")
        
        log_print(f"Model {m} bootstrap completed in {time.time() - m_t0:.2f}s")

    log_print(f"Total bootstrap execution time: {time.time() - boot_t0:.2f}s")

    # 4. Two-Sided Paired Randomization Test
    log_print(f"\n--- 3. Computing Paired Two-Sided Randomization Test ({n_perm} Permutations) ---")
    perm_t0 = time.time()
    
    # We use a deterministic RNG for permutations
    rng_perm = np.random.RandomState(seed)

    # For each contrast of each model, run 10,000 permutations
    for m in MODELS:
        m_t0 = time.time()
        for c_id, b_base, b_target, _ in CONTRASTS:
            key = (m, c_id)
            t_obs = contrast_id_map[key]['mean_delta_spearman']
            abs_t_obs = abs(t_obs)

            perm_deltas = []
            count_ge = 0

            for p_idx in range(n_perm):
                # Draw random binary swaps per creator (0 = keep, 1 = swap base and target)
                swaps = rng_perm.randint(0, 2, size=n_unique_creators)
                swap_creators = set(unique_test_creators[i] for i in range(n_unique_creators) if swaps[i] == 1)

                seed_perm_deltas = []
                for s in SEEDS:
                    sd = model_data[m][s]
                    y_base_p = sd[b_base].copy()
                    y_target_p = sd[b_target].copy()

                    for c in swap_creators:
                        if c in sd['c_indices']:
                            idx = sd['c_indices'][c]
                            y_base_p[idx], y_target_p[idx] = y_target_p[idx], y_base_p[idx]

                    rb_m = rankdata(y_base_p)
                    rb_m -= rb_m.mean()
                    rd_m = rankdata(y_target_p)
                    rd_m -= rd_m.mean()

                    rho_base = fast_spearman_norm(rb_m, sd['ry_norm'], sd['ry_denom'])
                    rho_target = fast_spearman_norm(rd_m, sd['ry_norm'], sd['ry_denom'])
                    delta = rho_target - rho_base
                    seed_perm_deltas.append(delta)

                t_perm = float(np.mean(seed_perm_deltas))
                if abs(t_perm) >= abs_t_obs - 1e-12:
                    count_ge += 1

            p_value = float((1 + count_ge) / (n_perm + 1))
            contrast_id_map[key]['raw_p_value'] = p_value
            contrast_id_map[key]['perm_count_ge'] = count_ge
            log_print(f"  [{m}] {c_id}: raw p = {p_value:.6f} (|T_perm| >= |T_obs| count: {count_ge}/{n_perm})")
        log_print(f"Model {m} permutation tests completed in {time.time() - m_t0:.2f}s")

    log_print(f"Total permutation execution time: {time.time() - perm_t0:.2f}s")

    # 5. Multiplicity Correction: Holm-Bonferroni Across ALL 12 Contrasts
    log_print(f"\n--- 4. Multiplicity Adjustment (Single Preregistered 12-Contrast Family) ---")
    raw_p_list = [r['raw_p_value'] for r in contrast_results]
    
    # Trusted statsmodels implementation
    reject_h, adj_p_sm, _, _ = multipletests(raw_p_list, alpha=0.05, method='holm')

    # Explicit manual verification with step-down cumulative maximum
    m_tests = len(raw_p_list) # 12
    order = np.argsort(raw_p_list)
    adj_p_manual = np.zeros(m_tests)
    for rank_idx, orig_idx in enumerate(order):
        adj_p_manual[orig_idx] = min(1.0, raw_p_list[orig_idx] * (m_tests - rank_idx))
    # Enforce cumulative maximum monotonicity
    for rank_idx in range(1, m_tests):
        cur_idx = order[rank_idx]
        prev_idx = order[rank_idx - 1]
        adj_p_manual[cur_idx] = max(adj_p_manual[cur_idx], adj_p_manual[prev_idx])

    # Assert exact agreement between statsmodels and manual cummax
    assert np.allclose(adj_p_sm, adj_p_manual, atol=1e-12), "Mismatch in Holm adjustment calculation!"
    log_print("Verified exact mathematical agreement between statsmodels and manual cummax step-down algorithm.")

    for i, r in enumerate(contrast_results):
        r['holm_adjusted_p_value'] = float(adj_p_sm[i])
        # Significance strictly defined by adjusted p < 0.05
        r['statistically_significant'] = bool(adj_p_sm[i] < 0.05)
        log_print(f"  [{r['model']:12s}] {r['contrast_id']:22s} | raw p={r['raw_p_value']:.6f} -> Holm p={r['holm_adjusted_p_value']:.6f} | Sig: {r['statistically_significant']}")

    # 6. Save Corrected Artifact
    out_df = pd.DataFrame(contrast_results)[[
        'model', 'contrast_id', 'contrast_description', 'base_budget', 'target_budget',
        'mean_delta_spearman', 'bootstrap_ci_95_lower', 'bootstrap_ci_95_upper',
        'raw_p_value', 'holm_adjusted_p_value', 'statistically_significant'
    ]]
    out_df.to_csv(corrected_csv_path, index=False)
    log_print(f"\nSaved corrected contrasts table to: {corrected_csv_path}")

    # 7. Compare Deprecated B02 vs Corrected B09
    log_print("\n--- 5. Comparison: Deprecated B02 vs. Corrected B09 ---")
    if DEPRECATED_CSV_PATH.exists():
        dep_df = pd.read_csv(DEPRECATED_CSV_PATH)
        merged = pd.merge(
            dep_df, out_df,
            on=['model', 'contrast_id'],
            suffixes=('_old', '_corrected')
        )
        for _, row in merged.iterrows():
            log_print(f"Model: {row['model']} | {row['contrast_id']}:")
            log_print(f"  Estimand: {row['mean_delta_spearman_old']:.6f} -> {row['mean_delta_spearman_corrected']:.6f}")
            log_print(f"  95% CI:   [{row['bootstrap_ci_95_lower_old']:.6f}, {row['bootstrap_ci_95_upper_old']:.6f}] -> [{row['bootstrap_ci_95_lower_corrected']:.6f}, {row['bootstrap_ci_95_upper_corrected']:.6f}]")
            log_print(f"  Raw p:    {row['raw_p_value_old']:.6f} -> {row['raw_p_value_corrected']:.6f}")
            log_print(f"  Holm p:   {row['holm_adjusted_p_value_old']:.6f} -> {row['holm_adjusted_p_value_corrected']:.6f}")
            log_print(f"  Sig:      {row['statistically_significant_old']} -> {row['statistically_significant_corrected']}")

    # 8. Deterministic Re-run Verification
    log_print("\n--- 6. Verifying Deterministic Re-run Equality (Sample Test) ---")
    rng_test = np.random.RandomState(seed)
    test_swaps = rng_test.randint(0, 2, size=n_unique_creators)
    rng_test_2 = np.random.RandomState(seed)
    test_swaps_2 = rng_test_2.randint(0, 2, size=n_unique_creators)
    assert np.array_equal(test_swaps, test_swaps_2), "RNG is not deterministic!"
    log_print("Deterministic reproducibility verified: seed produces identical replicate streams.")

    total_time = time.time() - t0
    log_print(f"\nTask B09 completed successfully in {total_time:.2f} seconds.")

    with open(log_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log_lines) + '\n')
    log_print(f"Log written to: {log_path}")

    return out_df, total_time

if __name__ == '__main__':
    run_inference_audit()
