# Initial Data Assessment

**Project:** Mạng lưới kết nối ngân hàng Việt Nam dựa trên tương đồng ứng dụng FinTech trong BCTN/BCTC, 2016–2025.
**Date:** 2026-12-07. **Produced by:** manual probing + `src/01_data_audit.py`.
**Scope of this document:** what the data *actually is*, not what the brief assumed it was.

---

## 1. Headline finding: the corpus is not raw reports

The brief (PHẦN 3) specifies a PDF/DOCX extraction + OCR pipeline. **No PDF, DOCX or TXT
exists in `Data/`.** All 35 files are `.xlsx` (29) and `.csv` (6).

The raw PDFs were processed on a *different machine* and are not shipped. Provenance
columns prove this and are preserved as audit trail:

- `Nguon_Bao_Cao.File_PDF` → `D:\vn-bank-fintech-pdfs\pdfs\VCB\VCB_2016_BCTN.pdf`
- `documents_log.file_path` → `C:\Users\Lenovo\.gemini\antigravity\scratch\...\KLB_BCTN_2019.pdf`
- `Nguon_Bao_Cao.Link_Nguon` → public vietstock.vn URLs (re-downloadable in principle)

**Consequence:** Phase 3 as written (PDF text extraction, scanned-PDF detection, OCR,
header/footer removal, Unicode repair) **cannot be executed** — there is nothing to extract
from. What we have instead is the *output* of that stage, already at keyword/evidence level.
This is recorded as a reproducibility limitation, not silently worked around.

---

## 2. What the data actually contains

### 2.1 Primary sources (report-based — these drive the network)

| Source | Shape | Grain | Role |
|---|---|---|---|
| `bctt_vn_27banks_fintech_keywords_2016_2025.xlsx` → `Data_Raw` | 270 × 28 | bank × year | **Complete** 27×10 grid of mention counts for 25 technology categories |
| … → `Nguon_Bao_Cao` | 270 × 11 | bank × year | Document provenance: report type, pages, word count, TEXT vs OCR, status, source URL |
| … → `Tu_dien_Keyword` | 25 × 5 | category | The keyword dictionary actually used (VN + EN + case-sensitive abbreviations) |
| `keyword_hits_raw.csv` | 29,599 × 10 | **keyword hit** | Evidence layer: ticker, year, doc_type, doc_id, **page**, group, keyword, tier, matched_text, **±110-char context** |
| `fintech_raw_dataset.xlsx` → `bank_year_keywords` | 2,268 × 9 | bank × year × keyword | **Second, independent** extraction (9 categories, 33 canonical keywords), BCTN + news |
| … → `documents_log` | 2,170 × 12 | document | Per-document extraction status: `OK` 2125, `NEEDS_OCR` 44, hard error 1 |
| … → `detailed_mentions` | — | mention | Context snippets with source URL |

### 2.2 Auxiliary sources (triangulation only — different universe)

| Source | Shape | Note |
|---|---|---|
| `master_financial_statements_27_banks_standardized/*.xlsx` | 27 files | Balance sheet, P&L, NPL/CASA, ratios, validation sheet, 2016–2025. **Bank-level controls**, not FinTech text |
| `fintech_banks_raw_2016_2026.csv` | 2,189 × 11 | Google-News RSS FinTech mentions |
| `press_signals.csv` | 1,072 × 19 | Press mentions with fintech_domains/keywords/**vendors** |
| `jobs_cleaned.csv` | 592 × 35 | Job ads; `fintech_vendors` populated for only **30** rows (temenos 24, backbase 2, fico/nice 2, fis 1, smartpay 1) |
| `fintech_keyword_report.csv` | 1,193 × 5 | Aggregated press mention counts |
| `wayback_probe.csv` | 26 × 17 | Job-board archive coverage probe — a data-collection diagnostic, not research data |

All 35 files are readable; **zero unreadable files, zero byte-identical duplicates.**

---

## 3. Coverage: strong, and the four states are genuinely distinguishable

27 banks × 10 years = **270 cells**, all four brief-mandated states separated:

| State | Cells | Meaning |
|---|---:|---|
| `FINTECH_FOUND` | 264 | Report read, ≥1 FinTech keyword |
| `NO_FINTECH` | 2 | Report read in full (12.5k / 45k words), **zero** keywords → true structural 0 (PGB 2018, EIB 2022) |
| `DEGRADED` | 2 | Extracted but <5,000 words → OCR/partial failure (SGB 2016: 3,499w / 9pp; SGB 2017: 4,766w / 10pp) |
| `UNREADABLE` | 0 | — |
| `NO_REPORT` | 2 | Not collected (VBB 2016, PGB 2017) → **missing, not 0** |

Banks: all 27 appear in all three of keyword panel, financial statements, and documents log —
ticker↔name mapping is unambiguous (ABB=ABBANK … VPB=VPBank). No bank/year identification failures.

**This is the key feasibility result:** 97.8% of the panel is observed. Missingness is 4 cells,
concentrated in two small banks (SGB, PGB) plus VBB 2016 — small enough to handle by explicit
`NaN` coding and a robustness check, not imputation.

---

## 4. Data-quality problems found (all material, none fatal)

1. **OCR affects 26% of documents (70/270).** OCR'd reports average 27,297 words vs 57,956 for
   text-layer reports — a 2.1× gap. Mean keyword total 38.3 (OCR) vs 91.9 (TEXT). This is a
   *systematic* measurement bias correlated with bank size (small banks file image PDFs).
   → Mitigation: normalise per 1,000 words; `extraction_method` as a robustness covariate.

2. **Document length drives raw counts.** `corr(keyword_total, word_count) = 0.710`. After
   per-1,000-word normalisation it falls to **0.078**. Raw counts must not be used as intensity.
   → Binary presence (the brief's Jaccard primitive) is largely immune to this; weighted variants are not.

3. **The two independent extractions disagree substantially.**
   `corr(Data_Raw.Tong, keyword_hits count) = 0.498` (Spearman 0.563); totals 20,885 vs 29,599.
   They use different dictionaries (25 vs 40 vs 33 keywords) and `keyword_hits_raw` also covers
   sustainability reports. → This is an *opportunity*: cross-source agreement is a built-in
   construct-validity check, and the disagreement is itself a reportable robustness finding.

4. **The evidence layer covers only 199 of 270 cells (73.7%).** `keyword_hits_raw.csv` has
   page+context for 199 bank-years; the remaining 71 cells have counts in `Data_Raw` but no
   retrievable sentence. Of those 71, 67 have `Tong > 0` — so evidence *existed* but was not
   exported. → Network A (mention) can use all 270 cells; any implementation-status network
   built from context is restricted to 199 cells. **This is the main methodological constraint.**

5. **Ubiquity / saturation.** `Ngan_hang_so` appears in 89.6% of cells, `Chuyen_doi_so` 80%,
   `Internet_Banking` 78%. `IoT` appears in 3%, `Blockchain` 13%. Near-universal features inflate
   Jaccard similarity without discriminating; near-absent ones add noise.
   → Mandatory: IDF/weighted-Jaccard robustness arm, plus a prevalence-trimmed arm.

6. **Mechanical breadth growth.** Mean technologies mentioned per bank-year rises 5.1 (2016) →
   16.6 (2024). Rising density may therefore be partly a *disclosure-volume* artefact, not
   genuine strategic convergence. → Any convergence claim must be tested against a
   breadth-conditioned null (degree-preserving rewiring / breadth-matched bootstrap).

7. **2026 exists only in auxiliary sources** (news, jobs), never in report data.
   → Excluded from the report-based panel; flagged `partial_year` if used at all.

8. **`jobs_cleaned.csv` vendor data is too sparse for Network C.** 30 of 592 rows name a vendor,
   5 distinct vendors, concentrated in 2025–2026. Shared-vendor edges would rest on <10 bank
   pairs in two years. → Network C is **not** constructible as specified. Per the brief
   ("Không suy diễn từ việc hai ngân hàng cùng đề cập một công nghệ") we must not fake it.

---

## 5. Feasibility verdict

**The core research design is feasible, and in one respect better-supported than expected.**

| Brief phase | Verdict |
|---|---|
| P2 Data audit | ✅ Done. Complete inventory, 270-cell coverage matrix, 4 states separated |
| P3 Document extraction / OCR | ❌ **Impossible** — no source documents. Stage is inherited, documented as a limitation |
| P3 `processed_documents.parquet` (bank/year/page/section/paragraph) | ⚠️ Partial. `page` and ±220-char context exist for 29,599 hits. No `section`/`paragraph_id`, no full text |
| P4 Taxonomy | ✅ Buildable, and *grounded*: three existing dictionaries (25/40/33 terms) harmonised into one hierarchy, mapped to the brief's 10 groups |
| P4.1 Status classification (mention/planned/implemented/negated) | ⚠️ Feasible on 199/270 cells via context regex. Markers are present: implementation 25.3%, planned 9.0%, negation 8.7% of contexts |
| P4.2 `fintech_evidence.csv` with traceability | ✅ Full chain to ticker/year/doc_id/page |
| P4.3 Validation metrics | ⚠️ No ground truth exists. Per the brief we will **not publish precision/recall**; instead: manual stratified audit of a labelled sample + inter-source agreement (Cohen's κ between the two extractions) |
| P5 Panel | ✅ 27×10×K with explicit 0 / 1 / NaN |
| P6 Network A (mention) | ✅ 270 cells |
| P6 Network B (implementation) | ⚠️ 199 cells — coverage asymmetry must be reported, not hidden |
| P6 Network C (vendor co-use) | ❌ Not constructible (see 4.8) |
| P7–P11 Network analysis, temporal, robustness, viz, report | ✅ Fully feasible |

---

## 6. Risks ranked by threat to validity

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | **Construct validity**: disclosure ≠ adoption. A bank that writes about AI may not use it | **High** | Reframe the object of study explicitly as *disclosure similarity*; triangulate against press/jobs |
| R2 | Breadth inflation drives apparent convergence (4.6) | **High** | Breadth-matched null model; report normalised density |
| R3 | OCR bias correlated with bank size (4.1) | Medium-High | Per-1,000-word normalisation; OCR-excluded robustness arm |
| R4 | Ubiquitous keywords inflate Jaccard (4.5) | Medium-High | IDF-weighted Jaccard; prevalence-trimmed arm |
| R5 | Inherited extraction is unauditable — we cannot see the PDFs | Medium | Dual-source agreement (κ); every number traced to doc_id + page |
| R6 | Network B's 199-cell coverage differs from A's 270 | Medium | Report both; restrict A to the same 199 cells as a matched comparison |
| R7 | Threshold choice determines network structure | Medium | Weighted network as primary; top-k and percentile sweeps as sensitivity |
| R8 | No ground truth → no honest precision/recall | Medium | Hand-label a stratified sample; report metrics *only* on that sample, with its size stated |

---

## 7. Proposed pipeline (adapted to the real data)

```
01_data_audit.py          ✅ DONE  → inventory, bank_master, coverage(4 states), quality report
02_source_harmonisation.py        → replaces "document extraction". Unify the 3 extractions into
                                    one long evidence table; reconcile tickers/years; κ agreement
03_evidence_processing.py         → Unicode NFC, OCR-artefact repair, dedup of context windows
04_fintech_taxonomy.py            → harmonise 25+40+33 terms → hierarchy mapped to brief's 10 groups
05_fintech_extraction.py          → context classifier: IMPLEMENTED / PLANNED / GENERIC / NEGATED;
                                    rule-based + tier + confidence; → fintech_evidence.csv
06_panel_construction.py          → bank×year×tech, mentioned/implemented/planned/confidence,
                                    explicit 0 vs NaN from the coverage state
07_similarity.py                  → Jaccard (primary), IDF-weighted Jaccard, cosine on normalised
                                    intensity; per year
08_network_construction.py        → W_t, adjacency matrices 2016–2025, weighted + top-k + percentile
09_network_analysis.py            → centralities, density, clustering, components, Louvain modularity
10_temporal_analysis.py           → density/degree/community/centrality evolution + null models
11_robustness.py                  → the 8 brief checks + breadth-matched null + OCR arm + κ
12_visualization.py               → yearly networks, evolution, heatmaps, centrality ranks
run_pipeline.py                   → orchestrates 01→12, fixed seed 42
```

---

## 8. Decisions requiring the researcher (see `docs/open_questions.md`)

Three choices change the *nature* of the study and are not mine to make silently:

**Q1. Framing.** The data measures *what banks disclose*, not what they operate. Does the study
claim "FinTech disclosure similarity" (defensible, honest) or "FinTech adoption similarity"
(what the title implies, but unsupported by this corpus)?

**Q2. Network B.** Implementation status is derivable for 199/270 cells only, by context rules
with no ground truth. Options: (a) build it on 199 cells and report the asymmetry; (b) build it
on all 270 using `tier=core` keywords as an implementation proxy; (c) drop Network B.

**Q3. Network C.** Vendor evidence is 30 rows / 5 vendors / 2 years. Options: (a) drop it;
(b) build a descriptive, explicitly-underpowered version and refuse to analyse it statistically.

My recommendation: Q1 → disclosure framing with adoption as a discussed-but-unverified construct;
Q2 → (a) with (b) as a robustness arm; Q3 → (a) drop, documented in Limitations.
