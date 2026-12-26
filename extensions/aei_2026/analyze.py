"""Compare AI applicability scores with Anthropic Economic Index (AEI) data."""
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
DATA, OUT = HERE / "data", HERE / "results"
THRESHOLD = 0.0005

weights = pd.read_csv(ROOT / "soc_iwa_weights.csv").set_index("SOC Code")
nonphysical = pd.read_csv(ROOT / "soc_iwa_nonphysical_weights.csv").set_index("SOC Code")
nonphysical = nonphysical.reindex(index=weights.index, columns=weights.columns)
iwa = pd.read_csv(ROOT / "iwa_metrics.csv").set_index("IWA").reindex(weights.columns)
published = pd.read_csv(ROOT / "ai_applicability_scores.csv").set_index("SOC Code").reindex(weights.index)
total = weights.sum(axis=1)


def side(w, who, covered):
    value = (iwa[f"completion_{who}"] * iwa[f"impact_scope_{who}"]).fillna(0) * covered
    return w.div(total, axis=0).mul(value, axis=1).sum(axis=1)


def score(threshold):
    return (side(weights, "user", iwa.share_user > threshold)
            + side(nonphysical, "ai", iwa.share_ai > threshold)) / 2


def rho(a, b):
    both = pd.concat([a, b], axis=1).dropna()
    return f"{spearmanr(both.iloc[:, 0], both.iloc[:, 1])[0]:.3f} (n={len(both)})"


scores = score(THRESHOLD)
error = (scores - published.ai_applicability_score).abs().max()
assert error < 1e-9, error
print(f"1. Published scores reproduced, max error {error:.1e}")

aei = pd.read_csv(DATA / "aei_job_exposure_2026_12.csv").set_index("occ_code").observed_exposure
wage = pd.read_csv(DATA / "oews_may_2025_wages.csv", na_values="-").set_index("soc").median_annual_wage
print("2. Spearman, applicability vs AEI observed exposure:", rho(scores, aei))
print("   subset, applicability vs May 2025 wage:", rho(scores, wage))
print("   subset, AEI exposure vs May 2025 wage:", rho(aei, wage))

table = pd.DataFrame({"title": published.title, "score": scores})
for t in (0.00025, 0.001):
    table[f"score_threshold_{t * 100:g}pct"] = score(t)
table["aei_observed_exposure"] = aei
low, high = table.iloc[:, 2], table.iloc[:, 3]
table["threshold_range"] = low - high
table.round(4).to_csv(OUT / "occupations.csv", index_label="SOC Code")
print("3. Threshold: rank correlation with 0.05% baseline:",
      f"0.025% {rho(scores, low)}, 0.1% {rho(scores, high)}")
print("   occupations moving >0.05 at 0.025%:", int((low - scores > 0.05).sum()))
print("   paralegals:", table.loc["23-2011"].iloc[1:].astype(float).round(3).to_dict())
p = weights.loc["23-2011"]
detail = pd.DataFrame({"title": iwa.title, "weight": p / p.sum(), "share_user_pct": iwa.share_user * 100,
                       "share_ai_pct": iwa.share_ai * 100})[p > 0].sort_values("weight", ascending=False)
print(detail.round(3).to_string())

monthly = pd.read_csv(DATA / "aei_iwa_monthly.csv")
rows = []
for geo, group in monthly.groupby("geo_id"):
    share = group.pivot(index="node_external_id", columns="date_start", values="value").reindex(iwa.index).fillna(0)
    share = share / share.sum()
    share.insert(0, "title", iwa.title)
    (share.set_index("title", append=True) * 100).round(3).to_csv(OUT / f"iwa_share_{geo}.csv")
    for month in share.columns[1:]:
        covered = share[month] > THRESHOLD
        rows.append({"geo": geo, "month": month[:7], "covered_iwas": int(covered.sum()),
                     "mean_user_side_score": side(weights, "user", covered).mean(),
                     "spearman_with_copilot_share": spearmanr(share[month], iwa.share_user)[0]})
trend = pd.DataFrame(rows).round(4)
trend.to_csv(OUT / "monthly_summary.csv", index=False)
print("4. Monthly AEI coverage with completion and scope held at Copilot 2024 values")
print(trend.to_string(index=False))
