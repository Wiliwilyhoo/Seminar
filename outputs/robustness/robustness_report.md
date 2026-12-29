# Robustness Checks

Every check re-estimates the **headline quantity**: the monotonic time trend in mean bank-to-bank FinTech disclosure similarity, 2016-2025. A conclusion is called robust when the trend's *sign and significance* survive; levels are expected to move under reweighting and are not the test.

## Baseline

`Jaccard, mention layer, all 27 banks, all 25 technologies`: 0.3142 -> 0.5586, Kendall tau = 0.822, p = 0.0004 (**increasing**).

## Summary

- Specifications tested: **39**
- Reproducing the baseline trend direction: **31/39** (79%)
- Specifications with a *flat* trend: 8
- Specifications with a *reversed* trend: 0

## All results

| check              | specification                                               |   first_year_value |   last_year_value |   kendall_tau |   p_value | trend      | note                                                                                 |
|:-------------------|:------------------------------------------------------------|-------------------:|------------------:|--------------:|----------:|:-----------|:-------------------------------------------------------------------------------------|
| R0_baseline        | Jaccard, mention layer, all 27 banks, all 25 technologies   |            0.31419 |           0.55861 |       0.82222 |   0.00036 | increasing | the headline specification                                                           |
| R1_measure         | mean jaccard                                                |            0.31419 |           0.55861 |       0.82222 |   0.00036 | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean idf_jaccard                                            |            0.24889 |           0.50465 |       0.91111 |   3e-05   | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean cosine                                                 |            0.54203 |           0.78788 |       0.82222 |   0.00036 | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean weighted_jaccard                                       |            0.20082 |           0.38001 |       0.91111 |   3e-05   | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R2_construct       | weighted density, A_mention                                 |            0.31419 |           0.55861 |       0.82222 |   0.00036 | increasing | A_matched199 isolates construct from sample                                          |
| R2_construct       | weighted density, A_matched199                              |            0.26824 |           0.61662 |       0.73333 |   0.00221 | increasing | A_matched199 isolates construct from sample                                          |
| R2_construct       | weighted density, B_implementation                          |            0.05238 |           0.39432 |       0.86667 |   0.00012 | increasing | A_matched199 isolates construct from sample                                          |
| R3_threshold       | absolute=0.3, binary density                                |            0.53538 |           0.92877 |       0.86667 |   0.00012 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.4, binary density                                |            0.36923 |           0.79772 |       0.77778 |   0.00095 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.5, binary density                                |            0.25538 |           0.65527 |       0.77778 |   0.00095 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.6, binary density                                |            0.08923 |           0.41026 |       0.86667 |   0.00012 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | null_model=90.0, binary density                             |            0.12615 |           0.11966 |      -0.29553 |   0.24113 | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | null_model=95.0, binary density                             |            0.06154 |           0.04843 |      -0.44234 |   0.08326 | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | null_model=99.0, binary density                             |            0.01538 |           0.0114  |      -0.13484 |   0.59001 | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | percentile=50.0, binary density                             |            0.51385 |           0.50997 |       0.08989 |   0.71944 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=60.0, binary density                             |            0.36923 |           0.41026 |       0.55556 |   0.02861 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=70.0, binary density                             |            0.28308 |           0.31054 |       0.26968 |   0.2812  | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=75.0, binary density                             |            0.25538 |           0.25071 |      -0.11641 |   0.64853 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=80.0, binary density                             |            0.25538 |           0.21652 |      -0.33333 |   0.21637 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=90.0, binary density                             |            0.08923 |           0.10256 |       0.2     |   0.48431 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=3.0, binary density                                    |            0.16923 |           0.19088 |       0.62925 |   0.01192 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=4.0, binary density                                    |            0.21538 |           0.24786 |       0.79566 |   0.0016  | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=5.0, binary density                                    |            0.27692 |           0.30484 |       0.62925 |   0.01192 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=6.0, binary density                                    |            0.32923 |           0.36182 |       0.68889 |   0.00469 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R4_missing_reports | drop banks with any non-clean year (EIB, PGB, SGB, VBB)     |            0.35759 |           0.59107 |       0.86667 |   0.00012 | increasing | 4 banks dropped, 23 retained                                                         |
| R4_missing_reports | complete-case years only (drop 2016, 2017)                  |          nan       |           0.55861 |       0.78571 |   0.00551 | increasing | VBB 2016 and PGB 2017 are the only uncollected cells                                 |
| R5_prevalence      | drop umbrella technologies (T23 Fintech, T25 Chuyen_doi_so) |            0.3358  |           0.54507 |       0.77778 |   0.00095 | increasing |                                                                                      |
| R5_prevalence      | drop ubiquitous (prevalence>0.75)                           |            0.21822 |           0.50358 |       0.86667 |   0.00012 | increasing |                                                                                      |
| R5_prevalence      | informative band only (0.15<=prevalence<=0.75)              |            0.21822 |           0.51445 |       0.91111 |   3e-05   | increasing |                                                                                      |
| R5_prevalence      | IDF-weighted Jaccard (down-weights ubiquitous)              |            0.28538 |           0.51463 |       0.86667 |   0.00012 | increasing |                                                                                      |
| R6_taxonomy        | aggregate to 11 categories instead of 25 technologies       |            0.38062 |           0.79248 |       0.86667 |   0.00012 | increasing | coarser axis; a technology counts if any member is mentioned                         |
| R6_taxonomy        | leave-one-technology-out (25 runs): min tau                 |            0.31419 |           0.56506 |       0.73333 |   0.00221 | increasing | tau range across all 25 drops: 0.733 to 0.911; all p<0.05: True                      |
| R7_ocr             | drop all OCR-extracted bank-years (70 of 270)               |            0.41356 |           0.58458 |       0.68889 |   0.00469 | increasing | OCR docs average 27.3k words vs 60.6k for text-layer docs                            |
| R7_ocr             | drop banks with a DEGRADED year (SGB)                       |            0.34037 |           0.58147 |       0.73333 |   0.00221 | increasing |                                                                                      |
| R8_volume          | long documents only (>= median 47438 words)                 |            0.44574 |           0.66685 |       0.86667 |   0.00012 | increasing | tests whether the trend is an artefact of growing report length                      |
| R8_volume          | short documents only (< median words)                       |            0.26043 |           0.44327 |       0.55556 |   0.02861 | increasing |                                                                                      |
| R10_provenance     | QD810 only (17 technologies)                                |            0.2387  |           0.63614 |       0.86667 |   0.00012 | increasing | excludes technologies no normative source names                                      |
| R10_provenance     | QD810 + FSB fintech tree (23 technologies)                  |            0.31952 |           0.56726 |       0.73333 |   0.00221 | increasing | excludes technologies no normative source names                                      |

## Leave-one-technology-out (R6)

Dropping any single technology leaves tau in [0.733, 0.911]; all 25 runs significant at 5%: **True**. No single technology drives the result.

| dropped   |    tau |      p |   last |
|:----------|-------:|-------:|-------:|
| T01       | 0.8222 | 0.0004 | 0.539  |
| T02       | 0.8667 | 0.0001 | 0.565  |
| T03       | 0.9111 | 0      | 0.5654 |
| T04       | 0.7778 | 0.0009 | 0.5673 |
| T05       | 0.7778 | 0.0009 | 0.5686 |
| T06       | 0.8222 | 0.0004 | 0.5704 |
| T07       | 0.8667 | 0.0001 | 0.5497 |
| T08       | 0.7778 | 0.0009 | 0.5474 |
| T09       | 0.8222 | 0.0004 | 0.5696 |
| T10       | 0.7778 | 0.0009 | 0.5648 |
| T11       | 0.7778 | 0.0009 | 0.5538 |
| T12       | 0.8222 | 0.0004 | 0.5685 |
| T13       | 0.8667 | 0.0001 | 0.5497 |
| T14       | 0.7778 | 0.0009 | 0.5586 |
| T15       | 0.8667 | 0.0001 | 0.5683 |
| T16       | 0.8222 | 0.0004 | 0.5384 |
| T17       | 0.7333 | 0.0022 | 0.5651 |
| T18       | 0.8667 | 0.0001 | 0.5613 |
| T19       | 0.8222 | 0.0004 | 0.5674 |
| T20       | 0.7778 | 0.0009 | 0.5588 |
| T21       | 0.7778 | 0.0009 | 0.5629 |
| T22       | 0.7778 | 0.0009 | 0.5431 |
| T23       | 0.7778 | 0.0009 | 0.5697 |
| T24       | 0.7778 | 0.0009 | 0.5584 |
| T25       | 0.7778 | 0.0009 | 0.5342 |

## Centrality rank stability (R2)

Spearman correlation of bank centrality ranks between Network A (270 cells) and the sample-matched A|199, computed per year on the banks scored in both: mean rho = 0.978 (min 0.943, max 0.998) over 10 years (2016-2025). High rho means restricting to the 199 context-covered cells does not reshuffle which banks are central.

## Interpretation

The checks that matter most are R5 and R8, because they target the two mechanisms that could manufacture a similarity trend without any real convergence: ubiquitous boilerplate terms, and growing report length. Where those specifications preserve the trend, the finding is not a disclosure-volume artefact; where they flatten it, the headline claim must be weakened accordingly. The breadth-matched null model in Phase 8 is the formal version of this same test and takes precedence over any single check here.