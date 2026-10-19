#!/usr/bin/env python3
"""Compute the manuscript's secondary metrics from completed B12 predictions."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import r2_score, ndcg_score

art = Path(__file__).resolve().parents[1] / 'artifacts'
pred = pd.read_csv(art / 'UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv')
records = []
for (seed, model, budget), g in pred.groupby(['seed', 'model', 'budget'], sort=False):
    y, p = g.y_true.to_numpy(), g.y_pred.to_numpy()
    k = max(1, int(np.ceil(len(y) * .1)))
    top_pred = set(np.argsort(p)[-k:])
    top_true = set(np.argsort(y)[-k:])
    ndcg_y = y - np.min(y)
    records.append({'seed': seed, 'model': model, 'budget': budget,
        'spearman': spearmanr(y, p).statistic, 'r2': r2_score(y, p),
        'precision_top10': len(top_pred & top_true) / k,
        'ndcg_top10': ndcg_score(ndcg_y.reshape(1, -1), p.reshape(1, -1), k=k)})
out = pd.DataFrame(records)
out.to_csv(art / 'UPGRADED_PRIMARY_RESULTS.csv', index=False)
print(out.groupby(['model','budget'])[['spearman','r2','precision_top10','ndcg_top10']].mean().round(4).to_string())
