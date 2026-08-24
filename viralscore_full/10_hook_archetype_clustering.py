"""
Buoc 10: Phan cum Archetype khong giam sat cho Hook - kiem tra cheo KHONG CAN GAN TAY
cho taxonomy 7 nhom rule-based (07_hooktype_content_taxonomy.py).

Theo plan trong hook_lable.md. Tai su dung dung split creator-disjoint (seed=42) va logic
build target/feature tu 08_full_creator_disjoint_pipeline.py, va logic trich text + tu khoa
tu 07_hooktype_content_taxonomy.py, thay vi viet lai.

KHONG dung ket qua o day lam ground truth cho codebook rule-based - chi la bang chung
"hai phuong phap tu dong hoi tu voi nhau toi muc nao", khong phai bang chung "ca hai deu dung".
"""
import sys
import json
import ast
import warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import normalized_mutual_info_score
from scipy.stats import chi2_contingency
from sentence_transformers import SentenceTransformer

import importlib.util

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

pipe08 = load_module('pipe08', 'viralscore_full/08_full_creator_disjoint_pipeline.py')
tax07 = load_module('tax07', 'viralscore_full/07_hooktype_content_taxonomy.py')

RANDOM_STATE = 42
TEST_CREATOR_FRAC = 0.2
MIN_SAMPLES = 30
DATA_DIR = 'data'
RESULTS_DIR = 'viralscore_full/results'
EMBED_MODEL = 'paraphrase-multilingual-MiniLM-L12-v2'


# ---------------------------------------------------------------------------
# Buoc 4: dat ten cum bang ho so tu tu (tai su dung tu khoa cua 07)
# ---------------------------------------------------------------------------

def cluster_profile(texts_nodiac, cluster_ids, cid, texts_raw):
    idx = [i for i, c in enumerate(cluster_ids) if c == cid]
    n = len(idx)
    if n == 0:
        return {'question_rate': 0, 'urgency_rate': 0, 'cta_rate': 0, 'emotional_rate': 0,
                'curiosity_rate': 0, 'social_proof_rate': 0, 'avg_wordcount': 0, 'n_docs': 0}
    sub_nodiac = [texts_nodiac[i] for i in idx]
    sub_raw = [texts_raw[i] for i in idx]
    return {
        'question_rate': sum('?' in t for t in sub_raw) / n,
        'urgency_rate': sum(tax07.contains_any(t, tax07.URGENCY_KW) for t in sub_nodiac) / n,
        'cta_rate': sum(tax07.contains_any(t, tax07.CTA_KW) for t in sub_nodiac) / n,
        'emotional_rate': sum(tax07.contains_any(t, tax07.EMOTIONAL_KW) for t in sub_nodiac) / n,
        'curiosity_rate': sum(tax07.contains_any(t, tax07.CURIOSITY_KW) for t in sub_nodiac) / n,
        'social_proof_rate': sum(tax07.contains_any(t, tax07.SOCIAL_PROOF_KW) for t in sub_nodiac) / n,
        'avg_wordcount': sum(len(t.split()) for t in sub_raw) / n,
        'n_docs': n,
    }


def name_clusters(profiles, k):
    """Ap dung quy tac tuan tu, loai tru dan. profiles: dict {cid: profile_dict}."""
    remaining = list(profiles.keys())
    names = {}

    def pick(criterion_key, label):
        nonlocal remaining
        if not remaining:
            return
        best = max(remaining, key=lambda cid: profiles[cid][criterion_key])
        names[best] = label
        remaining = [c for c in remaining if c != best]

    # 1) avg_wordcount cao nhat -> narrative_long
    pick('avg_wordcount', 'narrative_long')
    # 2) emotional_rate cao nhat trong con lai -> emotional_dominant
    pick('emotional_rate', 'emotional_dominant')
    if k >= 7:
        # 3) urgency_rate cao nhat -> urgency_dominant
        pick('urgency_rate', 'urgency_dominant')
        # 4) cta_rate cao nhat -> cta_dominant
        pick('cta_rate', 'cta_dominant')
        # 5) social_proof_rate cao nhat -> social_proof_dominant
        pick('social_proof_rate', 'social_proof_dominant')
    # curiosity_rate cao nhat trong con lai -> curiosity_dominant
    pick('curiosity_rate', 'curiosity_dominant')
    # con lai cuoi cung (it co tu tu nhat) -> informational_dominant
    for cid in remaining:
        names[cid] = 'informational_dominant'
    return names


def cramers_v(confusion_matrix):
    chi2, _, _, _ = chi2_contingency(confusion_matrix)
    n = confusion_matrix.sum().sum()
    r, c = confusion_matrix.shape
    return np.sqrt((chi2 / n) / (min(r - 1, c - 1)))


def permutation_nmi_baseline(labels_a, labels_b, n_perm=100, seed=RANDOM_STATE):
    rng = np.random.RandomState(seed)
    labels_b = np.array(labels_b)
    scores = []
    for _ in range(n_perm):
        shuffled = rng.permutation(labels_b)
        scores.append(normalized_mutual_info_score(labels_a, shuffled))
    return np.mean(scores), np.std(scores)


if __name__ == '__main__':
    # ---- Tai du lieu + split creator-disjoint (dung y het 08) ----
    train_raw = pd.read_csv(f'{DATA_DIR}/training_data.csv')
    stream_raw = pd.read_csv(f'{DATA_DIR}/streaming_data.csv')
    full_raw = pd.concat([train_raw, stream_raw], axis=0, ignore_index=True)

    from sklearn.model_selection import GroupShuffleSplit
    creators_full = full_raw['user_name'].values
    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_CREATOR_FRAC, random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(full_raw, groups=creators_full))
    new_train_raw = full_raw.iloc[tr_idx].reset_index(drop=True)
    new_test_raw = full_raw.iloc[te_idx].reset_index(drop=True)

    tb_train = pipe08.build_viral_score(new_train_raw)
    tb_test = pipe08.build_viral_score(new_test_raw)
    share_median = tb_train['vid_nshare'].median()
    train_t, winsor_cap = pipe08.finalize_viral_score(tb_train, share_median, fit_winsor=True)
    test_t, _ = pipe08.finalize_viral_score(tb_test, share_median, winsor_cap=winsor_cap, fit_winsor=False)

    print(f"[data] Train: {len(train_t)} video | Test: {len(test_t)} video")

    # ---- Buoc 1: trich van ban hook (tai su dung ham cua 07) + nhan rule-based ----
    def extract_and_classify(df):
        extracted = df['hook'].apply(tax07.extract_hook_text_and_visual)
        hook_text = extracted.apply(lambda t: t[0])
        visual_desc = extracted.apply(lambda t: t[1])
        dominant_shot = extracted.apply(lambda t: t[2])
        rule_label = pd.Series(
            [tax07.classify_hook_type_content(ht, vd, ds) for ht, vd, ds in
             zip(hook_text, visual_desc, dominant_shot)],
            index=df.index)
        return hook_text, rule_label

    hook_text_train, rule_label_train = extract_and_classify(train_t)
    hook_text_test, rule_label_test = extract_and_classify(test_t)

    n_before = len(hook_text_train)
    valid_mask_train = hook_text_train.str.strip() != ''
    n_empty = (~valid_mask_train).sum()
    print(f"[filter] Loai {n_empty}/{n_before} video co hook_text rong khoi phan cum train.")

    docs_train = hook_text_train[valid_mask_train].tolist()
    idx_train = hook_text_train[valid_mask_train].index
    valid_mask_test = hook_text_test.str.strip() != ''
    docs_test = hook_text_test[valid_mask_test].tolist()
    idx_test = hook_text_test[valid_mask_test].index

    # ---- Buoc 2: sentence embedding ----
    print(f"[embed] Dang tai model {EMBED_MODEL}...")
    embedder = SentenceTransformer(EMBED_MODEL)
    print(f"[embed] Encoding {len(docs_train)} train + {len(docs_test)} test docs...")
    emb_train = embedder.encode(docs_train, show_progress_bar=True, batch_size=64)
    emb_test = embedder.encode(docs_test, show_progress_bar=True, batch_size=64)

    topic_train = train_t.loc[idx_train, 'topic'].apply(tax07.first_topic).values
    viral_train = train_t.loc[idx_train, 'viral_score'].values
    rule_train_valid = rule_label_train.loc[idx_train].values
    texts_nodiac_train = [tax07.strip_accents(t) for t in docs_train]

    all_agreement_rows = []
    for k in (4, 7):
        print(f"\n{'='*70}\n[K={k}] Phan cum KMeans toan cuc\n{'='*70}")
        kmeans = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
        cluster_train = kmeans.fit_predict(emb_train)
        cluster_test = kmeans.predict(emb_test)

        # ---- Buoc 4: dat ten cum ----
        profiles = {cid: cluster_profile(texts_nodiac_train, cluster_train, cid, docs_train)
                    for cid in range(k)}
        names = name_clusters(profiles, k)

        prof_rows = []
        for cid in range(k):
            row = dict(profiles[cid])
            row['cluster_id'] = cid
            row['archetype_name'] = names[cid]
            row['k'] = k
            prof_rows.append(row)
        prof_df = pd.DataFrame(prof_rows).sort_values('n_docs', ascending=False)
        print(prof_df.to_string(index=False))
        prof_df.to_csv(f'{RESULTS_DIR}/hook_archetype_cluster_profile_k{k}.csv', index=False)

        archetype_train = pd.Series([names[c] for c in cluster_train], index=idx_train)
        archetype_test = pd.Series([names[c] for c in cluster_test], index=idx_test)

        # ---- Buoc 5: so sanh voi rule-based (KHONG phai ground truth) ----
        crosstab = pd.crosstab(rule_train_valid, archetype_train.values,
                                rownames=['rule_based_7nhom'], colnames=[f'archetype_k{k}'])
        print(f"\n=== Bang cheo rule-based vs archetype (k={k}) ===")
        print(crosstab.to_string())
        crosstab.to_csv(f'{RESULTS_DIR}/hook_archetype_vs_ruleBased_crosstab_k{k}.csv')

        nmi = normalized_mutual_info_score(rule_train_valid, archetype_train.values)
        cv = cramers_v(crosstab.values)
        perm_mean, perm_std = permutation_nmi_baseline(rule_train_valid, archetype_train.values)
        print(f"\nNMI thuc te = {nmi:.4f} | NMI baseline ngau nhien = {perm_mean:.4f} +- {perm_std:.4f}")
        print(f"Cramer's V = {cv:.4f}")
        z_score = (nmi - perm_mean) / perm_std if perm_std > 0 else float('nan')
        print(f"So voi baseline: {z_score:.2f} std tren muc ngau nhien")

        all_agreement_rows.append({
            'k': k, 'nmi': nmi, 'nmi_baseline_mean': perm_mean, 'nmi_baseline_std': perm_std,
            'nmi_z_score': z_score, 'cramers_v': cv,
        })

        # ---- Buoc 6: breakdown theo nganh ----
        merged = pd.DataFrame({
            'primary_topic': topic_train,
            'viral_score': viral_train,
            'archetype': archetype_train.values,
        })
        merged = merged[merged['primary_topic'] != 'unknown']

        breakdown_rows = []
        for topic in merged['primary_topic'].unique():
            sub = merged[merged['primary_topic'] == topic]
            stats = sub.groupby('archetype')['viral_score'].agg(['mean', 'median', 'count'])
            stats = stats[stats['count'] >= MIN_SAMPLES]
            for arch, row in stats.iterrows():
                breakdown_rows.append({'primary_topic': topic, 'archetype': arch,
                                        'mean_viral_score': round(row['mean'], 3),
                                        'median_viral_score': round(row['median'], 3),
                                        'n': int(row['count'])})
        breakdown_df = pd.DataFrame(breakdown_rows)
        print(f"\n=== Breakdown Viral Score theo (nganh x archetype), k={k}, n>={MIN_SAMPLES} ===")
        print(breakdown_df.to_string(index=False) if len(breakdown_df) else "(khong co o nao du mau)")
        breakdown_df.to_csv(f'{RESULTS_DIR}/hook_archetype_topic_breakdown_k{k}.csv', index=False)

    pd.DataFrame(all_agreement_rows).to_csv(f'{RESULTS_DIR}/hook_archetype_agreement_scores.csv', index=False)
    print(f"\nDa luu toan bo ket qua vao {RESULTS_DIR}/hook_archetype_*.csv")
