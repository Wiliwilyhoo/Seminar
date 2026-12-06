"""Phase 10 - Visualisation.

Figures are built for a print research paper: one idea per figure, readable at
column width, colour-blind-safe sequential/qualitative palettes, every panel
carrying units and a data-source line.

Node size encodes weighted-degree centrality (mean similarity to all peers) and is
stated in each caption, so size is never an unexplained aesthetic. Edge width
encodes Jaccard similarity. To keep yearly graphs legible, only edges above the
year's 75th percentile are drawn, and that is written on the figure itself.

Outputs: outputs/visualizations/*.png
"""
import logging, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import seaborn as sns
import yaml
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/visualizations"; OUT.mkdir(parents=True, exist_ok=True)
ADJ = ROOT / "outputs/networks"
MET = ROOT / "outputs/metrics"
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/10_viz.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("viz")
SEED = CFG["seed"]
YEARS = CFG["panel"]["years"]
SRC = "Source: Vietnamese bank annual and sustainability reports, 2016-2025 (27 banks)."

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 9, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.labelsize": 9, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
    "legend.frameon": False, "figure.facecolor": "white",
})
# Okabe-Ito: colour-blind safe qualitative palette
CB = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9",
      "#D55E00", "#F0E442", "#999999"]


def footer(fig, extra=""):
    fig.text(0.5, -0.015, (SRC + " " + extra).strip(), ha="center",
             fontsize=7, color="#555555")


def draw_network(ax, M, nm, year, pct=75):
    G = nx.from_pandas_adjacency(M)
    G.remove_edges_from([(u, v) for u, v, d in G.edges(data=True) if d["weight"] <= 0])
    w = np.array([d["weight"] for *_, d in G.edges(data=True)])
    cut = np.percentile(w, pct) if w.size else 0
    keep = [(u, v, d) for u, v, d in G.edges(data=True) if d["weight"] >= cut]
    H = nx.Graph(); H.add_nodes_from(G.nodes()); H.add_edges_from(
        [(u, v, {"weight": d["weight"]}) for u, v, d in keep])
    # A near-complete similarity graph collapses under a plain spring layout: every node
    # pulls on every other and labels pile up. Lay out on the THRESHOLDED graph (H) so the
    # strong edges set the geometry, seed it with a circle for a stable start, and give
    # each node room via a large k.
    n = H.number_of_nodes()
    init = nx.circular_layout(H)
    pos = nx.spring_layout(H, weight="weight", pos=init, seed=SEED,
                           k=2.6 / np.sqrt(max(n, 1)), iterations=600)
    # push apart any pair still closer than a label width
    P = np.array([pos[b] for b in H.nodes()])
    P = (P - P.mean(0)) / (np.abs(P).max() or 1)
    for _ in range(260):
        d = P[:, None, :] - P[None, :, :]
        dist = np.hypot(d[..., 0], d[..., 1])
        np.fill_diagonal(dist, np.inf)
        close = dist < 0.30
        if not close.any():
            break
        push = np.where(close[..., None], d / (dist[..., None] + 1e-9) * 0.016, 0).sum(1)
        P = np.clip(P + push, -1.15, 1.15)
    pos = {b: P[i] for i, b in enumerate(H.nodes())}
    c = nm.set_index("bank_id").reindex(list(H.nodes()))
    size = 120 + 1400 * c.weighted_degree_centrality.fillna(0).to_numpy()
    comm = c.community.fillna(-1).astype(int).to_numpy()
    ew = np.array([d["weight"] for *_, d in H.edges(data=True)])
    nx.draw_networkx_edges(H, pos, ax=ax, width=0.3 + 3.2 * (
        (ew - ew.min()) / (np.ptp(ew) or 1)), edge_color="#9aa5b1", alpha=0.55)
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=size,
                           node_color=[CB[i % len(CB)] for i in comm],
                           edgecolors="white", linewidths=0.8)
    nx.draw_networkx_labels(H, pos, ax=ax, font_size=6.5, font_weight="bold")
    ax.set_title(f"{year}")
    ax.text(0.5, -0.06, f"edges >= p{pct} ({cut:.2f})", transform=ax.transAxes,
            ha="center", fontsize=6.5, color="#666")
    ax.axis("off")


def main() -> None:
    nodes = pd.read_csv(MET / "node_metrics.csv")
    gl = pd.read_csv(MET / "network_metrics.csv")
    p = pd.read_parquet(ROOT / "outputs/panel/bank_technology_panel.parquet")
    tax = pd.read_csv(ROOT / "outputs/fintech/fintech_taxonomy.csv")
    sim = pd.read_csv(ROOT / "outputs/networks/similarity_long.csv")
    tc = pd.read_csv(MET / "temporal_technology_contribution.csv")
    nmA = nodes[nodes.network == "A_mention"]
    glA = gl[gl.network == "A_mention"].sort_values("year")

    # ---- F1: yearly networks ----
    fig, axes = plt.subplots(2, 5, figsize=(19, 8))
    for ax, y in zip(axes.ravel(), YEARS):
        M = pd.read_csv(ADJ / f"adjacency_matrix_{y}.csv", index_col=0)
        draw_network(ax, M, nmA[nmA.year == y], y)
    fig.suptitle("Vietnamese bank FinTech disclosure-similarity network, by year",
                 fontsize=14, fontweight="bold", y=0.99)
    fig.legend(handles=[
        Line2D([], [], marker="o", ls="", mfc=CB[0], mec="w", ms=7,
               label="node colour = Louvain community"),
        Line2D([], [], marker="o", ls="", mfc="#777", mec="w", ms=11,
               label="node size = weighted-degree centrality"),
        Line2D([], [], color="#9aa5b1", lw=3, label="edge width = Jaccard similarity")],
        loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02), fontsize=9)
    footer(fig, "Edge = similarity of disclosed FinTech portfolios (Jaccard on 25 technologies).")
    fig.savefig(OUT / "F01_network_by_year.png"); plt.close(fig)

    # ---- F2: first vs last ----
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
    for ax, y in zip(axes, [YEARS[0], YEARS[-1]]):
        draw_network(ax, pd.read_csv(ADJ / f"adjacency_matrix_{y}.csv", index_col=0),
                     nmA[nmA.year == y], y)
    fig.suptitle("Network evolution: 2016 versus 2025", fontsize=13, fontweight="bold")
    footer(fig)
    fig.savefig(OUT / "F02_network_evolution.png"); plt.close(fig)

    # ---- F3: centrality ranking over time (bump chart) ----
    rk = nmA.pivot_table(index="bank_id", columns="year",
                         values="weighted_degree_centrality").rank(ascending=False)
    fig, ax = plt.subplots(figsize=(11, 8))
    ends = rk[YEARS[-1]].sort_values()
    for i, b in enumerate(ends.index):
        hi = abs(rk.loc[b, YEARS[0]] - rk.loc[b, YEARS[-1]]) >= 6
        ax.plot(rk.columns, rk.loc[b], marker="o", ms=3.5, lw=2.2 if hi else 0.9,
                color=CB[i % len(CB)] if hi else "#c7cdd4",
                alpha=1.0 if hi else 0.75, zorder=3 if hi else 1)
        ax.text(YEARS[-1] + 0.12, rk.loc[b, YEARS[-1]], b, va="center", fontsize=7.5,
                fontweight="bold" if hi else "normal",
                color="#222" if hi else "#8b949e")
    ax.invert_yaxis(); ax.set_xlim(YEARS[0] - 0.3, YEARS[-1] + 1.3)
    ax.set_ylabel("Centrality rank (1 = most central)"); ax.set_xlabel("Year")
    ax.set_title("Centrality ranking over time\nbanks moving 6+ ranks highlighted")
    footer(fig, "Centrality = weighted degree, i.e. mean Jaccard similarity to all other banks.")
    fig.savefig(OUT / "F03_centrality_ranking.png"); plt.close(fig)

    # ---- F4: technology adoption heatmap ----
    ad = tc.pivot_table(index="technology_id", columns="year", values="prevalence")
    lbl = tax.set_index("technology_id").technology_name.to_dict()
    ad.index = [f"{t}  {lbl[t][:38]}" for t in ad.index]
    fig, ax = plt.subplots(figsize=(10, 9))
    sns.heatmap(ad, cmap="YlGnBu", vmin=0, vmax=1, annot=True, fmt=".2f",
                annot_kws={"size": 6.5}, linewidths=0.4, linecolor="white",
                cbar_kws={"label": "share of banks mentioning (0-1)"}, ax=ax)
    ax.set_title("FinTech technology adoption in bank disclosure, 2016-2025")
    ax.set_xlabel("Year"); ax.set_ylabel("")
    footer(fig, "Cell = fraction of the 27 banks whose report mentions that technology.")
    fig.savefig(OUT / "F04_technology_adoption_heatmap.png"); plt.close(fig)

    # ---- F5: bank x technology heatmap, final year ----
    B = p[(p.year == YEARS[-1])].pivot_table(index="bank_id", columns="technology_id",
                                             values="mentioned")
    order = B.sum(1).sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(11, 8))
    sns.heatmap(B.loc[order], cmap=["#f0f3f5", CB[0]], cbar=False,
                linewidths=0.5, linecolor="white", ax=ax)
    ax.set_title(f"Bank x technology disclosure matrix, {YEARS[-1]}\n"
                 "banks ordered by disclosure breadth")
    ax.set_xlabel("Technology"); ax.set_ylabel("")
    fig.legend(handles=[Line2D([], [], marker="s", ls="", mfc=CB[0], mec="none", ms=9,
                               label="mentioned"),
                        Line2D([], [], marker="s", ls="", mfc="#f0f3f5", mec="#ccc", ms=9,
                               label="not mentioned")],
               loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.04))
    footer(fig)
    fig.savefig(OUT / "F05_bank_technology_heatmap.png"); plt.close(fig)

    # ---- F6: density / similarity trend with null band if available ----
    nullf = MET / "temporal_null_model.csv"
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    ax.plot(glA.year, glA.weighted_density, marker="o", color=CB[0], lw=2.4,
            label="weighted density (mean similarity)")
    ax.plot(glA.year, glA.density, marker="s", color=CB[1], lw=1.6, ls="--",
            label="binary density (unweighted)")
    ax.set_ylim(0, 1.05); ax.set_xlabel("Year"); ax.set_ylabel("Density")
    ax.set_title("Network density trend"); ax.legend(fontsize=8)
    ax.annotate("binary density saturates:\nalmost every pair shares some technology",
                xy=(2020, 0.97), xytext=(2017.2, 0.74), fontsize=7, color="#555",
                arrowprops=dict(arrowstyle="->", color="#999", lw=0.8))
    ax = axes[1]
    if nullf.exists():
        nl = pd.read_csv(nullf)
        ax.fill_between(nl.year, nl.null_p2_5, nl.null_p97_5, color="#c7cdd4",
                        alpha=0.55, label="null model 95% band")
        ax.plot(nl.year, nl.null_mean, color="#6b7280", lw=1.4, ls=":",
                label="null mean (breadth-preserving)")
        ax.plot(nl.year, nl.observed_mean_jaccard, marker="o", color=CB[3], lw=2.4,
                label="observed mean Jaccard")
        ax.set_title("Observed similarity vs breadth-matched null")
    else:
        s = sim[sim.layer == "mention"].groupby("year").jaccard.mean()
        ax.plot(s.index, s.values, marker="o", color=CB[3], lw=2.4)
        ax.set_title("Mean pairwise Jaccard similarity")
    ax.set_xlabel("Year"); ax.set_ylabel("Mean Jaccard"); ax.legend(fontsize=8)
    footer(fig, "Null model holds each bank's disclosure breadth and each technology's "
                "prevalence fixed.")
    fig.savefig(OUT / "F06_density_trend.png"); plt.close(fig)

    # ---- F7: community evolution ----
    fig, ax = plt.subplots(figsize=(12, 7))
    cmat = nmA.pivot_table(index="bank_id", columns="year", values="community")
    ordr = cmat[YEARS[-1]].sort_values().index
    sns.heatmap(cmat.loc[ordr], cmap=sns.color_palette(CB[:int(np.nanmax(cmat.values))+1]),
                annot=True, fmt=".0f", annot_kws={"size": 7}, linewidths=0.5,
                linecolor="white", cbar_kws={"label": "Louvain community id"}, ax=ax)
    ax.set_title("Community membership over time\n"
                 "community ids are not comparable across years; colour blocks show co-membership")
    ax.set_xlabel("Year"); ax.set_ylabel("")
    footer(fig)
    fig.savefig(OUT / "F07_community_evolution.png"); plt.close(fig)

    # ---- F8: pairwise similarity heatmaps, first vs last ----
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.6))
    for ax, y in zip(axes, [YEARS[0], YEARS[-1]]):
        M = pd.read_csv(ADJ / f"adjacency_matrix_{y}.csv", index_col=0)
        sns.heatmap(M, cmap="rocket_r", vmin=0, vmax=1, square=True,
                    linewidths=0.2, linecolor="white", ax=ax,
                    cbar_kws={"label": "Jaccard similarity", "shrink": 0.75})
        ax.set_title(f"{y}   (mean off-diagonal = "
                     f"{M.values[np.triu_indices_from(M.values,1)].mean():.3f})")
        ax.tick_params(labelsize=6.5)
    fig.suptitle("Pairwise FinTech disclosure similarity", fontsize=13, fontweight="bold")
    footer(fig)
    fig.savefig(OUT / "F08_pairwise_similarity_heatmap.png"); plt.close(fig)

    # ---- F9: mention vs implementation network comparison ----
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for i, (net, lab) in enumerate([
            ("A_mention", "A: mention (270 bank-years)"),
            ("A_matched199", "A|199: mention, sample-matched"),
            ("B_implementation", "B: implementation (199 bank-years)")]):
        g = gl[gl.network == net].sort_values("year")
        ax.plot(g.year, g.weighted_density, marker="o", lw=2.2, color=CB[i], label=lab)
    ax.set_xlabel("Year"); ax.set_ylabel("Weighted density (mean similarity)")
    ax.set_title("Mention vs implementation similarity\nA|199 isolates construct from sample")
    ax.legend(fontsize=8)
    footer(fig, "Network B covers only the 199 bank-years with retrievable sentence context.")
    fig.savefig(OUT / "F09_mention_vs_implementation.png"); plt.close(fig)

    # ---- F10: technology discriminative power ----
    fin = tc[tc.year == YEARS[-1]].merge(
        tax[["technology_id", "technology_category"]], on="technology_id")
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    ax.scatter(fin.prevalence, fin.discriminative_rate,
               s=60 + 300 * fin.co_mention_rate,
               c=[CB[1] if u else CB[0] for u in fin.is_umbrella],
               alpha=0.8, edgecolors="white", linewidths=0.9)
    for _, r in fin.iterrows():
        ax.annotate(r.technology_id, (r.prevalence, r.discriminative_rate),
                    fontsize=6.5, xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("Prevalence (share of banks mentioning)")
    ax.set_ylabel("Discriminative rate (share of pairs that differ)")
    ax.set_title(f"Which technologies distinguish banks? ({YEARS[-1]})\n"
                 "marker size = co-mention rate")
    fig.legend(handles=[
        Line2D([], [], marker="o", ls="", mfc=CB[0], mec="w", ms=8, label="specific technology"),
        Line2D([], [], marker="o", ls="", mfc=CB[1], mec="w", ms=8, label="umbrella term")],
        loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.04))
    footer(fig, "Ubiquitous terms (top-left) inflate similarity without distinguishing banks.")
    fig.savefig(OUT / "F10_technology_discriminative.png"); plt.close(fig)

    figs = sorted(OUT.glob("*.png"))
    assert len(figs) >= 10, f"expected >=10 figures, got {len(figs)}"
    for f in figs:
        assert f.stat().st_size > 20_000, f"{f.name} looks empty ({f.stat().st_size} B)"
    log.info("wrote %d figures: %s", len(figs), ", ".join(f.name for f in figs))
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
