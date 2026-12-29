"""Re-check every figure quoted in LUA_CHON_MO_HINH.md against the result files.

Run from anywhere:  python docs/check_model_doc.py
Exits non-zero and names the first stale figure, so the doc cannot silently drift
from the outputs after a re-run. Numbers are compared at the precision the doc prints.
"""
import sys
from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
fails: list[str] = []


def eq(label: str, got, want, nd: int = 4) -> None:
    got = round(float(got), nd)
    if got != want:
        fails.append(f"{label}: doc says {want}, outputs say {got}")


sim = pd.read_csv(OUT / "networks/similarity_long.csv")
sim = sim[sim.layer == "mention"]
MS = ["jaccard", "idf_jaccard", "cosine", "weighted_jaccard"]
c = sim[MS].corr(method="spearman")
eq("Spearman Jaccard-IDF", c.loc["jaccard", "idf_jaccard"], 0.988, 3)
eq("Spearman Jaccard-cosine", c.loc["jaccard", "cosine"], 0.512, 3)
eq("Spearman cosine-weighted", c.loc["cosine", "weighted_jaccard"], 0.751, 3)

y = sim.groupby("year")[MS].mean()
taus = {k: stats.kendalltau(y.index, y[k]) for k in MS}
if min(v.statistic for v in taus.values()) < 0.822 - 5e-4:
    fails.append("doc claims every measure has tau >= +0.822")
if max(v.pvalue for v in taus.values()) > 0.0004 + 5e-5:
    fails.append("doc claims every measure has p <= 0.0004")

nl = pd.read_csv(OUT / "metrics/temporal_null_model.csv").set_index("year")
for yr, obs, null, exc, p in [(2016, .3142, .3122, .0020, .590),
                              (2019, .4098, .4041, .0057, .000),
                              (2022, .4101, .4106, -.0005, .630),
                              (2024, .5722, .5729, -.0007, .270),
                              (2025, .5586, .5594, -.0008, .215)]:
    r = nl.loc[yr]
    eq(f"null {yr} observed", r.observed_mean_jaccard, obs)
    eq(f"null {yr} null mean", r.null_mean, null)
    eq(f"null {yr} excess", r.excess, exc)
    eq(f"null {yr} p", r.p_empirical, p, 3)
if nl.excess.abs().max() >= 0.006:
    fails.append("doc states excess never exceeds 0.006")
if int((nl.p_empirical >= 0.05).sum()) != 9:
    fails.append("doc states 9 of 10 years are non-significant")
t = stats.kendalltau(nl.index, nl.excess)
eq("excess tau", t.statistic, -0.644, 3)
eq("excess p", t.pvalue, 0.0091, 4)
eq("breadth 2016", nl.mean_breadth.loc[2016], 5.3, 1)
eq("breadth 2024", nl.mean_breadth.loc[2024], 16.8, 1)

pan = pd.read_csv(OUT / "panel/bank_technology_panel.csv").dropna(subset=["mentioned"])
g = pan.groupby(["bank_id", "year"]).agg(
    raw=("mention_count", "sum"), norm=("mentions_per_1k_words", "sum"),
    words=("total_words", "first")).dropna()
eq("raw counts vs report length", stats.spearmanr(g.raw, g.words).statistic, 0.731, 3)
eq("normalised vs report length", stats.spearmanr(g.norm, g.words).statistic, 0.138, 3)
w = pan.pivot_table(index=["bank_id", "year"], columns="technology_id", values="mentioned")
eq("joint absences 2016", (w.xs(2016, level="year").dropna() == 0).sum(1).mean(), 19.7, 1)
eq("joint absences 2025", (w.xs(2025, level="year").dropna() == 0).sum(1).mean(), 9.1, 1)

pop = pd.read_csv(OUT / "fintech/validation_populations.csv").set_index("population")
cur = pop.loc["current corpus (headline)"]
dec = pop.loc["rule fired (decisions only)"]
eq("headline accuracy", cur.accuracy, 0.363, 3)
eq("headline kappa", cur.kappa, 0.185, 3)
eq("decisions-only accuracy", dec.accuracy, 0.474, 3)
eq("decisions-only kappa", dec.kappa, 0.294, 3)
for label, want, got in [("headline n", 256, cur.n), ("decisions n", 154, dec.n)]:
    if int(got) != want:
        fails.append(f"{label}: doc says {want}, outputs say {int(got)}")

ev = pd.read_csv(OUT / "fintech/fintech_evidence.csv",
                 usecols=["implementation_status", "rules_fired"], low_memory=False)
for label, want, got in [("evidence rows", 23792, len(ev)),
                         ("MENTIONED rows", 15314,
                          int(ev.implementation_status.eq("MENTIONED").sum())),
                         ("threshold grid rows", 510,
                          len(pd.read_csv(OUT / "networks/threshold_grid.csv")))]:
    if int(got) != want:
        fails.append(f"{label}: doc says {want:,}, outputs say {int(got):,}")
fired = ev.rules_fired.fillna("none").str.strip().ne("none")
if not bool((ev.implementation_status.eq("MENTIONED") ^ fired).all()):
    fails.append("doc states MENTIONED <=> no rule fired; outputs disagree")

# --- phase 13: budget sensitivity and the "below null" verdicts (section 6) ---
bs = pd.read_csv(OUT / "method_comparison/method_budget_sensitivity.csv").set_index("token_budget")
if list(bs.tfidf_verdict) != ["flat"] * 4:
    fails.append("doc states TF-IDF is flat at all four token budgets")
if list(bs.nmf_verdict) != ["increasing"] * 3 + ["flat"]:
    fails.append("doc states NMF increases at 3 of 4 budgets and goes flat at 1000")
for label, want, got in [("docs retained at 200 tokens", 187, bs.docs_retained.loc[200]),
                         ("min banks per year at 200", 11, bs.min_banks_per_year.loc[200]),
                         ("min banks per year at 1000", 4, bs.min_banks_per_year.loc[1000])]:
    if int(got) != want:
        fails.append(f"{label}: doc says {want}, outputs say {int(got)}")

mc = pd.read_csv(OUT / "method_comparison/method_null_models.csv")
for method, want_below in [("M2_tfidf_cosine", 10), ("M3_nmf_topic", 10)]:
    d = mc[mc.method == method]
    below = int((d.excess < 0).sum())
    if below != want_below:
        fails.append(f"doc states {method} sits below its null in all 10 years; "
                     f"outputs show {below}")
m1 = mc[mc.method == "M1_jaccard"]
if int((m1.p_empirical < 0.05).sum()) != 1:
    fails.append("doc states M1 Jaccard differs from chance in 1 of 10 years")

# --- derived edge threshold rises over time (section 3) ---
tg = pd.read_csv(OUT / "networks/threshold_grid.csv")
nm = tg[(tg.scheme == "null_model") & (tg.param == 95) & (tg.network == "A_mention")]
cut = nm.set_index("year").cutoff
eq("derived threshold 2016", cut.loc[2016], 0.636, 3)
eq("derived threshold 2024", cut.loc[2024], 0.870, 3)

if fails:
    print(f"LUA_CHON_MO_HINH.md is stale in {len(fails)} place(s):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("LUA_CHON_MO_HINH.md: all quoted figures match the outputs")
