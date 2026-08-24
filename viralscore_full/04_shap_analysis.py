"""
Bước 4: SHAP Analysis
Mô hình cuối: CatBoost + Feature Set C (metadata content-only + hook, KHÔNG có creator-history)
đạt Spearman cao nhất (0,528) trong thiết lập công bằng theo creator.
Giải thích đóng góp của từng đặc trưng / nhóm đặc trưng tới Viral Score.
"""
import pandas as pd
import numpy as np
from catboost import CatBoostRegressor
from sklearn.impute import SimpleImputer
import shap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RANDOM_STATE = 42

train = pd.read_csv('/home/claude/viralscore/data/train_with_target.csv')
stream = pd.read_csv('/home/claude/viralscore/data/stream_with_target.csv')
fa_tr = pd.read_csv('/home/claude/viralscore/data/feats_train_c.csv')
fa_st = pd.read_csv('/home/claude/viralscore/data/feats_stream_c.csv')

y_train = train['viral_score']
y_stream = stream['viral_score']

imputer = SimpleImputer(strategy='median')
X_train_imp = pd.DataFrame(imputer.fit_transform(fa_tr), columns=fa_tr.columns)
X_stream_imp = pd.DataFrame(imputer.transform(fa_st), columns=fa_st.columns)

model = CatBoostRegressor(iterations=300, depth=6, learning_rate=0.05,
                           random_state=RANDOM_STATE, verbose=False)
model.fit(X_train_imp, y_train)

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_stream_imp)

# Global feature importance (mean |SHAP|)
mean_abs_shap = np.abs(shap_values).mean(axis=0)
importance_df = pd.DataFrame({
    'feature': X_stream_imp.columns,
    'mean_abs_shap': mean_abs_shap
}).sort_values('mean_abs_shap', ascending=False)

print("=== Top 15 features by mean |SHAP| ===")
print(importance_df.head(15).to_string(index=False))

# Grouped SHAP by feature category
def categorize(f):
    if f.startswith('topic_'):
        return 'Topic'
    if f.startswith('hook_'):
        return 'Hook (5s đầu)'
    if f in ['post_hour','post_day_num','is_weekend','post_hour_sin','post_hour_cos']:
        return 'Timing'
    if f in ['music_nused','log_music_nused','music_originality']:
        return 'Music'
    if f in ['user_nfollower','user_total_likes','log_user_nfollower','log_user_total_likes','user_like_per_follower']:
        return 'Creator Influence'
    if f in ['vid_duration_sec','hashtag_count','has_caption','caption_len']:
        return 'Video/Content Technical'
    return 'Other'

importance_df['group'] = importance_df['feature'].apply(categorize)
group_importance = importance_df.groupby('group')['mean_abs_shap'].sum().sort_values(ascending=False)
group_pct = (group_importance / group_importance.sum() * 100).round(1)
print("\n=== Grouped SHAP importance (%) ===")
print(group_pct)

# Save figures
plt.figure(figsize=(10,7))
shap.summary_plot(shap_values, X_stream_imp, show=False, max_display=15)
plt.tight_layout()
plt.savefig('/home/claude/viralscore/figures/shap_summary.png', dpi=150, bbox_inches='tight')
plt.close()

plt.figure(figsize=(8,5))
group_pct.plot(kind='barh', color='#4C72B0')
plt.xlabel('SHAP contribution (%)')
plt.title('Grouped feature importance for Viral Score prediction')
plt.tight_layout()
plt.savefig('/home/claude/viralscore/figures/shap_grouped.png', dpi=150, bbox_inches='tight')
plt.close()

importance_df.to_csv('/home/claude/viralscore/results/shap_feature_importance.csv', index=False)
group_pct.to_csv('/home/claude/viralscore/results/shap_group_importance.csv')

print("\nSaved SHAP figures and tables.")
