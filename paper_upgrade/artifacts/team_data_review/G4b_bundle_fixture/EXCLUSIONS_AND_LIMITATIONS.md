---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/g4b-bundle-fixture/exclusions-and-limitations
title: EXCLUSIONS_AND_LIMITATIONS
type: note
---

# Exclusions, Data Governance & Scientific Limitations
Part of RIVF / ACIIDS 2027 Benchmark Reproducible Bundle.

---

## 1. Excluded Materials & Rationale

| Excluded Item | Rationale for Exclusion |
|---|---|
| **AI Hook Descriptors (`hook` column, Budgets C/D)** | **Strictly Quarantined per Owner Decision:** Earlier rounds explored 14 Doubao-Seed 2.0 Mini AI-derived opening hook descriptors. The study coordinators established that public benchmark replication must rely exclusively on published, auditable ViTIED CSV fields. AI hook features were completely expunged from the submission manuscript (`submission_v3.tex`), data inputs, and experiment pipelines. |
| **Raw Video Media (MP4 files)** | **Omitted Asset:** Raw video media files (MP4) are omitted from the repository. The benchmark operates entirely on post attributes recorded in the public CSV scrapes (publication time, duration, caption/hashtag text and text embeddings). Any decisions regarding raw-media redistribution, copyright assessments, ethics approvals, and formal distribution licensing terms remain strictly reserved for the dataset owners and paper authors. |
| **E5 Transformer Model Weights (~1.3 GB)** | **Omitted Asset:** Pretrained weights for `intfloat/multilingual-e5-small` (~1.3 GB) are omitted from git tracking. Benchmark runners load precomputed embedding matrices (`embeddings_e5.npy`) or utilize a locally populated HuggingFace model cache (`local_files_only=True`). |
| **E5 Revision Commit Hash** | **UNVERIFIED Limitation:** The exact git commit hash of the Hugging Face `intfloat/multilingual-e5-small` repository active when embeddings were extracted was not recorded. The embedding vectors and text SHA-256 digests are strictly frozen in `embeddings_e5.npy` and `embeddings_e5.json`. |
| **Embedding Caches (`*.npy`) in Git** | Large binary numpy arrays (14 MB each) are preserved locally under `artifacts/standard_ab_v2/` and `artifacts/media_matched/` but excluded from git version control. |
| **Raw Public CSV Redistribution & Unique Post Counts** | Public ViTIED CSV snapshots are referenced from their official public academic release: [https://github.com/dthn-anna/ViTIED/tree/main/Dataset](https://github.com/dthn-anna/ViTIED/tree/main/Dataset). The 9,114 post cohort comprises 7,409 unique posts in the training file and 1,705 unique posts in the streaming file (which contain repeated scrape snapshots in the raw CSVs). |
| **Credentials & Tokens** | External API credentials or private access tokens are not provided and were not utilized by the offline benchmark runners. |
| **Release Terms & Legal Declarations** | **NOT ASSERTED (Pending Author/Owner Decision):** Data governance declarations, ethics approvals, copyright assessments, and formal distribution licensing terms are not asserted by automated agents and remain strictly reserved for the paper authors. |

---

## 2. Scientific & Statistical Caveats

1. **Retrospective Velocity Outcome Proxy:**
   The primary target $y_1 = \ln(1 + \min(W_i, q_{99}) / \max(T_{\text{exist}, i}, 1.0))$ is a views-dominated weighted-count/age proxy (views count dominates $W_i$, rank correlation $\rho = 0.9996$ with raw uncapped views per hour). It is a retrospective observation over variable post ages, not an audience retention measure or causal virality forecast. No platform equilibrium is claimed or tested.
2. **Duration Missingness:**
   The recorded zero-coded state is observed at scrape time; its underlying cause and publication-time availability remain UNVERIFIED.
3. **Cross-Protocol Evaluation Gap:**
   Video-random five-fold cross-validation yields a higher Spearman correlation than creator-disjoint evaluation (e.g. CatBoost $\rho = 0.572$ vs $0.375$; a $+0.196$ gap for Budget B). This is a descriptive cross-protocol difference; held-out sets differ. Spearman $\rho$ does not quantify explained ranking variance.
4. **Tail Retrieval and Within-Creator Ranking:**
   Under the primary and latest-snapshot specification, neither TF-IDF text features (Budget B) nor dense E5 embeddings (Budget B_E5) yield statistically detectable improvements in within-creator ranking ($\Delta\rho \approx 0.00$) or top-decile retrieval (NDCG@10% and P@10% bootstrap intervals span zero). While an isolated first-snapshot secondary sensitivity interval excludes zero, no evidence of tail retrieval improvement is established under the primary specification.