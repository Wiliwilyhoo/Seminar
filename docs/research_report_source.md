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
measures how similar two banks are in the FinTech technologies their annual
reports disclose. It then asks whether the observed rise in similarity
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

**Period.** 2016–2025 (10 years), giving 270 bank-year cells, all measured from bank reports.

**2026 is a separate supplement.** No fiscal-2026 annual report has been published yet, so
2026 can only be observed through news coverage, which is a different instrument. It enters
no table, network, trend test or finding in the main text. Appendix A reports it on its own.

**Documents.** 268 annual reports. Ten bank-years of 2024–2025 (VCB, BID, CTG 2024; VCB, BID, CTG, TCB,
VPB, ACB, MSB 2025) were first collected as sustainability reports and later replaced by the annual
reports, counted with a rebuilt keyword counter. On 30 held-out reports that counter agrees with the
inherited data on presence in 99.7% of cells and on the exact count in 98.3%. The evidence layer holds
272 documents; it uses annual-report excerpts wherever they exist and falls back on a sustainability
report in five bank-years (BID 2023, MBB 2024, SHB 2024, TPB 2024, STB 2025).

**Coverage — 97.8% of the panel is observed:**

| State | Cells | Meaning |
|---|---:|---|
| `FINTECH_FOUND` | 264 | Report read, ≥1 FinTech keyword |
| `NO_FINTECH` | 2 | Report read in full, zero keywords — **a true zero** (PGB 2018, EIB 2022) |
| `DEGRADED` | 2 | Extracted but <5,000 words — OCR failure (SGB 2016, SGB 2017) |
| `NO_REPORT` | 2 | Not collected — **missing, not zero** (VBB 2016, PGB 2017) |
| `UNREADABLE` | 0 | — |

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
(`corr = 0.749`, Spearman 0.587; totals 22,158 vs 23,820), using different dictionaries
(25 / 40 / 33 terms) over partly different document sets. Rather than averaging this away:

- the extraction with **complete 270-cell coverage** defines the technology axis (it alone
  permits distinguishing an observed zero from missing data);
- the extraction with **page-level context** supplies the evidence layer;
- the third serves as an external agreement check.

The disagreement is reported as a construct-validity finding (F8, §14).

**Processing steps.** Unicode NFC normalisation of Vietnamese diacritics; OCR-artefact
repair (bullet glyphs, table pipes); removal of 36 exact-duplicate evidence records
(23,820 → 23,792). **No stopword removal and no stemming** — the status-classification rules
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

23,792 evidence records, each classified into one implementation status and traceable to a
bank, year, document and page.

| Status | Records | Share |
|---|---:|---:|
| MENTIONED | 15,311 | 64.4% |
| PLANNED | 3,513 | 14.8% |
| IMPLEMENTED | 3,174 | 13.3% |
| GENERIC | 1,650 | 6.9% |
| NEGATED | 141 | 0.6% |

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
300-record stratified sample was labelled blind by an AI at the author's
request; the `label_source` column records this. Because the classification rules and the
reference labels share one source, this is **self-grading, not independent validation**.

The sample was drawn before phase 00 replaced ten sustainability reports with annual
reports, so 44 of the 300 sampled excerpts no longer exist. The headline is scored on the
256 that do: **accuracy 0.363** (95% Wilson CI 0.307-0.424, n = 256) and **Cohen's kappa
0.185** - slight agreement. The full 300 give 0.347 and 0.172, so the replacement did not
change the conclusion; both are reported in `validation_populations.csv`.

That headline understates the rules in one specific way, which matters for knowing what to
fix. `MENTIONED` is not a predicted class: it is what the extractor emits when **no status
rule matched**, true of all 15,314 `MENTIONED` records (`rules_fired = none`, asserted in
notebook 11) and of 64.4% of the corpus. Scoring it as a class blends the rules' decisions
with their abstentions. Restricted to the 154 records where a rule did fire, accuracy is
**0.474** and kappa **0.294**.

Two failure modes are localised. First and dominant: of the 102 scored abstentions, **59
carry a real status** by the reference labels (36 `IMPLEMENTED`, 23 `PLANNED`), so the
binding defect is rule **coverage**, not misclassification - which is why `MENTIONED`
precision is only 0.196 (20/102). Second: `NEGATED` is wrong on all 17 predictions, because
the negation guard masks fixed `không` phrases but not `không` negating a *different* clause
in the same window.

Consequence: every figure broken down by `implementation_status` should be read as the
distribution of a rule, not of reality, and `NEGATED` should be treated as unmeasured. The
**network results are unaffected** - the binary panel asks only whether a technology appears
in a report, never its status. `implemented` must still be read as *"the report contains
language asserting completion"*, not *"the technology is in production"*. See
`docs/PROJECT_REPORT.md` §6.1 and Appendix B.

---

## 9. Bank-Technology Panel Construction

27 banks × 10 years × 25 technologies = **6,750 rows**, with 0, 1 and missing kept distinct:

| Layer | 1 | 0 | Missing | Missing because |
|---|---:|---:|---:|---|
| `mentioned` | 3,196 | 3,504 | **50** | 2 uncollected bank-years × 25 |
| `implemented` | 934 | 4,041 | **1,775** | 71 bank-years without retrievable context × 25 |

**Nothing is imputed.** A cell is 0 only where the audit confirms the report was read in
full; unobserved cells remain `NaN` and drop out pairwise in similarity computation.

**Length-bias correction.** Raw mention counts correlate **0.745** with document word count;
per-1,000-word normalisation reduces this to **0.135**. This is a substantive reason to
prefer binary presence as the primary primitive, not merely a convention.

**Cross-source disagreement, recorded.** 44 rows are `implemented=1` while `mentioned=0` —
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
**0.512**; Jaccard–weighted **0.702**. The low cosine agreement is itself a finding: binary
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

**Thresholds.** The weighted network is primary and uses **no threshold**. 17 binarisation
schemes (percentile, top-k, absolute, null-derived) across 510 network-year-scheme combinations are
reported as a sensitivity band, each with its failure mode named.

---

## 11. Network Analysis

### 11.1 Global structure, Network A

| Year | Nodes | Density | **Weighted density** | Clustering | Modularity | Communities |
|---:|---:|---:|---:|---:|---:|---:|
| 2016 | 26 | 0.868 | **0.314** | 0.386 | 0.049 | 4 |
| 2019 | 27 | 0.977 | 0.410 | 0.441 | 0.041 | 3 |
| 2022 | 27 | 0.926 | 0.410 | 0.452 | 0.021 | 3 |
| 2025 | 27 | 1.000 | **0.559** | 0.569 | 0.022 | 2 |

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
| Weighted density | 0.314 | 0.559 | 0.822 | 0.0004 | increasing |
| Mean strength | 7.855 | 14.524 | 0.867 | 0.0001 | increasing |
| Avg clustering | 0.386 | 0.569 | 0.911 | <0.0001 | increasing |
| Modularity | 0.049 | 0.022 | −0.644 | 0.0091 | **decreasing** |
| Communities | 4 | 2 | −0.692 | 0.0123 | **decreasing** |
| Degree centralisation | 0.100 | 0.000 | −0.740 | 0.0041 | decreasing |

The network becomes denser, more clustered, less modular and less centralised: a structure
with four distinguishable groups in 2016 collapses into two weakly separated ones by 2025.

### 12.2 RQ2 — Does similarity rise?

Mean Jaccard rises from **0.314 (2016) to 0.559 (2025)**
(τ = 0.822, p = 0.0004), with dips in 2018, 2022 and 2025. Taken alone this looks like strong convergence.

But mean disclosure breadth rises in parallel, from **5.3** of 25 technologies per
bank in 2016 to a peak of **16.8** in 2024 and 15.9 in 2025 (τ = 0.911, p < 0.0001). Two banks each mentioning 20 of 25 technologies *cannot*
have a low Jaccard. The raw trend is therefore uninterpretable on its own.

### 12.3 RQ3 — Which banks become central?

**21 of 27 banks show a statistically significant monotonic rise** in centrality; **none
shows a significant decline.** Largest risers: ACB (+0.468), PGB (+0.406), LPB (+0.379),
SHB (+0.350), MBB (+0.346). That the rise is near-universal is itself evidence that it
reflects a sector-wide shift in reporting rather than competitive repositioning.

### 12.4 RQ4 — Cluster formation

Mean year-to-year community-membership Jaccard is **0.554** (range 0.062–1.000) — moderate
persistence with substantial reshuffling. The structure simplifies markedly:

- **2016:** four communities — {BVB, LPB, OCB, SHB}, {SGB} (isolate), an 11-bank group, a
  10-bank group.
- **2025:** two communities — a 16-bank group (ACB, BVB, CTG, EIB, HDB, KLB, LPB, MBB, MSB,
  NVB, SHB, SSB, STB, TCB, VIB, VPB) and an 11-bank group (ABB, BAB, BID, NAB, OCB, PGB, SGB,
  TPB, VAB, VBB, VCB).

With modularity at 0.022 in 2025, this partition is barely distinguishable from no community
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
T09 Machine Learning and T19 Digital signature/OCR (0.518 each), T02 Internet Banking and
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
| 2024 | 16.8 | 0.5722 | 0.5729 | -0.0007 | -1.07 | 0.270 |
| 2025 | 15.9 | 0.5586 | 0.5594 | -0.0008 | -1.30 | 0.215 |

**In 9 of 10 years, observed similarity is not significantly different from the null**
(empirical p ≥ 0.05); 9 of 10 fall inside the null's 95% band. The single exception is 2019
(+0.0057, p < 0.001); the next closest is 2020 (+0.0024, p = 0.090), while
2022, 2024 and 2025 sit *below* the null mean, so what deviation there is does not point one way. The excess is never larger
than 0.006 — under 1.5% of the similarity level — and its trend over time is significantly
**negative** (τ = **−0.644**, p = 0.0091).

One year above the band in ten is close to what a 5% test produces by chance, so 2019 should
be read as noise unless a mechanism is proposed for it, not as a finding.

> ### Principal finding
>
> **The 78% rise in measured FinTech similarity (0.314 → 0.559) is almost entirely
> explained by growth in disclosure breadth.** Once each bank's disclosure volume and each
> technology's overall popularity are held fixed, banks are no more similar to one another
> than chance would predict — and if anything slightly *less* so over time.
>
> **There is no evidence of genuine convergence in FinTech disclosure strategy.** Banks
> write about more technologies; they do not write about *the same* technologies more than
> their individual disclosure volumes imply.

---

## 13. Robustness Checks

38 specifications across 9 check families, plus the baseline; **30 of 38 reproduce the
baseline increasing trend** in raw similarity over 2016–2025.

| Check | Threat | Specs | Result |
|---|---|---:|---|
| R1 measure | Jaccard vs cosine vs IDF vs weighted | 4 | all increasing |
| R2 construct | mention vs implementation vs matched | 3 | all increasing |
| R3 threshold | 17 binarisation schemes | 17 | 9 increasing, **8 flat** |
| R4 missing reports | drop affected banks / years | 2 | all increasing |
| R5 prevalence | drop umbrella, ubiquitous, IDF-weight | 4 | all increasing |
| R6 taxonomy | 11-category axis; 25 leave-one-out | 2 | all increasing |
| R7 OCR | drop all 70 OCR bank-years | 2 | all increasing |
| R8 volume | long vs short document subsamples | 2 | all increasing |
| R10 provenance | QD 810 / FSB technology bands | 2 | all increasing |

**All eight flat results are threshold specifications.** Five are percentile cutoffs (p50,
p70, p75, p80, p90), which fix the share of retained edges by construction, so binary density
cannot trend. The other three are the null-derived cutoffs (90, 95, 99). Those are free to
move, and they do not: the share of pairs more similar than chance does not grow. That agrees
with §12.6.

**Leave-one-technology-out:** dropping any single technology leaves τ between 0.733 and
0.911, and all 25 runs are significant at 5%. **No single technology drives the raw trend.**

**R10 dictionary provenance.** `Tu_dien_Keyword` states no authority for its own 25
technologies, so each carries a `provenance` band: 17 are named verbatim in
Quyết định 810/QĐ-NHNN, 6 more are nodes of the FSB (2017) fintech tree, and 2 (T04
STM/CDM, T14 IoT) rest on prior literature alone — both with zero source-B hits.
Restricting the axis to the 17 QĐ 810 technologies **strengthens** the trend rather than
weakening it (τ 0.822 → 0.867, p 0.0004 → 0.0001), and widens the range measured (0.239 → 0.636 against 0.314 → 0.559).
The normative subset is the more discriminating instrument. The 23-technology band is
weaker than either (τ = 0.733, p = 0.0022) because T02 (prevalence 0.79) and T03 (0.67) are near-saturated and add
little discriminating information — a prevalence effect (R5), not a provenance one.

**Centrality rank stability:** Spearman ρ between Network A and the sample-matched A|199
averages **0.978** (range 0.943–0.998) across all ten years. Restricting to the
context-covered cells does not reshuffle which banks are central.

**Critically:** the robustness suite confirms the *raw* trend is stable across nearly every
reasonable specification. It does **not** rescue the convergence interpretation. The null
model in §12.6 is the decisive test and takes precedence over any count of specifications,
because all 38 specifications share the same confound that the null model alone removes.

---

## 14. Findings

**F1. The raw rise in FinTech disclosure similarity is large and robust.** Mean Jaccard rose 0.314 (2016) → 0.559 (2025), +78%, with weighted
density and mean strength rising in step, all significant at p < 0.001. The trend survives
every robustness family except the threshold schemes discussed in §13.

**F2. That rise is a disclosure-volume artefact.** Against a null preserving disclosure
breadth and technology prevalence, observed similarity is statistically indistinguishable
from chance in **9 of 10 years** (p ≥ 0.05; 9 of 10 inside the 95% band), and the excess
trends *negatively* (τ = −0.644, p = 0.0091). The single year above the band is 2019; 2022,
2024 and 2025 sit *below* the null mean. **No evidence of genuine strategic convergence.**

**F3. Disclosure breadth tripled.** Mean technologies disclosed per bank rose from 5.3 of 25
in 2016 to 16.8 in 2024, then 15.9 in 2025 — the actual sector-level change the data supports.

**F4. The network loses structure.** Modularity 0.049 → 0.022, communities 4 → 2,
centralisation 0.100 → 0.000, binary density saturating at 1.000. By 2025 the network is
near-complete and barely partitionable: structural differentiation between banks has
*eroded* in disclosure terms.

**F5. Centrality rose almost universally.** 21 of 27 banks rose significantly; none fell
significantly. Consistent with a sector-wide reporting shift rather than competitive
repositioning.

**F6. The most-disclosed technologies are the least informative.** `Chuyển đổi số` is
mentioned by 100% of banks in 2025 (discriminative rate 0.000). Banks are actually separated
by mid-prevalence specifics: QR payment, machine learning, cloud, digital signature/OCR and
chatbots.

**F7. Implementation evidence is far sparser than mention evidence.** Network B's weighted
density (0.052 → 0.394) is below Network A's at every point, and it covers 199 of 270
bank-years. Banks mention far more than they evidence as implemented.

**F8. Two independent extractions of the same corpus agree only moderately** (ρ = 0.587;
44 panel rows implemented-but-unmentioned). Keyword-based disclosure measurement is
sensitive to dictionary choice, which cautions against treating any single extraction's
absolute counts as precise.

---

## 15. Limitations

Full treatment in `docs/PROJECT_REPORT.md`; the six that most constrain interpretation:

**15.1 Disclosure, not adoption.** Every edge is built from report text. Disclosure is
shaped by investor-relations capacity, reporting standards and house style as well as by
technology. No claim about actual technology adoption is supported.

**15.2 Shared external shocks are indistinguishable from convergence.** The null model
controls for breadth and prevalence, but a State Bank of Vietnam directive or a new
reporting standard that makes all banks disclose the same technologies in the same year
would be invisible to it.

**15.3 No access to source documents.** `Data/` contains no PDFs; the extraction is
inherited and cannot be inspected or re-run. Any systematic error in it propagates into
every result. Notebook 00 rebuilds the counter from the stored dictionary and reproduces the counts of
30 held-out text-layer reports closely, which makes a gross error there unlikely; the 70 OCR documents
remain unchecked.

**15.4 OCR bias is correlated with bank size.** 70 of 270 documents were OCR'd, averaging
27,297 words against 60,568 for text-layer documents. Smaller banks file image PDFs more
often, so measurement error systematically suppresses measured disclosure for smaller banks.
R7 drops all OCR bank-years and the raw trend survives, but the bias cannot be fully removed.

**15.5 The status classifier is measurably weak, and its reference labels are AI-produced.**
Accuracy 0.363 (95% Wilson CI 0.307-0.424, n = 256 still in the corpus; 0.347 on the full
300), Cohen's kappa 0.185. The reference labels in `manual_status` were produced by an AI,
not a human reader, so this is self-grading rather than independent validation. `MENTIONED`
precision is 0.196 and `NEGATED` is wrong on all 17 predictions. Restricting the score to
the 154 records where a rule actually fired gives 0.474 / 0.294, which locates the defect:
the rules fail by **never firing** on 64% of the corpus rather than by choosing wrongly.
Any claim broken down by implementation status carries this caveat; the network results do
not, since the binary panel ignores status.

**15.6 Ten bank-years were counted with a rebuilt tool.** The ten annual reports that replaced
sustainability reports were counted in notebook 00, the rest by the inherited tool. The two agree on
presence in 99.7% of cells. The replacement left the raw trend (τ = 0.822), the null-model result (9 of 10
years) and the direction of every robustness specification unchanged, but moved single banks a lot: in 2025
TCB rose from 19th to 5th in weighted degree and BID fell from 4th to 18th. Bank-level rankings are
sensitive to the source document. The dictionary also counts the slogan "Ngân hàng số 1" as digital
banking (85 of 105 hits in VCB 2022), which affects intensity-based measures but hardly the binary one. The
2024 to 2025 dip in mean breadth (16.8 to 15.9) is not significant (Wilcoxon p = 0.13).

Also material: Network C was not constructible; the implementation layer covers 199 of 270
cells; Louvain community ids are arbitrary across years;
and 27 banks are the population, so p-values describe within-population temporal pattern
only.

---

## 16. Future Research

1. **Re-acquire the source PDFs** via the preserved `Link_Nguon` URLs and re-run extraction
   with auditable code. This is the single highest-value next step: it would make the whole
   pipeline reproducible end to end and allow full-text, section-aware segmentation.
2. **Have an independent human reader re-label the validation sample**, in whole or in
   part. The 300 records are labelled, but by an AI, which makes the current accuracy of
   0.363 a self-grade. Human labels would yield a defensible kappa and let Network B be
   reported with known accuracy. Separately, the two localised rule failures are directly
   fixable in the extraction notebook, and the error analysis ranks them: widening the
   `IMPLEMENTED` and `PLANNED` cue lists addresses the 59-of-102 abstentions that carry a
   real status, which is worth more than re-tuning any rule that already fires; the negation
   guard's scope is the smaller second fix.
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

## Appendix A. News supplement, 2026

*Side analysis (`notebooks/09b_news_2026_supplement.ipynb`, `outputs/news_2026/`). It measures
what the press wrote, not what banks disclosed, and supports no main finding.*

- **Coverage.** Google-News items for 27 banks; 17 of the 25 technologies can be seen through
  the news keywords, the other 8 are missing, not zero. Mean breadth is 4.11 technologies.
- **News is not a stand-in for reports.** In 2025, on the 19 banks seen by both, reports yield
  18.21 dictionary keywords and news 3.68, and the two rank banks differently (Spearman
  −0.106).
- **Against its own null,** 2026 similarity (0.2736) is not distinguishable from chance (null
  mean 0.2772, z = −0.77, p = 0.440).
- **Why it is kept apart (R9).** Appending 2026 to the main series would cut τ from 0.822 to
  0.491 (p 0.0004 → 0.041). That is the instrument changing, not banks diverging.

---

## Reproducibility

```bash
pip install -r requirements.txt
jupyter lab
```

Run the notebooks in `notebooks/` in order: 01 to 09, 09b, then 10 to 14.

Seed 42 throughout. `Data/` is never written to. Every figure and table above regenerates
from the notebooks in `notebooks/`, and every number traces to a document and page via
`outputs/fintech/fintech_evidence.csv`. Phase 12 re-verifies the headline numbers quoted in
this report against the regenerated results, so the prose cannot drift from the data.

**Artefacts:** `outputs/audit/` · `outputs/fintech/` · `outputs/panel/` ·
`outputs/networks/` · `outputs/metrics/` · `outputs/robustness/` ·
`outputs/method_comparison/` ·
`outputs/news_2026/` (supplement) · `outputs/dashboard/` · `outputs/visualizations/` (10 figures).
