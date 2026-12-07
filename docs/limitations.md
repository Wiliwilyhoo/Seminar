# Limitations

Ordered by how much each constrains interpretation of the results.

---

## 1. The study measures disclosure, not adoption (construct validity)

**The limitation.** Every edge is built from text in annual and sustainability reports. A
bank that writes extensively about AI and a bank that operates AI systems are
indistinguishable in this corpus. Disclosure is shaped by investor-relations capacity,
reporting standards, report length and house style as well as by technology.

**Why it cannot be fixed with these data.** There is no operational, procurement, systems
or contract data at scale. The auxiliary press (1,072 rows) and job-ad (592 rows) files
offer only weak triangulation and cover a different universe (including 2026, which the
report data does not).

**How it is handled.** The framing is explicitly *disclosure similarity*
(`docs/decisions.md` Q1). Titles, abstracts and findings must say "FinTech as disclosed in
reports". Any sentence in the final paper claiming adoption similarity would be
unsupported.

## 2. Rising similarity is confounded with rising disclosure volume

**The limitation.** Mean disclosure breadth grows from 5.1 to 16.6 of 25 technologies per
bank-year. Two banks each mentioning 20 of 25 technologies cannot have a low Jaccard, so
measured similarity **must** rise as reports get more comprehensive, with or without any
strategic convergence.

**How it is handled.** The breadth-matched null model (Step 8) holds every bank's breadth
and every technology's prevalence fixed and re-randomises only which technologies each
bank mentions. The convergence claim rests on *excess over the null*, never on the raw
trend. Robustness checks R5 and R8 attack the same confound from different directions.

**Residual risk.** The null controls for breadth and prevalence but not for *shared
external shocks* — a State Bank of Vietnam directive or a new reporting standard can make
all banks disclose the same technologies in the same year. Such co-movement is
indistinguishable here from voluntary convergence.

## 3. No access to the source documents (reproducibility)

**The limitation.** `Data/` contains no PDFs. The corpus is the output of an extraction run
performed elsewhere (`D:\vn-bank-fintech-pdfs\…`, `C:\Users\Lenovo\.gemini\…`). The
extraction code, its dictionary application and its page-mapping cannot be inspected,
re-run or corrected. The brief's Phase 3 (PDF extraction, scanned-PDF detection, OCR,
header/footer removal) is therefore not executable.

**How it is handled.** Everything downstream of the extraction is fully reproducible from
`Data/` with a fixed seed. Provenance columns (`File_PDF`, `Link_Nguon`, `doc_id`, `page`)
are preserved on every evidence record, so each number can be traced back to a document
and page even though the document itself is absent. `Link_Nguon` holds public vietstock.vn
URLs, so re-acquisition is possible in principle.

**Residual risk.** Any systematic error in the inherited extraction propagates into every
result and cannot be detected from within this project. The 0.498 correlation between the
two independent extractions suggests such error is non-trivial.

## 4. The two extractions disagree substantially

**The limitation.** `corr(Data_Raw.Tong, keyword_hits count) = 0.498` (Spearman 0.563);
totals 20,885 vs 29,599. In the panel, 78 bank-year-technology rows are
`implemented=1` while `mentioned=0` — source B found implementation evidence where source
A's narrower 25-term dictionary found nothing.

**Cause.** Different dictionaries (25 / 40 / 33 terms), and `keyword_hits_raw` additionally
covers sustainability reports.

**How it is handled.** Reported as a construct-validity finding rather than averaged away.
Source A defines the panel axis (it alone covers all 270 cells); source B supplies
evidence. The disagreement is one reason Networks A and B are reported separately rather
than merged.

## 5. OCR bias is correlated with bank size

**The limitation.** 70 of 270 documents (26%) were OCR'd. They average **27,297 words**
against **57,956** for text-layer documents, and 38.3 vs 91.9 keyword mentions. Smaller
banks file image PDFs more often, so measurement error is **systematic**, not random: it
suppresses measured disclosure precisely for smaller banks.

**How it is handled.** `extraction_method` is carried on every panel row; the
length-normalised intensity variable exists; robustness check R7 drops all 70 OCR
bank-years and re-estimates the trend. Two bank-years (SGB 2016–17) are flagged `DEGRADED`
rather than treated as clean.

**Residual risk.** Binary presence is less length-sensitive than counts but not immune: a
technology mentioned once in a truncated OCR document may be missed entirely.

## 6. Coverage asymmetry between the mention and implementation layers

**The limitation.** The mention layer covers all 270 bank-years; the implementation layer
covers only the **199** with retrievable sentence context. Of the 71 excluded cells, 67
have non-zero counts in `Data_Raw` — evidence existed but was not exported.

**How it is handled.** `A_matched199` restricts the mention network to exactly Network B's
cells, so A-vs-B differences reflect the construct rather than the sample. The 71 cells are
`NaN` for implementation, never 0. Network B's thinner coverage is stated wherever it is
reported.

## 7. The implementation-status classifier has no ground truth

**The limitation.** Status labels come from hand-written regex rules over ±110-character
context windows. No labelled gold standard exists for Vietnamese bank FinTech disclosure,
so the classifier's precision and recall are **unknown**.

**How it is handled.** Per the brief, **no precision, recall or F1 is published.** What is
reported instead: a stratified sample for manual audit, full rule transparency
(`rules_fired` on every record), inter-source agreement as an external check, and four
behavioural assertions locking known-hard cases. See
`docs/fintech_extraction_validation.md`.

**Known weakness.** A ±110-character window often omits the sentence subject, so a
technology described in a market-overview passage can read as the bank's own. The `GENERIC`
class catches the clearest instances (awards, tables of contents, appointments) but cannot
catch all.

## 8. Short context windows limit semantic analysis

**The limitation.** Context is a fixed ±110-character window, not a sentence, paragraph or
section. There is no `section`, no `paragraph_id`, no heading, and no full document text.

**Consequence.** The brief's `processed_documents.parquet` (bank/year/page/section/
paragraph/text) cannot be produced as specified; section-based segmentation, embedding-based
semantic similarity over full passages, and topic modelling are all unavailable. Case B of
the brief's taxonomy (same meaning, different wording) is handled only by the dictionary's
built-in synonym lists, not by semantic matching.

## 9. Network C (technology co-use / shared vendor) was not constructed

**The limitation.** Vendor evidence is **30 of 592** job-ad rows naming **5 vendors**
(temenos 24, backbase 2, fico;nice actimize 2, temenos;fis 1, smartpay 1), concentrated in
**2025–2026**. `press_signals.csv`'s vendor column is largely null. Shared-vendor edges
would rest on fewer than 10 bank pairs in two years.

**Why nothing was built anyway.** The brief explicitly forbids inferring co-use from
co-mention ("Không suy diễn từ việc hai ngân hàng cùng đề cập một công nghệ"). Building a
descriptive network from 5 vendors would invite exactly that misreading.

**What would be needed.** Procurement and tender disclosures, vendor press releases,
core-banking vendor registries (e.g. Temenos/Oracle/Infosys client lists), or IT-spend
footnotes in the financial statements. Researcher-approved (Q3).

## 10. Smaller limitations

- **2026 is measured with a different instrument.** See §11 below — it is now the single
  most important caveat when reading any 2026 number.
- **Louvain community ids are arbitrary labels** and not comparable across years;
  persistence is therefore measured by membership-set Jaccard, not by id matching.
- **Binary density saturates** near 1.0 in Network A, making unweighted density, average
  degree and degree assortativity uninformative; weighted density carries the cohesion
  signal. Assortativity is NaN in complete-graph years by construction.
- **Weighted closeness is not bounded by 1** (distances d = 1 − w are below 1), so it is
  comparable within a year only.
- **27 banks are treated as the population**, not a sample; no sampling inference is drawn,
  and p-values from the trend tests describe within-population temporal pattern only.
- **Financial-statement data is unused** in the network. It is available for bank-level
  controls (size, CASA, NPL, ratios) should the analysis be extended to explain similarity.
- **Umbrella terms retained.** `T23 Fintech` and `T25 Chuyển đổi số` are rhetoric rather
  than specific technologies; they are kept (deleting them would be a silent judgement) but
  flagged, and robustness check R5 re-runs everything without them.

---

## 11. 2026 rests on press coverage, not bank disclosure

**The limitation.** Annual reports for fiscal 2026 publish in 2027, so **none exists
today**: `documents_log` holds **0 annual reports and 1,073 news items** for 2026. The year
is included in the main panel by explicit researcher decision (`docs/decisions.md` Q4), and
every 2026 cell is measured from Google-News coverage instead of from the bank's own
reporting.

**Why this is a change of instrument, not a weaker version of the same one.** At 2025, both
instruments observe the same 19 banks, so they can be compared directly:

| | news-measured | report-measured |
|---|---:|---:|
| mean technologies per bank | 3.68 | 18.21 |
| ratio | 0.20 | 1.00 |
| Spearman rank correlation between the two | **−0.106** | |

The near-zero, slightly negative rank correlation is the decisive number. If press coverage
were simply a sparser view of the same thing, it would rank banks similarly and merely
report fewer technologies. It does not. A bank's press volume tracks **media attention** —
SHB appears 101 times in 2026 and SGB once — which is a different construct from what a
bank chooses to disclose about itself.

**What this means for reading the results.**

- 2026's weighted density is **0.273** against 2025's **0.538**. This drop is the
  instrument changing, **not** banks becoming less similar. Mean breadth falls from 15.30
  to 4.11 technologies per bank-year for the same reason.
- Only **17 of 25** technologies are expressible from 2026 press coverage. The remaining 8
  are coded `NaN`, never 0 — absence from the news is not evidence a bank did not disclose
  something, because there is no disclosure document to check.
- **2026 carries no implementation evidence at all** (`implemented` is `NaN` for every 2026
  cell): the context classifier operates on report text, which does not exist for 2026.
- Two banks (MBB, SSB) have no 2026 news rows mapping onto the taxonomy.

**How it is handled.** A sixth coverage state `NEWS_ONLY` keeps these cells distinct from
the five report-based states; a `source_regime` column is carried on every downstream file;
and robustness check **R9** reports the headline trend three ways — with 2026 included,
with it excluded, and with the technology set held fixed across the break — so a reader can
see exactly what the inclusion does.

**The honest summary.** Any comparison *between* 2026 and earlier years confounds the
instrument with the phenomenon. 2026 is best read as a separate, press-based observation
that happens to sit in the same table, not as the next point in a continuous series.
