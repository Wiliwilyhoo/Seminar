# Data Dictionary

Every variable in every produced dataset. Source files in `Data/` are read-only inputs
and are described in §0; all other sections describe files this pipeline writes.

---

## 0. Input sources (read-only)

| File | Grain | Key columns |
|---|---|---|
| `bctt_vn_27banks_fintech_keywords_2016_2025.xlsx` / `Data_Raw` | bank × year | `Ma_CK` (ticker), `Nam` (year), 25 technology count columns, `Tong` (total) |
| … / `Nguon_Bao_Cao` | bank × year | `Loai_Bao_Cao` (BCTN/PTBV), `Phuong_Phap` (TEXT/OCR), `Trang_Thai` (OK/MISSING), `So_Trang`, `Tong_So_Tu`, `File_PDF`, `Link_Nguon` |
| … / `Tu_dien_Keyword` | technology | `Cot_Du_Lieu`, `Nhom`, `Mo_Ta`, case-insensitive terms, case-sensitive abbreviations |
| `keyword_hits_raw.csv` | keyword hit | `ticker`, `fiscal_year`, `doc_type`, `doc_id`, `page`, `group`, `keyword`, `tier` (core/broad), `matched_text`, `context` |
| `fintech_raw_dataset.xlsx` / `bank_year_keywords` | bank × year × keyword | `fintech_category`, `keyword_canonical`, `total_mentions`, `doc_count`, `matched_variants` |
| … / `documents_log` | document | `total_words`, `extraction_status` (OK/NEEDS_OCR/ERROR), `source_url`, `file_path` |
| `press_signals.csv`, `jobs_cleaned.csv`, `fintech_banks_raw_2016_2026.csv` | mention / job ad | auxiliary triangulation only; not used in the panel |
| `master_financial_statements_27_banks_standardized/*.xlsx` | bank | balance sheet, P&L, NPL/CASA, ratios; bank-level controls, not used in the network |

---

## 1. `outputs/audit/data_inventory.csv` — one row per file in `Data/`

| Variable | Type | Definition |
|---|---|---|
| `file_path` | str | Path relative to the project root |
| `ext` | str | File extension, lower-cased |
| `size_bytes` | int | File size |
| `sha256_16` | str | First 16 hex chars of the SHA-256 digest; used for duplicate detection |
| `readable` | bool | `True` if pandas opened it without error |
| `n_sheets` | int | Worksheet count (0 for CSV) |
| `sheet_names` | str | `;`-joined sheet names, or column names for CSV |
| `n_rows`, `n_cols` | int | Total rows across sheets; max column count |
| `error` | str | Exception text if unreadable, else empty |
| `bank_from_filename` | str | Ticker parsed from filename, only where the convention is unambiguous |

## 2. `outputs/audit/bank_master.csv` — one row per bank

| Variable | Type | Definition |
|---|---|---|
| `bank_id` | str | 3-letter ticker; the project-wide bank key |
| `bank_name` | str | Standardised name (e.g. `VCB` → `Vietcombank`) |
| `in_keyword_panel` | bool | Appears in `Data_Raw` |
| `in_financials` | bool | Has a financial-statement workbook |
| `in_documents_log` | bool | Appears in `documents_log` |

## 3. `outputs/audit/report_coverage.csv` — one row per bank-year (270 rows)

| Variable | Type | Definition |
|---|---|---|
| `bank_id`, `year` | str, int | Keys |
| **`coverage_state`** | cat | **The observability decision.** `FINTECH_FOUND` report read, ≥1 keyword · `NO_FINTECH` read in full, zero keywords (a true 0) · `DEGRADED` extracted but <5,000 words, OCR/partial failure · `UNREADABLE` referenced, 0 words · `NO_REPORT` not collected (→ missing, never 0) |
| `report_status` | cat | `OK` / `MISSING` from `Nguon_Bao_Cao.Trang_Thai` |
| `report_type` | cat | `BCTN` (annual report) / `PTBV` (sustainability report) |
| `extraction_method` | cat | `TEXT` (PDF text layer) / `OCR` — a measurement-bias flag |
| `n_pages_pdf`, `total_words` | int | Document size; `total_words` drives the DEGRADED test |
| `keyword_total` | float | Sum of the 25 technology counts |
| `tech_breadth` | int | Count of the 25 technologies with a non-zero count (0–25) |
| `evidence_hits`, `evidence_docs`, `evidence_pages` | int | Sentence-level evidence available for this cell |
| `has_sentence_evidence` | bool | `True` for the 199 cells with retrievable context → gates the implementation layer |
| `source_file`, `source_url` | str | Provenance of the original PDF (on the extraction machine / public URL) |

## 4. `outputs/fintech/fintech_taxonomy.csv` — 25 technologies

| Variable | Type | Definition |
|---|---|---|
| `technology_id` | str | `T01`–`T25`; the canonical technology key |
| `technology_name` | str | Human-readable name |
| `technology_category` | str | One of 11 categories mapped onto the brief's 10 groups (+ a cross-cutting one) |
| `source_a_column` | str | Originating `Data_Raw` column — the traceability link to the panel |
| `source_a_group` | str | Original group label in `Tu_dien_Keyword` |
| `Vietnamese_keywords`, `English_keywords` | str | `;`-joined match terms, split by script |
| `abbreviations` | str | Case-**sensitive** abbreviations (e.g. `AI`, `API`, `RPA`) |
| `synonyms`, `related_terms` | str | All case-insensitive terms; crosswalked terms from the other two dictionaries |
| `definition` | str | Technology definition plus the number of match terms |
| `n_match_terms` | int | Total terms matching this technology (≥2 by construction) |
| **`is_umbrella`** | bool | `True` for cross-cutting rhetoric (`T23` Fintech, `T25` Chuyển đổi số) rather than a specific technology; the robustness suite re-runs everything with these excluded |
| `prevalence_270_cells` | float | Share of the 270 bank-years mentioning it (0–1); the discriminative-power diagnostic |
| `xwalk_keyword_hits`, `xwalk_fintech_raw` | str | Mapped terms in sources B and C |
| `evidence_hits_source_b` | int | Sentence-level hits available for this technology |
| `tier_source_b` | str | `core` (specific term) / `broad` (proxy term) |

## 5. `outputs/fintech/fintech_evidence.csv` — 29,563 evidence records

| Variable | Type | Definition |
|---|---|---|
| `evidence_id` | str | `E000001`… unique record key |
| `bank_id`, `bank_name`, `year` | | Keys |
| `technology_id`, `technology_name`, `technology_category`, `is_umbrella` | | Taxonomy link |
| `keyword`, `matched_text_norm`, `tier` | str | The matched term, NFC-normalised, and its specificity tier |
| `evidence_text` | str | ±110-character context window, Unicode-NFC normalised, OCR artefacts repaired |
| **`implementation_status`** | cat | `IMPLEMENTED` report states completion/operation · `PLANNED` forward-looking only · `MENTIONED` present, no status marker · `GENERIC` non-attributable (award, ToC, sector rhetoric) · `NEGATED` absence/discontinuation |
| `evidence_type` | cat | `DIRECT` / `FORWARD_LOOKING` / `NON_ATTRIBUTABLE` / `NEGATED_CONTEXT`; maps to the brief's cases A–F |
| **`confidence_score`** | float | 0.05–0.99. **Evidence quality, not model self-assurance.** Rule base (IMPLEMENTED 0.90, 0.75 if also forward-looking · PLANNED 0.70 · NEGATED 0.55 · MENTIONED 0.50 · GENERIC 0.35) adjusted by observable signals: +0.05 `core` tier, −0.10 context <120 chars, −0.05 OCR noise ≥35% |
| `rules_fired` | str | Which regex families matched (`IMPL`, `PLAN`, `NEG`, `GENERIC`); makes each label auditable |
| `context_ocr_noise_ratio` | float | Non-alphabetic share of the context; an OCR-quality proxy |
| `report_id`, `report_type`, `page_number` | | **Traceability to the source document and page** |
| `source_group`, `source_file` | str | Originating keyword group and input file |

## 6. `outputs/panel/bank_technology_panel.{csv,parquet}` — 27 × 10 × 25 = 6,750 rows

| Variable | Type | Definition |
|---|---|---|
| `bank_id`, `bank_name`, `year`, `technology_id`, `technology_name`, `technology_category`, `is_umbrella` | | Keys and labels |
| `coverage_state` | cat | Inherited from the audit; **decides 0 vs missing** |
| `observed` | bool | `coverage_state` ∈ {FINTECH_FOUND, NO_FINTECH, DEGRADED} → the mention layer is interpretable |
| `evidence_layer_observed` | bool | `observed` **and** sentence context exists → the implementation layer is interpretable |
| `extraction_method`, `total_words` | | Document-level bias controls |
| **`mentioned`** | 0/1/NaN | 1 = technology mentioned · 0 = report read, not mentioned · NaN = not observed (50 rows: VBB 2016, PGB 2017) |
| `mention_count` | float | Raw occurrence count; NaN where unobserved |
| `mentions_per_1k_words` | float | Length-normalised intensity. Raw counts correlate 0.71 with document length; normalised, 0.08 |
| **`implemented`** | 0/1/NaN | 1 = ≥1 IMPLEMENTED record outweighing negations · 0 = context exists, no implementation evidence · NaN = no context (1,775 rows) |
| `planned` | 0/1/NaN | Forward-looking evidence present and no implementation evidence |
| `negated` | 0/1/NaN | Any negated/discontinued evidence |
| `confidence` | float | Maximum evidence confidence for this bank-year-technology |
| `n_evidence`, `n_implemented`, `n_planned`, `n_mentioned`, `n_generic`, `n_negated` | float | Record counts by status; NaN where the evidence layer is unobserved |
| `n_pages` | float | Distinct report pages supplying evidence |

## 7. `outputs/networks/similarity_long.csv` — bank-pair × year × layer

| Variable | Type | Definition |
|---|---|---|
| `layer` | cat | `mention` (270 cells) / `implementation` (199 cells) |
| `year`, `bank_i`, `bank_j` | | Keys; `bank_i` < `bank_j`, each unordered pair appears once |
| `n_shared_tech` | int | Technologies observed in **both** banks. Pairs below 10 get NaN similarity rather than a value computed on a handful of features |
| `n_intersect`, `n_union` | int | Jaccard numerator and denominator |
| **`jaccard`** | float | **Primary measure.** \|A∩B\|/\|A∪B\| on binary vectors. Ignores joint absences and is length-invariant |
| `idf_jaccard` | float | Jaccard with each technology weighted by log((N+1)/(n_t+1))+1, so ubiquitous features stop inflating similarity |
| `cosine` | float | Cosine on `mentions_per_1k_words`; retains emphasis that binarisation discards |
| `weighted_jaccard` | float | Ruzicka (Σmin/Σmax) on normalised intensity; the continuous analogue of the primary measure |

## 8. `outputs/networks/` — adjacency and edges

| File | Content |
|---|---|
| `adjacency/adjacency_matrix_<year>.csv` | **Primary** weighted matrix W_t for Network A. Symmetric, diagonal 0, entries = Jaccard ∈ [0,1] |
| `adjacency/adjacency_<network>_weighted_<year>.csv` | Same for each of the three networks |
| `adjacency/adjacency_binary_<year>.csv` | Binary A_t at the 75th-percentile cutoff (reference binarisation) |
| `network_edges.csv` | Long edge list: `network`, `year`, `source`, `target`, `weight` (= Jaccard), plus the three alternative measures and `n_intersect`/`n_union`/`n_shared_tech` |
| `threshold_grid.csv` | One row per network × year × binarisation scheme × parameter, with `n_edges`, `density`, `n_components`, `largest_cc`, `avg_clustering`, `isolates`. Schemes: `percentile` {50,60,70,75,80,90}, `topk` {3,4,5,6}, `absolute` {0.3,0.4,0.5,0.6} |

Networks: `A_mention` (primary, 270 cells) · `B_implementation` (199 cells) · `A_matched199` (mention layer restricted to B's cells, so A-vs-B differences reflect the construct, not the sample) · `C_vendor_couse` **not constructed** (see `docs/limitations.md`).

## 9. `outputs/metrics/node_metrics.csv` — bank × year × network

| Variable | Definition |
|---|---|
| `degree`, `degree_centrality` | Edge count; normalised by n−1 |
| `strength`, `weighted_degree_centrality` | Sum of incident weights; divided by n−1 → **mean Jaccard similarity to all other banks**, the measure with the clearest substantive reading |
| `betweenness_centrality` | Brandes betweenness on distance `d = 1 − w` (a more similar pair is a shorter path), normalised, seed 42 |
| `closeness_centrality` | (n−1)/Σd. **Not bounded by 1** when weighted distances are <1; compare within a year only |
| `eigenvector_centrality` | Weighted eigenvector centrality (numpy fallback if power iteration fails) |
| `pagerank` | Weighted PageRank; sums to 1 within each graph |
| `clustering` | Weighted local clustering coefficient |
| `community` | Louvain community id, weighted, seed 42. **Ids are arbitrary labels and not comparable across years** |

## 10. `outputs/metrics/network_metrics.csv` — network × year

| Variable | Definition |
|---|---|
| `n_nodes`, `n_edges` | Graph size |
| `density` | Realised / possible edges. **Saturates near 1.0** in Network A because almost every pair shares some technology |
| **`weighted_density`** | Mean similarity over all possible pairs. **The informative cohesion measure here**, precisely because binary density saturates |
| `mean_edge_weight`, `mean_degree`, `mean_strength` | Averages over edges / nodes |
| `avg_clustering`, `avg_clustering_unweighted`, `transitivity` | Local and global closure |
| `n_components`, `largest_component` | Fragmentation |
| `assortativity` | Degree assortativity (NaN when degree variance is 0, i.e. a complete graph) |
| `modularity`, `n_communities` | Louvain partition quality and count |
| `avg_shortest_path` | Mean weighted shortest path; NaN if disconnected |
| `degree_centralisation` | Freeman degree centralisation |

## 11. `outputs/metrics/temporal_*.csv`

| File | Content |
|---|---|
| `temporal_trends.csv` | Per global metric: `first`, `last`, `change`, `kendall_tau`, `p_value`, `verdict` (Mann-Kendall; non-parametric, appropriate for n=10) |
| **`temporal_null_model.csv`** | **The inferential core.** Per year: `observed_mean_jaccard`, `null_mean`, `null_sd`, `null_p2_5`, `null_p97_5`, `excess` (observed − null mean), `z_score`, `p_empirical`. 200 curveball randomisations per year preserve every bank's disclosure breadth (row sums) **and** every technology's prevalence (column sums), so the null isolates *which* technologies co-occur. A rising `excess` means genuine convergence; a flat `excess` means rising raw similarity is a disclosure-volume artefact |
| `temporal_centrality_evolution.csv` | Per bank: first/last/change in weighted-degree centrality, with Mann-Kendall tau and p |
| `temporal_community_persistence.csv` | Per consecutive year pair and community: `membership_jaccard` against its best-matching successor (0–1) |
| `temporal_technology_contribution.csv` | Per technology × year: `prevalence`, `co_mention_rate` (share of pairs both mentioning → drives measured similarity), `discriminative_rate` (share of pairs that differ → separates banks) |
| `temporal_pairwise_similarity.csv` | Mean of all four measures by year |

## 12. `outputs/robustness/robustness_results.csv` — one row per specification

| Variable | Definition |
|---|---|
| `check` | `R0_baseline` · `R1_measure` · `R2_construct` · `R3_threshold` · `R4_missing_reports` · `R5_prevalence` · `R6_taxonomy` · `R7_ocr` · `R8_volume` |
| `specification` | The exact variant tested |
| `first_year_value`, `last_year_value` | Headline quantity at each end of the window |
| `kendall_tau`, `p_value`, `trend` | Mann-Kendall trend: `increasing` / `decreasing` / `flat` / `insufficient` |
| `note` | What threat the specification addresses |

Robustness is judged on the **trend's sign and significance**, not its level: levels are expected to shift under any reweighting. `robustness_leave_one_tech_out.csv` holds the 25 leave-one-technology-out runs (`dropped`, `tau`, `p`, `last`).

---

## Conventions

- **Bank key** is always `bank_id` (3-letter ticker). **Technology key** is always `technology_id` (`T01`–`T25`).
- **Missing is never 0.** Every 0 in the panel is backed by a `coverage_state` confirming the report was read; unobserved cells are `NaN` and are dropped pairwise in similarity computation.
- All similarity measures lie in [0,1]; all adjacency matrices are symmetric with a zero diagonal.
- Random seed 42 everywhere (Louvain, betweenness, spring layouts, null models).
- Years 2016–2025 only. 2026 exists solely in news and job-ad sources, never in report data, and is excluded rather than shown as a partial year.
