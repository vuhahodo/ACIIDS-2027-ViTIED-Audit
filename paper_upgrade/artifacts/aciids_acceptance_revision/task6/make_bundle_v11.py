"""Create a V11 reproduction archive without raw CSVs or media."""

from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT / 'paper_upgrade/artifacts/aciids_acceptance_revision'
BASE = ROOT / 'paper_upgrade/ACIIDS_V10_REPRODUCTION.zip'
TARGET = ROOT / 'paper_upgrade/ACIIDS_V11_REPRODUCTION.zip'

extra = [
    'paper_upgrade/aciids_lncs_draft/submission_v11.tex',
    'paper_upgrade/aciids_lncs_draft/submission_v11.pdf',
    'paper_upgrade/aciids_lncs_draft/numbers_v11.tex',
    'paper_upgrade/aciids_lncs_draft/recording_results_v11.tex',
    'paper_upgrade/aciids_lncs_draft/tables_v11/tab_primary_estimand.tex',
    'paper_upgrade/artifacts/aciids_acceptance_revision/SPEC.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/AMENDMENTS.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/DECISIONS.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/CLAIM_LEDGER.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/MANUSCRIPT_CHANGELOG.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task1/data_integrity_corrected.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task1/REVIEW_TRIAGE.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task1/media_coverage.json',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task2/estimand_comparison.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task2/bootstrap_draws.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task2/verification.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task3/media_duration_manifest.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task3/coverage_and_selection.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/ROBUSTNESS_SUMMARY.md',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_refit.py',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_bootstrap.py',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_predictions.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_seed_metrics.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_contrasts.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/share_zero_bootstrap_draws.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age.py',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age_bootstrap.py',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age_predictions.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age_metrics.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age_contrasts.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/recording_no_age_bootstrap_draws.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support.py',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_predictions.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_eligibility.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_centered.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_seed_metrics.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_draws.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/indicator_common_support_summary.json',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/groupkfold_coverage.csv',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task4/timezone_audit.json',
    'paper_upgrade/artifacts/aciids_acceptance_revision/task5/make_v11_numbers.py',
]

files = {}
with zipfile.ZipFile(BASE) as old:
    for name in old.namelist():
        if name in ('README.md', 'MANIFEST.json'):
            continue
        files[name] = old.read(name)
for name in extra:
    files[name] = (ROOT / name).read_bytes()

readme = '''# ACIIDS V11 reproduction archive

Canonical submission preview: `paper_upgrade/aciids_lncs_draft/submission_v11.tex` and `.pdf` (15 pages). This V11 revision uses the full public ViTIED CSV corpus (9,114 posts), no generated hook features, and targets ACIIDS Track 2 on trustworthy benchmarking.

1. Run `python verify_bundle_v11.py` to check every archived byte against `MANIFEST.json`.
2. Run `python verify_saved_results.py` for the inherited frozen-result checks from the V10 archive. New V11 analyses and their saved predictions/draws are in `paper_upgrade/artifacts/aciids_acceptance_revision/`.
3. Rebuild the TeX with the bundled `llncs.cls` and a recent Tectonic engine from `paper_upgrade/aciids_lncs_draft` using `tectonic submission_v11.tex`.

The new split-mean intervals and Share/age/common-support checks are conditional on saved fits and reused creator splits. The media diagnostic directly measures 14 selected MP4s; raw media are excluded from this archive, and the four-arm media refit was not performed. The public ViTIED CSVs and local E5 cache are also excluded. Full training requires those external inputs, a compatible Python environment and the recorded E5 embedding cache; its exact upstream model revision was not retained. This archive verifies saved results and source provenance, not exact end-to-end refitting from a fresh download. V9/V10 files inherited from the previous archive are historical; V11 is the manuscript preview.
'''
verifier = '''from pathlib import Path
import hashlib, json
root=Path(__file__).resolve().parent
manifest=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
for name, expected in manifest['sha256'].items():
    actual=hashlib.sha256((root/name).read_bytes()).hexdigest()
    assert actual==expected, (name,actual,expected)
print('V11 archive hashes verified:',len(manifest['sha256']))
'''
files['README.md'] = readme.encode('utf-8')
files['verify_bundle_v11.py'] = verifier.encode('utf-8')
manifest = {'version': 'V11', 'canonical_tex': extra[0], 'canonical_pdf': extra[1],
            'sha256': {name: hashlib.sha256(blob).hexdigest()
                       for name, blob in sorted(files.items())}}
files['MANIFEST.json'] = json.dumps(manifest, indent=2).encode('utf-8')
with zipfile.ZipFile(TARGET, 'w', compression=zipfile.ZIP_DEFLATED,
                     compresslevel=6) as archive:
    for name, blob in sorted(files.items()):
        archive.writestr(name, blob)
print(TARGET, TARGET.stat().st_size, len(files), 'entries')
