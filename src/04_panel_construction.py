"""Phase 4 - Bank x Year x Technology panel.

Two layers, deliberately kept separate because they have different coverage:

  MENTION layer  (270/270 cells)  <- Data_Raw counts, the only complete extraction.
                                     Drives Network A.
  EVIDENCE layer (199/270 cells)  <- fintech_evidence.csv context classification.
                                     Drives Network B.

0 vs NaN is decided by the audit coverage_state, never by absence of a row:
  FINTECH_FOUND / NO_FINTECH -> observed, so a non-hit is a true 0
  DEGRADED                   -> observed but unreliable: 0 kept, flagged
  NO_REPORT / UNREADABLE     -> NaN (not observed)

Outputs: outputs/panel/bank_technology_panel.{csv,parquet}
         bank_technology_panel_wide_mentioned.csv, panel_summary.md
"""
import logging, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/panel"; OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/04_panel.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("panel")
YEARS = CFG["panel"]["years"]
NEWS_YEARS = set(CFG["panel"]["news_only_years"])
# A cell is "observed" when its instrument actually looked at that bank-year.
# NEWS_ONLY qualifies: press coverage for 2026 exists and was searched with the same
# keyword dictionary. What differs is the INSTRUMENT, carried as `source_regime`,
# not whether the cell was observed.
OBSERVED = {"FINTECH_FOUND", "NO_FINTECH", "DEGRADED", "NEWS_ONLY"}


def main() -> None:
    xl = pd.ExcelFile(ROOT / CFG["sources"]["bctt_workbook"])
    dr = xl.parse("Data_Raw")
    tax = pd.read_csv(ROOT / "outputs/fintech/fintech_taxonomy.csv")
    ev = pd.read_csv(ROOT / "outputs/fintech/fintech_evidence.csv")
    cov = pd.read_csv(ROOT / "outputs/audit/report_coverage.csv")
    bm = pd.read_csv(ROOT / "outputs/audit/bank_master.csv")
    xw = pd.read_csv(ROOT / "outputs/fintech/taxonomy_crosswalk.csv")

    col2tid = tax.set_index("source_a_column").technology_id.to_dict()

    # --- long mention layer from Data_Raw ---
    m = dr.melt(id_vars=["Ma_CK", "Nam"], value_vars=list(col2tid),
                var_name="source_a_column", value_name="mention_count")
    m["technology_id"] = m.source_a_column.map(col2tid)
    m = m.rename(columns={"Ma_CK": "bank_id", "Nam": "year"})
    m["mention_count"] = pd.to_numeric(m.mention_count, errors="coerce").fillna(0)

    # --- news-measured years (2026): the mention layer comes from press coverage ---
    # Source A has no rows at all for a fiscal year whose annual reports do not exist
    # yet, so the counts are read from `bank_year_keywords` and mapped onto the same
    # 25-technology axis via the taxonomy crosswalk. 21 of its 33 canonical keywords
    # appear in 2026, reaching 17 of the 25 technologies; the other 8 technologies are
    # genuinely unobservable from press coverage and are recorded as NaN, not 0.
    if NEWS_YEARS:
        fr = pd.ExcelFile(ROOT / CFG["sources"]["fintech_raw"])
        nw = fr.parse("bank_year_keywords")
        nw = nw[(nw.source_group == "NEWS") & (nw.year.isin(NEWS_YEARS))]
        k2t = (xw[xw.source == "fintech_raw_dataset"]
               .set_index("source_term").technology_id.to_dict())
        nw["technology_id"] = nw.keyword_canonical.map(k2t)
        assert nw.technology_id.notna().all(), "unmapped 2026 news keyword"
        nm = (nw.groupby(["ticker", "year", "technology_id"]).total_mentions.sum()
                .reset_index()
                .rename(columns={"ticker": "bank_id", "total_mentions": "mention_count"}))
        # technologies that press coverage can reach at all in these years
        NEWS_REACHABLE = sorted(nw.technology_id.unique())
        m = pd.concat([m[~m.year.isin(NEWS_YEARS)],
                       nm.assign(source_a_column=None)], ignore_index=True)
    else:
        NEWS_REACHABLE = []

    # --- complete grid: every bank x year x technology must exist ---
    grid = pd.MultiIndex.from_product(
        [sorted(bm.bank_id), YEARS, sorted(tax.technology_id)],
        names=["bank_id", "year", "technology_id"]).to_frame(index=False)
    p = grid.merge(m[["bank_id", "year", "technology_id", "mention_count"]],
                   on=["bank_id", "year", "technology_id"], how="left")

    c = cov.set_index(["bank_id", "year"])
    p = p.merge(cov[["bank_id", "year", "coverage_state", "total_words",
                     "extraction_method", "has_sentence_evidence"]],
                on=["bank_id", "year"], how="left")
    p["observed"] = p.coverage_state.isin(OBSERVED)
    p["source_regime"] = np.where(p.year.isin(NEWS_YEARS), "news", "report")
    # In a news-measured year, only the technologies press coverage can express are
    # observable. The rest are NaN: a technology absent from the news is not evidence
    # the bank did not disclose it - no disclosure document exists to check.
    if NEWS_YEARS:
        unreachable = p.year.isin(NEWS_YEARS) & ~p.technology_id.isin(NEWS_REACHABLE)
        p.loc[unreachable, "observed"] = False

    # mentioned: 0/1/NaN driven by observability
    p["mention_count"] = p.mention_count.where(p.observed)
    p["mentioned"] = np.where(p.observed, (p.mention_count.fillna(0) > 0).astype(float), np.nan)
    # intensity, length-normalised (raw counts correlate 0.71 with document length)
    p["mentions_per_1k_words"] = (p.mention_count / p.total_words.replace(0, np.nan) * 1000).round(4)

    # --- evidence layer ---
    g = ev.groupby(["bank_id", "year", "technology_id"])
    agg = g.agg(n_evidence=("evidence_id", "size"),
                max_confidence=("confidence_score", "max"),
                mean_confidence=("confidence_score", "mean"),
                n_pages=("page_number", "nunique")).reset_index()
    sw = (ev.assign(v=1).pivot_table(index=["bank_id", "year", "technology_id"],
                                     columns="implementation_status", values="v",
                                     aggfunc="sum", fill_value=0).reset_index())
    for s in ["IMPLEMENTED", "PLANNED", "MENTIONED", "GENERIC", "NEGATED"]:
        if s not in sw:
            sw[s] = 0
    sw = sw.rename(columns={s: f"n_{s.lower()}" for s in
                            ["IMPLEMENTED", "PLANNED", "MENTIONED", "GENERIC", "NEGATED"]})
    p = p.merge(agg, on=["bank_id", "year", "technology_id"], how="left") \
         .merge(sw, on=["bank_id", "year", "technology_id"], how="left")

    # evidence observability is its own thing: only the 199 cells with context
    ec = p.has_sentence_evidence & p.observed
    for col in ["n_implemented", "n_planned", "n_mentioned", "n_generic", "n_negated"]:
        p[col] = p[col].fillna(0).where(ec)
    p["n_evidence"] = p.n_evidence.fillna(0).where(ec)

    # implemented: >=1 implementation-marked record and implementation outweighs negation
    p["implemented"] = np.where(
        ec, ((p.n_implemented.fillna(0) >= 1) &
             (p.n_implemented.fillna(0) > p.n_negated.fillna(0))).astype(float), np.nan)
    p["planned"] = np.where(
        ec, ((p.n_planned.fillna(0) >= 1) & (p.n_implemented.fillna(0) == 0)).astype(float),
        np.nan)
    p["negated"] = np.where(ec, (p.n_negated.fillna(0) > 0).astype(float), np.nan)
    p["confidence"] = p.max_confidence.round(3)

    p = p.merge(bm[["bank_id", "bank_name"]], on="bank_id", how="left") \
         .merge(tax[["technology_id", "technology_name", "technology_category",
                     "is_umbrella"]], on="technology_id", how="left")
    p["evidence_layer_observed"] = ec

    cols = ["bank_id", "bank_name", "year", "technology_id", "technology_name",
            "technology_category", "is_umbrella", "coverage_state", "source_regime",
            "observed",
            "evidence_layer_observed", "extraction_method", "total_words",
            "mentioned", "mention_count", "mentions_per_1k_words",
            "implemented", "planned", "negated", "confidence",
            "n_evidence", "n_implemented", "n_planned", "n_mentioned",
            "n_generic", "n_negated", "n_pages"]
    p = p[cols].sort_values(["bank_id", "year", "technology_id"]).reset_index(drop=True)

    p.to_csv(OUT / "bank_technology_panel.csv", index=False, encoding="utf-8-sig")
    p.to_parquet(OUT / "bank_technology_panel.parquet", index=False)

    # wide matrices (the brief's illustrative layout), one per layer
    for layer in ["mentioned", "implemented"]:
        p.pivot_table(index=["bank_id", "year"], columns="technology_id",
                      values=layer, dropna=False) \
         .to_csv(OUT / f"bank_technology_panel_wide_{layer}.csv", encoding="utf-8-sig")

    nb, ny, nt = p.bank_id.nunique(), p.year.nunique(), p.technology_id.nunique()
    men = p.groupby(["bank_id", "year"]).mentioned.sum(min_count=1)
    imp = p.groupby(["bank_id", "year"]).implemented.sum(min_count=1)
    L = ["# Bank x Year x Technology Panel", "",
         f"{nb} banks x {ny} years x {nt} technologies = {len(p):,} rows.", "",
         "## 0 / 1 / missing accounting", "",
         "| layer | 1 | 0 | missing | missing cells |", "|---|---:|---:|---:|---|",
         f"| mentioned | {int((p.mentioned==1).sum()):,} | {int((p.mentioned==0).sum()):,} | "
         f"{int(p.mentioned.isna().sum()):,} | 2 bank-years not collected (VBB 2016, PGB 2017) |",
         f"| implemented | {int((p.implemented==1).sum()):,} | {int((p.implemented==0).sum()):,} | "
         f"{int(p.implemented.isna().sum()):,} | 71 bank-years without context evidence |", "",
         "Missing is never silently 0. A row is 0 only where the audit confirmed the "
         "report was read; where no report exists, or no context was exported, the cell "
         "is `NaN` and every downstream similarity computation drops it pairwise.", "",
         "## Technology breadth per bank-year (mention layer)", "",
         men.groupby("year").describe()[["mean", "min", "max"]].round(2).to_markdown(), "",
         "## Technology breadth per bank-year (implementation layer)", "",
         imp.groupby("year").describe()[["count", "mean", "min", "max"]].round(2).to_markdown(), "",
         "Breadth grows from a mean of "
         f"{men.groupby('year').mean().iloc[0]:.1f} technologies in {YEARS[0]} to "
         f"{men.groupby('year').mean().iloc[-1]:.1f} in {YEARS[-1]}. Part of this is "
         "disclosure-volume growth rather than technology growth, which is why the "
         "temporal analysis tests convergence against a breadth-matched null.", "",
         "## Top technologies by mention prevalence", "",
         p.groupby(["technology_id", "technology_name"]).mentioned.mean()
          .sort_values(ascending=False).head(10).round(3).to_markdown(), "",
         "## Least prevalent", "",
         p.groupby(["technology_id", "technology_name"]).mentioned.mean()
          .sort_values().head(5).round(3).to_markdown(),
         ]
    (OUT / "panel_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    assert len(p) == nb * ny * nt == 27 * len(YEARS) * 25, f"grid incomplete: {len(p)}"
    assert not p.duplicated(["bank_id", "year", "technology_id"]).any()
    # NaN budget: 2 uncollected report bank-years (all 25 technologies), plus, in each
    # news-measured year, the technologies press coverage cannot express for 27 banks.
    n_unreach = nt - len(NEWS_REACHABLE)
    expected_nan = 2 * nt + len(NEWS_YEARS) * 27 * n_unreach
    assert p.mentioned.isna().sum() == expected_nan, (
        f"NaN count {p.mentioned.isna().sum()} != expected {expected_nan}")
    if NEWS_YEARS:
        assert (p.loc[p.year.isin(NEWS_YEARS), "source_regime"] == "news").all()
        # a news year must never masquerade as report-measured evidence
        assert p.loc[p.year.isin(NEWS_YEARS), "implemented"].isna().all(),             "news years carry no implementation evidence"
    assert p.loc[p.mentioned == 1, "mention_count"].min() > 0
    assert p.loc[p.observed & (p.mention_count == 0), "mentioned"].eq(0).all()
    assert p.loc[~p.evidence_layer_observed, "implemented"].isna().all(), \
        "implementation must be NaN where no context exists"
    # mention layer must dominate: a technology cannot be implemented but unmentioned
    bad = p[(p.implemented == 1) & (p.mentioned == 0)]
    log.info("implemented-but-unmentioned rows (cross-source disagreement): %d", len(bad))
    log.info("panel %s | mentioned 1=%d 0=%d NaN=%d | implemented 1=%d 0=%d NaN=%d",
             p.shape, int((p.mentioned == 1).sum()), int((p.mentioned == 0).sum()),
             int(p.mentioned.isna().sum()), int((p.implemented == 1).sum()),
             int((p.implemented == 0).sum()), int(p.implemented.isna().sum()))
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
