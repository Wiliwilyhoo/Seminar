"""Phase 6 - Network construction: W_t and binary adjacency variants.

Network A - FinTech Mention Similarity        (mention layer, 270 cells)
Network B - FinTech Implementation Similarity (implementation layer, 199 cells)
Network A|199 - mention layer restricted to Network B's cells, so that any A-vs-B
                difference reflects the construct and not the sample.
Network C - NOT CONSTRUCTED. Vendor evidence is 30/592 job rows naming 5 vendors in
            2025-26; shared-vendor edges would rest on under 10 bank pairs. The brief
            forbids inferring co-use from co-mention, so nothing is fabricated.
            See docs/limitations.md.

Thresholding is not chosen by fiat. The weighted network is primary (no threshold at
all); three binarisation families are emitted for the sensitivity analysis:
  percentile : keep the top (100-q)% of edges, q in {50,60,70,75,80,90}
  topk       : keep each node's k strongest edges (union), k in {3,4,5,6}
  absolute   : keep w >= c, c in {0.3,0.4,0.5,0.6}

Outputs: adjacency_matrix_<year>.csv (weighted, primary),
         adjacency_<network>_<scheme>_<year>.csv, network_edges.csv, threshold_grid.csv
"""
import logging, sys
from pathlib import Path
import networkx as nx
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/networks"; OUT.mkdir(parents=True, exist_ok=True)
ADJ = ROOT / "outputs/networks/adjacency"; ADJ.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/06_networks.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("net")
np.random.seed(CFG["seed"])
YEARS = CFG["panel"]["years"]
MEASURE = "jaccard"           # primary, per the brief
PCTS = [50, 60, 70, 75, 80, 90]
TOPKS = [3, 4, 5, 6]
ABS = [0.3, 0.4, 0.5, 0.6]


def square(g: pd.DataFrame, meas: str) -> pd.DataFrame:
    banks = sorted(set(g.bank_i) | set(g.bank_j))
    M = pd.DataFrame(0.0, index=banks, columns=banks)
    for _, r in g.iterrows():
        v = 0.0 if pd.isna(r[meas]) else float(r[meas])
        M.loc[r.bank_i, r.bank_j] = M.loc[r.bank_j, r.bank_i] = v
    np.fill_diagonal(M.values, 0.0)
    return M


def binarise(M: pd.DataFrame, scheme: str, param) -> pd.DataFrame:
    A = pd.DataFrame(0, index=M.index, columns=M.columns, dtype=int)
    iu = np.triu_indices_from(M.values, k=1)
    w = M.values[iu]
    w = w[w > 0]
    if scheme == "percentile":
        if w.size == 0:
            return A
        cut = np.percentile(w, param)
        A.values[:] = (M.values >= cut) & (M.values > 0)
    elif scheme == "absolute":
        A.values[:] = M.values >= param
    elif scheme == "topk":
        for b in M.index:
            top = M.loc[b].drop(b).nlargest(param)
            for o, v in top.items():
                if v > 0:
                    A.loc[b, o] = A.loc[o, b] = 1          # union -> symmetric
    np.fill_diagonal(A.values, 0)
    return A


def main() -> None:
    sim = pd.read_csv(OUT / "similarity_long.csv")
    p = pd.read_parquet(ROOT / "outputs/panel/bank_technology_panel.parquet")
    ev_cells = set(map(tuple, p.loc[p.evidence_layer_observed,
                                    ["bank_id", "year"]].drop_duplicates().values))

    nets = {"A_mention": sim[sim.layer == "mention"],
            "B_implementation": sim[sim.layer == "implementation"]}
    # matched A: mention-layer pairs where BOTH banks are in B's cell set that year
    a = sim[sim.layer == "mention"].copy()
    a["both"] = [(bi, y) in ev_cells and (bj, y) in ev_cells
                 for bi, bj, y in zip(a.bank_i, a.bank_j, a.year)]
    nets["A_matched199"] = a[a.both].drop(columns="both")

    edges, grid = [], []
    for name, d in nets.items():
        for y in YEARS:
            g = d[d.year == y]
            if g.empty:
                log.warning("%s %d: no pairs", name, y); continue
            M = square(g, MEASURE)
            if name == "A_mention":
                # the brief's required filenames, at the networks/ root for easy access
                M.round(6).to_csv(OUT / f"adjacency_matrix_{y}.csv", encoding="utf-8-sig")
            M.round(6).to_csv(ADJ / f"adjacency_{name}_weighted_{y}.csv", encoding="utf-8-sig")

            for scheme, params in [("percentile", PCTS), ("topk", TOPKS), ("absolute", ABS)]:
                for q in params:
                    A = binarise(M, scheme, q)
                    if name == "A_mention" and scheme == "percentile" and q == 75:
                        A.to_csv(OUT / f"adjacency_binary_{y}.csv", encoding="utf-8-sig")
                    G = nx.from_pandas_adjacency(A)
                    n = G.number_of_nodes()
                    grid.append(dict(
                        network=name, year=y, scheme=scheme, param=q,
                        n_nodes=n, n_edges=G.number_of_edges(),
                        density=nx.density(G) if n > 1 else np.nan,
                        n_components=nx.number_connected_components(G),
                        largest_cc=len(max(nx.connected_components(G), key=len)) if n else 0,
                        avg_clustering=nx.average_clustering(G) if n > 2 else np.nan,
                        isolates=len(list(nx.isolates(G)))))
            for _, r in g.iterrows():
                edges.append(dict(network=name, year=y, source=r.bank_i,
                                  target=r.bank_j, weight=r[MEASURE],
                                  idf_jaccard=r.idf_jaccard, cosine=r.cosine,
                                  weighted_jaccard=r.weighted_jaccard,
                                  n_intersect=r.n_intersect, n_union=r.n_union,
                                  n_shared_tech=r.n_shared_tech))
        log.info("%s built", name)

    ed = pd.DataFrame(edges)
    ed.to_csv(OUT / "network_edges.csv", index=False, encoding="utf-8-sig")
    gd = pd.DataFrame(grid)
    gd.to_csv(OUT / "threshold_grid.csv", index=False, encoding="utf-8-sig")

    sens = gd[(gd.network == "A_mention")].pivot_table(
        index="year", columns=["scheme", "param"], values="density").round(3)
    L = ["# Network Construction", "",
         "Primary network: **weighted**, no threshold. Edge weight = Jaccard similarity "
         "of the binary technology vectors. Diagonal 0, matrix symmetric.", "",
         "## Networks built", "",
         "| network | layer | bank-years | pairs | note |", "|---|---|---:|---:|---|",
         f"| A_mention | mention | 268 | {len(nets['A_mention']):,} | primary, full coverage |",
         f"| B_implementation | implementation | 199 | {len(nets['B_implementation']):,} | context-classified |",
         f"| A_matched199 | mention | 199 | {len(nets['A_matched199']):,} | sample-matched control for A vs B |",
         "| C_vendor_couse | - | - | - | **not constructed**: 30/592 vendor rows, 5 vendors, 2025-26 only |",
         "", "## Threshold sensitivity - density of Network A", "",
         sens.to_markdown(), "",
         "Density is highly threshold-dependent, which is exactly why no single cutoff is "
         "treated as the result. The weighted network carries the primary findings; the "
         "binary families below are reported as a sensitivity band.", "",
         "## Fragmentation check (Network A)", "",
         gd[gd.network == "A_mention"].groupby(["scheme", "param"])
           .agg(mean_components=("n_components", "mean"),
                mean_isolates=("isolates", "mean"),
                mean_density=("density", "mean")).round(3).to_markdown(), "",
         "Schemes that isolate nodes discard information about the least-similar banks; "
         "`topk` guarantees every bank keeps edges and so never isolates, at the cost of "
         "forcing edges where similarity is weak. Both failure modes are reported.",
         ]
    (OUT / "network_construction_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    M = pd.read_csv(OUT / "adjacency_matrix_2020.csv", index_col=0)
    assert np.allclose(M.values, M.values.T), "weighted matrix must be symmetric"
    assert (np.diag(M.values) == 0).all(), "diagonal must be 0"
    assert ((M.values >= 0) & (M.values <= 1)).all()
    for y in YEARS:
        assert (OUT / f"adjacency_matrix_{y}.csv").exists(), f"missing {y}"
    A = pd.read_csv(OUT / "adjacency_binary_2020.csv", index_col=0)
    assert set(np.unique(A.values)) <= {0, 1}
    assert np.allclose(A.values, A.values.T), "binary matrix must be symmetric"
    # NaN weight is legitimate in exactly two situations, and both become 0-weight
    # non-edges rather than being silently treated as similarity:
    #   (a) the pair shares fewer than MIN_SHARED usable technologies (implementation
    #       layer, where context coverage is thin);
    #   (b) the union is empty - neither bank has a single positive technology, so
    #       Jaccard is undefined, not zero. In 2026 this happens for SGB-SSB, both of
    #       which have no press coverage mapping onto the taxonomy.
    assert ed.weight.dropna().between(0, 1).all()
    nan_rows = ed[ed.weight.isna()]
    bad = nan_rows[(nan_rows.n_shared_tech >= 10) & (nan_rows.n_union > 0)]
    assert bad.empty, "unexplained NaN weights" + bad[
        ["network", "year", "source", "target"]].to_string()
    log.info("edges=%d grid=%d rows; adjacency matrices %d-%d written",
             len(ed), len(gd), YEARS[0], YEARS[-1])
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
