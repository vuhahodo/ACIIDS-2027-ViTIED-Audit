#!/usr/bin/env python3
"""
Comprehensive Audit Script to compute empirical quantities for proposed Figures 1-7:
1. Age-stratified analysis: LOWESS correlation, tertile boundaries, Spearman rho(B) vs rho(D), delta_rho per age tertile with bootstrap CIs.
2. Follower tertile analysis: Delta_rho(D-B) per follower tertile, baseline rho(B) and rho(D), and formal testing of (Low - High) difference with bootstrap CI.
3. Random-split benchmark (5 seeds, identical models/budgets) vs Creator-disjoint benchmark.
4. Target anatomy: breakdown of views, likes, comments, shares, saves contribution to W.
5. Creator distribution: videos per creator distribution, Top-5/10/20 share, Gini coefficient.
"""

import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
from sklearn.model_selection import ShuffleSplit
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from catboost import CatBoostRegressor

REPO_ROOT = r'd:\HocTap\NCKH_2026\RIVF'
DATA_DIR = os.path.join(REPO_ROOT, 'data')
ARTIFACT_DIR = os.path.join(REPO_ROOT, 'paper_upgrade', 'artifacts')

def load_data():
    cols = ['vid_id', 'user_name', 'user_nfollower', 'vid_existtime_hrs', 'vid_nview', 'vid_nlike', 'vid_ncomment', 'vid_nshare', 'vid_nsave', 'vid_duration_sec', 'post_hour', 'post_day', 'vid_desc_clean', 'vid_hashtags_normalized']
    df_tr = pd.read_csv(os.path.join(DATA_DIR, 'training_data.csv'), usecols=cols)
    df_st = pd.read_csv(os.path.join(DATA_DIR, 'streaming_data.csv'), usecols=cols)
    df_pool = pd.concat([df_tr, df_st], ignore_index=True)
    df_pool = df_pool.drop_duplicates(subset=['vid_id']).copy().reset_index(drop=True)
    df_pool['row_id'] = np.arange(len(df_pool))
    
    preds = pd.read_csv(os.path.join(ARTIFACT_DIR, 'ROW_LEVEL_PREDICTIONS.csv'))
    
    # Merge age and follower count into preds
    meta = df_pool[['vid_id', 'vid_existtime_hrs', 'user_nfollower']].copy()
    preds = preds.merge(meta, on='vid_id', how='left')
    return df_pool, preds

def audit_target_anatomy(df_pool):
    print("=" * 60)
    print("1. TARGET ANATOMY & CREATOR CONCENTRATION")
    print("=" * 60)
    weights = {'view': 1.0, 'like': 3.0, 'comment': 5.0, 'share': 7.0, 'save': 4.0}
    
    # Median imputation for share
    share_med = df_pool['vid_nshare'].dropna().median()
    shares = df_pool['vid_nshare'].fillna(share_med)
    
    w_view = weights['view'] * df_pool['vid_nview'].fillna(0)
    w_like = weights['like'] * df_pool['vid_nlike'].fillna(0)
    w_comm = weights['comment'] * df_pool['vid_ncomment'].fillna(0)
    w_share = weights['share'] * shares
    w_save = weights['save'] * df_pool['vid_nsave'].fillna(0)
    
    w_total = w_view + w_like + w_comm + w_share + w_save
    
    sum_total = w_total.sum()
    pct_view = (w_view.sum() / sum_total) * 100
    pct_like = (w_like.sum() / sum_total) * 100
    pct_comm = (w_comm.sum() / sum_total) * 100
    pct_share = (w_share.sum() / sum_total) * 100
    pct_save = (w_save.sum() / sum_total) * 100
    
    print(f"Total Weighted Interactions W: {sum_total:,.0f}")
    print(f"  Views contribution:   {pct_view:.2f}%")
    print(f"  Likes contribution:   {pct_like:.2f}%")
    print(f"  Saves contribution:   {pct_save:.2f}%")
    print(f"  Comments contr.:      {pct_comm:.2f}%")
    print(f"  Shares contribution:  {pct_share:.2f}%")
    
    # Creator video distribution
    creator_counts = df_pool['user_name'].value_counts()
    n_creators = len(creator_counts)
    total_vids = len(df_pool)
    top1_share = creator_counts.iloc[:1].sum() / total_vids * 100
    top5_share = creator_counts.iloc[:5].sum() / total_vids * 100
    top10_share = creator_counts.iloc[:10].sum() / total_vids * 100
    top20_share = creator_counts.iloc[:20].sum() / total_vids * 100
    
    # Gini coefficient
    arr = np.sort(creator_counts.values)
    index = np.arange(1, len(arr) + 1)
    gini = (np.sum((2 * index - len(arr) - 1) * arr)) / (len(arr) * np.sum(arr))
    
    print(f"\nCreator video distribution (N = {total_vids} videos, {n_creators} creators):")
    print(f"  Mean videos/creator: {creator_counts.mean():.1f}, Median: {creator_counts.median():.1f}, Range: [{creator_counts.min()}, {creator_counts.max()}]")
    print(f"  Top 1 creator: {top1_share:.2f}%")
    print(f"  Top 5 creators: {top5_share:.2f}%")
    print(f"  Top 10 creators: {top10_share:.2f}%")
    print(f"  Top 20 creators: {top20_share:.2f}%")
    print(f"  Gini coefficient: {gini:.4f}")

def audit_age_control(df_pool, preds):
    print("\n" + "=" * 60)
    print("2. AGE-STRATIFIED ANALYSIS (CONTROL FOR AGE CONFOUNDING)")
    print("=" * 60)
    
    # Global age correlation with target
    # Build target
    share_med = df_pool['vid_nshare'].dropna().median()
    shares = df_pool['vid_nshare'].fillna(share_med)
    w = (1.0 * df_pool['vid_nview'].fillna(0) +
         3.0 * df_pool['vid_nlike'].fillna(0) +
         5.0 * df_pool['vid_ncomment'].fillna(0) +
         7.0 * shares +
         4.0 * df_pool['vid_nsave'].fillna(0))
    q99 = np.percentile(w, 99.0)
    y = np.log1p(w.clip(upper=q99) / df_pool['vid_existtime_hrs'].clip(lower=1.0))
    log_age = np.log(df_pool['vid_existtime_hrs'].clip(lower=1.0))
    
    rho_age, _ = spearmanr(df_pool['vid_existtime_hrs'], y)
    r_age, _ = pearsonr(log_age, y)
    print(f"Video Age vs Target Velocity y:")
    print(f"  Spearman rho = {rho_age:.4f}")
    print(f"  Pearson r(log(age), y) = {r_age:.4f}")
    
    # Age tertiles
    age_q1 = df_pool['vid_existtime_hrs'].quantile(0.333333)
    age_q2 = df_pool['vid_existtime_hrs'].quantile(0.666667)
    print(f"\nAge Tertiles: T1 <= {age_q1:.1f}h, T2 <= {age_q2:.1f}h, T3 > {age_q2:.1f}h")
    
    def assign_age_tier(val):
        if val <= age_q1: return 'Young (T1)'
        if val <= age_q2: return 'Mature (T2)'
        return 'Old (T3)'
        
    preds['age_tier'] = preds['vid_existtime_hrs'].apply(assign_age_tier)
    
    # Calculate for CatBoost D vs B across 5 seeds per age tertile
    cb_d = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_D')]
    cb_b = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_B')]
    
    tier_names = ['Young (T1)', 'Mature (T2)', 'Old (T3)']
    tier_results = []
    
    for tier in tier_names:
        seed_deltas = []
        seed_rho_b = []
        seed_rho_d = []
        for s in [42, 123, 456, 789, 1010]:
            d_sub = cb_d[(cb_d['seed'] == s) & (cb_d['age_tier'] == tier)]
            b_sub = cb_b[(cb_b['seed'] == s) & (cb_b['age_tier'] == tier)]
            rb, _ = spearmanr(b_sub['y_true'], b_sub['y_pred'])
            rd, _ = spearmanr(d_sub['y_true'], d_sub['y_pred'])
            seed_rho_b.append(rb)
            seed_rho_d.append(rd)
            seed_deltas.append(rd - rb)
            
        mean_b = np.mean(seed_rho_b)
        mean_d = np.mean(seed_rho_d)
        mean_delta = np.mean(seed_deltas)
        
        # Creator-clustered bootstrap for this tier delta across all seeds
        tier_d = cb_d[cb_d['age_tier'] == tier]
        tier_b = cb_b[cb_b['age_tier'] == tier]
        unique_creators = tier_d['user_name'].unique()
        
        rng = np.random.RandomState(42)
        boot_deltas = []
        d_by_c = dict(tuple(tier_d.groupby('user_name')))
        b_by_c = dict(tuple(tier_b.groupby('user_name')))
        
        for _ in range(1000):
            sampled_c = rng.choice(unique_creators, size=len(unique_creators), replace=True)
            d_rows = [d_by_c[c] for c in sampled_c if c in d_by_c]
            b_rows = [b_by_c[c] for c in sampled_c if c in b_by_c]
            if not d_rows: continue
            d_df = pd.concat(d_rows)
            b_df = pd.concat(b_rows)
            
            # calculate mean delta across seeds in sample
            sample_seed_deltas = []
            for s in [42, 123, 456, 789, 1010]:
                d_s = d_df[d_df['seed'] == s]
                b_s = b_df[b_df['seed'] == s]
                if len(d_s) > 10 and len(b_s) > 10:
                    rb_s, _ = spearmanr(b_s['y_true'], b_s['y_pred'])
                    rd_s, _ = spearmanr(d_s['y_true'], d_s['y_pred'])
                    sample_seed_deltas.append(rd_s - rb_s)
            if sample_seed_deltas:
                boot_deltas.append(np.mean(sample_seed_deltas))
                
        ci_l = np.percentile(boot_deltas, 2.5) if boot_deltas else np.nan
        ci_u = np.percentile(boot_deltas, 97.5) if boot_deltas else np.nan
        
        print(f"Age Tier {tier}:")
        print(f"  Rho(B): {mean_b:.4f}, Rho(D): {mean_d:.4f}")
        print(f"  Delta(D - B): {mean_delta:.4f} (95% Clustered CI: [{ci_l:.4f}, {ci_u:.4f}])")
        tier_results.append({'tier': tier, 'mean_b': mean_b, 'mean_d': mean_d, 'mean_delta': mean_delta, 'ci_l': ci_l, 'ci_u': ci_u})

def audit_follower_difference(df_pool, preds):
    print("\n" + "=" * 60)
    print("3. FOLLOWER TERTILE ANALYSIS & DIFFERENCE TESTING")
    print("=" * 60)
    
    # Tertiles on unique creators globally
    creator_foll = df_pool.drop_duplicates('user_name')[['user_name', 'user_nfollower']].copy()
    q1 = creator_foll['user_nfollower'].quantile(0.333333)
    q2 = creator_foll['user_nfollower'].quantile(0.666667)
    print(f"Creator-Level Follower Tertiles (N = {len(creator_foll)}):")
    print(f"  T1 (Low): <= {q1:,.0f} followers")
    print(f"  T2 (Medium): <= {q2:,.0f} followers")
    print(f"  T3 (High): > {q2:,.0f} followers")
    
    def assign_follower_tier(val):
        if val <= q1: return 'Low'
        if val <= q2: return 'Medium'
        return 'High'
        
    preds['follower_tier'] = preds['user_nfollower'].apply(assign_follower_tier)
    
    cb_d = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_D')]
    cb_b = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_B')]
    
    tier_stats = {}
    for tier in ['Low', 'Medium', 'High']:
        seed_b, seed_d, seed_delta = [], [], []
        for s in [42, 123, 456, 789, 1010]:
            d_s = cb_d[(cb_d['seed'] == s) & (cb_d['follower_tier'] == tier)]
            b_s = cb_b[(cb_b['seed'] == s) & (cb_b['follower_tier'] == tier)]
            rb, _ = spearmanr(b_s['y_true'], b_s['y_pred'])
            rd, _ = spearmanr(d_s['y_true'], d_s['y_pred'])
            seed_b.append(rb)
            seed_d.append(rd)
            seed_delta.append(rd - rb)
        tier_stats[tier] = {
            'mean_b': np.mean(seed_b),
            'mean_d': np.mean(seed_d),
            'mean_delta': np.mean(seed_delta),
            'seed_deltas': seed_delta
        }
        print(f"Follower Tier {tier}: Rho(B) = {np.mean(seed_b):.4f}, Rho(D) = {np.mean(seed_d):.4f}, Delta = {np.mean(seed_delta):.4f}")

    # Clustered bootstrap for Low vs High difference
    # Resample creators globally across all 358 creators
    all_creators = df_pool['user_name'].unique()
    creator_to_tier = dict(zip(creator_foll['user_name'], creator_foll['user_nfollower'].apply(assign_follower_tier)))
    
    d_by_c = dict(tuple(cb_d.groupby('user_name')))
    b_by_c = dict(tuple(cb_b.groupby('user_name')))
    
    rng = np.random.RandomState(42)
    boot_diffs = [] # Low_delta - High_delta
    boot_low_deltas = []
    boot_high_deltas = []
    
    for _ in range(1000):
        sampled_c = rng.choice(all_creators, size=len(all_creators), replace=True)
        low_d_rows, low_b_rows = [], []
        high_d_rows, high_b_rows = [], []
        
        for c in sampled_c:
            c_tier = creator_to_tier.get(c, 'Unknown')
            if c in d_by_c and c in b_by_c:
                if c_tier == 'Low':
                    low_d_rows.append(d_by_c[c])
                    low_b_rows.append(b_by_c[c])
                elif c_tier == 'High':
                    high_d_rows.append(d_by_c[c])
                    high_b_rows.append(b_by_c[c])
                    
        if not low_d_rows or not high_d_rows:
            continue
            
        low_d_df = pd.concat(low_d_rows)
        low_b_df = pd.concat(low_b_rows)
        high_d_df = pd.concat(high_d_rows)
        high_b_df = pd.concat(high_b_rows)
        
        # Calculate seed mean delta for Low and High
        low_deltas_s = []
        high_deltas_s = []
        for s in [42, 123, 456, 789, 1010]:
            ld_s = low_d_df[low_d_df['seed'] == s]
            lb_s = low_b_df[low_b_df['seed'] == s]
            hd_s = high_d_df[high_d_df['seed'] == s]
            hb_s = high_b_df[high_b_df['seed'] == s]
            if len(ld_s) > 10 and len(lb_s) > 10 and len(hd_s) > 10 and len(hb_s) > 10:
                low_deltas_s.append(spearmanr(ld_s['y_true'], ld_s['y_pred'])[0] - spearmanr(lb_s['y_true'], lb_s['y_pred'])[0])
                high_deltas_s.append(spearmanr(hd_s['y_true'], hd_s['y_pred'])[0] - spearmanr(hb_s['y_true'], hb_s['y_pred'])[0])
                
        if low_deltas_s and high_deltas_s:
            m_low = np.mean(low_deltas_s)
            m_high = np.mean(high_deltas_s)
            boot_low_deltas.append(m_low)
            boot_high_deltas.append(m_high)
            boot_diffs.append(m_low - m_high)
            
    diff_mean = np.mean(boot_diffs)
    diff_ci_l = np.percentile(boot_diffs, 2.5)
    diff_ci_u = np.percentile(boot_diffs, 97.5)
    
    low_ci_l = np.percentile(boot_low_deltas, 2.5)
    low_ci_u = np.percentile(boot_low_deltas, 97.5)
    high_ci_l = np.percentile(boot_high_deltas, 2.5)
    high_ci_u = np.percentile(boot_high_deltas, 97.5)
    
    print(f"\nClustered Bootstrap Results (1,000 resamples):")
    print(f"  Low Follower Delta:  {np.mean(boot_low_deltas):.4f} (95% CI: [{low_ci_l:.4f}, {low_ci_u:.4f}])")
    print(f"  High Follower Delta: {np.mean(boot_high_deltas):.4f} (95% CI: [{high_ci_l:.4f}, {high_ci_u:.4f}])")
    print(f"  Difference (Low - High): {diff_mean:.4f} (95% CI: [{diff_ci_l:.4f}, {diff_ci_u:.4f}])")
    if diff_ci_l > 0:
        print("  -> Verdict: Difference Low - High is STATISTICALLY SIGNIFICANT (> 0)!")
    else:
        print("  -> Verdict: Difference Low - High SPANS ZERO (not statistically significant).")

def audit_random_split(df_pool):
    print("\n" + "=" * 60)
    print("4. RANDOM SPLIT (VIDEO-LEVEL) BENCHMARK VS CREATOR-DISJOINT")
    print("=" * 60)
    
    # Load precomputed features
    hook_df = pd.read_csv(os.path.join(ARTIFACT_DIR, 'precomputed_hook_features.csv'))
    hook_cols = [c for c in hook_df.columns if c.startswith('hook_')]
    
    # Base metadata
    meta_df = pd.DataFrame(index=df_pool.index)
    meta_df['vid_duration_sec'] = pd.to_numeric(df_pool['vid_duration_sec'], errors='coerce')
    meta_df['post_hour'] = pd.to_numeric(df_pool['post_hour'], errors='coerce')
    meta_df['post_hour_sin'] = np.sin(2 * np.pi * meta_df['post_hour'] / 24.0)
    meta_df['post_hour_cos'] = np.cos(2 * np.pi * meta_df['post_hour'] / 24.0)
    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    meta_df['post_day_num'] = df_pool['post_day'].map(day_map).fillna(0)
    meta_df['is_weekend'] = meta_df['post_day_num'].isin([5, 6]).astype(int)
    
    caption_series = df_pool['vid_desc_clean'].fillna('')
    hashtag_series = df_pool['vid_hashtags_normalized'].fillna('')
    
    # We will run 5 seeds of random ShuffleSplit (80/20 train/test) matching the 5 seeds: 42, 123, 456, 789, 1010
    random_results = []
    
    SEEDS = [42, 123, 456, 789, 1010]
    for seed in SEEDS:
        rs = ShuffleSplit(n_splits=1, test_size=0.1974, random_state=seed) # approx 1391 test rows out of 7046
        train_idx, test_idx = next(rs.split(df_pool))
        
        train_df = df_pool.iloc[train_idx]
        test_df = df_pool.iloc[test_idx]
        
        # Check creator overlap
        overlap_creators = set(train_df['user_name']).intersection(set(test_df['user_name']))
        pct_overlap = len(overlap_creators) / len(set(test_df['user_name'])) * 100
        
        share_median = train_df['vid_nshare'].dropna().median()
        train_share = train_df['vid_nshare'].fillna(share_median)
        test_share = test_df['vid_nshare'].fillna(share_median)
        
        weighted_train = (1.0 * train_df['vid_nview'].fillna(0) +
                          3.0 * train_df['vid_nlike'].fillna(0) +
                          5.0 * train_df['vid_ncomment'].fillna(0) +
                          7.0 * train_share +
                          4.0 * train_df['vid_nsave'].fillna(0))
        weighted_test = (1.0 * test_df['vid_nview'].fillna(0) +
                         3.0 * test_df['vid_nlike'].fillna(0) +
                         5.0 * test_df['vid_ncomment'].fillna(0) +
                         7.0 * test_share +
                         4.0 * test_df['vid_nsave'].fillna(0))
        q99_cap = np.percentile(weighted_train.dropna(), 99.0)
        y_train = np.log1p(weighted_train.clip(upper=q99_cap) / train_df['vid_existtime_hrs'].clip(lower=1.0)).values
        y_test = np.log1p(weighted_test.clip(upper=q99_cap) / test_df['vid_existtime_hrs'].clip(lower=1.0)).values
        
        # Text features
        tfidf_cap = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        cap_tr_sp = tfidf_cap.fit_transform(caption_series.iloc[train_idx])
        cap_te_sp = tfidf_cap.transform(caption_series.iloc[test_idx])
        svd_cap = TruncatedSVD(n_components=10, random_state=seed)
        cap_svd_tr = svd_cap.fit_transform(cap_tr_sp)
        cap_svd_te = svd_cap.transform(cap_te_sp)
        
        tfidf_tag = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        tag_tr_sp = tfidf_tag.fit_transform(hashtag_series.iloc[train_idx])
        tag_te_sp = tfidf_tag.transform(hashtag_series.iloc[test_idx])
        svd_tag = TruncatedSVD(n_components=10, random_state=seed)
        tag_svd_tr = svd_tag.fit_transform(tag_tr_sp)
        tag_svd_te = svd_tag.transform(tag_te_sp)
        
        text_cols = [f'text_svd_{i}' for i in range(20)]
        text_df_tr = pd.DataFrame(np.hstack([cap_svd_tr, tag_svd_tr]), index=train_idx, columns=text_cols)
        text_df_te = pd.DataFrame(np.hstack([cap_svd_te, tag_svd_te]), index=test_idx, columns=text_cols)
        
        X_tr_A = meta_df.iloc[train_idx]
        X_te_A = meta_df.iloc[test_idx]
        X_tr_B = pd.concat([X_tr_A, text_df_tr], axis=1)
        X_te_B = pd.concat([X_te_A, text_df_te], axis=1)
        X_tr_C = pd.concat([X_tr_A, hook_df.iloc[train_idx][hook_cols]], axis=1)
        X_te_C = pd.concat([X_te_A, hook_df.iloc[test_idx][hook_cols]], axis=1)
        X_tr_D = pd.concat([X_tr_B, hook_df.iloc[train_idx][hook_cols]], axis=1)
        X_te_D = pd.concat([X_te_B, hook_df.iloc[test_idx][hook_cols]], axis=1)
        
        budgets = {'A': (X_tr_A, X_te_A), 'B': (X_tr_B, X_te_B), 'C': (X_tr_C, X_te_C), 'D': (X_tr_D, X_te_D)}
        models = {
            'Ridge': Ridge(alpha=1.0, random_state=seed),
            'RandomForest': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=seed, n_jobs=-1),
            'CatBoost': CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, random_seed=seed, verbose=0)
        }
        
        for b_name, (xtr, xte) in budgets.items():
            imp = SimpleImputer(strategy='median')
            xtr_imp = imp.fit_transform(xtr)
            xte_imp = imp.transform(xte)
            for m_name, m_obj in models.items():
                m_obj.fit(xtr_imp, y_train)
                preds_te = m_obj.predict(xte_imp)
                rho, _ = spearmanr(y_test, preds_te)
                random_results.append({'seed': seed, 'budget': b_name, 'model': m_name, 'rho_random': rho, 'overlap_pct': pct_overlap})
                
    rand_df = pd.DataFrame(random_results)
    rand_summary = rand_df.groupby(['model', 'budget'])['rho_random'].mean().unstack()
    print("Random Video-Split Spearman Rho (Mean across 5 seeds):")
    print(rand_summary)
    
    # Creator-disjoint baseline means from Table 1:
    cd_means = {
        'Ridge': {'A': 0.2999, 'B': 0.3666, 'C': 0.3118, 'D': 0.3677},
        'RandomForest': {'A': 0.3402, 'B': 0.3716, 'C': 0.3911, 'D': 0.4066},
        'CatBoost': {'A': 0.3644, 'B': 0.3749, 'C': 0.4102, 'D': 0.4201}
    }
    cd_df = pd.DataFrame(cd_means).T
    print("\nCreator-Disjoint Spearman Rho (Table 1 Benchmark):")
    print(cd_df)
    
    diff_df = rand_summary - cd_df
    print("\nInflation Gap (Random Split - Creator Disjoint):")
    print(diff_df)
    
    rand_df.to_csv(os.path.join(ARTIFACT_DIR, 'RANDOM_SPLIT_VS_CREATOR_DISJOINT.csv'), index=False)

def audit_group_permutation_importance(df_pool):
    print("\n" + "=" * 60)
    print("5. GROUP PERMUTATION IMPORTANCE ON TEST SET (CREATOR-DISJOINT)")
    print("=" * 60)
    
    split_manifest = pd.read_csv(os.path.join(ARTIFACT_DIR, 'SPLIT_MANIFEST.csv'))
    hook_df = pd.read_csv(os.path.join(ARTIFACT_DIR, 'precomputed_hook_features.csv'))
    hook_cols = [c for c in hook_df.columns if c.startswith('hook_')]
    
    meta_df = pd.DataFrame(index=df_pool.index)
    meta_df['vid_duration_sec'] = pd.to_numeric(df_pool['vid_duration_sec'], errors='coerce')
    meta_df['post_hour'] = pd.to_numeric(df_pool['post_hour'], errors='coerce')
    meta_df['post_hour_sin'] = np.sin(2 * np.pi * meta_df['post_hour'] / 24.0)
    meta_df['post_hour_cos'] = np.cos(2 * np.pi * meta_df['post_hour'] / 24.0)
    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    meta_df['post_day_num'] = df_pool['post_day'].map(day_map).fillna(0)
    meta_df['is_weekend'] = meta_df['post_day_num'].isin([5, 6]).astype(int)
    
    caption_series = df_pool['vid_desc_clean'].fillna('')
    hashtag_series = df_pool['vid_hashtags_normalized'].fillna('')
    
    SEEDS = [42, 123, 456, 789, 1010]
    
    group_defs = {
        'Metadata_Technical': ['vid_duration_sec'],
        'Metadata_Temporal': ['post_hour', 'post_hour_sin', 'post_hour_cos', 'post_day_num', 'is_weekend'],
        'Hook_Multimodal': hook_cols,
        'Text_SVD': [f'text_svd_{i}' for i in range(20)]
    }
    
    perm_results = []
    
    for seed in SEEDS:
        split_col = f'split_seed_{seed}'
        is_train = (split_manifest[split_col] == 'train')
        is_test = (split_manifest[split_col] == 'test')
        train_idx = df_pool.index[is_train]
        test_idx = df_pool.index[is_test]
        
        train_df = df_pool.loc[train_idx]
        test_df = df_pool.loc[test_idx]
        
        share_median = train_df['vid_nshare'].dropna().median()
        train_share = train_df['vid_nshare'].fillna(share_median)
        test_share = test_df['vid_nshare'].fillna(share_median)
        
        weighted_train = (1.0 * train_df['vid_nview'].fillna(0) +
                          3.0 * train_df['vid_nlike'].fillna(0) +
                          5.0 * train_df['vid_ncomment'].fillna(0) +
                          7.0 * train_share +
                          4.0 * train_df['vid_nsave'].fillna(0))
        weighted_test = (1.0 * test_df['vid_nview'].fillna(0) +
                         3.0 * test_df['vid_nlike'].fillna(0) +
                         5.0 * test_df['vid_ncomment'].fillna(0) +
                         7.0 * test_share +
                         4.0 * test_df['vid_nsave'].fillna(0))
        q99_cap = np.percentile(weighted_train.dropna(), 99.0)
        y_train = np.log1p(weighted_train.clip(upper=q99_cap) / train_df['vid_existtime_hrs'].clip(lower=1.0)).values
        y_test = np.log1p(weighted_test.clip(upper=q99_cap) / test_df['vid_existtime_hrs'].clip(lower=1.0)).values
        
        tfidf_cap = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        cap_tr_sp = tfidf_cap.fit_transform(caption_series.loc[train_idx])
        cap_te_sp = tfidf_cap.transform(caption_series.loc[test_idx])
        svd_cap = TruncatedSVD(n_components=10, random_state=seed)
        cap_svd_tr = svd_cap.fit_transform(cap_tr_sp)
        cap_svd_te = svd_cap.transform(cap_te_sp)
        
        tfidf_tag = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        tag_tr_sp = tfidf_tag.fit_transform(hashtag_series.loc[train_idx])
        tag_te_sp = tfidf_tag.transform(hashtag_series.loc[test_idx])
        svd_tag = TruncatedSVD(n_components=10, random_state=seed)
        tag_svd_tr = svd_tag.fit_transform(tag_tr_sp)
        tag_svd_te = svd_tag.transform(tag_te_sp)
        
        text_cols = [f'text_svd_{i}' for i in range(20)]
        text_df_tr = pd.DataFrame(np.hstack([cap_svd_tr, tag_svd_tr]), index=train_idx, columns=text_cols)
        text_df_te = pd.DataFrame(np.hstack([cap_svd_te, tag_svd_te]), index=test_idx, columns=text_cols)
        
        X_tr = pd.concat([meta_df.loc[train_idx], text_df_tr, hook_df.loc[train_idx][hook_cols]], axis=1)
        X_te = pd.concat([meta_df.loc[test_idx], text_df_te, hook_df.loc[test_idx][hook_cols]], axis=1)
        
        imp = SimpleImputer(strategy='median')
        X_tr_imp = pd.DataFrame(imp.fit_transform(X_tr), index=train_idx, columns=X_tr.columns)
        X_te_imp = pd.DataFrame(imp.transform(X_te), index=test_idx, columns=X_te.columns)
        
        cb = CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05, random_seed=seed, verbose=0)
        cb.fit(X_tr_imp, y_train)
        
        base_preds = cb.predict(X_te_imp)
        base_rho, _ = spearmanr(y_test, base_preds)
        
        rng = np.random.RandomState(seed)
        for g_name, cols in group_defs.items():
            g_deltas = []
            n_features = len(cols)
            for _ in range(20): # 20 shuffle repeats
                X_te_perm = X_te_imp.copy()
                perm_idx = rng.permutation(X_te_perm.index)
                X_te_perm[cols] = X_te_perm.loc[perm_idx, cols].values
                perm_preds = cb.predict(X_te_perm)
                rho_perm, _ = spearmanr(y_test, perm_preds)
                g_deltas.append(rho_perm - base_rho)
                
            mean_delta = np.mean(g_deltas)
            norm_delta = mean_delta / n_features
            perm_results.append({
                'seed': seed,
                'group': g_name,
                'n_features': n_features,
                'base_rho': base_rho,
                'delta_spearman': mean_delta,
                'normalized_delta_per_feature': norm_delta
            })
            
    p_df = pd.DataFrame(perm_results)
    p_summary = p_df.groupby('group')[['delta_spearman', 'normalized_delta_per_feature']].mean()
    p_summary['n_features'] = [group_defs[g] for g in p_summary.index]
    p_summary['n_features'] = p_summary['n_features'].apply(len)
    print("\nGroup Permutation Importance (Mean across 5 creator-disjoint seeds):")
    print(p_summary)
    p_df.to_csv(os.path.join(ARTIFACT_DIR, 'GROUP_PERMUTATION_IMPORTANCE.csv'), index=False)

def main():
    df_pool, preds = load_data()
    audit_target_anatomy(df_pool)
    audit_age_control(df_pool, preds)
    audit_follower_difference(df_pool, preds)
    audit_random_split(df_pool)
    audit_group_permutation_importance(df_pool)

if __name__ == '__main__':
    main()
