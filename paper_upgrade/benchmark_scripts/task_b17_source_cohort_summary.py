#!/usr/bin/env python3
"""Descriptive source-cohort metrics from frozen primary-target predictions."""
from pathlib import Path
import ast
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
ART, DATA = ROOT/'paper_upgrade'/'artifacts', ROOT/'data'

def main():
    train_src = pd.read_csv(DATA/'training_data.csv', usecols=['vid_id', 'topic'])
    stream_src = pd.read_csv(DATA/'streaming_data.csv', usecols=['vid_id', 'topic'])
    n_train = len(train_src)
    topics = pd.concat([train_src.topic, stream_src.topic], ignore_index=True)
    pred = pd.read_csv(ART/'UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv')
    pred['source_cohort'] = pred.row_id.map(lambda i: 'Initial training-data cohort' if i < n_train else 'Streaming cohort')
    pred['topic_tags'] = topics.iloc[pred.row_id].to_numpy()
    pred = pred[(pred.model == 'CatBoost') & pred.budget.isin(['BUDGET_B', 'BUDGET_D'])]
    records = []
    for (seed, source, budget), g in pred.groupby(['seed', 'source_cohort', 'budget']):
        records.append({'seed': seed, 'source_cohort': source, 'budget': budget,
            'n_videos': len(g), 'n_creators': g.user_name.nunique(),
            'spearman': spearmanr(g.y_true, g.y_pred).statistic})
    raw = pd.DataFrame(records)
    raw.to_csv(ART/'SOURCE_COHORT_HELDOUT_METRICS.csv', index=False)
    summary = raw.groupby(['source_cohort', 'budget']).agg(
        mean_spearman=('spearman', 'mean'), sd_spearman=('spearman', 'std'),
        mean_videos=('n_videos', 'mean'), mean_creators=('n_creators', 'mean')).reset_index()
    summary.to_csv(ART/'SOURCE_COHORT_HELDOUT_SUMMARY.csv', index=False)
    print(summary.to_string(index=False))

    subgroup = pred[pred.budget.isin(['BUDGET_B', 'BUDGET_D'])]
    subgroup = subgroup.copy()
    subgroup['topic'] = subgroup.topic_tags.map(lambda x: [str(t).strip().lower() for t in ast.literal_eval(x)] if isinstance(x, str) else [])
    subgroup = subgroup.explode('topic')
    domain_rows = []
    for (seed, model, budget, topic), g in subgroup.groupby(['seed', 'model', 'budget', 'topic']):
        if len(g) >= 10:
            domain_rows.append({'seed': seed, 'model': model, 'budget': budget, 'topic': topic,
                'n_videos': len(g), 'n_creators': g.user_name.nunique(),
                'spearman': spearmanr(g.y_true, g.y_pred).statistic})
    domain = pd.DataFrame(domain_rows)
    domain.to_csv(ART/'DOMAIN_STRATIFIED_HELDOUT_METRICS.csv', index=False)
    domain.groupby(['model', 'budget', 'topic']).agg(
        mean_rho=('spearman', 'mean'), sd_across_seeds=('spearman', 'std'),
        mean_videos=('n_videos', 'mean'), mean_creators=('n_creators', 'mean')).reset_index().to_csv(
            ART/'DOMAIN_STRATIFIED_HELDOUT_SUMMARY.csv', index=False)

    within_rows = []
    for (seed, model, budget), g in subgroup.groupby(['seed', 'model', 'budget']):
        if model not in ('CatBoost', 'RandomForest', 'Ridge'):
            continue
        crhos = []
        for creator, cg in g.groupby('user_name'):
            if len(cg) >= 3 and cg.y_true.nunique() > 1 and cg.y_pred.nunique() > 1:
                crhos.append(spearmanr(cg.y_true, cg.y_pred).statistic)
        within_rows.append({'seed': seed, 'model': model, 'budget': budget,
            'creators_n_ge3': len(crhos), 'mean_within_creator_rho': float(pd.Series(crhos).mean()) if crhos else float('nan')})
    within = pd.DataFrame(within_rows)
    within.to_csv(ART/'WITHIN_CREATOR_HELDOUT_METRICS.csv', index=False)
    within.groupby(['model', 'budget']).agg(
        mean_within_creator_rho=('mean_within_creator_rho', 'mean'),
        sd_across_seeds=('mean_within_creator_rho', 'std'),
        mean_creators_n_ge3=('creators_n_ge3', 'mean')).reset_index().to_csv(
            ART/'WITHIN_CREATOR_HELDOUT_SUMMARY.csv', index=False)

if __name__ == '__main__':
    main()
