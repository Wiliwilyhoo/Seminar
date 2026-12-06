# Processing Log

Record counts before and after every step, rows dropped, and why. Regenerate any figure
here by running the corresponding phase; per-phase logs are in `logs/`.

---

## Phase 01 — Data audit

| Operation | In | Out | Dropped | Reason |
|---|---:|---:|---:|---|
| Enumerate `Data/` | — | 35 files | 0 | 29 xlsx + 6 csv; **no PDF/DOCX/TXT found** |
| Open and probe each file | 35 | 35 readable | **0** | no unreadable files |
| SHA-256 duplicate scan | 35 | 35 unique | 0 | no byte-identical duplicates |
| Resolve bank identity (3 sources joined) | — | 27 banks | 0 | all 27 present in keyword panel, financials and documents log |
| Build coverage grid | 27 × 10 | 270 cells | 0 | complete grid, no gaps |

**Coverage states assigned:** `FINTECH_FOUND` 264 · `NO_FINTECH` 2 (PGB 2018, EIB 2022) ·
`DEGRADED` 2 (SGB 2016, SGB 2017) · `NO_REPORT` 2 (VBB 2016, PGB 2017) · `UNREADABLE` 0.
**97.8% of the panel is observed.**

**Issues recorded, none silently dropped:**
- 2 bank-years have no collected report → coded missing, never 0.
- 2 bank-years extracted under 5,000 words (SGB 2016: 3,499 words / 9 pages; SGB 2017:
  4,766 / 10) → flagged `DEGRADED`, values retained with a flag.
- 70 of 270 documents (26%) were OCR'd; they average 27,297 words vs 57,956 for text-layer
  documents → carried as `extraction_method` for robustness check R7.
- `documents_log` contains 44 `NEEDS_OCR` rows and 1 hard extraction error (a KLB 2019
  PDF); these belong to the auxiliary source, not the panel axis.

---

## Phase 02 — Taxonomy

| Operation | In | Out | Dropped | Reason |
|---|---:|---:|---:|---|
| Read source-A dictionary | 25 rows | 25 technologies | 0 | defines the canonical axis |
| Map to brief's categories | 25 | 11 categories | 0 | 10 brief groups + 1 cross-cutting |
| Crosswalk source B (`keyword_hits_raw`) | 40 keywords | 40 mapped | **0** | asserted zero unmapped |
| Crosswalk source C (`fintech_raw`) | 33 canonical | 33 mapped | **0** | asserted zero unmapped |
| Total crosswalk rows | — | 99 | — | one row per (technology, source, term) |

**Decisions:** source A defines the axis because it is the only extraction covering all 270
cells. Case-sensitive abbreviations (`AI`, `API`, `RPA`, `OCR`, `STM`, `CDM`, `Cloud`,
`Agile`) are kept separate from case-insensitive terms. Umbrella terms `T23 Fintech` and
`T25 Chuyển đổi số` are **retained and flagged**, not deleted — deleting them would be a
silent judgement; robustness check R5 re-runs everything without them.

**Prevalence diagnostic (share of 270 cells):** ubiquitous — T01 Ngân hàng số 0.896,
T25 Chuyển đổi số 0.800, T02 Internet Banking 0.781, T13 Core Banking 0.767; rare —
T14 IoT 0.030, T15 Blockchain 0.130. Both bands carry little discriminative information,
which is what motivates checks R5 and R6.

---

## Phase 03 — Evidence extraction

| Operation | In | Out | Dropped | Reason |
|---|---:|---:|---:|---|
| Load `keyword_hits_raw.csv` | 29,599 | 29,599 | 0 | — |
| Map keyword → technology | 29,599 | 29,599 | **0** | every keyword has a taxonomy home |
| Unicode NFC + OCR-artefact repair | 29,599 | 29,599 | 0 | normalisation, no record loss |
| **Exact-duplicate removal** | 29,599 | **29,563** | **36** | identical (bank, year, doc, page, keyword, context) = one observation reported twice, not independent evidence |
| Classify status | 29,563 | 29,563 | 0 | — |

**Status distribution:** MENTIONED 19,486 (65.9%) · PLANNED 4,081 (13.8%) ·
IMPLEMENTED 3,721 (12.6%) · GENERIC 2,119 (7.2%) · NEGATED 156 (0.5%).

**The one substantive text-processing intervention.** A naive negation regex flagged
**8.7%** of contexts. Inspection showed most were *positive*, because Vietnamese `không` is
lexicalised inside `thanh toán không dùng tiền mặt` (cashless), `thẻ không tiếp xúc`
(contactless), `không giấy` (paperless), `không chỉ` (not only) and `không ngừng`
(ceaselessly). Nine guard phrases are masked before negation matching:
**8.7% → 0.5%**, a 17× reduction in a measurable false-positive class, locked by assertions.

**No stopword removal and no stemming** — the status rules depend on exactly the function
words a stopword list would delete (`đã`, `sẽ`, `chưa`, `không`).

---

## Phase 04 — Panel construction

| Operation | In | Out | Dropped | Reason |
|---|---:|---:|---:|---|
| Melt source-A counts | 270 × 25 | 6,750 long rows | 0 | — |
| Reindex onto complete grid | 6,750 | **6,750** | 0 | 27 × 10 × 25, asserted exact |
| Join coverage state | 6,750 | 6,750 | 0 | supplies the 0-vs-missing decision |
| Join evidence aggregates | 6,750 | 6,750 | 0 | left join; absent = no evidence |

**Mention layer:** 3,174 ones · 3,526 zeros · **50 NaN** (2 uncollected bank-years × 25).
**Implementation layer:** 1,007 ones · 3,968 zeros · **1,775 NaN** (71 cells without
context × 25).

**Nothing is imputed.** Every 0 is backed by a `coverage_state` confirming the report was
read; unobserved cells stay `NaN` and drop out pairwise in similarity computation.

**Cross-source disagreement recorded:** 78 rows are `implemented=1` while `mentioned=0` —
source B found implementation evidence where source A's narrower 25-term dictionary found
nothing. This quantifies the 0.498 inter-source correlation at row level and is one reason
Networks A and B are reported separately rather than merged.

**Length-bias correction:** raw counts correlate **0.710** with document word count;
`mentions_per_1k_words` reduces this to **0.078**.

---

## Phase 05 — Similarity

| Operation | In | Out | Dropped | Reason |
|---|---:|---:|---:|---|
| Mention-layer pairs (10 years) | — | 3,458 | 0 | ≤ 27·26/2 per year |
| Implementation-layer pairs | — | 1,927 | — | fewer banks have context each year |
| **Insufficient-overlap rule** | 5,385 | 5,338 scored | **47 → NaN** | a pair needs ≥10 of 25 technologies observed in both banks; all 47 are in the implementation layer |

**Mean Jaccard (mention layer): 0.314 (2016) → 0.538 (2025).**
**Measure agreement (Spearman):** Jaccard–IDF **0.988** · Jaccard–cosine **0.517** ·
Jaccard–weighted **0.698**. The low cosine agreement is reported as a finding: binary
breadth and mention intensity capture different constructs.

---

## Phase 06 — Networks

| Operation | Out | Note |
|---|---:|---|
| Weighted matrices, Network A | 10 | `adjacency_matrix_2016..2025.csv`; symmetric, zero diagonal, entries ∈ [0,1] |
| Weighted matrices, all networks | 30 | A_mention, B_implementation, A_matched199 |
| Threshold grid | **420** rows | 3 networks × 10 years × 14 schemes |
| Edge list | 7,312 rows | all networks, all years, all four measures |

Networks: **A_mention** (270 cells, primary) · **B_implementation** (199 cells) ·
**A_matched199** (mention layer restricted to B's cells, so A-vs-B differences reflect the
construct, not the sample) · **C_vendor_couse — not constructed** (30/592 vendor rows,
5 vendors, 2025–26 only).

---

## Phase 07 — Network analysis

| Output | Rows |
|---|---:|
| `node_metrics.csv` | 666 bank-year-network records |
| `network_metrics.csv` | 30 network-years |
| `communities.csv` | 108 communities |

**Network A:** binary density 0.868 → 1.000 (**saturated** — almost every pair shares some
technology, so unweighted density, average degree and assortativity are uninformative);
**weighted density 0.314 → 0.538**, which is the cohesion measure actually reported.

**Two deviations recorded rather than suppressed:** weighted closeness is not bounded by 1
(distances d = 1 − w are below 1), so it is compared within a year only; degree
assortativity is NaN in complete-graph years by construction.

---

## Phase 08 — Temporal analysis

| Operation | Scale | Note |
|---|---|---|
| Mann-Kendall trend tests | 7 global metrics | non-parametric, appropriate for n=10 |
| **Breadth-matched null model** | **200 randomisations × 10 years** | curveball swaps preserving row sums (bank breadth) **and** column sums (technology prevalence); asserted in code |
| Centrality trajectories | 27 banks | per-bank Mann-Kendall on weighted degree |
| Community persistence | 9 year-pairs | membership-set Jaccard vs best-matching successor |
| Technology contribution | 25 × 10 | `co_mention_rate` reported beside `discriminative_rate` |

Mean disclosure breadth rises 5.1 → 16.6 of 25 technologies per bank-year, which is why the
convergence claim rests on *excess over the null* and never on the raw similarity trend.

---

## Phase 09 — Robustness

~35 specifications across 9 check families (R0 baseline, R1 measure, R2 construct,
R3 threshold, R4 missing reports, R5 prevalence, R6 taxonomy, R7 OCR, R8 document volume),
including **25 leave-one-technology-out runs**. Each re-estimates the headline quantity —
the *time trend* in mean similarity — because levels necessarily shift under any
reweighting and testing them would be a category error.

---

## Phase 10 — Visualisation

10 figures (`F01`–`F10`), each asserted non-empty (>20 KB). Yearly network panels draw only
edges above that year's 75th percentile, with the cutoff printed on the panel, because a
near-complete graph otherwise renders as an unreadable disc.

---

## Phase 11 — Validation

| Operation | Out | Note |
|---|---:|---|
| Stratified sample | **300** records | by predicted status × period × bank tier × technology category, seed 42; 352 strata with a floor of 1 so NEGATED (0.5%) survives |
| Scoring | **refused** | `manual_status` is unlabelled; no ground truth exists, so no precision/recall/F1 is published |

The scoring path was smoke-tested with simulated labels to confirm it works, then the
sample was restored to its unlabelled state. **No fabricated metric is stored anywhere in
`outputs/`.**

---

## Cumulative record accounting

```
35 files                   all readable, no duplicates
 └─ 270 bank-year cells    268 observed, 2 not collected
     ├─ 29,599 keyword hits
     │   └─ 29,563 evidence records        (−36 exact duplicates)
     └─ 6,750 panel rows                   (27 × 10 × 25, complete)
         ├─ mention:        3,174 / 3,526 / 50 NaN
         └─ implementation: 1,007 / 3,968 / 1,775 NaN
             └─ 5,385 pair-years           (47 NaN for insufficient overlap)
                 └─ 30 network-years, 666 node records, 108 communities
```
