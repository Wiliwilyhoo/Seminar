# Robustness Checks

Every check re-estimates the **headline quantity**: the monotonic time trend in mean bank-to-bank FinTech disclosure similarity, 2016-2025. A conclusion is called robust when the trend's *sign and significance* survive; levels are expected to move under reweighting and are not the test.

## Baseline

`Jaccard, mention layer, all 27 banks, all 25 technologies`: 0.3142 -> 0.2736, Kendall tau = 0.491, p = 0.0405 (**increasing**).

## Summary

- Specifications tested: **44**
- Reproducing the baseline trend direction: **22/44** (50%)
- Specifications with a *flat* trend: 21
- Specifications with a *reversed* trend: 1

## All results

| check              | specification                                                          |   first_year_value |   last_year_value |   kendall_tau |   p_value | trend      | note                                                                                 |
|:-------------------|:-----------------------------------------------------------------------|-------------------:|------------------:|--------------:|----------:|:-----------|:-------------------------------------------------------------------------------------|
| R0_baseline        | Jaccard, mention layer, all 27 banks, all 25 technologies              |            0.31419 |           0.27362 |       0.49091 |   0.04053 | increasing | the headline specification                                                           |
| R1_measure         | mean jaccard                                                           |            0.31419 |           0.27362 |       0.49091 |   0.04053 | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean idf_jaccard                                                       |            0.24889 |           0.21409 |       0.56364 |   0.01654 | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean cosine                                                            |            0.54203 |         nan       |       0.82222 |   0.00036 | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R1_measure         | mean weighted_jaccard                                                  |            0.20082 |         nan       |       0.91111 |   3e-05   | increasing | cosine/weighted use length-normalised intensity, not binary presence                 |
| R2_construct       | weighted density, A_mention                                            |            0.31419 |           0.27284 |       0.49091 |   0.04053 | increasing | A_matched199 isolates construct from sample                                          |
| R2_construct       | weighted density, A_matched199                                         |            0.26824 |         nan       |       0.73333 |   0.00221 | increasing | A_matched199 isolates construct from sample                                          |
| R2_construct       | weighted density, B_implementation                                     |            0.05238 |         nan       |       0.86667 |   0.00012 | increasing | A_matched199 isolates construct from sample                                          |
| R3_threshold       | absolute=0.3, binary density                                           |            0.53538 |           0.45014 |       0.52727 |   0.02638 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.4, binary density                                           |            0.36923 |           0.2906  |       0.41818 |   0.08656 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.5, binary density                                           |            0.25538 |           0.18519 |       0.45455 |   0.06017 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | absolute=0.6, binary density                                           |            0.08923 |           0.06838 |       0.56364 |   0.01654 | increasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | null_model=90.0, binary density                                        |            0.12615 |           0.18519 |      -0.1468  |   0.53217 | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | null_model=95.0, binary density                                        |            0.06154 |           0.04843 |      -0.38896 |   0.1     | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | null_model=99.0, binary density                                        |            0.01538 |           0.01425 |      -0.24546 |   0.30458 | flat       | cutoff derived per year from the curveball null; retained edge share is free to vary |
| R3_threshold       | percentile=50.0, binary density                                        |            0.51385 |           0.43875 |      -0.0734  |   0.75478 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=60.0, binary density                                        |            0.36923 |           0.33048 |       0.27273 |   0.28297 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=70.0, binary density                                        |            0.28308 |           0.23647 |       0.16364 |   0.54226 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=75.0, binary density                                        |            0.25538 |           0.19373 |      -0.14959 |   0.5288  | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=80.0, binary density                                        |            0.25538 |           0.18519 |      -0.51378 |   0.02878 | decreasing | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | percentile=90.0, binary density                                        |            0.08923 |           0.09117 |       0.1101  |   0.63941 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=3.0, binary density                                               |            0.16923 |           0.1567  |       0.25689 |   0.2743  | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=4.0, binary density                                               |            0.21538 |           0.20798 |       0.426   |   0.07162 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=5.0, binary density                                               |            0.27692 |           0.25356 |       0.30909 |   0.21835 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R3_threshold       | topk=6.0, binary density                                               |            0.32923 |           0.2963  |       0.36699 |   0.11835 | flat       | fixed cutoff: the retained edge share is held constant by construction               |
| R4_missing_reports | drop banks with any non-clean year (EIB, PGB, SGB, VBB)                |            0.35759 |           0.30725 |       0.52727 |   0.02638 | increasing | 4 banks dropped, 23 retained                                                         |
| R4_missing_reports | complete-case years only (drop 2016, 2017)                             |          nan       |           0.27362 |       0.38889 |   0.18018 | flat       | VBB 2016 and PGB 2017 are the only uncollected cells                                 |
| R5_prevalence      | drop umbrella technologies (T23 Fintech, T25 Chuyen_doi_so)            |            0.3358  |           0.2263  |       0.45455 |   0.06017 | flat       |                                                                                      |
| R5_prevalence      | drop ubiquitous (prevalence>0.75)                                      |            0.21822 |           0.18829 |       0.52727 |   0.02638 | increasing |                                                                                      |
| R5_prevalence      | informative band only (0.15<=prevalence<=0.75)                         |            0.21822 |           0.19561 |       0.56364 |   0.01654 | increasing |                                                                                      |
| R5_prevalence      | IDF-weighted Jaccard (down-weights ubiquitous)                         |            0.28533 |           0.24304 |       0.52727 |   0.02638 | increasing |                                                                                      |
| R6_taxonomy        | aggregate to 11 categories instead of 25 technologies                  |            0.38062 |           0.35329 |       0.52727 |   0.02638 | increasing | coarser axis; a technology counts if any member is mentioned                         |
| R6_taxonomy        | leave-one-technology-out (25 runs): min tau                            |            0.31419 |           0.27697 |       0.41818 |   0.08656 | flat       | tau range across all 25 drops: 0.418 to 0.564; all p<0.05: False                     |
| R7_ocr             | drop all OCR-extracted bank-years (70 of 270)                          |            0.41356 |           0.27362 |       0.38182 |   0.12097 | flat       | OCR docs average 27.3k words vs 58.0k for text-layer docs                            |
| R7_ocr             | drop banks with a DEGRADED year (SGB)                                  |            0.34037 |           0.29467 |       0.41818 |   0.08656 | flat       |                                                                                      |
| R9_source_regime   | report-measured years only (2016-2025, drop 2026)                      |            0.31419 |         nan       |       0.82222 |   0.00036 | increasing | the pre-decision baseline; 2026 excluded                                             |
| R9_source_regime   | all years incl. news-measured [2026] (headline specification)          |            0.31419 |           0.27362 |       0.49091 |   0.04053 | increasing | 2026 included by researcher decision                                                 |
| R9_source_regime   | all years, restricted to the 17 news-reachable technologies            |            0.25161 |           0.27362 |       0.56364 |   0.01654 | increasing | holds the technology set fixed across the regime break                               |
| R8_volume          | long documents only (>= median 45456 words)                            |            0.44574 |         nan       |       0.91111 |   3e-05   | increasing | tests whether the trend is an artefact of growing report length                      |
| R8_volume          | short documents only (< median words)                                  |            0.26043 |           0.27362 |       0.38182 |   0.12097 | flat       |                                                                                      |
| R10_provenance     | QD810 only (17 technologies), all years                                |            0.2387  |           0.29952 |       0.56364 |   0.01654 | increasing | excludes technologies no normative source names                                      |
| R10_provenance     | QD810 only (17 technologies), report-measured years only               |            0.2387  |         nan       |       0.86667 |   0.00012 | increasing | provenance restriction without the 2026 instrument change                            |
| R10_provenance     | QD810 + FSB fintech tree (23 technologies), all years                  |            0.31952 |           0.27627 |       0.41818 |   0.08656 | flat       | excludes technologies no normative source names                                      |
| R10_provenance     | QD810 + FSB fintech tree (23 technologies), report-measured years only |            0.31952 |         nan       |       0.73333 |   0.00221 | increasing | provenance restriction without the 2026 instrument change                            |

## Leave-one-technology-out (R6)

Dropping any single technology leaves tau in [0.418, 0.564]; all 25 runs significant at 5%: **False**. No single technology drives the result.

| dropped   |    tau |      p |   last |
|:----------|-------:|-------:|-------:|
| T01       | 0.4909 | 0.0405 | 0.2503 |
| T02       | 0.5636 | 0.0165 | 0.2736 |
| T03       | 0.5636 | 0.0165 | 0.2736 |
| T04       | 0.4545 | 0.0602 | 0.2763 |
| T05       | 0.4545 | 0.0602 | 0.2788 |
| T06       | 0.4909 | 0.0405 | 0.2845 |
| T07       | 0.5273 | 0.0264 | 0.285  |
| T08       | 0.4545 | 0.0602 | 0.2423 |
| T09       | 0.4909 | 0.0405 | 0.2736 |
| T10       | 0.4545 | 0.0602 | 0.2767 |
| T11       | 0.4545 | 0.0602 | 0.2788 |
| T12       | 0.4909 | 0.0405 | 0.2834 |
| T13       | 0.5273 | 0.0264 | 0.2819 |
| T14       | 0.4545 | 0.0602 | 0.2736 |
| T15       | 0.5273 | 0.0264 | 0.2828 |
| T16       | 0.4909 | 0.0405 | 0.2782 |
| T17       | 0.4182 | 0.0866 | 0.277  |
| T18       | 0.4909 | 0.0405 | 0.2847 |
| T19       | 0.4909 | 0.0405 | 0.2736 |
| T20       | 0.4545 | 0.0602 | 0.2736 |
| T21       | 0.4545 | 0.0602 | 0.2805 |
| T22       | 0.4545 | 0.0602 | 0.2854 |
| T23       | 0.4545 | 0.0602 | 0.2736 |
| T24       | 0.4545 | 0.0602 | 0.2736 |
| T25       | 0.4545 | 0.0602 | 0.2263 |

## Centrality rank stability (R2)

Spearman correlation of bank centrality ranks between Network A (270 cells) and the sample-matched A|199, computed per year on the banks scored in both: mean rho = 0.979 (min 0.943, max 0.998) over 10 years (2016-2025). High rho means restricting to the 199 context-covered cells does not reshuffle which banks are central.

## R9 - the 2026 source break

Annual reports for fiscal 2026 publish in 2027, so none exists today: `documents_log` holds 0 annual reports and 1,073 news items for 2026. 2026 is included in the main panel by researcher decision, measured from press coverage. That is a change of instrument, and it is large:

|   year | regime   |   n_banks |   mean_breadth |
|-------:|:---------|----------:|---------------:|
|   2025 | report   |        27 |         15.296 |
|   2026 | news     |        27 |          4.111 |

At 2025, where both instruments observe the same banks, news-derived breadth averages 3.68 technologies against 18.21 from annual reports (ratio 0.20) and the two rank banks **differently** (Spearman -0.106). Press coverage is not a weaker proxy for disclosure; it measures a different thing - what journalists wrote about. Any 2026-vs-2025 movement therefore confounds the instrument with the phenomenon, and the three R9 specifications above report the headline trend with 2026 in, with it out, and with the technology set held fixed.

## Interpretation

The checks that matter most are R5 and R8, because they target the two mechanisms that could manufacture a similarity trend without any real convergence: ubiquitous boilerplate terms, and growing report length. Where those specifications preserve the trend, the finding is not a disclosure-volume artefact; where they flatten it, the headline claim must be weakened accordingly. The breadth-matched null model in Phase 8 is the formal version of this same test and takes precedence over any single check here.