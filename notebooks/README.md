# Notebook edition

The same pipeline as `../src/`, as executable Jupyter notebooks. Identical logic,
identical outputs, identical seed — the only differences are presentation and the three
notebook-specific adaptations listed below.

Use this edition to **read and inspect** the analysis step by step. Use `../run_pipeline.py`
when you just want the results regenerated.

## Running

```bash
pip install -r ../requirements.txt
pip install nbformat nbclient            # notebook execution only

# headless, in order, saving outputs back into each notebook
python run_all_notebooks.py
python run_all_notebooks.py --from 05    # resume
python run_all_notebooks.py --only 08    # single phase

# or interactively
jupyter lab            # then run 01 -> 12 in order
```

Notebooks must be run **in numeric order**: each reads the files the previous one wrote.
They can be run from `notebooks/` or from the project root — `nbtools.find_root()` walks
upward to locate `configs/config.yaml`, so no path editing is ever needed.

**Runtime:** about 17 minutes total. Phase 08 is ~15 of those, because the breadth-matched
null model runs 200 randomisations per year for 11 years.

## The 2026 source break

The panel covers **2016-2026 (11 years)**, but 2026 is not measured the same way as the
other ten. No annual report exists for fiscal 2026 yet (those publish in 2027), so 2026
rests on Google-News coverage instead. This was an explicit researcher decision
(see `../docs/decisions.md` Q4); the pipeline makes the break visible rather than hiding it:

- `01` assigns those 27 bank-years a sixth coverage state, `NEWS_ONLY`, kept separate from
  the five report-based states.
- Every downstream table carries a `source_regime` column (`report` / `news`).
- Only 17 of the 25 technologies are reachable from news keywords; the other 8 are `NaN`
  in 2026, never `0`.
- `09` check family **R9** re-runs the headline trend without 2026, and restricted to the
  17 news-reachable technologies.

News-measured breadth is ~5x lower than report-measured breadth (3.68 vs 18.21 technologies
per bank), so 2026 levels are **not comparable** to 2016-2025 levels. What does transfer is
the null-model comparison: 2026 also sits below its breadth-matched null, so the central
finding survives a complete change of instrument. See `../docs/limitations.md` §11.

## Notebooks

| Notebook | Does | Key output |
|---|---|---|
| `01_data_audit.ipynb` | Audit `Data/`, classify all 297 bank-years | `report_coverage.csv`, `data_quality_report.md` |
| `02_fintech_taxonomy.ipynb` | Harmonise 3 dictionaries into 25 technologies | `fintech_taxonomy.csv` |
| `03_fintech_extraction.ipynb` | Classify 29,563 evidence records | `fintech_evidence.csv` |
| `04_panel_construction.ipynb` | Bank × Year × Technology panel, 0/1/NaN | `bank_technology_panel.parquet` |
| `05_similarity.ipynb` | Jaccard + 3 alternative measures | `similarity_long.csv` |
| `06_network_construction.ipynb` | W_t, adjacency matrices, threshold grid | `adjacency_matrix_<year>.csv` |
| `07_network_analysis.ipynb` | Centralities, communities, cohesion | `node_metrics.csv`, `network_metrics.csv` |
| `08_temporal_analysis.ipynb` | Trends + **breadth-matched null model** | `temporal_null_model.csv` |
| `09_robustness.ipynb` | Specifications across 9 check families (incl. R9 source regime) | `robustness_results.csv` |
| `10_visualization.ipynb` | 10 figures, rendered inline **and** saved | `outputs/visualizations/F01..F10.png` |
| `11_validation_metrics.ipynb` | Stratified sample; scores it only if labelled | `validation_sample.csv` |
| `12_research_report.ipynb` | Publish report, verify its headline numbers | `outputs/research_report.md` |

## What differs from the scripts, and why

Three adaptations were necessary. Nothing else changed — no constant, regex, formula,
threshold or output filename differs from `../src/`.

**1. Project root.** `__file__` does not exist in a notebook, so
`Path(__file__).resolve().parents[1]` cannot be used. `nbtools.find_root()` walks upward
looking for `configs/config.yaml` instead, which also makes the notebooks runnable from
any directory inside the project.

**2. Logging.** Re-running a `logging.basicConfig` cell attaches a second handler and every
later message prints twice. `nbtools.get_logger()` clears existing handlers first, so
cells are safe to re-execute. Logger names and log filenames are unchanged, so both
editions write to the same files in `logs/`.

**3. Failure handling.** `sys.exit()` kills the Jupyter kernel. Notebooks raise
`nbtools.PipelineError` instead, which stops the cell with a visible traceback and leaves
the kernel alive. Likewise `assert` is replaced by `nbtools.check()`, which cannot be
stripped by `python -O` and prints a clearer message — **every self-check from the script
edition is present, with the same condition**.

Two notebooks also replace a command-line interface:

- **`11_validation_metrics.ipynb`** has no `--score` flag. It exposes a parameter cell with
  `SCORE_MODE = False`. Set it to `True` only *after* hand-labelling
  `outputs/fintech/validation_sample.csv`. The refusal behaviour is preserved exactly: an
  unlabelled sample raises `PipelineError` rather than producing fabricated metrics.
- **`10_visualization.ipynb`** uses the inline backend so each figure renders in the
  notebook, while every `fig.savefig()` call is preserved so the PNGs still land in
  `outputs/visualizations/`.

## Shared helper

`nbtools.py` holds the bootstrap used by all 12 notebooks: `find_root()`, `load_config()`,
`get_logger()`, `setup()`, `check()` and `PipelineError`. Every notebook starts with:

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import nbtools
ROOT, CFG, log = nbtools.setup("<logger>", "<logfile>.log")
check = nbtools.check
```

## Reproducibility

Seed 42 throughout. `Data/` is read-only. Both editions write to the same `outputs/`
directory and produce identical results — the null model reproduces bit-identically.

Research context, methodology and findings are documented in `../docs/` and
`../outputs/research_report.md`. Start with `../README.md`.
