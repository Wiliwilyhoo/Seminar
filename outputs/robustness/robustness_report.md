# Robustness Checks

Every check re-estimates the **headline quantity**: the monotonic time trend in mean bank-to-bank FinTech disclosure similarity, 2016-2025. A conclusion is called robust when the trend's *sign and significance* survive; levels are expected to move under reweighting and are not the test.

## Baseline

`Jaccard, mention layer, all 27 banks, all 25 technologies`: 0.3142 -> 0.5377, Kendall tau = 0.822, p = 0.0004 (**increasing**).

## Summary

- Specifications tested: **34**
- Reproducing the baseline trend direction: **29/34** (85%)
- Specifications with a *flat* trend: 5
- Specifications with a *reversed* trend: 0

## All results

| check              | specification                                               |   first_year_value |   last_year_value |   kendall_tau |   p_value | trend      | note                                                                 |
|:-------------------|:------------------------------------------------------------|-------------------:|------------------:|--------------:|----------:|:-----------|:---------------------------------------------------------------------|
| R0_baseline        | Jaccard, mention layer, all 27 banks, all 25 technologies   |            0.31419 |           0.53768 |       0.82222 |   0.00036 | increasing | the headline specification                                           |
| R1_measure         | mean jaccard                                                |            0.31419 |           0.53768 |       0.82222 |   0.00036 | increasing | cosine/weighted use length-normalised intensity, not binary presence |
| R1_measure         | mean idf_jaccard                                            |            0.24889 |           0.47936 |       0.91111 |   3e-05   | increasing | cosine/weighted use length-normalised intensity, not binary presence |
| R1_measure         | mean cosine                                                 |            0.54203 |           0.81546 |       0.82222 |   0.00036 | increasing | cosine/weighted use length-normalised intensity, not binary presence |
| R1_measure         | mean weighted_jaccard                                       |            0.20082 |           0.37675 |       0.91111 |   3e-05   | increasing | cosine/weighted use length-normalised intensity, not binary presence |
| R2_construct       | weighted density, A_mention                                 |            0.31419 |           0.53768 |       0.82222 |   0.00036 | increasing | A_matched199 isolates construct from sample                          |
| R2_construct       | weighted density, A_matched199                              |            0.26824 |           0.58181 |       0.73333 |   0.00221 | increasing | A_matched199 isolates construct from sample                          |
| R2_construct       | weighted density, B_implementation                          |            0.05238 |           0.42911 |       0.86667 |   0.00012 | increasing | A_matched199 isolates construct from sample                          |
| R3_threshold       | absolute=0.3, binary density                                |            0.53538 |           0.93447 |       0.86667 |   0.00012 | increasing |                                                                      |
| R3_threshold       | absolute=0.4, binary density                                |            0.36923 |           0.78063 |       0.73333 |   0.00221 | increasing |                                                                      |
| R3_threshold       | absolute=0.5, binary density                                |            0.25538 |           0.63248 |       0.77778 |   0.00095 | increasing |                                                                      |
| R3_threshold       | absolute=0.6, binary density                                |            0.08923 |           0.35897 |       0.86667 |   0.00012 | increasing |                                                                      |
| R3_threshold       | percentile=50.0, binary density                             |            0.51385 |           0.51282 |       0.13484 |   0.59001 | flat       |                                                                      |
| R3_threshold       | percentile=60.0, binary density                             |            0.36923 |           0.41026 |       0.55556 |   0.02861 | increasing |                                                                      |
| R3_threshold       | percentile=70.0, binary density                             |            0.28308 |           0.31909 |       0.42222 |   0.10831 | flat       |                                                                      |
| R3_threshold       | percentile=75.0, binary density                             |            0.25538 |           0.25926 |       0.046   |   0.85592 | flat       |                                                                      |
| R3_threshold       | percentile=80.0, binary density                             |            0.25538 |           0.20513 |      -0.40452 |   0.106   | flat       |                                                                      |
| R3_threshold       | percentile=90.0, binary density                             |            0.08923 |           0.10826 |       0.31463 |   0.20867 | flat       |                                                                      |
| R3_threshold       | topk=3.0, binary density                                    |            0.16923 |           0.17949 |       0.53936 |   0.03114 | increasing |                                                                      |
| R3_threshold       | topk=4.0, binary density                                    |            0.21538 |           0.23932 |       0.70473 |   0.00519 | increasing |                                                                      |
| R3_threshold       | topk=5.0, binary density                                    |            0.27692 |           0.30199 |       0.6     |   0.01667 | increasing |                                                                      |
| R3_threshold       | topk=6.0, binary density                                    |            0.32923 |           0.35897 |       0.6742  |   0.00706 | increasing |                                                                      |
| R4_missing_reports | drop banks with any non-clean year (EIB, PGB, SGB, VBB)     |            0.35759 |           0.56639 |       0.86667 |   0.00012 | increasing | 4 banks dropped, 23 retained                                         |
| R4_missing_reports | complete-case years only (drop 2016, 2017)                  |          nan       |           0.53768 |       0.78571 |   0.00551 | increasing | VBB 2016 and PGB 2017 are the only uncollected cells                 |
| R5_prevalence      | drop umbrella technologies (T23 Fintech, T25 Chuyen_doi_so) |            0.3358  |           0.52206 |       0.77778 |   0.00095 | increasing |                                                                      |
| R5_prevalence      | drop ubiquitous (prevalence>0.75)                           |            0.21822 |           0.48356 |       0.86667 |   0.00012 | increasing |                                                                      |
| R5_prevalence      | informative band only (0.15<=prevalence<=0.75)              |            0.21822 |           0.49374 |       0.91111 |   3e-05   | increasing |                                                                      |
| R5_prevalence      | IDF-weighted Jaccard (down-weights ubiquitous)              |            0.28533 |           0.49112 |       0.86667 |   0.00012 | increasing |                                                                      |
| R6_taxonomy        | aggregate to 11 categories instead of 25 technologies       |            0.38062 |           0.78142 |       0.86667 |   0.00012 | increasing | coarser axis; a technology counts if any member is mentioned         |
| R6_taxonomy        | leave-one-technology-out (25 runs): min tau                 |            0.31419 |           0.54492 |       0.73333 |   0.00221 | increasing | tau range across all 25 drops: 0.733 to 0.911; all p<0.05: True      |
| R7_ocr             | drop all OCR-extracted bank-years (70 of 270)               |            0.41356 |           0.55653 |       0.68889 |   0.00469 | increasing | OCR docs average 27.3k words vs 58.0k for text-layer docs            |
| R7_ocr             | drop banks with a DEGRADED year (SGB)                       |            0.34037 |           0.55948 |       0.73333 |   0.00221 | increasing |                                                                      |
| R8_volume          | long documents only (>= median 45456 words)                 |            0.44574 |           0.63845 |       0.91111 |   3e-05   | increasing | tests whether the trend is an artefact of growing report length      |
| R8_volume          | short documents only (< median words)                       |            0.26043 |           0.47014 |       0.64444 |   0.00915 | increasing |                                                                      |

## Leave-one-technology-out (R6)

Dropping any single technology leaves tau in [0.733, 0.911]; all 25 runs significant at 5%: **True**. No single technology drives the result.

| dropped   |    tau |      p |   last |
|:----------|-------:|-------:|-------:|
| T01       | 0.8222 | 0.0004 | 0.5165 |
| T02       | 0.8667 | 0.0001 | 0.546  |
| T03       | 0.9111 | 0      | 0.5434 |
| T04       | 0.7778 | 0.0009 | 0.5461 |
| T05       | 0.7778 | 0.0009 | 0.548  |
| T06       | 0.8222 | 0.0004 | 0.5489 |
| T07       | 0.8667 | 0.0001 | 0.5274 |
| T08       | 0.7778 | 0.0009 | 0.5251 |
| T09       | 0.8222 | 0.0004 | 0.5479 |
| T10       | 0.7778 | 0.0009 | 0.546  |
| T11       | 0.7778 | 0.0009 | 0.5342 |
| T12       | 0.8222 | 0.0004 | 0.5432 |
| T13       | 0.8667 | 0.0001 | 0.5307 |
| T14       | 0.7778 | 0.0009 | 0.5395 |
| T15       | 0.8667 | 0.0001 | 0.5447 |
| T16       | 0.8222 | 0.0004 | 0.5159 |
| T17       | 0.7333 | 0.0022 | 0.5449 |
| T18       | 0.8222 | 0.0004 | 0.5432 |
| T19       | 0.8222 | 0.0004 | 0.5476 |
| T20       | 0.7778 | 0.0009 | 0.5409 |
| T21       | 0.7778 | 0.0009 | 0.537  |
| T22       | 0.7778 | 0.0009 | 0.5244 |
| T23       | 0.7778 | 0.0009 | 0.5482 |
| T24       | 0.7778 | 0.0009 | 0.5403 |
| T25       | 0.7778 | 0.0009 | 0.5117 |

## Centrality rank stability (R2)

Spearman correlation of bank centrality ranks between Network A (270 cells) and the sample-matched A|199, computed per year on the banks scored in both: mean rho = 0.979 (min 0.943, max 0.998) over 10 years (2016-2025). High rho means restricting to the 199 context-covered cells does not reshuffle which banks are central.

## Interpretation

The checks that matter most are R5 and R8, because they target the two mechanisms that could manufacture a similarity trend without any real convergence: ubiquitous boilerplate terms, and growing report length. Where those specifications preserve the trend, the finding is not a disclosure-volume artefact; where they flatten it, the headline claim must be weakened accordingly. The breadth-matched null model in Phase 8 is the formal version of this same test and takes precedence over any single check here.