import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

REPO_ROOT = r'd:\HocTap\NCKH_2026\RIVF'
DATA_DIR = os.path.join(REPO_ROOT, 'data')
ARTIFACT_DIR = os.path.join(REPO_ROOT, 'paper_upgrade', 'artifacts')

def load_raw_data():
    df_tr = pd.read_csv(os.path.join(DATA_DIR, 'training_data.csv'))
    df_st = pd.read_csv(os.path.join(DATA_DIR, 'streaming_data.csv'))
    df = pd.concat([df_tr, df_st], ignore_index=True)
    df = df.drop_duplicates(subset=['vid_id']).copy()
    return df

def bootstrap_tier_delta(preds, tier_col, tier_val, n_boot=1000, seed_val=42):
    rng = np.random.RandomState(seed_val)
    d_sub = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_D') & (preds[tier_col] == tier_val)]
    b_sub = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_B') & (preds[tier_col] == tier_val)]
    
    creators = d_sub['user_name'].unique()
    deltas = []
    
    d_groups = d_sub.groupby('user_name')
    b_groups = b_sub.groupby('user_name')
    
    for _ in range(n_boot):
        sample_creators = rng.choice(creators, size=len(creators), replace=True)
        d_sample_rows = []
        b_sample_rows = []
        for c in sample_creators:
            if c in d_groups.groups:
                d_sample_rows.append(d_groups.get_group(c))
                b_sample_rows.append(b_groups.get_group(c))
                
        if not d_sample_rows:
            continue
            
        d_df = pd.concat(d_sample_rows)
        b_df = pd.concat(b_sample_rows)
        
        rho_d, _ = spearmanr(d_df['y_true'], d_df['y_pred'])
        rho_b, _ = spearmanr(b_df['y_true'], b_df['y_pred'])
        deltas.append(rho_d - rho_b)
        
    deltas = np.array(deltas)
    return np.mean(deltas), np.percentile(deltas, 2.5), np.percentile(deltas, 97.5)

def main():
    df = load_raw_data()
    preds = pd.read_csv(os.path.join(ARTIFACT_DIR, 'ROW_LEVEL_PREDICTIONS.csv'))
    df_subset = df[['vid_id', 'user_nfollower']].copy()
    preds = preds.merge(df_subset, on='vid_id', how='left')
    
    q1 = df_subset['user_nfollower'].quantile(0.3333)
    q2 = df_subset['user_nfollower'].quantile(0.6667)
    
    def assign_tier(val):
        if pd.isna(val): return 'Unknown'
        if val <= q1: return 'Low'
        if val <= q2: return 'Medium'
        return 'High'
        
    preds['tier'] = preds['user_nfollower'].apply(assign_tier)
    
    for tier in ['Low', 'Medium', 'High']:
        mean_d, ci_l, ci_u = bootstrap_tier_delta(preds, 'tier', tier)
        print(f"Tier {tier}: mean delta = {mean_d:.4f}, 95% CI [{ci_l:.4f}, {ci_u:.4f}]")

if __name__ == '__main__':
    main()
