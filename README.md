# Vietnamese Bank FinTech Disclosure-Similarity Network, 2016–2025

A reproducible empirical study constructing yearly networks of 27 Vietnamese commercial
banks, 2016–2025, where an edge measures how similar two banks are in the FinTech
technologies their annual reports **disclose**.

> **Reports and news are kept apart.** The main results use bank reports for 2016–2025. No
> fiscal-2026 report has been published yet, so 2026 is covered only by a news supplement
> (notebook 09b, `outputs/news_2026/`) that enters no main result.

> **What this study measures.** The corpus is report text. An edge therefore measures
> *disclosure* similarity, not verified technology adoption. A bank with a strong
> investor-relations function is indistinguishable here from one with strong engineering.
> This framing is deliberate and researcher-approved (`docs/PROJECT_REPORT.md`); every finding is
> worded accordingly.

## Quick start

The pipeline is **14 Jupyter notebooks**, run in numeric order, plus one supplement (09b).

```bash
pip install -r requirements.txt
jupyter lab
```

Open the notebooks in `notebooks/` and use **Run > Run All Cells** in this order:
01 to 09, then 09b, then 10 to 14. Notebook 12 needs the output of 09b. The full run takes
about 2 minutes; notebook 13 is the longest at under a minute. To redo part of the work, start
from the notebook you changed and run the ones after it.

The null models (phases 06, 08 and 13) were the slow part at ~21 minutes combined. They now
use the vectorised curveball move, which samples the same null distribution - checked on
2020 against the previous cell-swap form: KS two-sample D = 0.058, p = 0.99, z +1.50 vs
+1.58 - at about 170x the speed.

**To change the technology axis or the dictionary, edit `configs/`, not a notebook:**

```bash
configs/taxonomy_axis.csv       add, drop or disable a technology; every row cites its source
configs/keyword_overrides.csv   add or drop a term; source_citation is required
configs/config.yaml             threshold: block - alphas for the null-derived edge cutoff
```

Re-run from phase 02 afterwards. Nothing hardcodes the technology count; the quality gates
fail loudly on an inconsistency rather than emitting a wrong number quietly.

Each notebook reads the previous one's files from `outputs/`, so a phase also runs on its
own once its inputs exist. `nbtools.find_root()` walks upward for `configs/config.yaml`,
so notebooks run from `notebooks/` or from the project root with no path editing.
Seed 42 throughout. **`Data/` is never written to.**

## What the pipeline does

| Phase | Notebook | Produces |
|---|---|---|
| 00 | `00_keyword_extraction.ipynb` | **Run only when a PDF or the counting rule changes:** rebuilt PDF keyword counter, its test against 43 existing reports, and the values of the 10 replacement annual reports (`Data/annual_report_replacements/`). The PDFs (about 120 MB) are not in the repo; the notebook downloads any that are missing into `downloads/` |
| 01 | `01_data_audit.ipynb` | File inventory, bank master, coverage matrix (270 report cells + 27 news-only) with 6 distinct states, quality report |
| 02 | `02_fintech_taxonomy.ipynb` | 25 technologies in 11 categories, harmonised from the **three** dictionaries already in the corpus, with a full crosswalk |
| 03 | `03_fintech_extraction.ipynb` | 23,792 evidence records classified IMPLEMENTED / PLANNED / MENTIONED / GENERIC / NEGATED, each traceable to document + page |
| 04 | `04_panel_construction.ipynb` | Bank × Year × Technology panel (6,750 rows) with **explicit 0 / 1 / missing** |
| 05 | `05_similarity.ipynb` | Jaccard (primary) + IDF-Jaccard, cosine, weighted Jaccard, per year |
| 06 | `06_network_construction.ipynb` | Weighted W_t for 2016–2025, three networks, 510-row threshold grid |
| 07 | `07_network_analysis.ipynb` | Centralities, cohesion, Louvain communities |
| 08 | `08_temporal_analysis.ipynb` | Trends + **breadth-matched null model** (the inferential core) |
| 09 | `09_robustness.ipynb` | The brief's 8 checks plus R10 (dictionary provenance), 39 specifications |
| 09b | `09b_news_2026_supplement.ipynb` | **Supplement:** 2026 seen through news, separate from the main results; includes R9 |
| 10 | `10_visualization.ipynb` | 10 publication figures |
| 11 | `11_validation_metrics.ipynb` | Stratified 300-record sample; **refuses to score until labelled**. Now labelled (by AI, not a human - see caveat below) and scored on three nested populations: accuracy 0.363 / kappa 0.185 on the 256 excerpts still in the corpus, 0.474 / 0.294 on the 154 where a status rule actually fired |
| 12 | `12_research_report.ipynb` | Verifies the headline numbers in `docs/research_report_source.md` against the result files |
| 13 | `13_method_comparison.ipynb` | Re-measures the same object with **two taxonomy-free models** (TF-IDF cosine, NMF topic mixture) against Jaccard, each with its own null; rarefies every document to a common token budget first |
| 14 | `14_dashboard_data.ipynb` | Per-bank source register (every document + its URL) and the dashboard itself |

## Dashboard

Open `outputs/dashboard/bank_explorer_standalone.html` in a browser. It is one self-contained
file, so it can be sent as is.

- **Banks:** pick a bank, then a year, to see that year's report (type, pages, words, source
  link), the technologies it mentions and a passage with its page number where one exists
  (199 of 268 reports).
- **Methods:** pick one of seven similarity methods, a bank and a year. The top part shows that
  year's result; the part below covers all ten years. It displays saved results and does not
  re-run any model. A chance test exists for Jaccard, TF-IDF and NMF only.

## Key design decisions

**Three extractions exist in the corpus and disagree** (`corr = 0.749`). The one with
complete 270-cell coverage defines the technology axis; the one with page-level context
supplies evidence; the third serves as an external check. The disagreement is reported as a
construct-validity finding, not averaged away.

**Missing is never 0.** A panel cell is 0 only where the audit confirms the report was read
in full. Bank-years with no collected report are `NaN` and drop out pairwise.

**Jaccard is primary on substantive grounds**, not just because the brief says so: the
panel primitive is presence/absence; Jaccard ignores joint absences (two banks both omitting
IoT share no strategy); and it is invariant to document length — the corpus's largest
artefact (raw counts correlate 0.75 with report length, 0.14 after normalisation).

**No threshold is treated as the result.** The weighted network is primary and uses none;
17 binarisation schemes are reported as a sensitivity band, each with its failure mode named.

**A null model, not a trend line, carries the convergence claim.** Mean disclosure breadth
grows from 5.3 of 25 technologies per bank in 2016 to a peak of 16.8 in 2024 (15.9 in 2025), so similarity *must* rise
mechanically. 200 curveball randomisations per year hold each bank's breadth **and** each
technology's prevalence fixed, re-randomising only which technologies each bank mentions.
Convergence is claimed only from *excess over this null*.

**Accuracy metrics rest on AI labels, not human ground truth.** No human-coded ground truth
exists for Vietnamese FinTech implementation status. The 300-record stratified sample was
labelled blind by an AI at the author's request (`label_source` records this), so the
resulting accuracy of 0.363 and kappa of 0.185 are **self-grading, not independent
validation**. The headline is scored on the 256 of 300 sampled excerpts that survive the
phase-00 report replacement; the full 300 give 0.347 / 0.172.

`MENTIONED` is not a predicted class but the extractor's abstention bucket (all 15,314 such
records have `rules_fired = none`), so scoring it as a class blends decisions with
abstentions. On the 154 records where a rule did fire, accuracy is 0.474 and kappa 0.294;
and of the 102 scored abstentions, 59 carry a real status. The binding defect is therefore
rule **coverage** - no rule fires on 64% of the corpus - not misclassification. `NEGATED` is
wrong on all 17 predictions. Both failures are localised in `docs/PROJECT_REPORT.md`
Appendix B. The network results are unaffected - the binary panel ignores implementation
status.

**Network C (shared-vendor co-use) was not built.** Vendor evidence is 30 of 592 job-ad rows
naming 5 vendors in 2025–26. The brief forbids inferring co-use from co-mention, so nothing
was fabricated. See `docs/PROJECT_REPORT.md` §6.4.

## Repository layout

```
Data/                             read-only inputs (29 xlsx, 6 csv)
configs/
  config.yaml                     paths, years, seed, and the derived-threshold settings
  taxonomy_axis.csv               the technology axis: provenance + citation per row,
                                  `enabled` flag; edit to add, drop or re-band a technology
  keyword_overrides.csv           terms added to / dropped from the dictionary; every row
                                  must carry a source_citation or the build refuses
notebooks/                        the pipeline: 01..14 *.ipynb, plus 09b (news supplement)
  nbtools.py                      shared bootstrap (root discovery, logging, check())
  dashboard_template.html         page layout that notebook 14 fills with data; edit this one
outputs/
  audit/        inventory, bank_master, report_coverage, data_quality_report
  fintech/      taxonomy, crosswalk, fintech_evidence, validation_sample + metrics
  panel/        bank_technology_panel.{csv,parquet}, wide matrices
  networks/     similarity_long, adjacency/, network_edges, threshold_grid
  metrics/      node_metrics, network_metrics, communities, temporal_*
  robustness/   robustness_results, leave_one_tech_out
  report_replacement/  test of the keyword counter and before/after comparison (phase 00)
  news_2026/    news supplement for 2026 (phase 09b), not part of the main results
  method_comparison/  three measurement models vs their own nulls (phase 13)
  dashboard/    bank_source_register, bank_source_summary, dashboard_data.json,
                bank_explorer_standalone.html (open in a browser)
  visualizations/  F01..F10 png  (gitignored, regenerated by notebook 10)
docs/
  PROJECT_REPORT.md               ★ THE document: architecture, flow, findings,
                                    limitations, keyword appendix, validation appendix
  HUONG_DAN_VA_PHAN_TICH.md       ★ operator + analyst guide (VI): how to run the
                                    pipeline and dashboard, pipeline walkthrough from
                                    PDF to conclusion, business insight, next steps
  THU_THAP_VA_XU_LY_DU_LIEU.md    data collection and processing (VI): sources, scraping
                                    tools, cleaning, from raw data to the network
  HOI_DAP_BAO_VE.md               defence questions and answers (VI)
  research_report_source.md       input to notebook 12 (authored prose + number checks)
  LUA_CHON_MO_HINH.md             ★ why these models and not others (VI): what each
                                    measure actually does, which alternatives were run
                                    and rejected, and on what evidence
  methodology.md                  per-step technical detail: formula, variables, assertions
  data_dictionary.md              every variable in every dataset
logs/                             one log per phase (gitignored, written on every run)
```

## Important caveat on reproducibility

`Data/` contains **no PDFs**. The reports were extracted on another machine
(`Nguon_Bao_Cao.File_PDF` still points there) and this project inherits that output, so the
brief's document-extraction/OCR stage is not executable or auditable here. Notebook 00 rebuilds the
keyword counter for PDFs with a text layer and reproduces the inherited counts closely. Everything
downstream is fully reproducible, and `Link_Nguon` holds public source URLs for
re-acquisition. See `docs/PROJECT_REPORT.md` §6.2.

## Reading the results correctly

**All 268 reports are annual reports.** Ten bank-years of 2024-2025 were first collected as
sustainability reports, which cover less of the business. They were replaced by the annual reports
(notebook 00; new values in `Data/annual_report_replacements/`, original files untouched). The main
conclusions did not change, but the position of single banks in 2024-2025 did: older tables or
slides that rank TCB, VPB, MSB, BID, CTG or VCB in those years are out of date.
See `docs/PROJECT_REPORT.md` §2.4.

Centrality in these networks indicates a bank whose disclosed technology portfolio
resembles many peers' — the **modal discloser**. A genuine pioneer disclosing a distinctive
portfolio would appear **peripheral**. Centrality is not a technology-capability ranking.
