"""
Bước 3: So sánh mô hình (ĐÃ SỬA — audit lần 2)

SỬA ĐỔI so với bản gốc:
1. KFold(shuffle=True) -> GroupKFold(user_name). KFold ngẫu nhiên trước đây có thể đặt
   video của CÙNG một creator vừa ở fold train vừa ở fold validation trong nội bộ CV —
   model học được "phong cách creator" (qua correlation gián tiếp của các đặc trưng nội
   dung với từng creator cụ thể) thay vì tín hiệu nội dung tổng quát, làm cv_spearman
   lạc quan giả tạo. GroupKFold đảm bảo một creator chỉ xuất hiện ở MỘT fold.
2. Set B (TF-IDF/SVD) trước đây fit MỘT LẦN trên toàn bộ train rồi tái sử dụng cho mọi
   fold CV -> rò rỉ thông tin: TF-IDF vocab/SVD components được học từ cả những video
   nằm trong fold validation. Sửa: refit TF-IDF/SVD RIÊNG trong từng fold, chỉ trên phần
   train của fold đó, bằng cách gọi lại build_feature_set_b() với dữ liệu thô mỗi fold.
   Set A/C không cần refit (không có bước fit thống kê ngoài median-impute, vốn đã áp
   dụng an toàn qua SimpleImputer.fit trên từng fold train).
3. Audit creator-overlap train/stream được in ra trước khi chạy — không còn là khẳng
   định không kiểm chứng trong docstring.

LƯU Ý: streaming_spearman (đánh giá cuối trên tập streaming) vẫn có ~99% dòng thuộc
creator đã xuất hiện trong train (audit in ra bên dưới). Đây KHÔNG phải leakage kỹ
thuật (train và stream không dùng chung dòng dữ liệu nào, TF-IDF của streaming vẫn chỉ
transform từ vocab học trên train) nhưng có nghĩa stream_spearman đo lường sát nhất khả
năng "dự báo video mới của creator đã biết", không phải khả năng cold-start cho creator
hoàn toàn mới. Vì các đặc trưng creator-history đã bị loại khỏi feature set, ảnh hưởng
của việc này được giảm nhẹ nhưng không triệt tiêu hoàn toàn (một số đặc trưng nội dung
như lựa chọn nhạc, chủ đề có thể tương quan với phong cách quen thuộc của từng creator).
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from scipy.stats import spearmanr, pearsonr
from sklearn.metrics import mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostRegressor

import importlib.util
spec = importlib.util.spec_from_file_location("feat_mod", "/home/claude/viralscore/scripts/02_feature_engineering.py")
feat_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feat_mod)

RANDOM_STATE = 42
N_SPLITS = 5

def load_all():
    train = pd.read_csv('/home/claude/viralscore/data/train_with_target.csv')
    stream = pd.read_csv('/home/claude/viralscore/data/stream_with_target.csv')
    feats_train_a = pd.read_csv('/home/claude/viralscore/data/feats_train_a.csv')
    feats_stream_a = pd.read_csv('/home/claude/viralscore/data/feats_stream_a.csv')
    feats_train_c = pd.read_csv('/home/claude/viralscore/data/feats_train_c.csv')
    feats_stream_c = pd.read_csv('/home/claude/viralscore/data/feats_stream_c.csv')
    return train, stream, feats_train_a, feats_stream_a, feats_train_c, feats_stream_c

def audit_creator_overlap(train, stream):
    train_users = set(train['user_name'])
    stream_users = set(stream['user_name'])
    overlap = train_users & stream_users
    vid_overlap = set(train['vid_id']) & set(stream['vid_id'])
    print("=== AUDIT: creator/video overlap train vs streaming ===")
    print(f"  Train creators: {len(train_users)} | Stream creators: {len(stream_users)}")
    print(f"  Creator overlap: {len(overlap)} ({len(overlap)/len(stream_users)*100:.1f}% of stream creators)")
    print(f"  Video ID overlap: {len(vid_overlap)}")
    stream_rows_overlap = stream['user_name'].isin(overlap).sum()
    print(f"  Stream rows from overlapping creators: {stream_rows_overlap}/{len(stream)} "
          f"({stream_rows_overlap/len(stream)*100:.1f}%)")
    print("  -> stream_spearman do 'du bao video moi cua creator da biet', KHONG phai cold-start creator moi.\n")

def groupkfold_cv_setA_or_C(model_fn, X, y, groups, n_splits=N_SPLITS):
    """CV cho Set A/C: khong can refit thong ke ngoai median-impute (an toan per-fold)."""
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(X, y, groups):
        imputer = SimpleImputer(strategy='median')
        X_tr = imputer.fit_transform(X.iloc[tr_idx])
        X_val = imputer.transform(X.iloc[val_idx])
        model = model_fn()
        model.fit(X_tr, y.iloc[tr_idx])
        pred = model.predict(X_val)
        rho, _ = spearmanr(y.iloc[val_idx], pred)
        scores.append(rho)
    return np.mean(scores)

def groupkfold_cv_setB(model_fn, train_raw, feats_train_a, y, groups, n_splits=N_SPLITS):
    """CV cho Set B: refit TF-IDF/SVD RIENG trong tung fold - khong tai su dung
    vectorizer da fit tren toan bo train, tranh ro ri thong tin van ban cua fold validation."""
    gkf = GroupKFold(n_splits=n_splits)
    scores = []
    for tr_idx, val_idx in gkf.split(feats_train_a, y, groups):
        df_fold_train = train_raw.iloc[tr_idx].reset_index(drop=True)
        df_fold_val = train_raw.iloc[val_idx].reset_index(drop=True)
        feats_fold_train_a = feats_train_a.iloc[tr_idx].reset_index(drop=True)
        feats_fold_val_a = feats_train_a.iloc[val_idx].reset_index(drop=True)

        feats_fold_train_b, feats_fold_val_b = feat_mod.build_feature_set_b(
            df_fold_train, df_fold_val, feats_fold_train_a, feats_fold_val_a
        )

        imputer = SimpleImputer(strategy='median')
        X_tr = imputer.fit_transform(feats_fold_train_b)
        X_val = imputer.transform(feats_fold_val_b)
        model = model_fn()
        model.fit(X_tr, y.iloc[tr_idx])
        pred = model.predict(X_val)
        rho, _ = spearmanr(y.iloc[val_idx], pred)
        scores.append(rho)
    return np.mean(scores)

def evaluate_stream(model_fn, X_train, y_train, X_stream, y_stream):
    """Fit tren toan bo train (Set B o day dung vectorizer fit 1 lan tren toan train,
    hop le vi day la danh gia cuoi train->stream, khong phai CV noi bo)."""
    imputer = SimpleImputer(strategy='median')
    X_train_imp = imputer.fit_transform(X_train)
    X_stream_imp = imputer.transform(X_stream)
    model = model_fn()
    model.fit(X_train_imp, y_train)
    pred_stream = model.predict(X_stream_imp)
    stream_spearman, _ = spearmanr(y_stream, pred_stream)
    stream_pearson, _ = pearsonr(y_stream, pred_stream)
    stream_mae = mean_absolute_error(y_stream, pred_stream)
    stream_r2 = r2_score(y_stream, pred_stream)
    return stream_spearman, stream_pearson, stream_mae, stream_r2

if __name__ == '__main__':
    train, stream, fa_tr, fa_st, fc_tr, fc_st = load_all()
    y_train = train['viral_score']
    y_stream = stream['viral_score']
    groups = train['user_name'].values

    audit_creator_overlap(train, stream)

    fb_tr, fb_st = feat_mod.build_feature_set_b(train, stream, fa_tr, fa_st)

    feature_sets_stream = {
        'SetA_metadata': (fa_tr, fa_st),
        'SetB_metadata+text': (fb_tr, fb_st),
        'SetC_metadata+hook': (fc_tr, fc_st),
    }

    model_fns = {
        'LinearRegression': lambda: LinearRegression(),
        'RandomForest': lambda: RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_leaf=3,
                                                         random_state=RANDOM_STATE, n_jobs=-1),
        'XGBoost': lambda: xgb.XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                              random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
        'LightGBM': lambda: lgb.LGBMRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                                                random_state=RANDOM_STATE, verbosity=-1),
        'CatBoost': lambda: CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                                                random_state=RANDOM_STATE, verbose=False),
    }

    results = []
    for model_name, model_fn in model_fns.items():
        for fs_name, (X_tr, _) in [('SetA_metadata', (fa_tr, fa_st)), ('SetC_metadata+hook', (fc_tr, fc_st))]:
            print(f"[GroupKFold CV] {model_name} on {fs_name}...")
            cv_rho = groupkfold_cv_setA_or_C(model_fn, X_tr, y_train, groups)
            stream_rho, stream_r, stream_mae, stream_r2 = evaluate_stream(
                model_fn, X_tr, y_train, feature_sets_stream[fs_name][1], y_stream
            )
            gap = cv_rho - stream_rho
            print(f"  GroupKFold CV Spearman={cv_rho:.4f} | Stream Spearman={stream_rho:.4f} | Gap={gap:.4f}")
            results.append({'feature_set': fs_name, 'model': model_name, 'cv_spearman': cv_rho,
                             'stream_spearman': stream_rho, 'stream_pearson': stream_r,
                             'stream_mae': stream_mae, 'stream_r2': stream_r2, 'generalization_gap': gap})

        print(f"[GroupKFold CV] {model_name} on SetB_metadata+text (refit TF-IDF moi fold)...")
        cv_rho = groupkfold_cv_setB(model_fn, train, fa_tr, y_train, groups)
        stream_rho, stream_r, stream_mae, stream_r2 = evaluate_stream(
            model_fn, fb_tr, y_train, fb_st, y_stream
        )
        gap = cv_rho - stream_rho
        print(f"  GroupKFold CV Spearman={cv_rho:.4f} | Stream Spearman={stream_rho:.4f} | Gap={gap:.4f}")
        results.append({'feature_set': 'SetB_metadata+text', 'model': model_name, 'cv_spearman': cv_rho,
                         'stream_spearman': stream_rho, 'stream_pearson': stream_r,
                         'stream_mae': stream_mae, 'stream_r2': stream_r2, 'generalization_gap': gap})

    results_df = pd.DataFrame(results).sort_values('stream_spearman', ascending=False)
    print("\n=== FINAL RANKING (by streaming Spearman, GroupKFold-corrected) ===")
    print(results_df.to_string(index=False))

    results_df.to_csv('/home/claude/viralscore/results/model_comparison.csv', index=False)
    print("\nSaved to results/model_comparison.csv")
