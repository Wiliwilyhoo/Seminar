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

- **2026 is absent from report data.** It exists only in news and job-ad sources, so it is
  excluded entirely rather than reported as a partial year.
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
