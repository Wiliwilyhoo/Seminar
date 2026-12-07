# Progress Log

Seed 42. `Data/` is never written to. Run `python run_pipeline.py` to regenerate everything.

| Phase | Script | Status | Key output |
|---|---|---|---|
| 0 Exploration | manual probing | DONE | Found the corpus is pre-extracted xlsx/csv, **no PDFs** |
| 1 Data audit | `01_data_audit.py` | DONE | 35 files all readable; **297 cells** (27x11): 264 FINTECH_FOUND / 27 NEWS_ONLY / 2 NO_FINTECH / 2 DEGRADED / 2 NO_REPORT |
| 2 Taxonomy | `02_fintech_taxonomy.py` | DONE | 25 technologies, 11 categories, 99 crosswalk rows, 0 unmapped |
| 3 Evidence extraction | `03_fintech_extraction.py` | DONE | 29,563 records; negation false positives 8.7% -> 0.5% |
| 4 Panel | `04_panel_construction.py` | DONE | **7,425 rows** (27x11x25); mention 3,285/3,874/266 NaN; implementation 1,007/3,968/2,450 NaN |
| 5 Similarity | `05_similarity.py` | DONE | 5,385 pair-years, 4 measures; mean Jaccard 0.314 -> 0.538 |
| 6 Networks | `06_network_construction.py` | DONE | 3 networks, 30 weighted matrices, 420-cell threshold grid |
| 7 Network analysis | `07_network_analysis.py` | DONE | 666 node records, 30 network-years, 108 communities |
| 8 Temporal + null | `08_temporal_analysis.py` | DONE | **Convergence CONTRADICTED**: excess tau = -0.600, p = 0.0167 |
| 9 Robustness | `09_robustness.py` | DONE | **37 specifications** incl. R9 source-regime; rank stability rho = 0.979 |
| 10 Visualisation | `10_visualization.py` | DONE | 10 figures F01-F10 |
| 11 Validation | `11_validation_metrics.py` | DONE (sample) | 300-record stratified sample; scoring **refuses** while unlabelled |
| Report | — | DONE | `outputs/research_report.md` |

## Documentation

`initial_data_assessment.md` · `decisions.md` · `methodology.md` · `data_dictionary.md` ·
`processing_log.md` · `limitations.md` · `fintech_extraction_validation.md` ·
`open_questions.md` · `README.md`

## Headline result

Raw similarity rose 71% (0.314 -> 0.538, p = 0.0004) and survives 29 of 34 robustness
specifications. Against a breadth-matched null it is indistinguishable from chance in 9 of
10 years, with the excess trending **negative**. The rise is a disclosure-volume artefact;
**there is no evidence of genuine FinTech strategy convergence.**

## Open items for the researcher

1. Label `outputs/fintech/validation_sample.csv` (300 records), then run
   `python src/11_validation_metrics.py --score` for legitimate precision/recall.
2. Consider re-acquiring source PDFs via the preserved `Link_Nguon` URLs to make the
   extraction stage auditable.

## Issues found and how each was handled

1. **No source documents.** Brief's Phase 3 (PDF/OCR) not executable; extraction inherited. Documented as a limitation, not worked around.
2. **OCR bias**, 70/270 docs, 2.1x fewer words, correlated with bank size -> carried as a covariate; R7 drops them.
3. **Length bias**, corr 0.710 -> 0.078 after per-1k normalisation -> binary presence used as primary.
4. **Two extractions disagree** (corr 0.498) -> reported as a construct-validity finding.
5. **Evidence layer covers 199/270 cells** -> `A_matched199` added so A-vs-B is not confounded with sample.
6. **Ubiquity**: `Chuyen_doi_so` in 100% of banks by 2025 -> flagged umbrella; R5 re-runs without.
7. **Breadth inflation** 5.1 -> 16.6 -> the breadth-matched null, which reversed the headline conclusion.
8. **Network C infeasible** (30 vendor rows, 5 vendors) -> not built, documented.
9. **2026 has 0 annual reports** (they publish in 2027) -> INCLUDED by researcher decision, measured from press coverage, flagged `NEWS_ONLY` + `source_regime`; R9 quantifies the break.
10. **Vietnamese negation false positives** -> 9 guard phrases, 17x reduction, locked by assertions.
