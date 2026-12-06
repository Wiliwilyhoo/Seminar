"""Phase 5 - Technology similarity between banks, per year.

Primary measure: Jaccard on the binary technology vector (the brief's baseline).
    J(A,B) = |A n B| / |A u B|

Why Jaccard is the right primary here:
  - the panel primitive is presence/absence, which is what Jaccard is defined on;
  - it ignores joint absences, which matters because the 25 technologies are not a
    random sample of all technologies - co-absence of IoT says nothing about strategy;
  - it is invariant to document length, the corpus's largest measurement artefact
    (corr(count, words) = 0.71).

Three further measures are computed because each neutralises a specific, identified
threat rather than to add complexity:
  idf_jaccard : weights each technology by log(N/n_t), so near-universal features
                (Ngan_hang_so, 89.6% of cells) stop inflating similarity.
  cosine      : on length-normalised intensity, retaining emphasis information that
                binarisation discards.
  weighted_jac: Ruzicka (min/max) on normalised intensity - the continuous analogue
                of the primary measure, for a like-for-like comparison.

Pairwise-complete handling: a technology is dropped from a pair's computation when
either bank's cell is NaN. Pairs with fewer than MIN_SHARED usable technologies get
NaN similarity rather than a number computed on a handful of features.

Outputs: outputs/networks/similarity_long.csv, similarity_<measure>_<year>.csv
"""
import logging, sys
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/networks"; OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/05_similarity.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("sim")
np.random.seed(CFG["seed"])
YEARS = CFG["panel"]["years"]
MIN_SHARED = 10          # a pair needs >=10 usable technologies of 25


def jaccard(a, b, w=None):
    """Weighted Jaccard on binary vectors; w=None -> classic unweighted."""
    w = np.ones_like(a, dtype=float) if w is None else w
    inter = np.sum(w * ((a == 1) & (b == 1)))
    union = np.sum(w * ((a == 1) | (b == 1)))
    return np.nan if union == 0 else inter / union


def cosine(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return np.nan if na == 0 or nb == 0 else float(a @ b / (na * nb))


def ruzicka(a, b):
    s = np.sum(np.maximum(a, b))
    return np.nan if s == 0 else float(np.sum(np.minimum(a, b)) / s)


def main() -> None:
    p = pd.read_parquet(ROOT / "outputs/panel/bank_technology_panel.parquet")
    techs = sorted(p.technology_id.unique())
    rows = []

    for layer, valcol, obscol in [("mention", "mentioned", "observed"),
                                  ("implementation", "implemented", "evidence_layer_observed")]:
        for y in YEARS:
            d = p[p.year == y]
            B = d.pivot(index="bank_id", columns="technology_id", values=valcol)[techs]
            I = d.pivot(index="bank_id", columns="technology_id",
                        values="mentions_per_1k_words")[techs]
            # IDF from the binary matrix of THIS year's observed banks
            n_t = B.sum(axis=0, min_count=1)
            N = B.notna().sum(axis=0).replace(0, np.nan)
            idf = np.log((N + 1) / (n_t + 1)) + 1.0          # smoothed, always > 0
            banks = [b for b in B.index if B.loc[b].notna().any()]

            for bi, bj in combinations(banks, 2):
                ai, aj = B.loc[bi].to_numpy(float), B.loc[bj].to_numpy(float)
                ok = ~(np.isnan(ai) | np.isnan(aj))
                n_shared = int(ok.sum())
                if n_shared < MIN_SHARED:
                    rows.append(dict(layer=layer, year=y, bank_i=bi, bank_j=bj,
                                     n_shared_tech=n_shared, jaccard=np.nan,
                                     idf_jaccard=np.nan, cosine=np.nan,
                                     weighted_jaccard=np.nan, n_union=0, n_intersect=0))
                    continue
                x, z = ai[ok], aj[ok]
                wv = idf.to_numpy(float)[ok]
                ii, jj = I.loc[bi].to_numpy(float)[ok], I.loc[bj].to_numpy(float)[ok]
                ii, jj = np.nan_to_num(ii), np.nan_to_num(jj)
                rows.append(dict(
                    layer=layer, year=y, bank_i=bi, bank_j=bj,
                    n_shared_tech=n_shared,
                    n_intersect=int(np.sum((x == 1) & (z == 1))),
                    n_union=int(np.sum((x == 1) | (z == 1))),
                    jaccard=jaccard(x, z),
                    idf_jaccard=jaccard(x, z, wv),
                    cosine=cosine(ii, jj),
                    weighted_jaccard=ruzicka(ii, jj)))
            log.info("%s %d: %d banks", layer, y, len(banks))

    sim = pd.DataFrame(rows)
    for c in ["jaccard", "idf_jaccard", "cosine", "weighted_jaccard"]:
        sim[c] = sim[c].round(6)
    sim.to_csv(OUT / "similarity_long.csv", index=False, encoding="utf-8-sig")

    # square matrices per layer/measure/year
    for (layer, y), g in sim.groupby(["layer", "year"]):
        banks = sorted(set(g.bank_i) | set(g.bank_j))
        for meas in ["jaccard", "idf_jaccard", "cosine", "weighted_jaccard"]:
            M = pd.DataFrame(np.nan, index=banks, columns=banks, dtype=float)
            for _, r in g.iterrows():
                M.loc[r.bank_i, r.bank_j] = M.loc[r.bank_j, r.bank_i] = r[meas]
            np.fill_diagonal(M.values, 0.0)          # brief: diagonal = 0
            M.round(6).to_csv(OUT / f"similarity_{layer}_{meas}_{y}.csv",
                              encoding="utf-8-sig")

    # measure agreement - a robustness input, reported not asserted
    corr = sim[sim.layer == "mention"][["jaccard", "idf_jaccard", "cosine",
                                        "weighted_jaccard"]].corr(method="spearman")
    L = ["# Similarity Measures", "",
         f"{len(sim):,} bank-pair-year observations across 2 layers "
         f"({sim[sim.layer=='mention'].shape[0]:,} mention / "
         f"{sim[sim.layer=='implementation'].shape[0]:,} implementation).", "",
         "## Distribution by measure (mention layer)", "",
         sim[sim.layer == "mention"][["jaccard", "idf_jaccard", "cosine",
                                      "weighted_jaccard"]].describe().round(4).to_markdown(), "",
         "## Spearman agreement between measures (mention layer)", "",
         corr.round(3).to_markdown(), "",
         "## Mean Jaccard by year and layer", "",
         sim.pivot_table(index="year", columns="layer", values="jaccard",
                         aggfunc="mean").round(4).to_markdown(), "",
         "## Pairs dropped for insufficient shared technologies", "",
         f"- mention layer: {int(sim[(sim.layer=='mention')].jaccard.isna().sum())}",
         f"- implementation layer: {int(sim[(sim.layer=='implementation')].jaccard.isna().sum())}",
         f"- threshold: a pair needs >= {MIN_SHARED} of 25 technologies observed in both banks.",
         ]
    (OUT / "similarity_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    exp = len(YEARS) * 2 * (27 * 26 // 2)
    assert len(sim) <= exp and sim.duplicated(["layer", "year", "bank_i", "bank_j"]).sum() == 0
    v = sim[["jaccard", "idf_jaccard", "cosine", "weighted_jaccard"]].stack()
    assert v.between(0, 1).all(), "all similarities must lie in [0,1]"
    # symmetry + zero diagonal on a spot-checked matrix
    M = pd.read_csv(OUT / "similarity_mention_jaccard_2020.csv", index_col=0)
    assert np.allclose(M.values, M.values.T, equal_nan=True), "matrix must be symmetric"
    assert (np.diag(M.values) == 0).all(), "diagonal must be 0"
    # identical vectors must score 1.0, disjoint 0.0
    assert jaccard(np.array([1., 0, 1]), np.array([1., 0, 1])) == 1.0
    assert jaccard(np.array([1., 0]), np.array([0., 1])) == 0.0
    log.info("similarity rows=%d  mean jaccard(mention)=%.4f",
             len(sim), sim[sim.layer == "mention"].jaccard.mean())
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
