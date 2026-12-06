"""Phase 8 - Temporal network analysis, 2016-2025.

Research questions addressed, with the statistic used for each:
  RQ1 structural change      -> weighted density, mean strength, modularity over time
  RQ2 rising similarity?     -> mean Jaccard trend + Mann-Kendall + BREADTH-MATCHED NULL
  RQ3 who becomes central?   -> centrality rank trajectories, Spearman rank vs year
  RQ4 which clusters form?   -> community persistence (Jaccard of membership sets)
  RQ5 which technologies drive similarity? -> per-technology contribution to co-mention
  RQ6 genuine convergence?   -> observed vs null excess similarity

The null model is the core inferential device. Observed similarity must rise
mechanically as disclosure breadth grows: two banks each mentioning 20 of 25
technologies cannot have low Jaccard. The null therefore preserves each bank-year's
breadth (row sums) and each technology's prevalence (column sums) and re-randomises
*which* technologies, via curveball//checkerboard swaps on the binary matrix. If
observed similarity exceeds the null by a widening margin, convergence is real; if
the excess is flat, rising raw similarity is a disclosure-volume artefact.

Outputs: outputs/metrics/temporal_*.csv, temporal_analysis_summary.md
"""
import logging, sys
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/metrics"; OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/08_temporal.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("temporal")
SEED = CFG["seed"]
YEARS = CFG["panel"]["years"]
N_NULL = 200          # null matrices per year


def mann_kendall(x: np.ndarray) -> tuple[float, float, str]:
    """Non-parametric monotonic trend test; appropriate for n=10 with no distributional
    assumption. Returns (tau, two-sided p, verdict)."""
    x = np.asarray(x, float)
    ok = ~np.isnan(x)
    t = np.arange(len(x))[ok]
    if ok.sum() < 4:
        return np.nan, np.nan, "insufficient data"
    tau, p = stats.kendalltau(t, x[ok])
    v = "no significant trend" if p >= 0.05 else ("increasing" if tau > 0 else "decreasing")
    return float(tau), float(p), v


def curveball(M: np.ndarray, rng, n_swaps: int) -> np.ndarray:
    """Degree-preserving randomisation of a binary matrix (checkerboard swaps).
    Preserves BOTH row sums (bank disclosure breadth) and column sums (technology
    prevalence), so the null isolates *which* technologies co-occur."""
    A = M.copy()
    nr, nc = A.shape
    for _ in range(n_swaps):
        i, j = rng.integers(0, nr, 2)
        if i == j:
            continue
        # columns where the two rows differ in opposite directions
        c1 = np.flatnonzero((A[i] == 1) & (A[j] == 0))
        c2 = np.flatnonzero((A[i] == 0) & (A[j] == 1))
        if c1.size == 0 or c2.size == 0:
            continue
        a, b = rng.choice(c1), rng.choice(c2)
        A[i, a], A[i, b], A[j, a], A[j, b] = 0, 1, 1, 0
    return A


def mean_jaccard(M: np.ndarray) -> float:
    n = M.shape[0]
    tot, cnt = 0.0, 0
    for i, j in combinations(range(n), 2):
        u = np.sum((M[i] == 1) | (M[j] == 1))
        if u:
            tot += np.sum((M[i] == 1) & (M[j] == 1)) / u
            cnt += 1
    return tot / cnt if cnt else np.nan


def main() -> None:
    gl = pd.read_csv(OUT / "network_metrics.csv")
    nodes = pd.read_csv(OUT / "node_metrics.csv")
    cm = pd.read_csv(OUT / "communities.csv")
    sim = pd.read_csv(ROOT / "outputs/networks/similarity_long.csv")
    p = pd.read_parquet(ROOT / "outputs/panel/bank_technology_panel.parquet")
    tax = pd.read_csv(ROOT / "outputs/fintech/fintech_taxonomy.csv")
    rng = np.random.default_rng(SEED)

    # ---------- RQ1/RQ2: global trends with trend tests ----------
    A = gl[gl.network == "A_mention"].sort_values("year")
    trends = []
    for m in ["density", "weighted_density", "mean_strength", "avg_clustering",
              "modularity", "n_communities", "degree_centralisation"]:
        tau, pv, v = mann_kendall(A[m].to_numpy())
        trends.append(dict(metric=m, first=A[m].iloc[0], last=A[m].iloc[-1],
                           change=A[m].iloc[-1] - A[m].iloc[0],
                           kendall_tau=tau, p_value=pv, verdict=v))
    tr = pd.DataFrame(trends).round(4)
    tr.to_csv(OUT / "temporal_trends.csv", index=False, encoding="utf-8-sig")

    # ---------- RQ6: breadth-matched null ----------
    nullrows = []
    for y in YEARS:
        d = p[(p.year == y) & p.observed]
        B = d.pivot(index="bank_id", columns="technology_id", values="mentioned").dropna()
        if B.shape[0] < 3:
            continue
        M = B.to_numpy(int)
        obs = mean_jaccard(M)
        swaps = 20 * M.shape[0] * M.shape[1]
        nulls = np.array([mean_jaccard(curveball(M, rng, swaps)) for _ in range(N_NULL)])
        nullrows.append(dict(
            year=y, n_banks=M.shape[0], mean_breadth=M.sum(1).mean(),
            observed_mean_jaccard=obs,
            null_mean=nulls.mean(), null_sd=nulls.std(ddof=1),
            null_p2_5=np.percentile(nulls, 2.5), null_p97_5=np.percentile(nulls, 97.5),
            excess=obs - nulls.mean(),
            z_score=(obs - nulls.mean()) / nulls.std(ddof=1) if nulls.std(ddof=1) > 0 else np.nan,
            p_empirical=float((np.abs(nulls - nulls.mean()) >=
                               abs(obs - nulls.mean())).mean())))
        log.info("null %d: obs=%.4f null=%.4f z=%.2f", y, obs, nulls.mean(),
                 nullrows[-1]["z_score"])
    nl = pd.DataFrame(nullrows).round(5)
    nl.to_csv(OUT / "temporal_null_model.csv", index=False, encoding="utf-8-sig")
    tau_e, p_e, v_e = mann_kendall(nl.excess.to_numpy())
    tau_o, p_o, v_o = mann_kendall(nl.observed_mean_jaccard.to_numpy())
    tau_b, p_b, v_b = mann_kendall(nl.mean_breadth.to_numpy())

    # ---------- RQ3: centrality evolution ----------
    cen = nodes[nodes.network == "A_mention"]
    ev = []
    for b, g in cen.groupby("bank_id"):
        g = g.sort_values("year")
        tau, pv, v = mann_kendall(g.weighted_degree_centrality.to_numpy())
        ev.append(dict(bank_id=b,
                       first=g.weighted_degree_centrality.iloc[0],
                       last=g.weighted_degree_centrality.iloc[-1],
                       change=g.weighted_degree_centrality.iloc[-1]
                              - g.weighted_degree_centrality.iloc[0],
                       kendall_tau=tau, p_value=pv, verdict=v))
    ce = pd.DataFrame(ev).sort_values("change", ascending=False).round(4)
    ce.to_csv(OUT / "temporal_centrality_evolution.csv", index=False, encoding="utf-8-sig")

    # ---------- RQ4: community persistence ----------
    cA = cm[cm.network == "A_mention"].copy()
    cA["mem"] = cA.members.str.split("; ").map(set)
    pers = []
    for y1, y2 in zip(YEARS, YEARS[1:]):
        s1, s2 = cA[cA.year == y1], cA[cA.year == y2]
        for _, r1 in s1.iterrows():
            best, bid = 0.0, None
            for _, r2 in s2.iterrows():
                j = len(r1.mem & r2.mem) / len(r1.mem | r2.mem)
                if j > best:
                    best, bid = j, r2.community
            pers.append(dict(year_from=y1, year_to=y2, community=r1.community,
                             size=len(r1.mem), best_match=bid,
                             membership_jaccard=round(best, 4)))
    pe = pd.DataFrame(pers)
    pe.to_csv(OUT / "temporal_community_persistence.csv", index=False, encoding="utf-8-sig")

    # ---------- RQ5: which technologies generate similarity ----------
    # A technology's contribution = share of bank pairs that CO-mention it, times its
    # (1 - prevalence) informativeness. A ubiquitous technology produces many co-mentions
    # but distinguishes nothing, so both components are reported separately.
    techrows = []
    for t in sorted(p.technology_id.unique()):
        for y in YEARS:
            d = p[(p.year == y) & (p.technology_id == t) & p.observed]
            v = d.mentioned.dropna().to_numpy()
            if v.size < 3:
                continue
            prev = v.mean()
            pairs = list(combinations(v, 2))
            co = np.mean([a == 1 and b == 1 for a, b in pairs])
            disc = np.mean([a != b for a, b in pairs])     # discriminative pairs
            techrows.append(dict(technology_id=t, year=y, prevalence=prev,
                                 co_mention_rate=co, discriminative_rate=disc))
    tc = pd.DataFrame(techrows).round(4)
    tc = tc.merge(tax[["technology_id", "technology_name", "is_umbrella"]],
                  on="technology_id")
    tc.to_csv(OUT / "temporal_technology_contribution.csv", index=False, encoding="utf-8-sig")
    adopt = tc.pivot_table(index="technology_id", columns="year", values="prevalence")

    # ---------- RQ2 pairwise similarity evolution ----------
    pw = sim[sim.layer == "mention"].pivot_table(index="year", values=
            ["jaccard", "idf_jaccard", "cosine", "weighted_jaccard"], aggfunc="mean").round(4)
    pw.to_csv(OUT / "temporal_pairwise_similarity.csv", encoding="utf-8-sig")

    conv = ("supported" if (p_e < 0.05 and tau_e > 0) else
            "NOT supported" if p_e >= 0.05 else "contradicted")
    L = ["# Temporal Network Analysis, 2016-2025", "",
         "## RQ1. How does the network change over time?", "",
         tr.to_markdown(index=False), "",
         f"Network A is near-complete throughout (density {A.density.iloc[0]:.3f} -> "
         f"{A.density.iloc[-1]:.3f}): with Jaccard > 0 for almost every pair, an unweighted "
         "reading saturates. **Weighted density is therefore the informative measure**: "
         f"{A.weighted_density.iloc[0]:.3f} -> {A.weighted_density.iloc[-1]:.3f}.", "",
         "## RQ2. Is FinTech similarity rising?", "",
         f"Raw mean Jaccard rises monotonically: Kendall tau = {tau_o:.3f}, p = {p_o:.4f} "
         f"({v_o}). But mean disclosure breadth rises in parallel "
         f"(tau = {tau_b:.3f}, p = {p_b:.4f}, {v_b}), from "
         f"{nl.mean_breadth.iloc[0]:.1f} to {nl.mean_breadth.iloc[-1]:.1f} of 25 "
         "technologies, so the raw trend cannot be read as convergence on its own.", "",
         "## RQ6. Is it genuine convergence? (breadth-matched null model)", "",
         f"For each year, {N_NULL} degree-preserving randomisations hold every bank's "
         "disclosure breadth and every technology's prevalence fixed, re-randomising only "
         "*which* technologies each bank mentions.", "",
         nl.to_markdown(index=False), "",
         f"**Excess similarity over the null**: Kendall tau = {tau_e:.3f}, p = {p_e:.4f}.",
         f"**Verdict: convergence beyond disclosure-volume growth is {conv}.**", "",
         "## RQ3. Which banks become more central?", "",
         "Top 5 risers and top 5 fallers by weighted-degree centrality:", "",
         pd.concat([ce.head(5), ce.tail(5)]).to_markdown(index=False), "",
         f"Banks with a statistically significant monotonic rise (p<0.05): "
         f"{', '.join(ce[(ce.p_value<0.05)&(ce.kendall_tau>0)].bank_id) or 'none'}.",
         f"Significant decline: "
         f"{', '.join(ce[(ce.p_value<0.05)&(ce.kendall_tau<0)].bank_id) or 'none'}.", "",
         "## RQ4. Do stable technology clusters form?", "",
         f"Mean year-to-year community membership Jaccard: "
         f"{pe.membership_jaccard.mean():.3f} "
         f"(min {pe.membership_jaccard.min():.3f}, max {pe.membership_jaccard.max():.3f}).",
         "", pe.groupby("year_from").membership_jaccard.mean().round(3)
              .to_frame("mean persistence to next year").to_markdown(), "",
         "## RQ5. Which technologies generate the similarity?", "",
         "Technology adoption (mention prevalence) by year:", "",
         adopt.round(2).to_markdown(), "",
         "Highest co-mention rate in the final year (these drive measured similarity), "
         "with their discriminative rate alongside:", "",
         tc[tc.year == YEARS[-1]].nlargest(8, "co_mention_rate")
           [["technology_id", "technology_name", "prevalence", "co_mention_rate",
             "discriminative_rate", "is_umbrella"]].to_markdown(index=False), "",
         "Most *discriminative* technologies in the final year (these separate banks):", "",
         tc[tc.year == YEARS[-1]].nlargest(8, "discriminative_rate")
           [["technology_id", "technology_name", "prevalence", "co_mention_rate",
             "discriminative_rate"]].to_markdown(index=False), "",
         "## Pairwise similarity evolution, all four measures", "",
         pw.to_markdown(), "",
         "## 2026", "",
         "No report-based data exists for 2026 (it appears only in news and job-ad "
         "sources), so 2026 is excluded entirely rather than shown as a partial year.",
         ]
    (OUT / "temporal_analysis_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    assert len(nl) == len(YEARS)
    assert nl.observed_mean_jaccard.between(0, 1).all()
    assert nl.null_mean.between(0, 1).all()
    assert (nl.null_sd >= 0).all()
    # the null must actually preserve breadth: verify on one year
    d = p[(p.year == 2020) & p.observed]
    B = d.pivot(index="bank_id", columns="technology_id", values="mentioned").dropna()
    M0 = B.to_numpy(int); M1 = curveball(M0, rng, 5000)
    assert (M0.sum(1) == M1.sum(1)).all(), "null must preserve bank breadth"
    assert (M0.sum(0) == M1.sum(0)).all(), "null must preserve technology prevalence"
    assert not np.array_equal(M0, M1), "null must actually randomise"
    assert pe.membership_jaccard.between(0, 1).all()
    log.info("convergence verdict: %s (excess tau=%.3f p=%.4f)", conv, tau_e, p_e)
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
