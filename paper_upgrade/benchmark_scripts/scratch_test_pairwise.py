import sys
from pathlib import Path
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import numpy as np
import time
from scipy.stats._stats_py import _kendall_dis
from macro_within_creator import compute_all_pairs_accuracy

def fast_exact_pairwise_acc(y_true, pred):
    x = np.asarray(y_true)
    y = np.asarray(pred)
    size = x.size
    if size < 2:
        return np.nan

    # Sort on y and convert y to dense ranks
    perm = np.argsort(y)
    x, y = x[perm], y[perm]
    y = np.r_[True, y[1:] != y[:-1]].cumsum(dtype=np.intp)

    # Stable sort on x and convert x to dense ranks
    perm = np.argsort(x, kind='mergesort')
    x, y = x[perm], y[perm]
    x = np.r_[True, x[1:] != x[:-1]].cumsum(dtype=np.intp)

    dis = int(_kendall_dis(x, y))

    obs = np.r_[True, (x[1:] != x[:-1]) | (y[1:] != y[:-1]), True]
    cnt = np.diff(np.nonzero(obs)[0]).astype('int64', copy=False)
    ntie = int((cnt * (cnt - 1) // 2).sum())

    cx = np.bincount(x).astype('int64', copy=False)
    cx = cx[cx > 1]
    xtie = int((cx * (cx - 1) // 2).sum())

    cy = np.bincount(y).astype('int64', copy=False)
    cy = cy[cy > 1]
    ytie = int((cy * (cy - 1) // 2).sum())

    tot = (size * (size - 1)) // 2
    denom = tot - xtie
    if denom == 0:
        return np.nan

    con = tot - xtie - ytie + ntie - dis
    ties_p_diff_x = ytie - ntie
    return float(con + 0.5 * ties_p_diff_x) / float(denom)

if __name__ == '__main__':
    for seed in range(50):
        np.random.seed(seed)
        yt = np.random.choice([1.0, 2.0, 3.0, 4.0, 5.0], size=100)
        yp = np.random.choice([0.1, 0.2, 0.3, 0.4], size=100)
        exact = compute_all_pairs_accuracy(yt, yp)
        fast = fast_exact_pairwise_acc(yt, yp)
        assert np.isclose(exact, fast), f'Seed {seed}: {exact} vs {fast}'
    print('All 50 random tests match compute_all_pairs_accuracy!')

    # Benchmark on N=1400
    yt = np.random.choice([1.0, 2.0, 3.0, 4.0, 5.0], size=1400)
    yp = np.random.choice([0.1, 0.2, 0.3, 0.4], size=1400)
    t0 = time.time()
    for _ in range(500):
        fast_exact_pairwise_acc(yt, yp)
    t1 = time.time()
    print(f'500 calls on N=1400 took {t1 - t0:.4f}s ({(t1-t0)/500*1000:.3f} ms/call)')
