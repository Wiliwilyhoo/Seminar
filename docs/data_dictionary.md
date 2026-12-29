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
| `annual_report_replacements/counts.csv`, `sources.csv`, `keyword_hits.csv` | as the three sources above | Annual-report values for 10 bank-years first collected as sustainability reports, and excerpts for VCB 2025 and ACB 2025. Written by notebook 00, applied by `nbtools.report_workbook` / `nbtools.keyword_hits` |
| `fintech_raw_dataset.xlsx` / `bank_year_keywords` | bank × year × keyword | `fintech_category`, `keyword_canonical`, `total_mentions`, `doc_count`, `matched_variants` |
| … / `documents_log` | document | `total_words`, `extraction_status` (OK/NEEDS_OCR/ERROR), `source_url`, `file_path` |
| `press_signals.csv`, `jobs_cleaned.csv`, `fintech_banks_raw_2016_2026.csv` | mention / job ad | auxiliary triangulation only; not used in the panel |
| `master_financial_statements_27_banks_standardized/*.xlsx` | bank | balance sheet, P&L, NPL/CASA, ratios; bank-level controls, not used in the network |

## 0b. Configuration (edit these, not the notebooks)

These files carry the choices the pipeline used to hardcode. Changing them changes the
result; nothing downstream assumes a fixed technology count.

**`configs/taxonomy_axis.csv`** — one row per technology

| Variable | Type | Definition |
|---|---|---|
| `technology_id` | str | `T01`…; must be unique. A new row adds a technology |
| `technology_name`, `technology_category` | str | Display name and the category it rolls up to |
| `source_a_column` | str | The `Tu_dien_Keyword` column this technology reads its terms from |
| `is_umbrella` | bool | Cross-cutting rhetoric rather than a specific technology; the robustness suite re-runs everything with these excluded |
| `provenance` | cat | `QD810` · `FSB` · `LIT` — which normative source names this technology |
| **`provenance_source`** | str | The full citation for that band. **Required**; the build refuses a blank |
| `provenance_locator` | str | The specific phrase in the source document, so the claim is checkable rather than asserted |
| **`enabled`** | bool | `False` drops the technology from the axis entirely |
| `literature_note` | str | Free text; the place to justify a `LIT` row |

**`configs/keyword_overrides.csv`** — one row per term added to or dropped from the
inherited dictionary

| Variable | Type | Definition |
|---|---|---|
| `technology_id` | str | Which technology the term belongs to; must exist in the axis |
| `term` | str | The term itself. **Write Vietnamese with diacritics** — matching is NFC-normalised, not accent-folded, so `ngan hang mo` finds nothing and `ngân hàng mở` finds 213 hits |
| `case_sensitive` | bool | `True` routes the term to the case-sensitive abbreviation list, so `AI` cannot match inside `email` |
| `action` | cat | `add` or `drop` |
| **`source_citation`** | str | Where the term comes from. **Required** — an uncited term is exactly the provenance gap this file exists to close |
| `note` | str | Free text |

**`configs/config.yaml` → `threshold:`** — `null_alphas`, `headline_alpha`, `null_reps`.
The network's edge cutoff is **derived** from each year's curveball null rather than picked;
see §8 and `PROJECT_REPORT.md` Phase 06.

---

---

## 1. `outputs/audit/data_inventory.csv` — one row per file in `Data/`

| Variable | Type | Definition |
|---|---|---|
| `file_path`, `file_name` | str | Path relative to the project root; file name alone |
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

## 3. `outputs/audit/report_coverage.csv` — one row per bank-year (297 rows: 270 report cells for 2016–2025 and 27 for 2026)

| Variable | Type | Definition |
|---|---|---|
| `bank_id`, `year` | str, int | Keys |
| **`coverage_state`** | cat | **The observability decision.** `FINTECH_FOUND` report read, ≥1 keyword · `NO_FINTECH` read in full, zero keywords (a true 0) · `DEGRADED` extracted but <5,000 words, OCR/partial failure · `UNREADABLE` referenced, 0 words · `NO_REPORT` not collected (→ missing, never 0) · `NEWS_ONLY` 2026, no report exists; used only by the news supplement |
| `source_regime` | cat | `report` or `news` |
| `report_status` | cat | `OK` / `MISSING` from `Nguon_Bao_Cao.Trang_Thai` |
| `report_type` | cat | `BCTN` (annual report) in every collected cell since the 10 sustainability reports (`PTBV`) were replaced |
| `extraction_method` | cat | `TEXT` (PDF text layer) / `OCR` — a measurement-bias flag |
| `n_pages_pdf`, `total_words` | int | Document size; `total_words` drives the DEGRADED test |
| `keyword_total` | float | Sum of the 25 technology counts |
| `tech_breadth` | int | Count of the 25 technologies with a non-zero count (0–25) |
| `evidence_hits`, `evidence_docs`, `evidence_pages` | int | Sentence-level evidence available for this cell |
| `has_sentence_evidence` | bool | `True` for the 199 cells with retrievable context → gates the implementation layer |
| `n_news_keywords`, `n_news_documents` | int | News counts, used only by the 2026 supplement |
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
| `provenance`, `provenance_source`, `provenance_locator` | | Carried over from `configs/taxonomy_axis.csv` (§0b) |
| `added_terms`, `n_added_terms` | str, int | Terms added through `configs/keyword_overrides.csv` |
| `prevalence_270_cells` | float | Share of the 270 bank-years mentioning it (0–1); the discriminative-power diagnostic |
| `xwalk_keyword_hits`, `xwalk_fintech_raw` | str | Mapped terms in sources B and C |
| `evidence_hits_source_b` | int | Sentence-level hits available for this technology |
| `tier_source_b` | str | `core` (specific term) / `broad` (proxy term) |

Two companion files: `taxonomy_crosswalk.csv` maps each term of the three source dictionaries to a
`technology_id` (99 rows); `fintech_keyword_additions.csv` counts the added terms, as a biased lower
bound because only stored context windows could be searched.

## 5. `outputs/fintech/fintech_evidence.csv` — 23,792 evidence records

| Variable | Type | Definition |
|---|---|---|
| `evidence_id` | str | `E000001`… unique record key. Ids have gaps: unused excerpts keep their number, so an id always means the same excerpt |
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

## 5b. `outputs/fintech/validation_sample.csv` — 300 records

Stratified by predicted status × period × bank tier × technology category, seed 42. Rare
classes are oversampled on purpose: a simple random sample would hold ~1 `NEGATED` record.

| Variable | Type | Definition |
|---|---|---|
| `evidence_id` … `rules_fired` | | Carried over from `fintech_evidence.csv` (§5) |
| `bank_tier`, `period` | cat | The stratification keys: `large`/`mid`/`small` and `2016-2018`/`2019-2021`/`2022-2025` |
| **`manual_status`** | cat | The reference label under which metrics are reported. Same five values as `implementation_status`. **Produced by an AI, not a human reader** — see `label_source` |
| `manual_status_v1` | cat | First labelling pass, kept for audit. Pass 2 reclassified 22 award/recognition records to `GENERIC` per codebook case E; that correction was made *after* seeing the confusion matrix and raised accuracy from 0.310 to 0.347 (both on the full 300-record sample, for comparability) |
| **`label_source`** | str | Who produced `manual_status`. Currently `AI - blind to prediction; NOT human ground truth`. **Any accuracy figure drawn from this file must be reported with this provenance.** |
| `manual_notes` | str | Free text; intended for marking records the context window cannot decide |

283 of 300 `evidence_text` values begin mid-word and are capped at 250 characters, so some
records carry too little context to separate `IMPLEMENTED` from `PLANNED`. This limits any
labeller, human or otherwise.

## 5c. `outputs/fintech/validation_metrics.csv` — one row per status class

Written only when `11_validation_metrics.ipynb` runs with `SCORE_MODE = True`; the notebook
raises rather than scoring an unlabelled sample.

| Variable | Type | Definition |
|---|---|---|
| `status` | cat | The class being scored |
| `n_manual`, `n_predicted` | int | Reference count and predicted count among the 256 sampled records still in the corpus |
| `true_positives`, `false_positives`, `false_negatives` | int | Confusion counts for this class |
| `precision`, `recall`, `f1` | float | Per-class metrics; `f1` is `NaN` when precision and recall are both 0 |
| `precision_ci_low/high`, `recall_ci_low/high` | float | **Wilson score 95% intervals**, not normal-approximation. A class with `n_manual` under 20 has an uninformative interval and must not be quoted as a point estimate |

Headline figures (`validation_metrics.md`): accuracy **0.363** (Wilson CI 0.307–0.424,
n = 256), Cohen's kappa **0.185**. These measure agreement between the rules and AI labels,
not against human ground truth.

The sample was drawn before phase 00 replaced 10 reports, so 44 of the 300 sampled excerpts
no longer exist; the headline is scored on the 256 that do. `validation_populations.csv`
carries all three scoring populations side by side:

| `population` | `n` | `accuracy` | `kappa` |
|---|---:|---:|---:|
| current corpus (headline) | 256 | 0.363 | 0.185 |
| full sample incl. replaced reports | 300 | 0.347 | 0.172 |
| rule fired (decisions only) | 154 | 0.474 | 0.294 |

The third row matters most: `MENTIONED` is not a predicted class but the bucket for
"no status rule matched" (all 15,314 `MENTIONED` records have `rules_fired = none`, asserted
in notebook 11). Scoring it as a class blends decisions with abstentions. Of the 102 scored
abstentions, 59 carry a real status — the rules fail on **coverage**, not on confusion.

## 6. `outputs/panel/bank_technology_panel.{csv,parquet}` — 27 × 10 × 25 = 6,750 rows

| Variable | Type | Definition |
|---|---|---|
| `bank_id`, `bank_name`, `year`, `technology_id`, `technology_name`, `technology_category`, `is_umbrella` | | Keys and labels |
| `coverage_state` | cat | Inherited from the audit; **decides 0 vs missing** |
| `observed` | bool | `coverage_state` ∈ {FINTECH_FOUND, NO_FINTECH, DEGRADED} → the mention layer is interpretable |
| `evidence_layer_observed` | bool | `observed` **and** sentence context exists → the implementation layer is interpretable |
| `source_regime` | cat | Always `report` in this file |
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
| `adjacency/adjacency_<network>_weighted_<year>.csv` | **Primary** weighted matrix W_t, one per network (`A_mention`, `B_implementation`, `A_matched199`). Symmetric, diagonal 0, entries = Jaccard ∈ [0,1]. Read by phases 07 and 10 |
| `adjacency_binary_<year>.csv` | Binary A_t at the **derived** cutoff: the `headline_alpha`-th percentile (default 95) of that year's own curveball null. An edge survives only where the two banks are more similar than that share of equally-prolific pairs would be by chance. The cutoff is re-estimated per year, so it tracks rising disclosure breadth instead of being frozen. **A year with fewer than 3 banks holding a complete technology vector gets no file at all** rather than an invented cutoff; no year currently trips that guard. |
| `network_edges.csv` | Long edge list: `network`, `year`, `source`, `target`, `weight` (= Jaccard), plus the three alternative measures and `n_intersect`/`n_union`/`n_shared_tech` |
| `threshold_grid.csv` | One row per network × year × binarisation scheme × parameter, with `n_edges`, `density`, `n_components`, `largest_cc`, `avg_clustering`, `isolates`. Schemes: `percentile` {50,60,70,75,80,90}, `topk` {3,4,5,6}, `absolute` {0.3,0.4,0.5,0.6}, `null_model` {90,95,99}. The `cutoff` column holds the derived threshold and is `NaN` for the fixed schemes.<br><br>**The two kinds of scheme answer different questions.** `percentile` and `topk` fix the retained share of edges *by construction*, so their density cannot trend and a flat reading there is arithmetic, not evidence. Only `null_model` leaves that share free to move. The scheme is named `null_model`, not `null`, because `pandas.read_csv` parses the bare string `null` as a missing value and silently empties the column |

Networks: `A_mention` (primary, 270 cells) · `B_implementation` (199 cells) · `A_matched199` (mention layer restricted to B's cells, so A-vs-B differences reflect the construct, not the sample) · `C_vendor_couse` **not constructed** (see `docs/PROJECT_REPORT.md`).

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

`communities.csv` lists the same communities with their `size` and `members`, one row per community.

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
| **`temporal_null_model.csv`** | **The inferential core.** Per year: `n_banks`, `mean_breadth`, `observed_mean_jaccard`, `null_mean`, `null_sd`, `null_p2_5`, `null_p97_5`, `excess` (observed − null mean), `z_score`, `p_empirical`. 200 curveball randomisations per year preserve every bank's disclosure breadth (row sums) **and** every technology's prevalence (column sums), so the null isolates *which* technologies co-occur. A rising `excess` means genuine convergence; a flat `excess` means rising raw similarity is a disclosure-volume artefact |
| `temporal_centrality_evolution.csv` | Per bank: first/last/change in weighted-degree centrality, with Mann-Kendall tau and p |
| `temporal_community_persistence.csv` | Per consecutive year pair and community: `membership_jaccard` against its best-matching successor (0–1) |
| `temporal_technology_contribution.csv` | Per technology × year: `prevalence`, `co_mention_rate` (share of pairs both mentioning → drives measured similarity), `discriminative_rate` (share of pairs that differ → separates banks) |
| `temporal_pairwise_similarity.csv` | Mean of all four measures by year |

## 12. `outputs/robustness/robustness_results.csv` — one row per specification

| Variable | Definition |
|---|---|
| `check` | `R0_baseline` · `R1_measure` · `R2_construct` · `R3_threshold` · `R4_missing_reports` · `R5_prevalence` · `R6_taxonomy` · `R7_ocr` · `R8_volume` · `R10_provenance` (R9 is in the news supplement, §12b) |
| `specification` | The exact variant tested |
| `first_year_value`, `last_year_value` | Headline quantity at each end of the window |
| `kendall_tau`, `p_value`, `trend` | Mann-Kendall trend: `increasing` / `decreasing` / `flat` / `insufficient` |
| `note` | What threat the specification addresses |

Robustness is judged on the **trend's sign and significance**, not its level: levels are expected to shift under any reweighting. `robustness_leave_one_tech_out.csv` holds the 25 leave-one-technology-out runs (`dropped`, `tau`, `p`, `last`).

## 12b. `outputs/news_2026/` — news supplement (phase 09b, not part of the main results)

| File | Content |
|---|---|
| `news_panel_2026.csv` | Same columns as §6, 675 rows, `source_regime = news`. Written by phase 04. 216 rows are NaN: 8 technologies the news keywords cannot reach × 27 banks |
| `news_network_2026.csv` | 27 × 27 Jaccard matrix; pairs where neither bank has any mention are 0 |
| `news_node_metrics_2026.csv` | `breadth`, `weighted_degree_centrality`, `community` per bank |
| `news_vs_report_2025.csv` | Dictionary keywords per bank in 2025, from reports and from news, 19 banks |
| `trend_sensitivity_R9.csv` | Main trend, with 2026 appended, and on the news-reachable technologies only |
| `news_2026_summary.md` | Readable summary of the above |

---

## 13. `outputs/method_comparison/` — phase 13, three measurement models

Phase 13 re-measures convergence with three independent models on the **same 199 observed
bank-year cells**, each against its own null. All three operate on documents **rarefied to a
common token budget** (200 tokens, drawn without replacement), because raw context length
rises monotonically across years (Kendall tau = +1.000) and would otherwise drive any
text-based measure on its own.

**`method_trend_comparison.csv`** — one row per model (`M1_jaccard`, `M2_tfidf_cosine`, `M3_nmf_topic`)

| Variable | Type | Definition |
|---|---|---|
| `observed_first`, `observed_last`, `observed_tau`, `observed_p`, `observed_verdict` | | Raw mean similarity in the first and last year, plus the Kendall trend over the raw series |
| `excess_*` | | The same quantities for **observed minus null mean**, which is what the convergence claim rests on |
| `excess_sign` | cat | Whether the observed series sits `above null` or `below null` |
| `years_differing_from_null` / `n_years` | int | How many years fall outside the null's 95% band |

The headline disagreement lives in this file: M1's raw series rises (tau +0.689) while its
**excess falls** (tau −0.539), whereas M2 and M3 sit *below* their nulls with rising excess.
A raw trend and an excess trend are different claims; see `PROJECT_REPORT.md` §6.5.

**`method_null_models.csv`** — one row per model × year: `observed`, `null_mean`, `null_sd`,
the 2.5/97.5 percentiles, `excess`, `z_score` and `p_empirical`. M1 uses the curveball move
(degree-preserving: both margins held fixed); M2 and M3 use a pooled-term multinomial null.

**`method_pair_agreement.csv`** — one row per year. Spearman rho between each pair of models
over the `n_pairs` bank pairs, plus `mean_tokens_raw` and `rarefy_sd_tfidf` (the measure's
own sampling noise across rarefaction draws).

**`method_length_confound.csv`** — one row per model: Spearman rho of the observed series and
of the excess series against mean token count. **Reported because it is unflattering**:
rarefaction moved the confound rather than removing it — M2's excess still tracks length at
rho = +0.99, and M3's at +0.77.

**`method_budget_sensitivity.csv`** — one row per token budget (200/300/500/1000) with each
text model's tau, p and verdict, plus how many documents survive that budget. TF-IDF
is flat at all four budgets; NMF rises at 200, 300 and 500 but not at 1,000 (p = 0.108).

**`method_pair_similarity.csv`** — TF-IDF and NMF similarity of every bank pair per year
(`year`, `bank_i`, `bank_j`, `tfidf_cosine`, `nmf_topic`), averaged over the 25 rarefaction
draws. The yearly mean equals the curve in `method_null_models.csv`.

## 14. `outputs/dashboard/` — phase 14, per-bank source register

**`bank_source_register.csv`** — one row per document or signal attached to a bank

| Variable | Type | Definition |
|---|---|---|
| `bank_id`, `year` | | Keys |
| `source_kind` | cat | `annual_report` (the only source the panel is built from) · `news` · `press` · `job_ad`. The last three are triangulation only and never enter the network |
| `doc_type` | cat | `BCTN` (annual report); blank for auxiliary rows |
| `extraction_method` | cat | `TEXT` (PDF text layer) or `OCR`. OCR documents average 27,297 words against 60,568 for text-layer ones, so this column is the OCR-bias flag at document level |
| `status` | cat | `OK` or `MISSING`. The two `MISSING` rows (VBB 2016, PGB 2017) are **kept**: a bank-year with no document is a coverage fact, and dropping it would make the register look complete |
| `n_pages`, `n_words`, `n_keyword_hits` | num | Document size and raw hit count; `NaN` on auxiliary rows |
| `title`, `url` | str | The document's own title and the URL it was collected from. **This is the only surviving pointer to the source** — the PDFs themselves are gone (`PROJECT_REPORT.md` §6.1 limit 2) |
| `pdf_file` | str | Original file name only; the collector's local path is stripped as it is a dead reference |
| `publisher` | str | For auxiliary rows, who published the item |

**`bank_source_summary.csv`** — one row per bank: `reports_ok`, `reports_missing`,
`ocr_docs`, `total_pages`, `total_words`, `first_year`, `last_year`, plus a column per
auxiliary `source_kind`. Counts **documents**, not keyword hits, so it answers "what is this
bank's evidence base" rather than "how much did it disclose".

**`dashboard_data.json`** — the same data plus results per method (`methods`: series, trend, null, pair similarities ×1000), one passage per mentioned technology (`evidence`), auxiliary counts by year (`aux_year`), disclosure breadth, per-bank technology lists
and mention-layer centrality, bundled for the viewer. Every value is copied from an existing
output; notebook 14 asserts the copy back against the panel bank-year by bank-year.

**`bank_explorer_standalone.html`** — the viewer, with the bundle inlined by
the last cell of notebook 14. Self-contained, so it opens with a double click and needs no server.
Its template is **`notebooks/dashboard_template.html`**: edit that one, then re-run notebook 14.

## Conventions

- **Bank key** is always `bank_id` (3-letter ticker). **Technology key** is always `technology_id` (`T01`–`T25`).
- **Missing is never 0.** Every 0 in the panel is backed by a `coverage_state` confirming the report was read; unobserved cells are `NaN` and are dropped pairwise in similarity computation.
- All similarity measures lie in [0,1]; all adjacency matrices are symmetric with a zero diagonal.
- Random seed 42 everywhere (Louvain, betweenness, spring layouts, null models).
- **Accuracy figures are self-graded.** `manual_status` in the validation sample is AI-produced, never human-coded; `label_source` carries that provenance and it must travel with every metric quoted from it.
- **2026 is a separate supplement.** No fiscal-2026 report exists yet, so 2026 is seen only through news. It lives in `outputs/news_2026/` and never enters the main panel, networks, metrics or dashboard.

## 15. `outputs/report_replacement/` — phase 00, keyword counter test

| File | Content |
|---|---|
| `validation_by_report.csv` | 43 existing reports counted again: `group` (tuning/test), pages, words and hits old and new, `cells_equal` and `presence_equal` out of 25 |
| `validation_differences.csv` | Every cell where the new count differs from the old one |
| `comparison_old_new.csv` | The 10 replaced bank-years: sustainability against annual report |
| `excerpt_check.csv` | Number of excerpts rebuilt against the copies already in `keyword_hits_raw.csv` |
| `trend_before_after.csv` | Mean technologies and mean Jaccard per year, before and after the replacement |
