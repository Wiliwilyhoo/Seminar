# Vietnamese Bank FinTech Disclosure-Similarity Network, 2016–2026

A reproducible empirical study constructing yearly networks of 27 Vietnamese commercial
banks, 2016–2026, where an edge measures how similar two banks are in the FinTech
technologies their annual and sustainability reports **disclose**.

> **2026 is measured differently.** Annual reports for fiscal 2026 publish in 2027, so none
> exists yet: the year rests on press coverage instead (0 annual reports, 1,073 news items).
> It is included in the main network by researcher decision, flagged by a `source_regime`
> column and a `NEWS_ONLY` coverage state throughout. Its numbers are **not continuous**
> with 2016–2025 — see `docs/limitations.md` §11.

> **What this study measures.** The corpus is report text. An edge therefore measures
> *disclosure* similarity, not verified technology adoption. A bank with a strong
> investor-relations function is indistinguishable here from one with strong engineering.
> This framing is deliberate and researcher-approved (`docs/decisions.md`); every finding is
> worded accordingly.

## Quick start

Two editions of the same pipeline, producing **byte-identical** outputs. Pick one.

**Scripts** — for regenerating results:

```bash
pip install -r requirements.txt
python run_pipeline.py                 # all 12 phases, ~14 min (the null model dominates)
python run_pipeline.py --only 05       # a single phase
python run_pipeline.py --from 07       # resume
```

**Notebooks** — for reading and inspecting the analysis step by step:

```bash
pip install -r requirements.txt && pip install nbformat nbclient
cd notebooks && python run_all_notebooks.py     # headless, in order
# or: jupyter lab   -> run 01 -> 12 in order
```

Both write to the same `outputs/`. Verified identical across all 177 output files,
including the null model. See `notebooks/README.md` for the three notebook-specific
adaptations (root discovery, re-runnable logging, `PipelineError` instead of `sys.exit`).

Phases read the previous phase's files from `outputs/`, so each script also runs standalone.
Seed 42 throughout. **`Data/` is never written to.**

## What the pipeline does

| Phase | Script | Produces |
|---|---|---|
| 01 | `01_data_audit.py` | File inventory, bank master, 297-cell coverage matrix with 6 distinct states, quality report |
| 02 | `02_fintech_taxonomy.py` | 25 technologies in 11 categories, harmonised from the **three** dictionaries already in the corpus, with a full crosswalk |
| 03 | `03_fintech_extraction.py` | 29,563 evidence records classified IMPLEMENTED / PLANNED / MENTIONED / GENERIC / NEGATED, each traceable to document + page |
| 04 | `04_panel_construction.py` | Bank × Year × Technology panel (7,425 rows) with **explicit 0 / 1 / missing** |
| 05 | `05_similarity.py` | Jaccard (primary) + IDF-Jaccard, cosine, weighted Jaccard, per year |
| 06 | `06_network_construction.py` | Weighted W_t for 2016–2026, three networks, 420-cell threshold grid |
| 07 | `07_network_analysis.py` | Centralities, cohesion, Louvain communities |
| 08 | `08_temporal_analysis.py` | Trends + **breadth-matched null model** (the inferential core) |
| 09 | `09_robustness.py` | The brief's 8 checks plus R9 (source regime), 37 specifications |
| 10 | `10_visualization.py` | 10 publication figures |
| 11 | `11_validation_metrics.py` | Stratified sample for hand-labelling; scores it on request |

## Key design decisions

**Three extractions exist in the corpus and disagree** (`corr = 0.498`). The one with
complete 297-cell coverage defines the technology axis; the one with page-level context
supplies evidence; the third serves as an external check. The disagreement is reported as a
construct-validity finding, not averaged away.

**Missing is never 0.** A panel cell is 0 only where the audit confirms the report was read
in full. Bank-years with no collected report are `NaN` and drop out pairwise.

**Jaccard is primary on substantive grounds**, not just because the brief says so: the
panel primitive is presence/absence; Jaccard ignores joint absences (two banks both omitting
IoT share no strategy); and it is invariant to document length — the corpus's largest
artefact (raw counts correlate 0.71 with report length, 0.08 after normalisation).

**No threshold is treated as the result.** The weighted network is primary and uses none;
14 binarisation schemes are reported as a sensitivity band, each with its failure mode named.

**A null model, not a trend line, carries the convergence claim.** Mean disclosure breadth
grows from 5.1 to 16.6 of 25 technologies per bank-year, so similarity *must* rise
mechanically. 200 curveball randomisations per year hold each bank's breadth **and** each
technology's prevalence fixed, re-randomising only which technologies each bank mentions.
Convergence is claimed only from *excess over this null*.

**No accuracy metrics without ground truth.** None exists for Vietnamese FinTech
implementation status, so none is published. `11_validation_metrics.py` ships a 300-record
stratified sample and **refuses to score it while unlabelled**.

**Network C (shared-vendor co-use) was not built.** Vendor evidence is 30 of 592 job-ad rows
naming 5 vendors in 2025–26. The brief forbids inferring co-use from co-mention, so nothing
was fabricated. See `docs/limitations.md` §9.

## Repository layout

```
Data/                             read-only inputs (29 xlsx, 6 csv)
configs/config.yaml               paths, years, thresholds, seed
src/01..12_*.py                   pipeline phases, each independently runnable
run_pipeline.py                   orchestrator
notebooks/                        notebook edition: 01..12 *.ipynb + nbtools.py
  run_all_notebooks.py            executes every notebook in order
outputs/
  audit/        inventory, bank_master, report_coverage, data_quality_report
  fintech/      taxonomy, crosswalk, fintech_evidence, validation_sample
  panel/        bank_technology_panel.{csv,parquet}, wide matrices
  networks/     similarity_long, adjacency/, network_edges, threshold_grid
  metrics/      node_metrics, network_metrics, communities, temporal_*
  robustness/   robustness_results, leave_one_tech_out
  visualizations/  F01..F10 png
  research_report.md
docs/
  initial_data_assessment.md      what the data actually is; feasibility verdict
  decisions.md                    the three researcher-approved framing choices
  methodology.md                  every step: purpose, formula, code, checks
  data_dictionary.md              every variable in every dataset
  processing_log.md               record counts before/after each step
  limitations.md                  ranked by threat to interpretation
  fintech_extraction_validation.md  what can be evidenced without ground truth
  open_questions.md               the questions as originally posed
  progress.md                     phase status
logs/                             one log per phase
```

## Important caveat on reproducibility

`Data/` contains **no PDFs**. The reports were extracted on another machine
(`Nguon_Bao_Cao.File_PDF` still points there) and this project inherits that output, so the
brief's document-extraction/OCR stage is not executable or auditable here. Everything
downstream is fully reproducible, and `Link_Nguon` holds public source URLs for
re-acquisition. See `docs/limitations.md` §3.

## Reading the results correctly

Centrality in these networks indicates a bank whose disclosed technology portfolio
resembles many peers' — the **modal discloser**. A genuine pioneer disclosing a distinctive
portfolio would appear **peripheral**. Centrality is not a technology-capability ranking.
