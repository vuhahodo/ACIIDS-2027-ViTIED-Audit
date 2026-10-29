---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/g4b-bundle-fixture/readme-reproduce
title: README_REPRODUCE
type: note
---

# Reproduction Guide: RIVF / ACIIDS 2027 Benchmark Suite

This bundle provides an **in-repository MANIFEST and verification check suite** for empirical tables, figures, statistical tests, and sensitivity analyses reported in:
**"Duration Missingness and Evaluation Protocol in Creator Cold-Start Reach Ranking on Public ViTIED"** (LNCS submission).

> **Important Scope Limitation:** This bundle is an in-repository index and audit verification suite, NOT a standalone self-contained distribution archive containing all scripts, raw datasets, and model weights. Portable reproduction claims are strictly limited to **verification of saved held-out predictions, audit recomputations, and manuscript table/figure regeneration**. Full model re-fitting and text embedding extraction from scratch require the local repository environment, cached E5 embeddings (`local_files_only=True`), and the pinned dependency stack.

---

## 1. Environment & Requirements

### System Specifications
- **Operating System:** Tested on Windows 10/11 x64; scripts use standard POSIX-compatible Python paths.
- **Python Version:** `3.10.11` (tested on Python 3.10.11).
- **Compute Requirements:** Standard multi-core CPU (4–8 cores, 16 GB RAM recommended). All reported benchmarks execute on CPU; no GPU was used.

### Pinned Core Dependencies
The primary dependencies pinned for deterministic reproduction are:
- `catboost==1.2.10`
- `lightgbm==4.6.0`
- `scikit-learn==1.7.2`
- `scipy==1.15.3`
- `numpy==2.2.6`
- `pandas==2.3.3`
- `torch==2.11.0`
- `transformers==5.8.1`

Complete `pip freeze` environment capture is provided in Section 5 below. Execution timings cited below are **estimates**, not guaranteed full-run promises.

---

## 2. Reproduction Steps & Execution Workflow

### Step 0: Quick Verification (Smoke Test)
To verify that saved row predictions reproduce headline manuscript figures within seconds without model retraining, run:
```bash
python paper_upgrade/artifacts/reproduction_bundle/smoke_test.py
```
**Expected Behavior:**
- Resolves CANONICAL manuscript macros from `aciids_lncs_draft/numbers_v2.tex` and `aciids_lncs_draft/tables_v3/numbers_v3.tex`.
- Compares artifact mirror `artifacts/media_matched/tables_v3/numbers_v3.tex` directly to canonical file and verifies agreement.
- Logs canonical paths and SHA-256 hashes.
- Recomputes CatBoost Budget A (`0.361`), Budget B (`0.388`), Budget B_E5 (`0.426`), unresampled pooled contrasts (B$-$A = `+0.030`, B_E5$-$B = `+0.041`), sample appearance count (`9{,}096`), CatBoost 97.5% Bonferroni interval (`[+0.003, +0.078]`), and LightGBM rhos (`0.344`, `0.371`, `0.418`).
- Runs dual negative sensitivity tests: tampers canonical v3 macro in an isolated temp fixture (mirror left correct) and verifies failure; tampers row predictions and verifies failure.
- Runs recursive inventory and CSV header quarantine check.
**Estimated Wall Time:** < 5 seconds.

---

### Step 1: Base Table Derivation (Stages D1 & D2)
Ingests the public source snapshots (`training_data.csv` and `streaming_data.csv`), derives publication-time metadata and clean text, validates 1-to-1 video deduplication across snapshots, and prepares the 9,114 post master dataset:
```bash
python paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py --stage d1_d2
```
*Note on E5 model loading:* In `task_b72_standard_ab_v2.py`, text embedding extraction sets `local_files_only=True` to load from local HuggingFace cache or precomputed matrix (`embeddings_e5.npy`); it does not attempt automatic online downloading during benchmark execution.
**Estimated Wall Time:** ~5 seconds.

---

### Step 2: Main Benchmark Suite (Stages E1 – E4, X1 – X4)
Executes the full tabular benchmark:
- **E1:** Protocol comparison (video-random vs creator-disjoint 5-fold CV).
- **E2:** Main creator-disjoint benchmark across Budgets A, B, B_E5, Ridge, CatBoost, 5 outer seeds, and 2,000 creator-cluster bootstrap draws.
- **E3:** Duration sensitivity across flag, drop, raw, repair, and photo modes.
- **E4 & e4_contrasts:** Within-creator ranking (creators with >=5 and >=10 test videos) and NDCG@10% / P@10% tail retrieval.
- **X1–X4:** Secondary sensitivity suites (missingness-flag baselines, repair-keepflag, text structure ablations, scrape-to-scrape view growth target).
```bash
python paper_upgrade/benchmark_scripts/task_b72_standard_ab_v2.py --stage all
```
**Estimated Wall Time:** ~30–60 minutes (timing is an estimate dependent on CPU core count).

---

### Step 3: Generate Manuscript Tables & Figures
Generates all LaTeX tables under `paper_upgrade/aciids_lncs_draft/tables_v2/`, macro constants `numbers_v2.tex`, and publication figure `fig_v2_main.pdf`:
```bash
python paper_upgrade/benchmark_scripts/task_b73_make_manuscript_tables.py
python paper_upgrade/benchmark_scripts/task_b74_make_figure.py
```
**Estimated Wall Time:** ~10 seconds.

---

### Step 4: Run Audits & Sensitivity Suite
1. **Inference & Estimand Audit (Task G2):** Recomputes contrast estimands, Bonferroni CIs, threshold table, and undefined statistics:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b83_inference_audit.py
   ```
2. **Boosting Sensitivity (Task G3):** Runs frozen LightGBM sensitivity on 5 seeds and generates CatBoost vs LightGBM comparisons:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b84_boosting_sensitivity.py
   ```
3. **V3 Tables & Macro Compilation (Task G5):** Generates tables_v3 fragments and numbers_v3.tex strictly from saved audit CSVs:
   ```bash
   python paper_upgrade/benchmark_scripts/task_b81_make_v3_tables.py
   ```
*(Note: Task b82 / claim ledger and internal task b80 are dropped from the active reproduction recipe; they represent superseded historical audits or internal checks).*
**Estimated Wall Time:** ~2–3 minutes.

---

### Step 5: PDF Compilation
To build the target submission document from source using the bundled deterministic Tectonic compiler:
```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& 'paper_upgrade\tools\tectonic.exe' 'paper_upgrade\aciids_lncs_draft\submission_v3.tex' '--outdir' 'paper_upgrade\aciids_lncs_draft'"
```
**Expected Output:** Compilation producing `submission_v3.pdf` (15 pages).
*Note:* The target reviewed submission build has SHA-256 `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329` (147,464 bytes). Byte-identical PDF output across unverified environments, different OS platforms, or alternative TeX engine caches is not guaranteed.

---

## 3. Manifest Summary
All tracked files, SHA-256 digests, and file roles are detailed in `MANIFEST.csv`.

---

## 4. Complete Environment (pip freeze)
```text
accelerate==1.13.0
aiohappyeyeballs==2.6.1
aiohttp==3.13.5
aiosignal==1.4.0
alembic==1.18.5
altair==6.1.0
annotated-doc==0.0.4
annotated-types==0.8.0
ansicon==1.89.0
anthropic==1.5.0
anyio==4.13.0
argcomplete==3.7.0
argon2-cffi==25.1.0
argon2-cffi-bindings==25.1.0
arrow==1.4.0
ast_serialize==0.6.0
astor==0.8.1
asttokens==3.0.1
async-lru==2.3.0
async-timeout==5.0.1
attrs==26.1.0
babel==2.18.0
backports.asyncio.runner==1.2.0
bcrypt==5.0.0
beautifulsoup4==4.15.0
bleach==6.4.0
blessed==1.49.0
blinker==1.9.0
blosc2==4.3.3
breizhcrops==0.0.4.1
cachetools==7.1.3
catboost==1.2.10
certifi==2026.4.22
cffi==2.0.0
charset-normalizer==3.4.7
click==8.5.0
cloudpickle==3.1.2
colorama==0.4.6
colorlog==6.12.0
comm==0.2.3
contourpy==1.3.2
coverage==7.15.2
cryptography==50.0.0
cycler==0.12.1
datasets==4.8.5
debugpy==1.8.21
decorator==5.3.1
defusedxml==0.7.1
dill==0.4.1
distro==1.9.0
docstring_parser==0.18.0
easyocr==1.7.2
edge-tts==7.2.8
editor==1.8.0
et_xmlfile==2.0.0
evaluate==0.4.6
exceptiongroup==1.3.1
executing==2.2.1
fastapi==0.140.7
fastjsonschema==2.21.2
fastuuid==0.14.0
filelock==3.29.0
fonttools==4.63.0
fqdn==1.5.1
frozenlist==1.8.0
fsspec==2026.2.0
gdown==6.4.2
geojson==3.3.0
geopandas==1.1.4
git-python==1.0.3
gitdb==4.0.12
GitPython==3.1.50
google-ai-generativelanguage==0.6.6
google-api-core==2.30.3
google-api-python-client==2.200.0
google-auth==2.57.1
google-auth-httplib2==0.4.2
google-generativeai==0.7.2
googleapis-common-protos==1.75.0
graphviz==0.21
greenlet==3.5.4
grpcio==1.83.1
grpcio-status==1.62.3
h11==0.16.0
h5py==3.16.0
hf-xet==1.6.0
html2image==2.0.7
html2text==2024.2.26
httpcore==1.0.9
httpcore2==2.12.0
httplib2==0.32.0
httptools==0.7.1
httpx==0.28.1
httpx2==2.12.0
huggingface_hub==1.30.0
idna==3.19
imagecodecs==2025.3.30
ImageIO==2.37.3
imageio-ffmpeg==0.6.0
importlib_metadata==9.0.1
iniconfig==2.3.0
inquirer==3.4.1
ipykernel==6.31.0
ipython==8.39.0
ipywidgets==8.1.8
isoduration==20.11.0
itsdangerous==2.2.0
jedi==0.20.0
Jinja2==3.1.6
jinxed==2.1.0
jiter==0.16.0
joblib==1.5.3
json5==0.14.0
jsonpointer==3.1.1
jsonschema==4.26.0
jsonschema-specifications==2025.9.1
jupyter==1.1.1
jupyter-console==6.6.3
jupyter-events==0.12.1
jupyter-lsp==2.3.1
jupyter_client==8.9.0
jupyter_core==5.9.1
jupyter_server==2.19.0
jupyter_server_terminals==0.5.4
jupyterlab==4.5.8
jupyterlab_pygments==0.3.0
jupyterlab_server==2.28.0
jupyterlab_widgets==3.0.16
kaggle==1.7.4.5
kiwisolver==1.5.0
langdetect==1.0.9
lark==1.3.1
lazy-loader==0.5
librt==0.13.0
lightgbm==4.6.0
litellm==1.83.0
llvmlite==0.48.0
lxml==6.1.1
Mako==1.3.12
Markdown==3.10.3
markdown-it-py==4.2.0
MarkupSafe==3.0.3
matplotlib==3.10.9
matplotlib-inline==0.2.2
mdurl==0.1.2
mistune==3.2.1
mpmath==1.3.0
msgpack==1.2.2
multidict==6.7.1
multiprocess==0.70.19
mypy==2.3.0
mypy_extensions==1.1.0
narwhals==2.21.2
nbclient==0.11.0
nbconvert==7.17.1
nbformat==5.10.4
ndindex==1.10.1
nest-asyncio==1.6.0
networkx==3.4.2
ninja==1.13.0
nltk==3.10.3
notebook==7.5.7
notebook_shim==0.2.4
numba==0.66.0
numexpr==2.14.1
numpy==2.2.6
open-interpreter==0.4.3
openai==3.8.0
opencv-python==4.13.0.92
opencv-python-headless==4.13.0.92
openpyxl==3.1.5
optuna==5.0.0
outcome==1.3.0.post0
overrides==7.7.0
packaging==26.2
pandas==2.3.3
pandocfilters==1.5.1
parso==0.8.7
pathspec==1.1.1
patsy==1.0.2
pdfminer.six==20260107
peft==0.19.1
pillow==12.2.0
pipx==1.16.0
platformdirs==4.10.0
playwright==1.62.0
plotly==6.8.0
pluggy==1.6.0
polars==1.44.0
polars-runtime-32==1.44.0
portalocker==3.2.0
prometheus_client==0.25.0
prompt_toolkit==3.0.52
propcache==0.5.2
proto-plus==1.28.2
protobuf==4.25.9
psutil==5.9.8
psycopg==3.3.4
psycopg-binary==3.3.4
pure_eval==0.2.3
py-cpuinfo==9.0.0
pyarrow==24.0.0
pyasn1==0.6.4
pyasn1_modules==0.4.2
pyclipper==1.4.0
pycparser==3.0
pydantic==2.13.4
pydantic_core==2.46.4
pydeck==0.9.2
pyee==13.0.1
Pygments==2.20.0
PyJWT==2.13.0
pymupdf==1.28.0
pyogrio==0.13.0
pypandoc==1.17
pypandoc_binary==1.17
pyparsing==3.3.2
pypdf==6.12.0
pyperclip==1.11.0
pyproj==3.7.1
PyQt5==5.15.11
PyQt5-Qt5==5.15.2
PyQt5_sip==12.19.0
pyreadline3==3.5.6
PySocks==1.7.1
pytesseract==0.3.13
pytest==9.1.1
pytest-asyncio==1.4.0
pytest-cov==7.1.0
python-bidi==0.6.10
python-crfsuite==0.9.12
python-dateutil==2.9.0.post0
python-docx==1.2.0
python-dotenv==1.2.2
python-frontmatter==1.3.0
python-json-logger==4.1.0
python-multipart==0.0.29
python-pptx==1.0.2
python-slugify==8.0.4
pytz==2026.2
pyvi==0.1.1
pywin32==311
pywinpty==3.0.3
PyYAML==6.0.3
pyzmq==27.1.0
readchar==4.2.2
referencing==0.37.0
regex==2026.5.9
reportlab==5.0.1
requests==2.34.2
rfc3339-validator==0.1.4
rfc3986-validator==0.1.1
rfc3987-syntax==1.1.0
rich==13.9.4
rpds-py==0.30.0
ruff==0.16.0
runs==1.3.0
sacrebleu==2.6.0
safetensors==0.7.0
schedule==1.2.2
scikit-image==0.25.2
scikit-learn==1.7.2
scipy==1.15.3
seaborn==0.13.2
segmentation_models_pytorch==0.5.0
selenium==4.48.0
Send2Trash==1.8.3
sentencepiece==0.2.1
shap==0.49.1
shapely==2.1.2
shellingham==1.5.4
shortuuid==1.0.13
six==1.17.0
sklearn-crfsuite==0.5.0
slicer==0.0.8
smmap==5.0.3
sniffio==1.3.1
sortedcontainers==2.4.0
soupsieve==2.8.4
SQLAlchemy==2.0.51
stack-data==0.6.3
starlette==1.6.0
statsmodels==0.14.6
streamlit==1.57.0
superclaude==4.3.0
sympy==1.14.0
tables==3.10.1
tabulate==0.10.0
tenacity==9.1.4
termcolor==3.3.0
terminado==0.18.1
text-unidecode==1.3
threadpoolctl==3.6.0
tifffile==2025.5.10
tiktoken==0.7.0
timm==1.0.27
tinycss2==1.5.1
tokenizers==0.22.2
tokentrim==0.1.13
toml==0.10.2
tomli==2.4.1
torch==2.11.0
torchvision==0.26.0
tornado==6.5.6
tqdm==4.67.3
traitlets==5.15.1
transformers==5.8.1
trio==0.34.0
trio-websocket==0.12.2
truststore==0.10.4
typer==0.12.5
typing-inspection==0.4.2
typing_extensions==4.15.0
tzdata==2026.2
ultralytics==8.4.50
ultralytics-thop==2.1.6
underthesea==9.5.0
underthesea_core==3.3.2
uri-template==1.3.0
uritemplate==4.2.0
urllib3==2.7.0
userpath==1.9.2
uv==0.12.5
uvicorn==0.47.0
watchdog==6.0.0
watchfiles==1.2.0
wcwidth==0.8.3
webcolors==25.10.0
webdriver-manager==4.1.2
webencodings==0.5.1
websocket-client==1.9.0
websockets==16.0
wget==3.2
widgetsnbextension==4.0.15
wsproto==1.3.2
xgboost==3.2.0
xlsxwriter==3.2.9
xmod==1.10.0
xxhash==3.7.0
yarl==1.24.2
yaspin==3.4.0
yt-dlp==2026.7.4
zipp==4.1.0

```