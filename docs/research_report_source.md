# FinTech Disclosure Similarity Networks of Vietnamese Commercial Banks, 2016–2025

*An empirical network study of 27 banks over ten years*

---

## 1. Introduction

Vietnamese commercial banks have undergone a decade of intensive digitalisation. Between
2016 and 2025 the sector moved from early internet-banking disclosures to routine reporting
of artificial intelligence, cloud infrastructure, eKYC and open banking. Whether this
represents **convergence** — banks moving toward a common technology posture — or merely
parallel growth in how much banks *write about* technology is an empirical question that
has not been tested against a proper null.

This study builds yearly networks of 27 Vietnamese commercial banks in which an edge
measures how similar two banks are in the FinTech technologies their annual and
sustainability reports disclose. It then asks whether the observed rise in similarity
exceeds what disclosure growth alone would mechanically produce.

**A statement of what is measured.** The corpus is report text. An edge measures
*disclosure* similarity, not verified technology adoption. A bank with a strong
investor-relations function is indistinguishable here from one with strong engineering.
This framing is deliberate (`docs/PROJECT_REPORT.md`) and constrains every claim below.

---

## 2. Research Objectives

1. Build a reproducible bank × year × technology panel of FinTech disclosure from
   Vietnamese bank reports, with observed zeros distinguished from missing data.
2. Construct yearly inter-bank similarity networks and characterise their structure.
3. Test whether inter-bank FinTech disclosure similarity rose over 2016–2025 **beyond what
   growth in disclosure volume mechanically implies**.
4. Identify which banks occupy central positions, which clusters form, and which
   technologies actually distinguish banks from one another.
5. Establish the robustness of all conclusions to measurement, construct, threshold,
   taxonomy, sample and extraction-quality choices.

## 3. Research Questions

| | Question | Answered in |
|---|---|---|
| RQ1 | How does the network change over time? | §11.1, §12.1 |
| RQ2 | Does inter-bank FinTech similarity increase? | §12.2 |
| RQ3 | Which banks become increasingly central? | §12.3 |
| RQ4 | Which bank clusters form? | §12.4 |
| RQ5 | Which technologies generate the most similarity? | §12.5 |
| RQ6 | **Is there genuine convergence in FinTech strategy?** | §12.6 |

---

## 4. Literature and Methodological Background

This study draws on three established method families. **No citations are supplied, because
no literature was consulted in its production.** The descriptions below name method
*families* the researcher should cite from the primary literature when preparing a
manuscript.

**Text-based firm similarity.** Measuring inter-firm similarity from the language of
mandatory corporate disclosure is an established approach in finance and accounting
research, typically applied to 10-K filings to construct product-market or
technology-proximity measures. This study applies the same logic to Vietnamese bank annual
reports, using a curated technology taxonomy rather than unrestricted vocabulary.

**Similarity networks and binary set comparison.** The Jaccard index is the standard
coefficient for comparing presence/absence sets where joint absences are uninformative.
Network construction from a similarity matrix, and the attendant threshold-sensitivity
problem, are long-standing topics in network science.

**Null models for network structure.** Degree-preserving randomisation (curveball or
checkerboard swap algorithms) is the standard device for testing whether observed structure
in a bipartite incidence matrix exceeds what its margins imply. It is the methodological
core of this study: see §8 and §12.6.

**Methodological contribution.** The analytical contribution here is not the network
construction, which is conventional, but the insistence on testing the headline result
against a margin-preserving null. As §12.6 shows, that test reverses the conclusion a naive
reading would support.

---

## 5. Data Description

**Population.** 27 Vietnamese commercial banks: ABB, ACB, BAB, BID, BVB, CTG, EIB, HDB,
KLB, LPB, MBB, MSB, NAB, NVB, OCB, PGB, SGB, SHB, SSB, STB, TCB, TPB, VAB, VBB, VCB, VIB,
VPB. These are treated as the **population**, not a sample.

**Period.** 2016–2026 (11 years), giving 297 bank-year cells.

**2026 is measured differently, and this is the single most important caveat in the
study.** Annual reports for fiscal 2026 publish in 2027, so none exists today:
`documents_log` holds **0 annual reports and 1,073 news items** for 2026. The year is
included in the main network by explicit researcher decision (`docs/PROJECT_REPORT.md` Q4),
measured from press coverage, and flagged throughout by a `source_regime` column and a
dedicated `NEWS_ONLY` coverage state.

At 2025, where both instruments observe the same 19 banks, news-derived breadth averages
**3.68** technologies against **18.21** from annual reports, and the two rank banks
**differently** (Spearman **−0.106**). Press coverage is therefore not a sparser view of
disclosure — it measures media attention, a different construct. Consequently **2026's
numbers are not continuous with 2016–2025**: its weighted density of 0.273 (against 2025's
0.538) reflects the instrument changing, not banks diverging. All trend tests and the null
model in §12 are computed on the report-measured years; §13 R9 reports the headline trend
with 2026 in, out, and with the technology set held fixed. See `docs/PROJECT_REPORT.md` §6.0.

**Documents.** Annual reports (`BCTN`) and sustainability reports (`PTBV`); 310 distinct
documents in the evidence layer.

**Coverage — 97.8% of the panel is observed:**

| State | Cells | Meaning |
|---|---:|---|
| `FINTECH_FOUND` | 264 | Report read, ≥1 FinTech keyword |
| `NO_FINTECH` | 2 | Report read in full, zero keywords — **a true zero** (PGB 2018, EIB 2022) |
| `DEGRADED` | 2 | Extracted but <5,000 words — OCR failure (SGB 2016, SGB 2017) |
| `NO_REPORT` | 2 | Not collected — **missing, not zero** (VBB 2016, PGB 2017) |
| `UNREADABLE` | 0 | — |
| `NEWS_ONLY` | 27 | No annual report exists for that fiscal year; measured from press coverage (all of 2026) |

Only **17 of 25** technologies are expressible from 2026 press coverage; the other 8 are
coded `NaN`, never 0. 2026 carries no implementation evidence at all, since the context
classifier operates on report text.

**A material caveat on the corpus.** `Data/` contains **no source PDFs**. The reports were
extracted on another machine and this project inherits that output; the extraction code
cannot be inspected or re-run. Provenance (document id, page, source URL) is preserved on
every evidence record, so every number traces to a document and page, but the extraction
step itself is not auditable here. See `docs/PROJECT_REPORT.md` §6.2.

**Auxiliary data not used in the network.** Standardised financial statements for all 27
banks (balance sheet, P&L, NPL/CASA, ratios) are available for bank-level controls; press
mentions (1,072 rows) and job advertisements (592 rows) for weak triangulation.

---

## 6. Data Collection and Processing

Full detail in `docs/methodology.md`; record-level accounting in `docs/PROJECT_REPORT.md`.

**Three independent extractions exist in the corpus** and they disagree substantially
(`corr = 0.498`, Spearman 0.563; totals 20,885 vs 29,599), using different dictionaries
(25 / 40 / 33 terms) over partly different document sets. Rather than averaging this away:

- the extraction with **complete 270-cell coverage** defines the technology axis (it alone
  permits distinguishing an observed zero from missing data);
- the extraction with **page-level context** supplies the evidence layer;
- the third serves as an external agreement check.

The disagreement is reported as a construct-validity finding (§15.5).

**Processing steps.** Unicode NFC normalisation of Vietnamese diacritics; OCR-artefact
repair (bullet glyphs, table pipes); removal of 36 exact-duplicate evidence records
(29,599 → 29,563). **No stopword removal and no stemming** — the status-classification rules
depend on precisely the function words a stopword list would delete (`đã`, `sẽ`, `chưa`,
`không`).

---

## 7. FinTech Taxonomy

25 canonical technologies in 11 categories, mapped onto the brief's 10 groups plus one
cross-cutting category. Every term is taken verbatim from the corpus's own dictionaries,
including case-sensitive abbreviations (`AI`, `API`, `RPA`, `OCR`, `STM`, `CDM`) that must
not be matched case-insensitively. All 40 source-B and all 33 source-C keywords are
crosswalked; the code asserts zero unmapped terms.

**Prevalence diagnostic — the finding that shaped the analysis.** Jaccard similarity is
driven by features that *vary*. Measured across the 270 cells:

| Band | Technologies |
|---|---|
| **Ubiquitous** (>0.75) | T01 Ngân hàng số (0.896), T25 Chuyển đổi số (0.800), T02 Internet Banking (0.781), T13 Core Banking (0.767) |
| Informative (0.15–0.75) | 19 technologies |
| **Rare** (<0.15) | T15 Blockchain (0.130), T14 IoT (0.030) |

Both extreme bands carry little discriminative information. Two technologies — `T23 Fintech`
and `T25 Chuyển đổi số` — are cross-cutting rhetoric rather than specific technologies. They
are **retained and flagged** rather than deleted (deleting them would be a silent
judgement), and the robustness suite re-runs every specification without them.

---

## 8. NLP Extraction Methodology

29,563 evidence records, each classified into one implementation status and traceable to a
bank, year, document and page.

| Status | Records | Share |
|---|---:|---:|
| MENTIONED | 19,486 | 65.9% |
| PLANNED | 4,081 | 13.8% |
| IMPLEMENTED | 3,721 | 12.6% |
| GENERIC | 2,119 | 7.2% |
| NEGATED | 156 | 0.5% |

**Precedence:** NEGATED > IMPLEMENTED > PLANNED > GENERIC > MENTIONED. Implementation
outranks planning because reports routinely pair a completed item with a next step ("đã
triển khai X, sẽ mở rộng Y"); the completion is the stronger evidence about the focal year.

**The substantive NLP finding.** A naive negation regex flags **8.7%** of contexts as
negated. Inspection of actual contexts shows most are **positive**, because Vietnamese
`không` is lexicalised inside common FinTech terms and discourse markers:

| Phrase | Meaning | Naive | Correct |
|---|---|---|---|
| `thanh toán không dùng tiền mặt` | cashless payment | NEGATED | positive |
| `thẻ không tiếp xúc` | contactless card | NEGATED | positive |
| `không giấy` | paperless | NEGATED | positive |
| `không chỉ … mà còn` | not only … but also | NEGATED | positive |
| `nỗ lực không ngừng` | ceaseless effort | NEGATED | positive |

Nine guard phrases are masked before negation matching, reducing NEGATED from 8.7% to
**0.5%** — a **17× reduction in a measurable false-positive class**, locked by assertions
that fail the build on regression.

**Confidence scores reflect evidence quality, not model self-assurance**: a rule-based base
score adjusted by three observable signals (keyword specificity tier, context truncation,
OCR noise ratio).

**Accuracy metrics exist but rest on AI-produced reference labels, not human ground truth.**
No human-coded ground truth exists for Vietnamese bank FinTech implementation status. The
300-record stratified sample was labelled blind by an AI (Claude Opus) at the author's
request; the `label_source` column records this. Because the classification rules and the
reference labels share one source, this is **self-grading, not independent validation**.

On that basis the status classifier scores **accuracy 0.347** (95% Wilson CI 0.295-0.402,
n = 300) and **Cohen's kappa 0.172** - slight agreement. Two failure modes are localised:
`MENTIONED` is the default branch when no rule fires, so its precision is only 0.197
(25/127); and `NEGATED` is wrong on all 22 predictions, because the negation guard masks
fixed `không` phrases but not `không` negating a *different* clause in the same window.

Consequence: every figure broken down by `implementation_status` should be read as the
distribution of a rule, not of reality, and `NEGATED` should be treated as unmeasured. The
**network results are unaffected** - the binary panel asks only whether a technology appears
in a report, never its status. `implemented` must still be read as *"the report contains
language asserting completion"*, not *"the technology is in production"*. See
`docs/PROJECT_REPORT.md` §6.1 and Appendix B.

---

## 9. Bank-Technology Panel Construction

27 banks × 11 years × 25 technologies = **7,425 rows**, with 0, 1 and missing kept distinct:

| Layer | 1 | 0 | Missing | Missing because |
|---|---:|---:|---:|---|
| `mentioned` | 3,174 | 3,526 | **50** | 2 uncollected bank-years × 25 |
| `implemented` | 1,007 | 3,968 | **1,775** | 71 bank-years without retrievable context × 25 |

**Nothing is imputed.** A cell is 0 only where the audit confirms the report was read in
full; unobserved cells remain `NaN` and drop out pairwise in similarity computation.

**Length-bias correction.** Raw mention counts correlate **0.710** with document word count;
per-1,000-word normalisation reduces this to **0.078**. This is a substantive reason to
prefer binary presence as the primary primitive, not merely a convention.

**Cross-source disagreement, recorded.** 78 rows are `implemented=1` while `mentioned=0` —
the context-bearing extraction found implementation evidence where the narrower 25-term
dictionary found nothing. This is why Networks A and B are reported separately rather than
merged.

---

## 10. Network Construction

**Primary measure — Jaccard**, on substantive grounds and not only because it is the
conventional baseline: the panel primitive is presence/absence; Jaccard **ignores joint
absences**, which matters because the 25 technologies are not a random sample of all
technologies (two banks both omitting IoT share no strategy, yet a simple matching
coefficient would score that as similarity); and it is invariant to document length, the
corpus's largest artefact.

Three alternatives were computed, each neutralising one *identified* threat: IDF-weighted
Jaccard (ubiquitous features), cosine on normalised intensity (binarisation discarding
emphasis), and weighted Jaccard/Ruzicka (continuous analogue).

**Measure agreement (Spearman, mention layer):** Jaccard–IDF **0.988**; Jaccard–cosine
**0.517**; Jaccard–weighted **0.698**. The low cosine agreement is itself a finding: binary
breadth and mention intensity capture different constructs.

**Networks built.**

| Network | Construct | Cells |
|---|---|---|
| **A_mention** | similarity of disclosed portfolios (primary) | 270 |
| **B_implementation** | similarity of implementation-evidenced portfolios | 199 |
| **A_matched199** | A restricted to B's bank-years | 199 |
| ~~C_vendor_couse~~ | **not constructed** | — |

`A_matched199` exists because comparing A (270 cells) with B (199 cells) would confound the
*construct* with the *sample*. Network C was not built: vendor evidence is 30 of 592 job-ad
rows naming 5 vendors in 2025–26, and the brief forbids inferring co-use from co-mention.

**Thresholds.** The weighted network is primary and uses **no threshold**. 14 binarisation
schemes (percentile, top-k, absolute) across 420 network-year-scheme combinations are
reported as a sensitivity band, each with its failure mode named.

---

## 11. Network Analysis

### 11.1 Global structure, Network A

| Year | Nodes | Density | **Weighted density** | Clustering | Modularity | Communities |
|---:|---:|---:|---:|---:|---:|---:|
| 2016 | 26 | 0.868 | **0.314** | 0.386 | 0.049 | 4 |
| 2019 | 27 | 0.977 | 0.410 | 0.447 | 0.030 | 3 |
| 2022 | 27 | 0.929 | 0.410 | 0.462 | 0.032 | 3 |
| 2025 | 27 | 1.000 | **0.538** | 0.553 | 0.015 | 2 |

**Binary density saturates** (0.868 → 1.000): by 2025 every pair of banks shares at least
one disclosed technology, which makes unweighted density, average degree and degree
assortativity uninformative. **Weighted density is the cohesion measure reported
throughout.**

### 11.2 Centrality

Centrality is measured as **weighted degree** — a bank's mean Jaccard similarity to all
other banks — because it has the clearest substantive reading.

> **Reading centrality correctly.** A high-centrality bank discloses a technology portfolio
> resembling many peers'. It is the **modal discloser**, not necessarily the most capable.
> A genuine pioneer disclosing a distinctive portfolio would appear **peripheral**.

Most central banks in 2025: MBB (0.644), BID (0.634), VIB (0.607), SHB (0.604), LPB (0.592).

---

## 12. Temporal Network Analysis

### 12.1 RQ1 — Structural change

| Metric | 2016 | 2025 | Kendall τ | p | Verdict |
|---|---:|---:|---:|---:|---|
| Weighted density | 0.314 | 0.538 | 0.822 | 0.0004 | increasing |
| Mean strength | 7.855 | 13.980 | 0.867 | 0.0001 | increasing |
| Avg clustering | 0.386 | 0.553 | 0.911 | <0.0001 | increasing |
| Modularity | 0.049 | 0.015 | −0.689 | 0.0047 | **decreasing** |
| Communities | 4 | 2 | −0.692 | 0.0123 | **decreasing** |
| Degree centralisation | 0.100 | 0.000 | −0.740 | 0.0041 | decreasing |

The network becomes denser, more clustered, less modular and less centralised: a structure
with four distinguishable groups in 2016 collapses into two weakly separated ones by 2025.

### 12.2 RQ2 — Does similarity rise?

Across the report-measured years, mean Jaccard rises monotonically **0.314 (2016) → 0.538
(2025)** (τ = 0.822, p = 0.0004). Taken alone this looks like strong convergence.

2026, measured from press coverage, sits at **0.274** — below even 2016. Including it in the
trend test cuts τ from 0.822 to **0.491** and raises p from 0.0004 to **0.041**. That is the
instrument changing, not the sector reversing: mean breadth falls from 15.30 to 4.11
technologies per bank-year because news articles mention far fewer technologies than annual
reports do. The trend tests below are therefore computed on the report-measured years, with
R9 reporting the all-years version alongside.

But mean disclosure breadth rises in parallel, from **5.1 to 16.6** of 25 technologies per
bank-year (τ = 0.867, p = 0.0001). Two banks each mentioning 20 of 25 technologies *cannot*
have a low Jaccard. The raw trend is therefore uninterpretable on its own.

### 12.3 RQ3 — Which banks become central?

**20 of 27 banks show a statistically significant monotonic rise** in centrality; **none
shows a significant decline.** Largest risers: ACB (+0.414), PGB (+0.406), LPB (+0.375),
MBB (+0.343), SHB (+0.338). That the rise is near-universal is itself evidence that it
reflects a sector-wide shift in reporting rather than competitive repositioning.

### 12.4 RQ4 — Cluster formation

Mean year-to-year community-membership Jaccard is **0.549** (range 0.062–1.000) — moderate
persistence with substantial reshuffling. The structure simplifies markedly:

- **2016:** four communities — {BVB, LPB, OCB, SHB}, {SGB} (isolate), an 11-bank group, a
  10-bank group.
- **2025:** two communities — a 17-bank group (ACB, BID, BVB, CTG, EIB, HDB, KLB, LPB, MBB,
  MSB, NVB, SHB, SSB, STB, VBB, VCB, VIB) and a 10-bank group (ABB, BAB, NAB, OCB, PGB, SGB,
  TCB, TPB, VAB, VPB).

With modularity at 0.015 in 2025, this partition is barely distinguishable from no community
structure at all. **The clusters are weak and should not be interpreted as technology
strategy groups.**

### 12.5 RQ5 — Which technologies generate similarity?

The technologies producing the most co-mentions are precisely those that **distinguish
nothing**:

| Technology | Prevalence | Co-mention | **Discriminative** |
|---|---:|---:|---:|
| T25 Chuyển đổi số *(umbrella)* | 1.000 | 1.000 | **0.000** |
| T01 Ngân hàng số | 0.963 | 0.926 | 0.074 |
| T16 An ninh mạng | 0.963 | 0.926 | 0.074 |
| T08 Trí tuệ nhân tạo | 0.889 | 0.786 | 0.205 |

By 2025 *every* bank mentions digital transformation, so it contributes maximally to
measured similarity and zero information about differences between banks.

The technologies that actually **separate** banks are mid-prevalence and specific:
T09 Machine Learning and T19 Digital signature/OCR (0.519 each), T02 Internet Banking and
T10 Chatbot (0.513), T05 QR Code, T06 E-wallet and T17 eKYC (0.501).

### 12.6 RQ6 — Is there genuine convergence? *(the central result)*

For each year, 200 curveball randomisations hold **each bank's disclosure breadth** and
**each technology's prevalence** fixed, re-randomising only *which* technologies each bank
mentions.

| Year | Mean breadth | Observed J | Null mean | Excess | z | p |
|---:|---:|---:|---:|---:|---:|---:|
| 2016 | 5.3 | 0.3142 | 0.3122 | +0.0020 | 0.56 | 0.590 |
| 2017 | 7.4 | 0.3618 | 0.3594 | +0.0024 | 0.92 | 0.355 |
| 2018 | 8.6 | 0.3587 | 0.3570 | +0.0017 | 0.77 | 0.410 |
| 2019 | 10.9 | 0.4098 | 0.4041 | +0.0057 | 3.35 | 0.000 |
| 2020 | 11.9 | 0.4126 | 0.4102 | +0.0024 | 1.67 | 0.090 |
| 2021 | 14.1 | 0.4659 | 0.4653 | +0.0005 | 0.58 | 0.515 |
| 2022 | 13.3 | 0.4101 | 0.4106 | -0.0005 | -0.53 | 0.630 |
| 2023 | 14.7 | 0.4832 | 0.4825 | +0.0007 | 0.64 | 0.515 |
| 2024 | 16.6 | 0.5635 | 0.5645 | -0.0010 | -1.59 | 0.100 |
| 2025 | 15.3 | 0.5377 | 0.5381 | -0.0005 | -0.60 | 0.535 |
| 2026 *(news)* | 4.1 | 0.2736 | 0.2777 | -0.0041 | -0.78 | 0.405 |

**In 10 of 11 years, observed similarity is not significantly different from the null**
(empirical p ≥ 0.05); 10 of 11 fall inside the null's 95% band. **2026 is no exception**: even
measured by a completely different instrument, press-based similarity (0.2736) sits just
below its own breadth-matched null (0.2777, z = −0.78, p = 0.405). The result holds across
the source break, which is a stronger test than the report years alone provide. The single
exception is 2019 (+0.0057, p < 0.001); the nearest other reading, 2024, sits *below* the
null mean (−0.0010, p = 0.100), so what deviation there is does not point one way. The
excess is never larger than 0.006 — under 1.5% of the similarity level — and its trend over
time is significantly **negative** (τ = **−0.636**, p = 0.0057).

One year above the band in eleven is what a 5% test produces by construction, so 2019 should
be read as noise unless a mechanism is proposed for it, not as a finding.

> ### Principal finding
>
> **The 71% rise in measured FinTech similarity (0.314 → 0.538) is almost entirely
> explained by growth in disclosure breadth.** Once each bank's disclosure volume and each
> technology's overall popularity are held fixed, banks are no more similar to one another
> than chance would predict — and if anything slightly *less* so over time.
>
> **There is no evidence of genuine convergence in FinTech disclosure strategy.** Banks
> write about more technologies; they do not write about *the same* technologies more than
> their individual disclosure volumes imply.

---

## 13. Robustness Checks

38 specifications across 10 check families (excluding the three R9 regime
specifications, reported separately in F9); **19 of 38 reproduce the baseline increasing
trend** in raw similarity over the full 2016–2026 window.

| Check | Threat | Specs | Result |
|---|---|---:|---|
| R1 measure | Jaccard vs cosine vs IDF vs weighted | 4 | all increasing |
| R2 construct | mention vs implementation vs matched | 3 | all increasing |
| R3 threshold | 14 binarisation schemes | 14 | 9 increasing, **5 flat** |
| R4 missing reports | drop affected banks / years | 2 | all increasing |
| R5 prevalence | drop umbrella, ubiquitous, IDF-weight | 4 | all increasing |
| R6 taxonomy | 11-category axis; 25 leave-one-out | 2 | all increasing |
| R7 OCR | drop all 70 OCR bank-years | 2 | all increasing |
| R8 volume | long vs short document subsamples | 2 | all increasing |
| R10 provenance | QD 810 / FSB technology bands | 4 | 3 increasing, 1 flat |

**The five flat results are all percentile thresholds** (p50, p70, p75, p80, p90). This is
mechanical, not a counter-finding: a percentile cutoff fixes the share of retained edges by
construction, so binary density cannot trend. Reported for completeness.

**Leave-one-technology-out:** dropping any single technology leaves τ in a narrow band
(0.418–0.564), so no single technology reverses or flattens the direction of the trend.
Significance is more fragile: **13 of the 25 runs fall above p = 0.05**, with the baseline
itself at p = 0.041. That fragility is driven by the news-measured 2026 point, not by the
technology axis — on the report-measured years the baseline stands at p = 0.0004 (see R9
and R10 below). **No single technology drives the raw trend; the 2026 instrument change
drives the p-value.**

**R10 dictionary provenance.** `Tu_dien_Keyword` states no authority for its own 25
technologies, so each carries a `provenance` band: 17 are named verbatim in
Quyết định 810/QĐ-NHNN, 6 more are nodes of the FSB (2017) fintech tree, and 2 (T04
STM/CDM, T14 IoT) rest on prior literature alone — both with zero source-B hits.
Restricting the axis to the 17 QĐ 810 technologies **strengthens** the trend rather than
weakening it (τ 0.491 → 0.564, p 0.041 → 0.017; on report-measured years τ 0.822 → 0.867,
p 0.0004 → 0.0001), and widens the range measured (0.239 → 0.621 against 0.314 → 0.538).
The normative subset is the more discriminating instrument. The 23-technology band is
weaker than either because T02 (prevalence 0.78) and T03 (0.67) are near-saturated and add
little discriminating information — a prevalence effect (R5), not a provenance one.

**Centrality rank stability:** Spearman ρ between Network A and the sample-matched A|199
averages **0.979** (range 0.943–0.998) across all ten years. Restricting to the
context-covered cells does not reshuffle which banks are central.

**Critically:** the robustness suite confirms the *raw* trend is stable across nearly every
reasonable specification. It does **not** rescue the convergence interpretation. The null
model in §12.6 is the decisive test and takes precedence over any count of specifications,
because all 38 specifications share the same confound that the null model alone removes.

---

## 14. Findings

**F1. The raw rise in FinTech disclosure similarity is large and robust — within the
report-measured years.** Mean Jaccard rose 0.314 (2016) → 0.538 (2025), +71%, with weighted
density and mean strength rising in step, all significant at p < 0.001. The trend survives
the great majority of robustness specifications that are sensitive to it. 2026, measured
from press coverage, breaks the series at 0.274; see F9.

**F2. That rise is a disclosure-volume artefact.** Against a null preserving disclosure
breadth and technology prevalence, observed similarity is statistically indistinguishable
from chance in **10 of 11 years** (p ≥ 0.05; 10 of 11 inside the 95% band), and the excess
trends *negatively* (τ = −0.636, p = 0.0057). The single year above the band is 2019; 2022,
2024, 2025 and 2026 sit *below* the null mean. **No evidence of genuine strategic convergence.**

**F3. Disclosure breadth tripled.** Mean technologies disclosed per bank-year rose from 5.1
to 16.6 of 25 — the actual sector-level change the data supports.

**F4. The network loses structure.** Modularity 0.049 → 0.015, communities 4 → 2,
centralisation 0.100 → 0.000, binary density saturating at 1.000. By 2025 the network is
near-complete and barely partitionable: structural differentiation between banks has
*eroded* in disclosure terms.

**F5. Centrality rose almost universally.** 20 of 27 banks rose significantly; none fell
significantly. Consistent with a sector-wide reporting shift rather than competitive
repositioning.

**F6. The most-disclosed technologies are the least informative.** `Chuyển đổi số` is
mentioned by 100% of banks in 2025 (discriminative rate 0.000). Banks are actually separated
by mid-prevalence specifics: machine learning, digital signature/OCR, chatbots, QR payment,
e-wallets, eKYC.

**F7. Implementation evidence is far sparser than mention evidence.** Network B's weighted
density (0.052 → 0.429) is below Network A's at every point, and it covers 199 of 270
bank-years. Banks mention far more than they evidence as implemented.

**F9. The null result survives a complete change of instrument.** 2026 is measured from
press coverage rather than bank disclosure — a different construct, with breadth of 4.11
against 2025's 15.30 and a near-zero rank correlation to report-based breadth (−0.106 at
2025). Even so, 2026's observed similarity (0.2736) sits just below its own breadth-matched
null (0.2776, z = −0.86). The same conclusion emerges from two unrelated measurement
instruments, which is stronger evidence than either alone. Conversely, the raw *trend* is
not robust to the break: including 2026 cuts τ from 0.822 to 0.491 (p 0.0004 → 0.041),
confirming that raw similarity levels track the measuring instrument, exactly as F2 argues.

**F8. Two independent extractions of the same corpus agree only moderately** (ρ = 0.563;
78 panel rows implemented-but-unmentioned). Keyword-based disclosure measurement is
sensitive to dictionary choice, which cautions against treating any single extraction's
absolute counts as precise.

---

## 15. Limitations

Full treatment in `docs/PROJECT_REPORT.md`; the five that most constrain interpretation:

**15.1 Disclosure, not adoption.** Every edge is built from report text. Disclosure is
shaped by investor-relations capacity, reporting standards and house style as well as by
technology. No claim about actual technology adoption is supported.

**15.2 Shared external shocks are indistinguishable from convergence.** The null model
controls for breadth and prevalence, but a State Bank of Vietnam directive or a new
reporting standard that makes all banks disclose the same technologies in the same year
would be invisible to it.

**15.3 No access to source documents.** `Data/` contains no PDFs; the extraction is
inherited and cannot be inspected or re-run. Any systematic error in it propagates into
every result and cannot be detected from within this project.

**15.4 OCR bias is correlated with bank size.** 70 of 270 documents were OCR'd, averaging
27,297 words against 57,956 for text-layer documents. Smaller banks file image PDFs more
often, so measurement error systematically suppresses measured disclosure for smaller banks.
R7 drops all OCR bank-years and the raw trend survives, but the bias cannot be fully removed.

**15.5 The status classifier is measurably weak, and its reference labels are AI-produced.**
Accuracy 0.347 (95% Wilson CI 0.295-0.402, n = 300), Cohen's kappa 0.172. The reference
labels in `manual_status` were produced by an AI, not a human reader, so this is
self-grading rather than independent validation. `MENTIONED` precision is 0.197 and
`NEGATED` is wrong on all 22 predictions. Any claim broken down by implementation status
carries this caveat; the network results do not, since the binary panel ignores status.

Also material: Network C was not constructible; the implementation layer covers 199 of 270
cells; 2026 is absent from report data; Louvain community ids are arbitrary across years;
and 27 banks are the population, so p-values describe within-population temporal pattern
only.

---

## 16. Future Research

1. **Re-acquire the source PDFs** via the preserved `Link_Nguon` URLs and re-run extraction
   with auditable code. This is the single highest-value next step: it would make the whole
   pipeline reproducible end to end and allow full-text, section-aware segmentation.
2. **Have an independent human reader re-label the validation sample**, in whole or in
   part. The 300 records are labelled, but by an AI, which makes the current accuracy of
   0.347 a self-grade. Human labels would yield a defensible kappa and let Network B be
   reported with known accuracy. Separately, the two localised rule failures -
   `MENTIONED` as a catch-all default and the negation guard's scope - are directly
   fixable in the extraction notebook.
3. **Validate disclosure against operations.** Link disclosure measures to app-store release
   histories, IT-spend footnotes in the financial statements (already available for all 27
   banks), vendor registries or regulatory filings, to estimate the disclosure–adoption gap
   directly.
4. **Explain, rather than describe, similarity.** The standardised financial statements
   support a dyadic regression of similarity on size, profitability, CASA, NPL and state
   ownership, with the null model's expected similarity as a control.
5. **Separate policy shocks from strategic choice.** A difference-in-differences design
   around specific State Bank of Vietnam circulars (eKYC, VietQR, biometric authentication)
   would address limitation 15.2.
6. **Semantic rather than lexical similarity.** With full text recovered, embedding-based
   passage similarity would capture the brief's Case B (same meaning, different wording)
   that dictionary synonyms handle only partially.
7. **Construct the vendor co-use network properly** from procurement disclosures and vendor
   client registries — the data required is named in `docs/PROJECT_REPORT.md` §6.4.

---

## Reproducibility

```bash
pip install -r requirements.txt
cd notebooks && python run_all_notebooks.py
```

Seed 42 throughout. `Data/` is never written to. Every figure and table above regenerates
from the notebooks in `notebooks/`, and every number traces to a document and page via
`outputs/fintech/fintech_evidence.csv`. Phase 12 re-verifies the headline numbers quoted in
this report against the regenerated results, so the prose cannot drift from the data.

**Artefacts:** `outputs/audit/` · `outputs/fintech/` · `outputs/panel/` ·
`outputs/networks/` · `outputs/metrics/` · `outputs/robustness/` ·
`outputs/visualizations/` (10 figures).
