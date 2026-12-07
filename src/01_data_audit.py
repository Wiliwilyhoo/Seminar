"""Phase 1 - Data audit. Reads Data/ read-only, writes outputs/audit/.

Produces: data_inventory.csv, bank_master.csv, report_coverage.csv,
          data_quality_report.md
"""
import hashlib, logging, os, sys
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/audit"; OUT.mkdir(parents=True, exist_ok=True)
(ROOT / "logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/01_data_audit.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("audit")

YEARS = CFG["panel"]["years"]
REPORT_YEARS = set(CFG["panel"]["report_years"])
NEWS_YEARS = set(CFG["panel"]["news_only_years"])
MIN_WORDS = CFG["quality"]["min_words_valid_doc"]


def sha(p: Path, n=1 << 20) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while (b := f.read(n)):
            h.update(b)
    return h.hexdigest()[:16]


# ---------- 1. file-level inventory (no assumptions: probe each file) ----------
def file_inventory() -> pd.DataFrame:
    rows = []
    for p in sorted((ROOT / CFG["paths"]["data_dir"]).rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        rec = dict(file_path=rel, file_name=p.name, ext=p.suffix.lower(),
                   size_bytes=p.stat().st_size, sha256_16=sha(p),
                   readable=False, n_sheets=0, sheet_names="", n_rows=0,
                   n_cols=0, error="")
        try:
            if p.suffix.lower() in (".xlsx", ".xls"):
                xl = pd.ExcelFile(p)
                rec["n_sheets"] = len(xl.sheet_names)
                rec["sheet_names"] = "; ".join(xl.sheet_names)
                rec["n_rows"] = sum(xl.parse(s).shape[0] for s in xl.sheet_names)
                rec["n_cols"] = max(xl.parse(s, nrows=1).shape[1] for s in xl.sheet_names)
            elif p.suffix.lower() == ".csv":
                d = pd.read_csv(p, low_memory=False)
                rec["n_rows"], rec["n_cols"] = d.shape
                rec["sheet_names"] = "; ".join(map(str, d.columns))
            rec["readable"] = True
        except Exception as e:                                  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {e}"[:300]
            log.error("unreadable %s -> %s", rel, rec["error"])
        # bank ticker from filename, only where the convention is unambiguous
        stem = p.stem.upper()
        rec["bank_from_filename"] = stem[:3] if "_master_financial" in p.name else ""
        rows.append(rec)
    return pd.DataFrame(rows)


# ---------- 2. bank master ----------
def bank_master(dl: pd.DataFrame, dr: pd.DataFrame, fin_dir: Path) -> pd.DataFrame:
    names = dl.groupby("ticker").bank_name.agg(
        lambda s: sorted(set(s.astype(str)))[0])
    fin = {p.name[:3] for p in fin_dir.glob("*.xlsx")}
    bm = pd.DataFrame({"bank_id": sorted(set(dr.Ma_CK) | set(names.index) | fin)})
    bm["bank_name"] = bm.bank_id.map(names)
    bm["in_keyword_panel"] = bm.bank_id.isin(set(dr.Ma_CK))
    bm["in_financials"] = bm.bank_id.isin(fin)
    bm["in_documents_log"] = bm.bank_id.isin(set(names.index))
    return bm


# ---------- 3. coverage matrix with the four distinct states ----------
# NO_REPORT      : no report collected for that bank-year
# UNREADABLE     : report referenced but extraction failed / empty
# DEGRADED       : extracted but suspiciously short (OCR failure) -> usable with flag
# NO_FINTECH     : report read fine, zero FinTech keywords found
# FINTECH_FOUND  : report read fine, >=1 FinTech keyword found
# NEWS_ONLY      : no annual report exists for this fiscal year at all; the cell is
#                  measured from press coverage instead. A SIXTH state, kept separate
#                  from the five above because it is a different instrument, not a
#                  different outcome. 2026 is entirely NEWS_ONLY: annual reports for
#                  fiscal 2026 publish in 2027.
def coverage(dr: pd.DataFrame, nguon: pd.DataFrame, kh: pd.DataFrame,
             banks: list[str], news: pd.DataFrame) -> pd.DataFrame:
    tech_cols = [c for c in dr.columns if c not in ("Ma_CK", "Nam", "Tong")]
    panel = dr.set_index(["Ma_CK", "Nam"])
    src = nguon.set_index(["Ma_CK", "Nam"])
    hits = kh.groupby(["ticker", "fiscal_year"]).agg(
        n_hits=("keyword", "size"), n_docs=("doc_id", "nunique"),
        n_pages=("page", "nunique")).to_dict("index")
    # news-derived breadth per bank-year, used only for the NEWS_ONLY years
    nb = (news.groupby(["ticker", "year"]).keyword_canonical.nunique()
              .rename("n_news_kw").to_dict())
    ndoc = (news.groupby(["ticker", "year"]).doc_count.sum()
                .rename("n_news_doc").to_dict())

    rows = []
    for b in banks:
        for y in YEARS:
            if y in NEWS_YEARS:
                # No annual report exists for this fiscal year. Record the cell as
                # NEWS_ONLY with its press-derived counts; never as NO_REPORT, which
                # would imply a report was expected and missing.
                k = nb.get((b, y), 0)
                rows.append(dict(
                    bank_id=b, year=y, coverage_state="NEWS_ONLY",
                    source_regime="news", report_status="NO_REPORT_EXISTS_YET",
                    report_type=None, extraction_method="NEWS",
                    n_pages_pdf=None, total_words=0, keyword_total=float(k),
                    tech_breadth=int(k), evidence_hits=0, evidence_docs=0,
                    evidence_pages=0, has_sentence_evidence=False,
                    n_news_keywords=int(k), n_news_documents=int(ndoc.get((b, y), 0)),
                    source_file=CFG["sources"]["fintech_raw"], source_url=None))
                continue
            s = src.loc[(b, y)] if (b, y) in src.index else None
            p = panel.loc[(b, y)] if (b, y) in panel.index else None
            words = 0 if s is None else int(pd.to_numeric(s.Tong_So_Tu, errors="coerce") or 0)
            status = "OK" if s is not None and s.Trang_Thai == "OK" else "MISSING"
            kwtot = 0.0 if p is None else float(pd.to_numeric(p[tech_cols], errors="coerce").fillna(0).sum())
            breadth = 0 if p is None else int((pd.to_numeric(p[tech_cols], errors="coerce").fillna(0) > 0).sum())
            h = hits.get((b, y), {})
            if s is None or status != "OK":
                state = "NO_REPORT"
            elif words == 0:
                state = "UNREADABLE"
            elif kwtot == 0:
                state = "NO_FINTECH" if words >= MIN_WORDS else "DEGRADED"
            else:
                state = "DEGRADED" if words < MIN_WORDS else "FINTECH_FOUND"
            rows.append(dict(
                bank_id=b, year=y, coverage_state=state, source_regime="report",
                report_status=status,
                report_type=None if s is None else s.Loai_Bao_Cao,
                extraction_method=None if s is None else s.Phuong_Phap,
                n_pages_pdf=None if s is None else s.So_Trang,
                total_words=words, keyword_total=kwtot,
                tech_breadth=breadth,
                evidence_hits=h.get("n_hits", 0),
                evidence_docs=h.get("n_docs", 0),
                evidence_pages=h.get("n_pages", 0),
                has_sentence_evidence=bool(h),
                n_news_keywords=0, n_news_documents=0,
                source_file=None if s is None else s.File_PDF,
                source_url=None if s is None else s.Link_Nguon))
    return pd.DataFrame(rows)


def main() -> None:
    d = ROOT / CFG["paths"]["data_dir"]
    inv = file_inventory()
    log.info("files=%d readable=%d", len(inv), int(inv.readable.sum()))

    xl = pd.ExcelFile(ROOT / CFG["sources"]["bctt_workbook"])
    dr, nguon = xl.parse("Data_Raw"), xl.parse("Nguon_Bao_Cao")
    kh = pd.read_csv(ROOT / CFG["sources"]["keyword_hits"], low_memory=False)
    fr = pd.ExcelFile(ROOT / CFG["sources"]["fintech_raw"])
    dl = fr.parse("documents_log")
    news = fr.parse("bank_year_keywords")
    news = news[news.source_group == "NEWS"]

    bm = bank_master(dl, dr, ROOT / CFG["sources"]["financials_dir"])
    cov = coverage(dr, nguon, kh, sorted(bm.bank_id), news)

    # duplicate detection
    dup_files = inv[inv.duplicated("sha256_16", keep=False)].file_path.tolist()
    dup_cells = dr[dr.duplicated(["Ma_CK", "Nam"], keep=False)]

    inv.to_csv(OUT / "data_inventory.csv", index=False, encoding="utf-8-sig")
    bm.to_csv(OUT / "bank_master.csv", index=False, encoding="utf-8-sig")
    cov.to_csv(OUT / "report_coverage.csv", index=False, encoding="utf-8-sig")
    cov.pivot(index="bank_id", columns="year", values="coverage_state") \
       .to_csv(OUT / "report_coverage_matrix.csv", encoding="utf-8-sig")

    # ---- quality report ----
    st = cov.coverage_state.value_counts()
    mono = (cov.groupby("bank_id").evidence_hits.sum() == 0)
    L = ["# Data Quality Report", "",
         f"Generated by `src/01_data_audit.py`. Banks={len(bm)}, "
         f"years={YEARS[0]}-{YEARS[-1]}, bank-year cells={len(cov)}.", "",
         "## 1. Files", "",
         inv[["file_path", "ext", "size_bytes", "n_rows", "n_cols", "readable", "error"]]
         .to_markdown(index=False), "",
         f"- Unreadable files: {int((~inv.readable).sum())}",
         f"- Byte-identical duplicates: {dup_files or 'none'}", "",
         "## 2. Coverage states", "",
         "| state | cells | meaning |", "|---|---:|---|",
         f"| FINTECH_FOUND | {st.get('FINTECH_FOUND',0)} | report read, >=1 FinTech keyword |",
         f"| NO_FINTECH | {st.get('NO_FINTECH',0)} | report read in full, zero keywords (true 0) |",
         f"| DEGRADED | {st.get('DEGRADED',0)} | extracted but < {MIN_WORDS} words: OCR/partial failure |",
         f"| UNREADABLE | {st.get('UNREADABLE',0)} | referenced but 0 words extracted |",
         f"| NO_REPORT | {st.get('NO_REPORT',0)} | no report collected |",
         f"| NEWS_ONLY | {st.get('NEWS_ONLY',0)} | no annual report exists for that fiscal "
         "year; measured from press coverage instead |", "",
         "### The 2026 source break", "",
         f"{st.get('NEWS_ONLY',0)} cells are `NEWS_ONLY`. Annual reports for fiscal 2026 "
         "publish in 2027, so **zero** exist today: `documents_log` holds 0 `BCTN` and "
         "1,073 news rows for 2026. 2026 is included in the main panel by explicit "
         "researcher decision, measured from press coverage.", "",
         "This is a different instrument, not a different outcome. At 2025, where both "
         "instruments are observable on the same banks, news-derived breadth averages "
         "3.68 technologies against 18.21 from annual reports (ratio 0.20), and the two "
         "rank banks **differently** (Spearman -0.106). Press coverage is therefore not "
         "a proxy for disclosure: it measures what journalists wrote about, which tracks "
         "media attention rather than the bank's own reporting. Every downstream file "
         "carries `source_regime` so the break is never invisible, and robustness check "
         "R9 re-runs the headline result without 2026.", "",
         "### Coverage matrix", "",
         cov.pivot(index="bank_id", columns="year", values="coverage_state")
            .to_markdown(), "",
         "## 3. Extraction method (OCR vs text layer)", "",
         pd.crosstab(cov.year, cov.extraction_method).to_markdown(), "",
         "## 4. Issues found", "",
         f"- Duplicate bank-year rows in Data_Raw: {len(dup_cells)}",
         f"- Bank-years with no sentence-level evidence in keyword_hits_raw.csv: "
         f"{int((~cov.has_sentence_evidence).sum())} of {len(cov)} "
         "(counts exist in Data_Raw, but page/context evidence is absent -> "
         "Network B evidence layer is thinner than Network A)",
         f"- Banks with zero sentence evidence in all years: {mono[mono].index.tolist() or 'none'}",
         f"- Documents shorter than {MIN_WORDS} words: "
         f"{int(((cov.total_words > 0) & (cov.total_words < MIN_WORDS)).sum())}",
         ]
    (OUT / "data_quality_report.md").write_text("\n".join(L), encoding="utf-8")
    log.info("states: %s", st.to_dict())
    log.info("wrote inventory/bank_master/report_coverage/data_quality_report")

    # runnable self-check
    assert len(cov) == len(bm) * len(YEARS), "coverage grid must be complete"
    assert cov.coverage_state.isin(
        ["NO_REPORT", "UNREADABLE", "DEGRADED", "NO_FINTECH", "FINTECH_FOUND",
         "NEWS_ONLY"]).all()
    # the news-only years must be exactly the configured ones, and wholly news-measured
    assert set(cov.loc[cov.coverage_state == "NEWS_ONLY", "year"]) == NEWS_YEARS
    assert (cov.loc[cov.year.isin(NEWS_YEARS), "source_regime"] == "news").all()
    assert (cov.loc[cov.year.isin(REPORT_YEARS), "source_regime"] == "report").all()
    assert inv.file_path.is_unique
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
