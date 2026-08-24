"""
Bước 1b: Kiểm định độ nhạy của trọng số Viral Score (#5)
Trọng số gốc (1,3,5,7,4) là lựa chọn thủ công. Script này chạy lại toàn bộ
target construction + Feature Set A + Random Forest với 2 bộ trọng số thay thế,
kiểm tra xem THỨ HẠNG feature-set/model có ổn định hay không — không phải để
tìm bộ trọng số "đúng nhất" (không có ground truth để tối ưu tới).
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from scipy.stats import spearmanr
import warnings
warnings.filterwarnings('ignore')

import sys
sys.path.insert(0, '/home/claude/viralscore/scripts')
import importlib.util
spec = importlib.util.spec_from_file_location("target_mod", "/home/claude/viralscore/scripts/01_target_construction.py")
target_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(target_mod)

RANDOM_STATE = 42

WEIGHT_SETS = {
    'original (1,3,5,7,4)':      {'view':1.0, 'like':3.0, 'comment':5.0, 'share':7.0, 'save':4.0},
    'uniform (1,1,1,1,1)':       {'view':1.0, 'like':1.0, 'comment':1.0, 'share':1.0, 'save':1.0},
    'share-dominant (1,2,3,10,3)': {'view':1.0, 'like':2.0, 'comment':3.0, 'share':10.0, 'save':3.0},
}

def build_target_with_weights(train_raw, stream_raw, weights):
    train, _ = target_mod.build_viral_score(train_raw.copy())
    stream, _ = target_mod.build_viral_score(stream_raw.copy())
    share_median = train['vid_nshare'].median()
    train, cap = target_mod.finalize_viral_score(train, weights, share_median, fit_winsor=True)
    stream, _ = target_mod.finalize_viral_score(stream, weights, share_median, winsor_cap=cap, fit_winsor=False)
    return train['viral_score'], stream['viral_score']

if __name__ == '__main__':
    train_raw = pd.read_csv('/home/claude/viralscore/data/training_data.csv')
    stream_raw = pd.read_csv('/home/claude/viralscore/data/streaming_data.csv')
    feats_train_a = pd.read_csv('/home/claude/viralscore/data/feats_train_a.csv')
    feats_stream_a = pd.read_csv('/home/claude/viralscore/data/feats_stream_a.csv')
    groups = train_raw['user_name'].values

    imputer = SimpleImputer(strategy='median')
    X_train_imp = imputer.fit_transform(feats_train_a)
    X_stream_imp = imputer.transform(feats_stream_a)

    print("Kiểm định độ nhạy trọng số — Random Forest + Feature Set A, GroupKFold(user_name)\n")
    results = []
    for wname, weights in WEIGHT_SETS.items():
        y_train, y_stream = build_target_with_weights(train_raw, stream_raw, weights)

        gkf = GroupKFold(n_splits=5)
        cv_scores = []
        for tr_idx, val_idx in gkf.split(X_train_imp, y_train, groups):
            model = RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                            random_state=RANDOM_STATE, n_jobs=-1)
            model.fit(X_train_imp[tr_idx], y_train.iloc[tr_idx])
            pred = model.predict(X_train_imp[val_idx])
            rho, _ = spearmanr(y_train.iloc[val_idx], pred)
            cv_scores.append(rho)
        cv_mean = np.mean(cv_scores)

        model = RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                        random_state=RANDOM_STATE, n_jobs=-1)
        model.fit(X_train_imp, y_train)
        pred_stream = model.predict(X_stream_imp)
        stream_rho, _ = spearmanr(y_stream, pred_stream)

        print(f"{wname}: GroupKFold CV Spearman={cv_mean:.4f}, Streaming Spearman={stream_rho:.4f}")
        results.append({'weight_set': wname, 'cv_spearman_groupkfold': cv_mean, 'stream_spearman': stream_rho})

    results_df = pd.DataFrame(results)
    print("\n=== Tóm tắt ===")
    print(results_df.to_string(index=False))
    results_df.to_csv('/home/claude/viralscore/results/weight_sensitivity.csv', index=False)
    print("\nSaved to results/weight_sensitivity.csv")
    print("\nDiễn giải: nếu Spearman dao động trong khoảng hẹp (~0.02-0.05) giữa các bộ trọng số,")
    print("thứ hạng model/feature-set được coi là ỔN ĐỊNH, không nhạy cảm với lựa chọn trọng số cụ thể.")
