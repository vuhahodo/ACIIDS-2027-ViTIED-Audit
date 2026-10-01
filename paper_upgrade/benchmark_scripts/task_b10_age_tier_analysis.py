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

def main():
    df = load_raw_data()
    preds = pd.read_csv(os.path.join(ARTIFACT_DIR, 'ROW_LEVEL_PREDICTIONS.csv'))
    df_subset = df[['vid_id', 'user_nfollower']].copy()
    preds = preds.merge(df_subset, on='vid_id', how='left')
    
    cb_d = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_D')].copy()
    cb_b = preds[(preds['model'] == 'CatBoost') & (preds['budget'] == 'BUDGET_B')].copy()
    
    q1 = df_subset['user_nfollower'].quantile(0.3333)
    q2 = df_subset['user_nfollower'].quantile(0.6667)
    
    def assign_tier(val):
        if pd.isna(val): return 'Unknown'
        if val <= q1: return 'Low'
        if val <= q2: return 'Medium'
        return 'High'
        
    cb_d['tier'] = cb_d['user_nfollower'].apply(assign_tier)
    cb_b['tier'] = cb_b['user_nfollower'].apply(assign_tier)
    
    res = []
    for seed in cb_d['seed'].unique():
        for tier in ['Low', 'Medium', 'High']:
            d_sub = cb_d[(cb_d['seed'] == seed) & (cb_d['tier'] == tier)]
            b_sub = cb_b[(cb_b['seed'] == seed) & (cb_b['tier'] == tier)]
            if len(d_sub) > 5 and len(b_sub) > 5:
                rho_d, _ = spearmanr(d_sub['y_true'], d_sub['y_pred'])
                rho_b, _ = spearmanr(b_sub['y_true'], b_sub['y_pred'])
                res.append({'seed': seed, 'tier': tier, 'rho_B': rho_b, 'rho_D': rho_d, 'delta': rho_d - rho_b})
                
    res_df = pd.DataFrame(res)
    tier_means = res_df.groupby('tier')[['rho_B', 'rho_D', 'delta']].mean()
    print("Follower Tertiles:", q1, q2)
    print(tier_means)

if __name__ == '__main__':
    main()
