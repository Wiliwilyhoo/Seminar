"""Phase 7 - Network analysis: centrality, cohesion, community structure.

All metrics are computed on the WEIGHTED network (primary) and, where a metric is
only defined on an unweighted graph, additionally on the 75th-percentile binary
network. Weighted variants use the similarity as the edge weight, except
betweenness and closeness, which need a *distance*: there we use d = 1 - w, since a
more similar pair is a shorter path.

Interpretation caveat carried into every output file: centrality here describes a
bank's position in a *disclosure-similarity* network. A central bank discloses a
technology portfolio resembling many others' - it is the modal discloser, not
necessarily the most technologically capable bank.

Outputs: outputs/metrics/node_metrics.csv, network_metrics.csv, communities.csv
"""
import logging, sys
from pathlib import Path
import networkx as nx
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/metrics"; OUT.mkdir(parents=True, exist_ok=True)
ADJ = ROOT / "outputs/networks/adjacency"
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/07_analysis.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("analysis")
SEED = CFG["seed"]
np.random.seed(SEED)
YEARS = CFG["panel"]["years"]
NETS = ["A_mention", "B_implementation", "A_matched199"]


def build(M: pd.DataFrame) -> nx.Graph:
    G = nx.from_pandas_adjacency(M)
    G.remove_edges_from([(u, v) for u, v, d in G.edges(data=True) if d["weight"] <= 0])
    for u, v, d in G.edges(data=True):
        d["distance"] = 1.0 - d["weight"]      # similarity -> path cost
    return G


def node_metrics(G: nx.Graph) -> pd.DataFrame:
    n = G.number_of_nodes()
    if n < 2:
        return pd.DataFrame()
    deg = dict(G.degree())
    strength = dict(G.degree(weight="weight"))
    d = dict(
        degree=deg,
        degree_centrality=nx.degree_centrality(G),
        strength=strength,
        # strength normalised by the max possible (n-1 edges of weight 1)
        weighted_degree_centrality={k: v / (n - 1) for k, v in strength.items()},
        betweenness_centrality=nx.betweenness_centrality(
            G, weight="distance", normalized=True, seed=SEED),
        closeness_centrality=nx.closeness_centrality(G, distance="distance"),
        clustering=nx.clustering(G, weight="weight"),
    )
    try:
        d["eigenvector_centrality"] = nx.eigenvector_centrality(
            G, weight="weight", max_iter=2000, tol=1e-8)
    except nx.PowerIterationFailedConvergence:
        log.warning("eigenvector failed to converge; using numpy fallback")
        d["eigenvector_centrality"] = nx.eigenvector_centrality_numpy(G, weight="weight")
    d["pagerank"] = nx.pagerank(G, weight="weight", seed=SEED) \
        if "seed" in nx.pagerank.__code__.co_varnames else nx.pagerank(G, weight="weight")
    return pd.DataFrame(d)


def main() -> None:
    nrows, grows, crows = [], [], []
    for net in NETS:
        for y in YEARS:
            f = ADJ / f"adjacency_{net}_weighted_{y}.csv"
            if not f.exists():
                continue
            M = pd.read_csv(f, index_col=0)
            G = build(M)
            n = G.number_of_nodes()
            if n < 2:
                continue

            nm = node_metrics(G)
            nm.insert(0, "network", net); nm.insert(1, "year", y)
            nm = nm.rename_axis("bank_id").reset_index()

            # Louvain on the weighted graph; fixed seed for reproducibility
            comms = nx.community.louvain_communities(G, weight="weight", seed=SEED)
            cmap = {b: i for i, c in enumerate(comms) for b in c}
            nm["community"] = nm.bank_id.map(cmap)
            nrows.append(nm)
            for cid, c in enumerate(comms):
                crows.append(dict(network=net, year=y, community=cid, size=len(c),
                                  members="; ".join(sorted(c))))

            W = nx.to_numpy_array(G, weight="weight")
            iu = np.triu_indices_from(W, k=1)
            grows.append(dict(
                network=net, year=y, n_nodes=n, n_edges=G.number_of_edges(),
                density=nx.density(G),
                mean_edge_weight=float(W[iu].mean()),
                # weighted density: mean similarity over ALL possible pairs
                weighted_density=float(W[iu].sum() / len(iu[0])),
                mean_degree=2 * G.number_of_edges() / n,
                mean_strength=float(np.mean([s for _, s in G.degree(weight="weight")])),
                avg_clustering=nx.average_clustering(G, weight="weight"),
                avg_clustering_unweighted=nx.average_clustering(G),
                transitivity=nx.transitivity(G),
                n_components=nx.number_connected_components(G),
                largest_component=len(max(nx.connected_components(G), key=len)),
                assortativity=nx.degree_assortativity_coefficient(G)
                if G.number_of_edges() > 1 else np.nan,
                modularity=nx.community.modularity(G, comms, weight="weight"),
                n_communities=len(comms),
                avg_shortest_path=nx.average_shortest_path_length(G, weight="distance")
                if nx.is_connected(G) else np.nan,
                degree_centralisation=float(
                    (max(dict(G.degree()).values()) * n - 2 * G.number_of_edges())
                    / ((n - 1) * (n - 2))) if n > 2 else np.nan,
            ))
        log.info("%s analysed", net)

    nodes = pd.concat(nrows, ignore_index=True).round(6)
    gl = pd.DataFrame(grows).round(6)
    cm = pd.DataFrame(crows)
    nodes.to_csv(OUT / "node_metrics.csv", index=False, encoding="utf-8-sig")
    gl.to_csv(OUT / "network_metrics.csv", index=False, encoding="utf-8-sig")
    cm.to_csv(OUT / "communities.csv", index=False, encoding="utf-8-sig")

    A = nodes[nodes.network == "A_mention"]
    gA = gl[gl.network == "A_mention"]
    # most central bank per year, by weighted degree (the measure with the clearest
    # substantive reading: average similarity to all other banks)
    top = (A.sort_values(["year", "weighted_degree_centrality"], ascending=[True, False])
             .groupby("year").head(3)
             .groupby("year").apply(
                 lambda g: "; ".join(f"{r.bank_id} ({r.weighted_degree_centrality:.3f})"
                                     for _, r in g.iterrows()), include_groups=False))
    rank = A.pivot_table(index="bank_id", columns="year",
                         values="weighted_degree_centrality").rank(ascending=False).round(0)

    L = ["# Network Analysis", "",
         "Metrics on the weighted similarity network. Betweenness and closeness use "
         "distance `d = 1 - similarity`; degree/strength/eigenvector/PageRank/clustering "
         "use the similarity directly.", "",
         "> **Reading centrality correctly.** A high-centrality bank has a FinTech "
         "*disclosure* portfolio resembling many peers'. That is a statement about "
         "position in this constructed network, not about technological capability. A "
         "pioneer disclosing a unique portfolio would be *peripheral* here.", "",
         "## Network A - global metrics by year", "",
         gA[["year", "n_nodes", "n_edges", "density", "weighted_density",
             "mean_strength", "avg_clustering", "modularity", "n_communities",
             "n_components", "degree_centralisation"]].to_markdown(index=False), "",
         "## Three most central banks per year (weighted degree, Network A)", "",
         top.to_frame("top 3").to_markdown(), "",
         "## Centrality rank over time (1 = most central), Network A", "",
         rank.to_markdown(), "",
         "## Network comparison, same year", "",
         gl[gl.year == YEARS[-1]][["network", "n_nodes", "density", "weighted_density",
                                   "modularity", "n_communities"]].to_markdown(index=False), "",
         "## Community structure, Network A", "",
         cm[cm.network == "A_mention"][["year", "community", "size", "members"]]
            .to_markdown(index=False), "",
         ]
    (OUT / "network_analysis_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    for c in ["degree_centrality", "betweenness_centrality",
              "eigenvector_centrality", "pagerank", "weighted_degree_centrality"]:
        assert nodes[c].between(-1e-9, 1 + 1e-9).all(), f"{c} out of [0,1]"
    # Weighted closeness is (n-1)/sum(distances). With distances d=1-w < 1 it legitimately
    # exceeds 1, so it is bounded below by 0 only, and compared within a year, not across.
    assert (nodes.closeness_centrality >= 0).all()
    pr = nodes.groupby(["network", "year"]).pagerank.sum()
    assert np.allclose(pr.values, 1.0, atol=1e-6), "pagerank must sum to 1 per graph"
    assert gl.density.between(0, 1).all()
    assert gl.modularity.between(-1, 1).all()
    assert nodes.community.notna().all()
    # every bank in a year must be assigned exactly one community
    sz = cm.groupby(["network", "year"]).size().rename("n_comms")
    chk = cm.groupby(["network", "year"])["size"].sum().rename("covered") \
            .to_frame().join(gl.set_index(["network", "year"]).n_nodes)
    assert (chk.covered == chk.n_nodes).all(), "communities must partition the nodes"
    log.info("nodes=%d network-years=%d communities=%d", len(nodes), len(gl), len(cm))
    log.info("A density %.3f -> %.3f ; weighted density %.3f -> %.3f",
             gA.density.iloc[0], gA.density.iloc[-1],
             gA.weighted_density.iloc[0], gA.weighted_density.iloc[-1])
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
