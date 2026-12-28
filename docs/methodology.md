# Methodology

This document records each step: its purpose, method, formula, implementing code, inputs,
outputs, quality checks, and the data-handling decisions taken. Read it alongside
[`PROJECT_REPORT.md`](PROJECT_REPORT.md) (architecture and findings) and
[`HUONG_DAN_VA_PHAN_TICH.md`](HUONG_DAN_VA_PHAN_TICH.md) (how to run it, and what the
results mean).

**Unit of analysis:** bank × year. **Population:** 27 Vietnamese commercial banks,
2016–2026 (2026 is news-measured; see Step 8). **Object measured:** similarity between banks in the FinTech technologies
their annual and sustainability reports *disclose*.

---

## Step 0. What the input data actually is

**Purpose.** Establish the corpus before designing anything.

**Finding that reshaped the pipeline.** The brief specified a PDF/DOCX extraction and OCR
pipeline. `Data/` contains **no PDF, DOCX or TXT** — 29 `.xlsx` and 6 `.csv` files only.
The reports were processed on another machine; the provenance columns still point there
(`Nguon_Bao_Cao.File_PDF` → `D:\vn-bank-fintech-pdfs\…`; `documents_log.file_path` →
`C:\Users\Lenovo\.gemini\…`) and `Link_Nguon` holds public vietstock.vn URLs.

**Consequence.** Document extraction, scanned-PDF detection, OCR, header/footer removal
and Unicode repair of raw documents **cannot be performed**; we inherit their output. This
is a reproducibility limitation, recorded rather than worked around. What remains
executable — Unicode normalisation, OCR-artefact repair and de-duplication of the
*extracted context strings* — is done in Step 3.

**Three extractions exist in the corpus**, with different dictionaries and coverage:

| Source | Grain | Dictionary | Coverage |
|---|---|---|---|
| A `Data_Raw` + `Nguon_Bao_Cao` | bank × year counts | 25 technologies | **270/270 cells** |
| B `keyword_hits_raw.csv` | keyword hit + page + context | 40 keywords, core/broad tier | 199/270 cells |
| C `fintech_raw_dataset.xlsx` | bank × year × keyword | 33 canonical keywords | BCTN + news |

They disagree substantially: `corr(A.Tong, B hit count) = 0.498` (Spearman 0.563), totals
20,885 vs 29,599. This is treated as a construct-validity signal to report, not a defect
to average away.

---

## Step 1. Data audit — `notebooks/01_data_audit.ipynb`

**Purpose.** Inventory every file, verify readability, and decide for each of the 270
bank-years what we can and cannot claim to have observed.

**Method.** Every file is opened (not inferred from its name): SHA-256 prefix for
duplicate detection, sheet/column enumeration, row counts, and an explicit `error` field.
Bank identity is resolved by joining three independent sources (`Data_Raw` tickers,
`documents_log` names, financial-statement filenames) rather than parsing filenames alone.

**The central decision — 0 versus missing.** The brief requires four states be kept
distinct. They are operationalised as:

| `coverage_state` | Rule | Downstream meaning |
|---|---|---|
| `FINTECH_FOUND` | report `OK`, ≥5,000 words, ≥1 keyword | observed, value 1 |
| `NO_FINTECH` | report `OK`, ≥5,000 words, **zero** keywords | observed, a **true 0** |
| `DEGRADED` | report `OK` but <5,000 words | observed but unreliable; 0 retained and flagged |
| `UNREADABLE` | referenced, 0 words extracted | **missing** |
| `NO_REPORT` | not collected | **missing** |

The 5,000-word threshold is set from the data: text-layer reports average 57,956 words and
OCR reports 27,297, while the two flagged cases (SGB 2016: 3,499 words / 9 pages; SGB 2017:
4,766 / 10) are an order of magnitude below any plausible annual report.

**Outputs.** `data_inventory.csv` (35 files, all readable, no duplicates),
`bank_master.csv` (27 banks, present in all three sources), `report_coverage.csv` +
`report_coverage_matrix.csv` (270 cells), `data_quality_report.md`.

**Result.** 264 `FINTECH_FOUND`, 2 `NO_FINTECH` (PGB 2018, EIB 2022), 2 `DEGRADED`
(SGB 2016–17), 2 `NO_REPORT` (VBB 2016, PGB 2017), 0 `UNREADABLE`. **97.8% observed.**

**Quality checks (assertions in code).** Coverage grid is complete (27×10); every state is
one of the five; file paths unique.

---

## Step 2. FinTech taxonomy — `notebooks/02_fintech_taxonomy.ipynb`

**Purpose.** One hierarchical technology axis, mapped onto the brief's 10 categories, with
every term traceable to the dictionary that produced it.

**Method and principles.**
1. **Source A defines the axis.** It is the only extraction covering all 270 cells. B and C
   become evidence and validation layers. Choosing the complete extraction as the axis is
   what lets the panel distinguish 0 from missing at all.
2. **No invented keywords.** Terms are taken verbatim from `Tu_dien_Keyword`, including the
   case-sensitive abbreviations (`AI`, `API`, `RPA`, `OCR`, `STM`, `CDM`, `Cloud`, `Agile`)
   that must not be matched case-insensitively.
3. **Nothing dropped silently.** All 40 source-B keywords and all 33 source-C canonical
   keywords are mapped; the code asserts zero unmapped source-B terms, and
   `taxonomy_report.md` lists any unmapped term explicitly.
4. **Umbrella terms flagged, not deleted.** `T23 Fintech` and `T25 Chuyển đổi số` are
   cross-cutting rhetoric rather than specific technologies. They are retained (deleting
   them would be a silent judgement) and marked `is_umbrella`, and the robustness suite
   re-runs everything without them.

**Result.** 25 technologies, 11 categories, 99 crosswalk rows.

**Discriminative-power diagnostic.** Jaccard is driven by features that *vary*, so each
technology's prevalence across the 270 cells is computed and banded:

- **ubiquitous (>0.75):** T01 Ngân hàng số (0.896), T25 Chuyển đổi số (0.800), T02 Internet Banking (0.781), T13 Core Banking (0.767)
- **rare (<0.15):** T14 IoT (0.030), T15 Blockchain (0.130)

Both bands carry little information. This diagnostic is what motivates robustness checks
R5 (prevalence) and R6 (taxonomy) rather than being discovered afterwards.

---

## Step 3. Evidence extraction and status classification — `notebooks/03_fintech_extraction.ipynb`

**Purpose.** Turn 29,599 keyword hits into auditable evidence records, each classified by
implementation status, each traceable to a document and page.

**Text processing (what is still possible without the PDFs).** Unicode **NFC**
normalisation (Vietnamese diacritics decompose inconsistently across OCR engines); non-
breaking spaces and BOM removed; PDF bullet glyphs (`· • ▪ ◦`) stripped; OCR table pipes
(`word | word`) repaired; whitespace collapsed. **No stopword removal and no stemming** —
the brief rightly forbids it, and the status rules depend on exactly the function words a
stopword list would delete (`đã`, `sẽ`, `chưa`, `không`).

**De-duplication.** Records identical on (bank, year, doc, page, keyword, context) are one
observation reported twice by the extractor, not independent evidence: 29,599 → 29,563
(36 removed).

**The brief's six cases map as follows.**

| Case | Handling |
|---|---|
| A direct mention | `evidence_type=DIRECT`, status from context |
| B same meaning, different term | handled *upstream*: the dictionary carries VN/EN synonyms, so a synonym hit arrives as a normal hit on the same `technology_id` |
| C intended / planned | `PLANNED` |
| D implemented / operating | `IMPLEMENTED` |
| E generic trend, no bank subject | `GENERIC` |
| F negated / discontinued | `NEGATED` |

**Rule families** (regex, Vietnamese and English):
- **IMPL** — `đã triển khai/hoàn thành/ra mắt/đưa vào/áp dụng`, `golive`, `triển khai thành công`, `chính thức`, `đang vận hành`, `ngân hàng đầu tiên`, `has been launched/implemented/deployed`, `went live`
- **PLAN** — `sẽ`, `dự kiến`, `kế hoạch`, `định hướng`, `lộ trình`, `hướng tới`, `mục tiêu`, `nghiên cứu triển khai`, `will`, `plans to`, `roadmap`
- **NEG** — `chưa có/được/triển khai`, `không có/được/còn/sử dụng`, `ngừng/dừng cung cấp`, `loại bỏ`, `trước đây`, `no longer`, `discontinued`
- **GENERIC** — `giải thưởng`/`award`/`vinh danh`, `mục lục`/`table of contents`, `thuyết minh kèm theo`, `báo cáo thường niên <year>`, `bổ nhiệm`/`thôi giữ`, `xu hướng chung/ngành`

**Precedence: NEGATED > IMPLEMENTED > PLANNED > GENERIC > MENTIONED.** Implementation
outranks planning because reports routinely pair a completed item with a next step
("đã triển khai X, sẽ mở rộng Y"); the completion is the stronger evidence about the focal
year, and that co-occurrence is recorded in `rules_fired` and discounted in confidence.

**False-positive control — the substantive NLP decision.** A naive negation regex flags
**8.7%** of contexts. Inspection of real contexts showed most are *positive*: Vietnamese
`không` is lexicalised inside `thanh toán không dùng tiền mặt` (cashless), `thẻ không tiếp
xúc` (contactless), `không giấy` (paperless), and inside the discourse markers `không chỉ`
(not only) and `không ngừng` (ceaselessly). Nine guard phrases are masked before negation
matching, which takes `NEGATED` from 8.7% to **0.5%** (156 of 29,563). Four assertions in
the code lock this behaviour in, including that
"ngân hàng đã triển khai thanh toán không dùng tiền mặt" is **not** negated.

**Confidence score — evidence quality, not model self-assurance.** Rule base
(IMPLEMENTED 0.90, or 0.75 when a plan marker co-occurs · PLANNED 0.70 · NEGATED 0.55 ·
MENTIONED 0.50 · GENERIC 0.35), adjusted by three *observable* signals: **+0.05** if the
keyword is `core` tier (a specific technology term, not a broad proxy); **−0.10** if the
context is under 120 characters (truncated, less interpretable); **−0.05** if ≥35% of the
context is non-alphabetic (OCR table/number soup). Clipped to [0.05, 0.99].

**Result.** 29,563 records: MENTIONED 19,486 · PLANNED 4,081 · IMPLEMENTED 3,721 ·
GENERIC 2,119 · NEGATED 156.

**Quality checks.** `evidence_id` unique; every record carries a `technology_id`;
traceability fields (`bank_id`, `year`, `report_id`, `page_number`) never null; four
classifier behaviour assertions.

**What is not claimed.** These labels are **reproducible, not validated**. No ground truth
exists, so — as the brief requires — **no precision, recall or F1 is reported.** See
`docs/PROJECT_REPORT.md` for what is reported instead.

---

## Step 4. Panel construction — `notebooks/04_panel_construction.ipynb`

**Purpose.** A complete bank × year × technology panel in which 0, 1 and missing are
distinct and justified.

**Two layers, deliberately separate** because their coverage differs:

| Layer | Source | Cells | Drives |
|---|---|---|---|
| mention | `Data_Raw` counts | **270** | Network A |
| implementation | context classification | **199** | Network B |

**Formulae.** For bank *i*, year *t*, technology *k*:

```
observed(i,t)            = coverage_state(i,t) ∈ {FINTECH_FOUND, NO_FINTECH, DEGRADED}
evidence_observed(i,t)   = observed(i,t) ∧ has_sentence_evidence(i,t)

mentioned(i,t,k)   = 1[count(i,t,k) > 0]              if observed(i,t),       else NaN
implemented(i,t,k) = 1[n_impl(i,t,k) ≥ 1 ∧ n_impl > n_neg]  if evidence_observed, else NaN
planned(i,t,k)     = 1[n_plan ≥ 1 ∧ n_impl = 0]       if evidence_observed,   else NaN
intensity(i,t,k)   = count(i,t,k) / words(i,t) × 1000
```

**Why the intensity variable exists.** Raw counts correlate **0.710** with document
length; per-1,000-word normalisation reduces this to **0.078**. Binary presence (the
Jaccard primitive) is largely immune to length, which is a substantive reason to prefer it
as the primary measure rather than a convenience.

**Result.** 7,425 rows (27 banks × 11 years × 25 technologies). `mentioned`: 3,285 ones /
3,874 zeros / **266 NaN**. `implemented`: 1,007 / 3,968 / **2,450 NaN** (cells with no
retrievable context).

**Cross-source disagreement recorded, not hidden.** 78 rows are `implemented=1` while
`mentioned=0` — source B found implementation evidence where source A's narrower
25-term dictionary found nothing. This is logged as a direct measure of the 0.498
inter-source correlation, and is one reason Network B is reported separately rather than
merged into A.

**Quality checks.** Grid is exactly 27×10×25; no duplicate keys; `mentioned` NaN count is
exactly 2×25; every `mentioned=1` has a positive count; every observed zero-count row is
`mentioned=0`; `implemented` is NaN wherever context is absent.

---

## Step 5. Similarity — `notebooks/05_similarity.ipynb`

**Purpose.** Quantify, per year, how alike two banks' disclosed technology portfolios are.

**Primary measure — Jaccard**, as the brief specifies. For binary vectors
X_i,t = (x_i1t … x_iKt):

```
J(A,B) = |A ∩ B| / |A ∪ B|
```

**Why Jaccard is right here, not merely prescribed.** (i) The panel primitive is
presence/absence, which is what Jaccard is defined on. (ii) It **ignores joint absences** —
and that matters, because the 25 technologies are not a random sample of all technologies:
two banks both omitting IoT tells us nothing about shared strategy, yet a simple matching
coefficient would count it as similarity. (iii) It is invariant to document length, the
corpus's largest measurement artefact.

**Three alternatives, each neutralising one identified threat** (not added for complexity):

| Measure | Formula | Threat addressed |
|---|---|---|
| IDF-weighted Jaccard | weights w_k = log((N+1)/(n_k+1)) + 1 | ubiquitous features (T01 at 89.6%) inflating similarity |
| Cosine | on `mentions_per_1k_words` | binarisation discarding emphasis |
| Weighted Jaccard (Ruzicka) | Σmin(a,b) / Σmax(a,b) on intensity | continuous analogue, like-for-like comparison |

**Pairwise-complete handling.** A technology is dropped from a pair's computation when
either bank's cell is NaN. A pair with fewer than **10 of 25** usable technologies receives
NaN rather than a number computed on a handful of features (47 such pairs, all in the
implementation layer).

**Results.** 5,385 pair-year observations (3,458 mention / 1,927 implementation). Mean
Jaccard rises **0.314 (2016) → 0.538 (2025)**. Measure agreement (Spearman): Jaccard–IDF
**0.988**, Jaccard–cosine **0.517**, Jaccard–weighted **0.698**. The low cosine agreement is
itself a reportable finding: binary breadth and mention intensity capture different things.

**Quality checks.** All values in [0,1]; matrices symmetric with zero diagonal; identical
vectors score exactly 1.0 and disjoint vectors 0.0.

---

## Step 6. Network construction — `notebooks/06_network_construction.ipynb`

**Purpose.** Build W_t for each year, plus the binarisation families needed for the
sensitivity analysis.

**Adjacency matrix.** W_t = [w_ij,t] with w_ij,t = J(X_i,t, X_j,t), **symmetric**, **zero
diagonal**, entries in [0,1]. Written as `adjacency/adjacency_<network>_weighted_<year>.csv`
for 2016–2026.

**Networks.**

| Network | Construct | Cells |
|---|---|---|
| **A_mention** | similarity of *disclosed* portfolios (primary) | 270 |
| **B_implementation** | similarity of *implementation-evidenced* portfolios | 199 |
| **A_matched199** | A restricted to B's bank-years | 199 |
| ~~C_vendor_couse~~ | **not constructed** | — |

**Why A_matched199 exists.** Comparing A (270 cells) with B (199 cells) would confound the
*construct* with the *sample*. A|199 holds the sample fixed so any remaining A-vs-B
difference is attributable to the construct. Without it, "mention and implementation
networks differ" would be uninterpretable.

**Why Network C is absent.** Vendor evidence is 30 of 592 job-ad rows naming 5 vendors
(temenos 24, backbase 2, fico/nice 2, fis 1, smartpay 1), concentrated in 2025–26.
Shared-vendor edges would rest on under 10 bank pairs in two years. The brief forbids the
shortcut of inferring co-use from co-mention, so nothing is fabricated. Researcher-approved
(`docs/PROJECT_REPORT.md` Q3); recorded in `docs/PROJECT_REPORT.md`.

**Thresholding — not chosen by fiat.** The **weighted network is primary and uses no
threshold at all**. Three binarisation families are emitted purely for sensitivity:
`percentile` {50,60,70,75,80,90}, `topk` {3,4,5,6} (union-symmetrised), `absolute`
{0.3,0.4,0.5,0.6} — 420 network-year-scheme combinations in `threshold_grid.csv`. Each
family's failure mode is reported: percentile and absolute cutoffs **isolate** the
least-similar banks (discarding information about them); `topk` never isolates but **forces**
edges where similarity is weak.

**Quality checks.** Weighted and binary matrices symmetric with zero diagonal; binary
values ⊆ {0,1}; every required `adjacency/adjacency_<network>_weighted_<year>.csv` exists; NaN weights
occur only in the implementation layer.

---

## Step 7. Network analysis — `notebooks/07_network_analysis.ipynb`

**Purpose.** Characterise position and structure per network-year.

**Metrics and their meaning here.**

| Metric | Computation | Reading in this network |
|---|---|---|
| Degree / degree centrality | edges, ÷(n−1) | saturates: almost every pair shares something |
| **Strength / weighted degree** | Σw, ÷(n−1) | **mean Jaccard similarity to all peers** — the clearest reading, used as the headline centrality |
| Betweenness | Brandes on **d = 1 − w** | bridges between dissimilar disclosure profiles |
| Closeness | (n−1)/Σd | **not bounded by 1** with weighted distances; compare within a year only |
| Eigenvector / PageRank | weighted | similarity to banks that are themselves similar to many |
| Clustering / transitivity | weighted / global | closure of similarity triads |
| **Weighted density** | mean w over all possible pairs | **the informative cohesion measure**, because binary density saturates at ~1.0 |
| Modularity + Louvain | weighted, seed 42 | partition into technology-profile clusters |

**Distance conversion.** Betweenness and closeness require a *cost*, not a similarity, so
d = 1 − w: a more similar pair is a shorter path. Stated because it reverses the metric's
direction and would otherwise be a silent transformation.

**Interpretation caveat, carried into every output file.** A high-centrality bank has a
disclosure portfolio resembling many peers' — it is the **modal discloser**. A genuine
pioneer disclosing a unique portfolio would appear **peripheral**. Centrality here is
therefore not a technology-capability ranking, and the summary files say so.

**Result.** Network A density 0.868 → 1.000 (saturated), **weighted density 0.314 → 0.538**.
666 node-year records, 30 network-years, 108 communities.

**Quality checks.** Bounded centralities in [0,1] (closeness exempted, with the reason
recorded); PageRank sums to 1 per graph; density ∈ [0,1]; modularity ∈ [−1,1]; communities
partition the nodes exactly.

---

## Step 8. Temporal analysis — `notebooks/08_temporal_analysis.ipynb`

**Purpose.** Answer the six research questions, and test whether rising similarity is real.

**Trend test.** Mann-Kendall (Kendall's tau of value against year) — non-parametric, no
distributional assumption, appropriate for n=10.

**The inferential core — the breadth-matched null model.** Observed similarity **must** rise
mechanically as disclosure breadth grows: two banks each mentioning 20 of 25 technologies
cannot have a low Jaccard. Mean breadth rises from 5.1 to 16.6 technologies per bank-year,
so the raw trend is uninterpretable on its own.

The null uses **curveball (checkerboard) swaps** on the binary bank × technology matrix,
preserving **both**:
- **row sums** — each bank's disclosure breadth, and
- **column sums** — each technology's prevalence,

re-randomising only *which* technologies each bank mentions. 200 randomisations per year,
seed 42. The code asserts that both margins are preserved and that the matrix actually
changes.

**Decision rule.** If `excess = observed − null_mean` **rises** over time, convergence is
genuine. If `excess` is **flat** while raw similarity rises, the rise is a
disclosure-volume artefact and the convergence claim must be withdrawn. This test takes
precedence over any single robustness check.

**Other questions.** Centrality trajectories (per-bank Mann-Kendall on weighted degree);
community persistence (Jaccard of membership sets against the best-matching successor
community); per-technology `co_mention_rate` (what drives measured similarity) reported
*alongside* `discriminative_rate` (what actually separates banks) — a ubiquitous
technology scores high on the first and near zero on the second.

**2026.** Kept in the panel and in every network, flagged by `source_regime`. It appears
only in news and job-ad sources, never in report data, so its levels are never compared
with the report-measured years — see `PROJECT_REPORT.md` §F5 and robustness family R9,
which reports every trend with 2026, without 2026, and on a fixed technology set.

---

## Step 9. Robustness — `notebooks/09_robustness.ipynb`

**Purpose.** Test whether the headline conclusion survives alternative defensible choices.

**What is held fixed as "the result".** The **time trend in mean similarity** (sign and
significance), not its level — levels necessarily shift under any reweighting, so testing
them would be a category error.

| Check | Threat tested | Specifications |
|---|---|---|
| R1 | measure choice | Jaccard, IDF-Jaccard, cosine, weighted Jaccard |
| R2 | construct choice | A vs B vs **A\|199** (sample-matched) |
| R3 | threshold choice | 14 binarisation schemes |
| R4 | incomplete reports | drop affected banks; drop 2016–17 |
| R5 | **over-prevalent technologies** | drop umbrella; drop prevalence>0.75; informative band only; IDF weights |
| R6 | taxonomy | 11-category axis; **25 leave-one-technology-out runs** |
| R7 | **OCR error** | drop all 70 OCR bank-years; drop DEGRADED banks |
| R8 | **document volume** | long-document subsample; short-document subsample |

R5, R7 and R8 are the checks that matter most: they target the three mechanisms that could
manufacture a trend without convergence — boilerplate ubiquity, degraded extraction, and
growing report length. Centrality-rank stability between A and A|199 is reported as a
Spearman correlation per year.

---

## Step 10. Visualisation — `notebooks/10_visualization.ipynb`

**Purpose.** Ten print-ready figures, one idea each.

**Encoding decisions, all stated on the figures.** Node size = weighted-degree centrality;
node colour = Louvain community; edge width = Jaccard. Only edges above each year's 75th
percentile are drawn, and the cutoff value is printed on every panel — otherwise a
near-complete graph renders as an unreadable disc. The Okabe-Ito colour-blind-safe palette
is used throughout; every figure carries a data-source line. The community-evolution figure
states that Louvain ids are arbitrary labels and **not comparable across years**.

---

## Research assumptions used

1. **Disclosure ≠ adoption.** Edges measure disclosure similarity. Researcher-approved
   framing (Q1); adoption is treated as an unverified latent construct.
2. **Source A defines the technology axis**, because it is the only extraction with
   complete 270-cell coverage.
3. **A report read in full with no keyword is a true 0**, not missing.
4. **A bank-year with no collected report is missing**, never 0.
5. **Presence/absence is the primary primitive**, because it is length-invariant and the
   corpus's dominant artefact is document length.
6. **Report language reflects the reporting year.** Annual reports are retrospective, so a
   completion claim is attributed to the report's fiscal year.
7. **The 27 banks are the population**, not a sample; no sampling inference is drawn.
8. **Rule-based status labels are reproducible, not validated.** No accuracy metric is
   published without ground truth.

## Methodological limitations

See `docs/PROJECT_REPORT.md`. The four that most constrain interpretation: no access to source
documents (inherited extraction, unauditable); OCR bias correlated with bank size (70/270
documents, 2.1× fewer words); coverage asymmetry between the mention and implementation
layers (270 vs 199 cells); and no ground truth for the status classifier.
