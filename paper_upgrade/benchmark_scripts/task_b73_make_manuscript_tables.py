"""Generate LaTeX tables and number macros for the standard-ViTIED manuscript.

Reads only the CSV/JSON outputs of the standard (hook-free) audit and writes
LaTeX fragments, so no number in the paper is typed by hand.

Usage:
    python task_b73_make_manuscript_tables.py --src paper_upgrade/artifacts/standard_ab_v2 \
        --out paper_upgrade/aciids_lncs_draft/tables_v2
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

BUDGETS = ["A", "B", "B_E5"]
BUDGET_TEX = {"A": "A", "B": "B", "B_E5": "B$_{\\mathrm{E5}}$"}


def f3(x, sign=False):
    if pd.isna(x):
        return "--"
    s = f"{x:+.3f}" if sign else f"{x:.3f}"
    return s.replace("-", "$-$") if "-" in s else s


def f4(x, sign=False):
    s = f"{x:+.4f}" if sign else f"{x:.4f}"
    return s.replace("-", "$-$")


def ci(row):
    return f"{f3(row.mean_delta, True)} [{f3(row.ci_95_lower, True)}, {f3(row.ci_95_upper, True)}]"


def write(out, name, text):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), "w", encoding="utf-8") as fh:
        fh.write(text)


def main_table(src, out):
    s = pd.read_csv(os.path.join(src, "e2_seed_metrics.csv"))
    s = s[(s.target == "y1") & (s.snapshot == "latest")]
    rows = []
    for model, budgets in (("CatBoost", BUDGETS), ("Ridge", ["A", "B"])):
        for b in budgets:
            d = s[(s.model == model) & (s.budget == b)]
            if d.empty:
                continue
            rows.append(
                f"{model} & {BUDGET_TEX[b]} & {f3(d.pooled_rho.mean())} ({f3(d.pooled_rho.std(ddof=1))}) & "
                f"{f3(d.centered_rho.mean())} & {f3(d.ndcg10.mean())} & {f3(d.p10.mean())}\\\\"
            )
    body = "\n".join(rows)
    write(out, "tab_main.tex", f"""\\begin{{tabular}}{{llcccc}}
\\toprule
Model & Set & Pooled $\\rho$ (SD) & Centered $\\rho$ & NDCG@10\\% & P@10\\%\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")
    return s


def contrast_table(src, out, s):
    c2 = pd.read_csv(os.path.join(src, "e2_contrasts.csv"))
    p4 = os.path.join(src, "e4_contrasts.csv")
    c4 = pd.read_csv(p4) if os.path.exists(p4) else pd.DataFrame(columns=["contrast", "metric", "target", "snapshot"])
    cb = s[s.model == "CatBoost"]
    piv = cb.pivot(index="seed", columns="budget", values="pooled_rho")
    lines = []
    for name, (hi, lo) in {"B$-$A": ("B", "A"), "B$_{\\mathrm{E5}}-$B": ("B_E5", "B"),
                           "B$_{\\mathrm{E5}}-$A": ("B_E5", "A")}.items():
        key = f"{hi}_minus_{lo}"
        seed_mean = (piv[hi] - piv[lo]).mean()
        p = c2[(c2.model == "CatBoost") & (c2.target == "y1") & (c2.snapshot == "latest") & (c2.contrast == key)].iloc[0]
        if "diff_seed_means" in p.index:
            assert abs(p.diff_seed_means - seed_mean) < 1e-6, "runner's seed-mean difference disagrees with e2_seed_metrics"
        lines.append(f"{name} & Pooled $\\rho$ & {f3(seed_mean, True)} & {ci(p)}\\\\")
        for metric, mlab in (("centered_rho", "Centered $\\rho$"), ("ndcg10", "NDCG@10\\%"), ("p10", "P@10\\%")):
            r = c4[(c4.contrast == key) & (c4.metric == metric) & (c4.target == "y1") & (c4.snapshot == "latest")]
            if r.empty:
                print(f"WARNING: missing e4 contrast {key}/{metric}", file=sys.stderr)
                lines.append(f" & {mlab} & -- & --\\\\")
            else:
                r = r.iloc[0]
                lines.append(f" & {mlab} & {f3(r.diff_seed_means, True)} & {ci(r)}\\\\")
        lines.append("\\midrule")
    lines = lines[:-1]
    body = "\n".join(lines)
    write(out, "tab_contrasts.tex", f"""\\begin{{tabular}}{{llcc}}
\\toprule
Contrast & Metric & Split-mean difference & Bootstrap mean [95\\% CI]\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


def protocol_table(src, out):
    e1 = pd.read_csv(os.path.join(src, "e1_protocol.csv"))
    lines = []
    for b in BUDGETS:
        v = e1[(e1.scheme == "video_random_kfold5") & (e1.budget == b)].iloc[0]
        g = e1[(e1.scheme != "video_random_kfold5") & (e1.budget == b)].iloc[0]
        lines.append(f"{BUDGET_TEX[b]} & {f3(v.fold_mean_rho)} ({f3(v.fold_sd_rho)}) & "
                     f"{f3(g.fold_mean_rho)} ({f3(g.fold_sd_rho)}) & {f3(v.fold_mean_rho - g.fold_mean_rho, True)}\\\\")
    body = "\n".join(lines)
    write(out, "tab_protocol.tex", f"""\\begin{{tabular}}{{lccc}}
\\toprule
Set & Post-random $\\rho$ (SD) & Creator-grouped $\\rho$ (SD) & Gap\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


def duration_table(src, out):
    e3 = pd.read_csv(os.path.join(src, "e3_duration.csv"))
    cells = e3[e3.contrast.isna()]
    x2p = os.path.join(src, "x2_duration_keepflag.csv")
    x2 = pd.read_csv(x2p) if os.path.exists(x2p) else pd.DataFrame()
    order = [("raw", "Raw", e3), ("flag", "Flag (primary)", e3), ("drop", "Drop value and flag", e3),
             ("repair", "Repair, flag remaining zeros", e3), ("photo", "Raw + photo-URL flag", e3),
             ("value_dropped_keepflag", "Drop value, keep flag", x2),
             ("repair_keepflag", "Repair value, keep original flag", x2)]
    lines = []
    for mode, label, df in order:
        if df.empty:
            continue
        d = df[df["mode"] == mode]
        if "contrast" in d.columns:
            d = d[d.contrast.isna()]
        vals = []
        for b in BUDGETS:
            r = d[d.budget == b]
            vals.append(f3(r.iloc[0].mean_rho if "mean_rho" in r.columns else r.iloc[0].pooled_rho_mean) if len(r) else "--")
        lines.append(f"{label} & " + " & ".join(vals) + "\\\\")
    body = "\n".join(lines)
    write(out, "tab_duration.tex", f"""\\begin{{tabular}}{{lccc}}
\\toprule
Duration treatment & A & B & B$_{{\\mathrm{{E5}}}}$\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


def flag_table(src, out):
    p = os.path.join(src, "x1_flag_baselines.csv")
    if not os.path.exists(p):
        return
    x1 = pd.read_csv(p)
    labels = {"F0": "Zero-duration indicator only", "F3": "Time features only",
              "F1": "Indicator + time features", "F2": "Set A (flag mode)"}
    lines = []
    for k in ("F0", "F3", "F1", "F2"):
        r = x1[x1.f_name == k].iloc[0]
        lines.append(f"{labels[k]} & {int(r.n_feats)} & {f3(r.pooled_rho_mean)} ({f3(r.pooled_rho_sd)}) & "
                     f"{f3(r.centered_rho_mean)} & {f3(r.ndcg10_mean)} & {f3(r.p10_mean)}\\\\")
    body = "\n".join(lines)
    write(out, "tab_flag.tex", f"""\\begin{{tabular}}{{lccccc}}
\\toprule
Inputs & \\# & Pooled $\\rho$ (SD) & Centered $\\rho$ & NDCG@10\\% & P@10\\%\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


PUBLIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "artifacts", "vitied_public_source")


def parse_duration(v):
    """mm:ss, hh:mm:ss or plain seconds -> seconds (NaN if unparsable)."""
    s = str(v).strip()
    if not s or s.lower() == "nan":
        return np.nan
    try:
        parts = [float(p) for p in s.split(":")]
    except ValueError:
        return np.nan
    sec = 0.0
    for p in parts:
        sec = sec * 60 + p
    return sec


def parse_count(v):
    """'1.2M' / '11.3K' / '24' / 'Share' -> float (NaN when not a number)."""
    if isinstance(v, (int, float, np.integer, np.floating)):
        return float(v)
    s = str(v).strip().upper().replace(",", "")
    mult = 1.0
    if s and s[-1] in "KMB":
        mult = {"K": 1e3, "M": 1e6, "B": 1e9}[s[-1]]
        s = s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return np.nan


def independent_numbers():
    """Numbers recomputed from the raw public CSVs (cross-check of the runner and values it does not export)."""
    frames = []
    for name in ("training_data.csv", "streaming_data.csv"):
        d = pd.read_csv(os.path.join(PUBLIC, name))
        d["cohort"] = name.split("_")[0]
        frames.append(d)
    raw = pd.concat(frames, ignore_index=True)
    compact_views = raw["vid_nview"].astype(str).str.contains(r"[KMB]$", regex=True)
    for c in ("vid_nview", "vid_nlike", "vid_ncomment", "vid_nshare", "vid_nsave"):
        raw[c] = raw[c].map(parse_count)
    raw["dur"] = raw["vid_duration"].map(parse_duration)
    raw["post"] = pd.to_datetime(raw["vid_postTime"], utc=True, errors="coerce")
    raw["scrape"] = pd.to_datetime(raw["vid_scrapeTime"], utc=True, errors="coerce")
    raw["compact_views"] = compact_views.values
    latest = raw.sort_values("scrape").groupby("vid_id").tail(1).copy()
    n_compact_latest = int(latest["compact_views"].sum())
    latest["T"] = (latest["scrape"] - latest["post"]).dt.total_seconds() / 3600.0
    anypos = raw.assign(pos=raw["dur"] > 0).groupby("vid_id")["pos"].any()
    zero = latest["dur"].fillna(0) <= 0
    repairable = int((zero & latest["vid_id"].map(anypos).fillna(False)).sum())
    share = latest[["vid_nshare"]].fillna(latest["vid_nshare"].median())["vid_nshare"]
    w = latest.vid_nview + 3 * latest.vid_nlike + 5 * latest.vid_ncomment + 7 * share + 4 * latest.vid_nsave
    y1 = np.log1p(np.minimum(w, w.quantile(0.99)) / np.maximum(latest["T"], 1.0))
    vph = latest.vid_nview / np.maximum(latest["T"], 1.0)
    rho_vph = float(pd.Series(y1.values).corr(pd.Series(vph.values), method="spearman"))
    # growth-target eligibility (24 h between first and last scrape; snapshot nearest to first+48 h in [42, 54] h)
    snaps = raw.sort_values(["vid_id", "scrape"])
    first = snaps.groupby("vid_id").head(1).set_index("vid_id")
    last = snaps.groupby("vid_id").tail(1).set_index("vid_id")
    dt = (last["scrape"] - first["scrape"]).dt.total_seconds() / 3600.0
    ok24 = (dt >= 24) & (last["vid_nview"] >= first["vid_nview"])
    j = snaps.join(first[["scrape", "vid_nview"]].rename(columns={"scrape": "s0", "vid_nview": "v0"}), on="vid_id")
    j["d"] = (j["scrape"] - j["s0"]).dt.total_seconds() / 3600.0
    w = j[(j.d >= 42) & (j.d <= 54) & (j.vid_nview >= j.v0)].copy()
    w["off"] = (w.d - 48).abs()
    w = w.sort_values("off").groupby("vid_id").head(1)
    g24_users = first.loc[ok24[ok24].index, "user_name"]
    g48_users = first.loc[w["vid_id"], "user_name"]
    from sklearn.model_selection import GroupShuffleSplit
    split_counts = set()
    for seed in (42, 123, 456, 789, 1010):
        tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(latest, groups=latest["user_name"]))
        split_counts.add((latest.iloc[tr]["user_name"].nunique(), latest.iloc[te]["user_name"].nunique()))
    assert len(split_counts) == 1, f"creator counts differ between seeds: {split_counts}"
    n_train_cre, n_test_cre = split_counts.pop()
    return {"n_zero_latest": int(zero.sum()), "n_repairable": repairable, "rho_views_hour": rho_vph,
            "n_videos": int(latest.shape[0]), "n_compact_views_latest": n_compact_latest,
            "n_train_creators": n_train_cre, "n_test_creators": n_test_cre,
            "n_g24": int(ok24.sum()), "n_g24_creators": int(g24_users.nunique()),
            "n_g48": int(len(w)), "n_g48_creators": int(g48_users.nunique()),
            "median_views_zero": float(latest.loc[zero, "vid_nview"].median()),
            "median_views_positive": float(latest.loc[~zero, "vid_nview"].median())}


def rd(x, nd=3, sign=False):
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace("-", "$-$")


def rci(r, nd=3):
    mean = r["mean_delta"] if "mean_delta" in r.index else r["bootstrap_mean_delta"]
    return f"{rd(mean, nd, True)} [{rd(r.ci_95_lower, nd, True)}, {rd(r.ci_95_upper, nd, True)}]"


def prose_macros(src):
    """Numbers quoted in the running text of the Results section, read from the CSV outputs."""
    m = {}
    short = {"A": "A", "B": "B", "B_E5": "E"}
    e1 = pd.read_csv(os.path.join(src, "e1_protocol.csv"))
    for b, k in short.items():
        v = e1[(e1.scheme == "video_random_kfold5") & (e1.budget == b)].iloc[0].fold_mean_rho
        g = e1[(e1.scheme == "creator_grouped_kfold5") & (e1.budget == b)].iloc[0].fold_mean_rho
        m[f"vr{k}"], m[f"cg{k}"], m[f"gap{k}"] = rd(v), rd(g), rd(v - g, 3, True)
    s = pd.read_csv(os.path.join(src, "e2_seed_metrics.csv"))
    s = s[(s.target == "y1") & (s.snapshot == "latest")]
    for model, tag in (("CatBoost", "cb"), ("Ridge", "rg")):
        for b, k in short.items():
            d = s[(s.model == model) & (s.budget == b)]
            if len(d):
                m[f"rho{tag}{k}"] = rd(d.pooled_rho.mean())
                m[f"cen{tag}{k}"] = rd(d.centered_rho.mean())
    c2 = pd.read_csv(os.path.join(src, "e2_contrasts.csv"))
    for model, snap, tgt, tag in (("CatBoost", "latest", "y1", "cbo"), ("CatBoost", "latest", "y2", "cby"),
                                  ("CatBoost", "first", "y1", "cbf"), ("Ridge", "latest", "y1", "rgo")):
        for key, k in (("B_minus_A", "BA"), ("B_E5_minus_B", "EB"), ("B_E5_minus_A", "EA")):
            r = c2[(c2.model == model) & (c2.snapshot == snap) & (c2.target == tgt) & (c2.contrast == key)]
            if len(r):
                m[f"ci{tag}{k}"] = rci(r.iloc[0])
                m[f"sm{tag}{k}"] = rd(r.iloc[0].diff_seed_means, 3, True)
    e3 = pd.read_csv(os.path.join(src, "e3_duration.csv"))
    for b, k in short.items():
        r = e3[(e3.contrast == "flag_minus_drop") & (e3.budget == b)].iloc[0]
        m[f"fd{k}"] = rci(r)
        mean = r["mean_delta"]
        m[f"fdabs{k}"] = f"{mean:.3f} [{r.ci_95_lower:.3f}, {r.ci_95_upper:.3f}]"
        for mode in ("raw", "flag", "drop", "repair"):
            d = e3[(e3["mode"] == mode) & (e3.budget == b) & e3.contrast.isna()]
            m[f"m{mode}{k}"] = rd(d.iloc[0].mean_rho)
        r = e3[(e3.contrast == "photo_minus_raw") & (e3.budget == b)]
        if len(r):
            m[f"pr{k}"] = rci(r.iloc[0])
    x1 = pd.read_csv(os.path.join(src, "x1_flag_baselines.csv")).set_index("f_name")
    for f, nm in (("F0", "Fzero"), ("F1", "Fone"), ("F2", "Ftwo"), ("F3", "Fthree")):
        m[f"x{nm}"] = rd(x1.loc[f, "pooled_rho_mean"])
    p = os.path.join(src, "x_contrasts.csv")
    if os.path.exists(p):
        xc = pd.read_csv(p)
        tnames = {"G24": "Tf", "G48": "Fe"}
        mnames = {"pooled_rho": "pool", "centered_rho": "cen", "ndcg10": "ndcg", "p10": "pten"}
        knames = {"B_minus_A": "BA", "B_E5_minus_B": "EB"}
        for _, r in xc[xc.experiment.str.startswith("X4")].iterrows():
            m[f"g{tnames[r.target]}{knames[r.contrast]}{mnames[r.metric]}"] = rci(r)
        # X1 / X2 contrasts: names are explicit so the prose cannot pick up a wrong row.
        # xc* = bootstrap mean with 95% CI, xs* = difference of the five split means.
        x1names = {"F1_minus_F0": "OneZero", "F1_minus_F3": "OneThree", "F2_minus_F1": "TwoOne"}
        x2names = {"flag_minus_valdrop": "Val", "valdrop_minus_drop": "Flg", "repair_keepflag_minus_flag": "Rep"}
        bnames = {"A": "A", "B": "B", "B_E5": "E"}
        for _, r in xc[~xc.experiment.str.startswith("X4") & (xc.metric == "pooled_rho")].iterrows():
            exp = str(r.experiment)
            if exp.startswith("X1") and r.contrast in x1names:
                tag = x1names[r.contrast]
            elif exp.startswith("X2") and r.contrast in x2names and r.budget in bnames:
                tag = "X" + x2names[r.contrast] + bnames[r.budget]
            else:
                continue
            m[f"xc{tag}"] = rci(r)
            m[f"xs{tag}"] = rd(r.diff_seed_means, 3, True)
    x3 = pd.read_csv(os.path.join(src, "x3_text_structure.csv")).set_index("budget")
    for b, k in (("B", "B"), ("B_E5", "E")):
        r = x3.loc[b]
        m[f"vrperm{k}"], m[f"cgperm{k}"] = rd(r.vr_permuted_rho), rd(r.cg_permuted_rho)
        m[f"gapperm{k}"], m[f"vrdrop{k}"], m[f"cgdrop{k}"] = rd(r.permuted_gap, 3, True), rd(r.vr_drop), rd(r.cg_drop)
    x3s = pd.read_csv(os.path.join(src, "x3_similarity.csv"))
    for t, k in (("low", "Low"), ("mid", "Mid"), ("high", "High")):
        m[f"ter{k}"] = rd(x3s[x3s.tercile == t].iloc[0].tercile_rho)
    o = x3s[x3s.tercile == "all"].iloc[0]
    m["simSame"], m["simOther"] = rd(o.median_max_sim_same), rd(o.median_max_sim_other)
    e4 = pd.read_csv(os.path.join(src, "e4_within_tail.csv"))
    for a, tag in (("within_creator_min_5", "wfive"), ("within_creator_min_10", "wten")):
        for b, k in short.items():
            r = e4[(e4.audit == a) & (e4.budget == b)].iloc[0]
            m[f"{tag}{k}"] = rd(r.mean_within_rho)
            m[f"{tag}n"] = int(r.n_evaluations)
    e4c = pd.read_csv(os.path.join(src, "e4_contrasts.csv"))
    excl = e4c[(e4c.ci_95_lower > 0) | (e4c.ci_95_upper < 0)]
    m["nEfourTotal"], m["nEfourExcl"] = len(e4c), len(excl)
    assert len(excl) == 1 and excl.iloc[0].snapshot == "first" and excl.iloc[0].contrast == "B_E5_minus_A" \
        and excl.iloc[0].metric == "p10", "the single-exception sentence in the manuscript must be rewritten"
    m["eFirstEAPten"] = rci(excl.iloc[0])
    cb = pd.read_csv(os.path.join(src, "cohort_breakdown.csv"))
    for coh, tag in (("initial", "Init"), ("streaming", "Stream")):
        for b, k in short.items():
            r = cb[(cb.cohort == coh) & (cb.budget == b)].iloc[0]
            m[f"coh{tag}{k}"] = rd(r.pooled_rho_mean)
            m[f"coh{tag}n"] = int(r.n_videos)
    sel = pd.read_csv(os.path.join(src, "selection_audit.csv")).set_index("feature")
    m["selYold"], m["selYother"] = rd(sel.loc["primary_target_y1", "old_7046_mean"], 2), rd(sel.loc["primary_target_y1", "other_2068_mean"], 2)
    m["selYd"] = rd(sel.loc["primary_target_y1", "standardized_difference_cohen_d"], 2, True)
    m["selZold"], m["selZother"] = rd(100 * sel.loc["zero_duration_share", "old_7046_mean"], 1), rd(100 * sel.loc["zero_duration_share", "other_2068_mean"], 1)
    m["selCold"], m["selCother"] = rd(100 * sel.loc["caption_missing_share", "old_7046_mean"], 1), rd(100 * sel.loc["caption_missing_share", "other_2068_mean"], 1)
    m["selCd"] = rd(sel.loc["caption_missing_share", "standardized_difference_cohen_d"], 2, True)
    m["selCreOld"], m["selCreOther"] = int(sel.loc["unique_creators", "old_7046_mean"]), int(sel.loc["unique_creators", "other_2068_mean"])
    return m


def tex_int(n):
    return f"{int(n):,}".replace(",", "{,}")


def numbers(src, out, tables_dir):
    audit = json.load(open(os.path.join(src, "audit_v2.json")))
    ind = independent_numbers()
    assert ind["n_videos"] == audit["n_videos_total"], "video count differs between runner and independent recomputation"
    assert ind["n_zero_latest"] == audit["zero_duration_stats"]["overall_count"], "zero-duration count differs"
    z = audit["zero_duration_stats"]
    m = {
        "nVid": tex_int(audit["n_videos_total"]), "nCre": audit["n_creators_total"],
        "nTrainFileVid": tex_int(audit["videos_by_cohort"]["initial"]),
        "nStreamFileVid": tex_int(audit["videos_by_cohort"]["streaming"]),
        "nCreBoth": audit["creator_overlap_cohorts"], "nOldVid": "7{,}046",
        "nCreInit": audit["creators_by_cohort"]["initial"], "nCreStream": audit["creators_by_cohort"]["streaming"],
        "zeroShareInit": f"{100 * z['initial_cohort_share']:.1f}", "zeroShareStream": f"{100 * z['streaming_cohort_share']:.1f}",
        "ageMedInit": f"{audit['age_hours_distribution']['initial']['median']:.0f}",
        "ageMedStream": f"{audit['age_hours_distribution']['streaming']['median']:.0f}",
        "nZero": tex_int(z["overall_count"]), "zeroShare": f"{100 * z['overall_share']:.1f}",
        "nPhoto": tex_int(z["photo_count"]), "zeroVideoShare": f"{100 * z['video_url_share']:.1f}",
        "nRepairable": tex_int(ind["n_repairable"]),
        "nCompactViews": tex_int(ind["n_compact_views_latest"]),
        "rhoViewsHour": f"{ind['rho_views_hour']:.4f}",
        "ageMedian": f"{audit['age_hours_distribution']['overall']['median']:.1f}",
        "ageMin": f"{audit['age_hours_distribution']['overall']['min']:.1f}",
        "ageMax": f"{audit['age_hours_distribution']['overall']['max']:,.1f}".replace(",", "{,}"),
        "rhoTimeAge": f"{audit['post_time_vs_age_spearman']:.3f}",
        "iccVal": f"{audit['primary_target_icc']:.3f}", "giniVal": f"{audit['top_decile_gini']:.3f}",
        "shareNoTop": f"{100 * audit['share_creators_no_top_decile']:.1f}",
        "nHalf": audit["creators_holding_half_top_decile"],
        "nTrainCre": ind["n_train_creators"], "nTestCre": ind["n_test_creators"],
    }
    m["medViewsZero"], m["medViewsPos"] = tex_int(ind["median_views_zero"]), tex_int(ind["median_views_positive"])
    m.update({k: str(v) for k, v in prose_macros(src).items()})
    m["nGrowthTwentyFour"], m["nGrowthFortyEight"] = tex_int(ind["n_g24"]), tex_int(ind["n_g48"])
    x4p = os.path.join(src, "x4_growth.csv")
    if os.path.exists(x4p):
        x4 = pd.read_csv(x4p)
        if "n_videos" in x4.columns:  # the runner's counts must agree with the independent recount
            for col, key in (("G24", "n_g24"), ("G48", "n_g48")):
                got = int(x4[x4.target == col].n_videos.iloc[0])
                assert got == ind[key], f"runner n_videos for {col} is {got}, independent count is {ind[key]}"
    lines = ["% generated by task_b73_make_manuscript_tables.py; do not edit by hand"]
    for k, v in m.items():
        lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    for name in ("nGrowthTwentyFour", "nGrowthFortyEight"):
        if name not in m:
            lines.append(f"\\newcommand{{\\{name}}}{{\\textbf{{??}}}}")
            print("WARNING: missing", name, file=sys.stderr)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("macros written to", out)
    return ind


def robust_table(src, out):
    c2 = pd.read_csv(os.path.join(src, "e2_contrasts.csv"))
    specs = [("Primary outcome, latest snapshot", "CatBoost", "y1", "latest"),
             ("Secondary outcome (views per hour)", "CatBoost", "y2", "latest"),
             ("Primary outcome, first snapshot", "CatBoost", "y1", "first"),
             ("Primary outcome, Ridge", "Ridge", "y1", "latest")]
    names = {"B_minus_A": "B$-$A", "B_E5_minus_B": "B$_{\\mathrm{E5}}-$B", "B_E5_minus_A": "B$_{\\mathrm{E5}}-$A"}
    lines = []
    for label, model, tgt, snap in specs:
        for i, (key, nm) in enumerate(names.items()):
            r = c2[(c2.model == model) & (c2.target == tgt) & (c2.snapshot == snap) & (c2.contrast == key)]
            if len(r):
                lines.append(f"{label if i == 0 else ''} & {nm} & {ci(r.iloc[0])}\\\\")
        lines.append("\\midrule")
    lines = lines[:-1]
    body = "\n".join(lines)
    write(out, "tab_robust.tex", f"""\\begin{{tabular}}{{llc}}
\\toprule
Specification & Contrast & Bootstrap mean [95\\% CI]\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


def growth_table(src, out):
    p = os.path.join(src, "x4_growth.csv")
    if not os.path.exists(p):
        return
    g = pd.read_csv(p)
    names = {"G24": "$\\geq$24 h", "G48": "$\\approx$48 h"}
    lines = []
    for t in ("G24", "G48"):
        for b in BUDGETS:
            r = g[(g.target == t) & (g.budget == b)].iloc[0]
            lines.append(f"{names[t]} & {BUDGET_TEX[b]} & {f3(r.pooled_rho_mean)} ({f3(r.pooled_rho_sd)}) & "
                         f"{f3(r.centered_rho_mean)} & {f3(r.ndcg10_mean)} & {f3(r.p10_mean)}\\\\")
        if t == "G24":
            lines.append("\\midrule")
    body = "\n".join(lines)
    write(out, "tab_growth.tex", f"""\\begin{{tabular}}{{llcccc}}
\\toprule
Window & Set & Pooled $\\rho$ (SD) & Centered $\\rho$ & NDCG@10\\% & P@10\\%\\\\
\\midrule
{body}
\\bottomrule
\\end{{tabular}}
""")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--numbers", help="path of numbers_v2.tex to write")
    a = ap.parse_args()
    if a.numbers:
        print(numbers(a.src, a.numbers, a.out))
    s = main_table(a.src, a.out)
    contrast_table(a.src, a.out, s)
    protocol_table(a.src, a.out)
    duration_table(a.src, a.out)
    flag_table(a.src, a.out)
    robust_table(a.src, a.out)
    growth_table(a.src, a.out)
    print("tables written to", a.out)


if __name__ == "__main__":
    sys.exit(main())
