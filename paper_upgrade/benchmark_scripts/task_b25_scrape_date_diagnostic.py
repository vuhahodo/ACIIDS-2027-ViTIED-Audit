"""Descriptive date-of-crawl sensitivity using frozen primary predictions."""
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
pred_path = ROOT / "paper_upgrade/artifacts/UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv"
raw_paths = [ROOT / "data/training_data.csv", ROOT / "data/streaming_data.csv"]
out_detail = ROOT / "paper_upgrade/artifacts/ROUND6_SCRAPE_DATE_DIAGNOSTIC_SEED.csv"
out_summary = ROOT / "paper_upgrade/artifacts/ROUND6_SCRAPE_DATE_DIAGNOSTIC.csv"

raw = pd.concat([pd.read_csv(path) for path in raw_paths], ignore_index=True)
raw["crawl_day"] = pd.to_datetime(raw["vid_scrapeTime"], utc=True).dt.strftime("%Y-%m-%d")
pred = pd.read_csv(pred_path)
pred = pred.merge(raw[["vid_id", "crawl_day"]], on="vid_id", how="left", validate="many_to_one")
pred = pred[(pred["model"] == "CatBoost") & pred["budget"].isin(["BUDGET_B", "BUDGET_D"])]

rows = []
for (day, seed), group in pred.groupby(["crawl_day", "seed"], sort=True):
    wide = group.pivot(index="vid_id", columns="budget", values=["y_true", "y_pred"]).dropna()
    if len(wide) < 20:
        continue
    rho_b = spearmanr(wide[("y_true", "BUDGET_B")], wide[("y_pred", "BUDGET_B")]).statistic
    rho_d = spearmanr(wide[("y_true", "BUDGET_D")], wide[("y_pred", "BUDGET_D")]).statistic
    rows.append({
        "crawl_day": day,
        "seed": seed,
        "n_videos": len(wide),
        "n_creators": group["user_name"].nunique(),
        "rho_B": rho_b,
        "rho_D": rho_d,
        "delta_D_minus_B": rho_d - rho_b,
    })

detail = pd.DataFrame(rows).sort_values(["crawl_day", "seed"])
summary = detail.groupby("crawl_day", as_index=False).agg(
    seed_days=("seed", "nunique"),
    videos_min=("n_videos", "min"),
    videos_max=("n_videos", "max"),
    creators_min=("n_creators", "min"),
    creators_max=("n_creators", "max"),
    rho_B_mean=("rho_B", "mean"),
    rho_D_mean=("rho_D", "mean"),
    delta_mean=("delta_D_minus_B", "mean"),
    delta_sd_across_seed_days=("delta_D_minus_B", "std"),
)
detail.to_csv(out_detail, index=False)
summary.to_csv(out_summary, index=False)
print(summary.round(4).to_string(index=False))
print(f"Wrote {out_detail.relative_to(ROOT)} and {out_summary.relative_to(ROOT)}")
print("Descriptive only: repeated seed-days overlap in creators; no inferential p-value is computed.")
