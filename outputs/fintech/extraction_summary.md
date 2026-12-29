# FinTech Evidence Extraction Summary

Input `keyword_hits_raw.csv`: 23,820 hits. After exact-duplicate removal: 23,792 evidence records.

Coverage: 27 banks, 10 years, 199 of 270 bank-year cells, 272 documents, 23 of 25 technologies.

## Implementation status

| implementation_status   |   records |   share |
|:------------------------|----------:|--------:|
| MENTIONED               |     15314 |    64.4 |
| PLANNED                 |      3513 |    14.8 |
| IMPLEMENTED             |      3174 |    13.3 |
| GENERIC                 |      1650 |     6.9 |
| NEGATED                 |       141 |     0.6 |

## Status by year

|   year |   GENERIC |   IMPLEMENTED |   MENTIONED |   NEGATED |   PLANNED |
|-------:|----------:|--------------:|------------:|----------:|----------:|
|   2016 |        27 |            27 |         254 |         5 |        47 |
|   2017 |        33 |           100 |         318 |         1 |        88 |
|   2018 |        45 |            86 |         465 |         3 |        91 |
|   2019 |        71 |           127 |         594 |         5 |       102 |
|   2020 |       102 |           229 |         867 |        19 |       241 |
|   2021 |       145 |           294 |        1331 |        20 |       347 |
|   2022 |       174 |           289 |        1784 |         8 |       358 |
|   2023 |       253 |           428 |        2109 |        21 |       503 |
|   2024 |       399 |           543 |        3154 |        23 |       753 |
|   2025 |       401 |          1051 |        4438 |        36 |       983 |

## Confidence distribution

|       |   confidence_score |
|:------|-------------------:|
| count |          23792     |
| mean  |              0.605 |
| std   |              0.15  |
| min   |              0.3   |
| 25%   |              0.5   |
| 50%   |              0.55  |
| 75%   |              0.7   |
| max   |              0.95  |

## Rules fired

| rules_fired       |   count |
|:------------------|--------:|
| none              |   15314 |
| PLAN              |    3307 |
| IMPL              |    2476 |
| GENERIC           |    1650 |
| IMPL+PLAN         |     503 |
| PLAN+GENERIC      |     206 |
| IMPL+GENERIC      |     143 |
| NEG               |     116 |
| NEG+IMPL          |      26 |
| IMPL+PLAN+GENERIC |      24 |
| NEG+PLAN          |      18 |
| NEG+GENERIC       |       6 |

## Status by technology category

| technology_category                    |   GENERIC |   IMPLEMENTED |   MENTIONED |   NEGATED |   PLANNED |
|:---------------------------------------|----------:|--------------:|------------:|----------:|----------:|
| Advanced Financial Technology          |        17 |            44 |         328 |         4 |       155 |
| Artificial Intelligence                |       101 |           546 |        1926 |        20 |       376 |
| Automation                             |         1 |           115 |         204 |         0 |        30 |
| Big Data and Analytics                 |        28 |           127 |         727 |        12 |       122 |
| Blockchain and Distributed Ledger      |         9 |            28 |          63 |         4 |        18 |
| Cloud Computing and Infrastructure     |        16 |           241 |         604 |         6 |       123 |
| Cybersecurity and Digital Identity     |        86 |           296 |        1261 |        13 |       151 |
| Digital Banking                        |       443 |           653 |        3154 |        27 |       708 |
| Digital Transformation (cross-cutting) |       524 |           461 |        2148 |        17 |       810 |
| Open Banking and Ecosystem             |       250 |           475 |        3185 |        21 |       864 |
| Payment Technology                     |       175 |           188 |        1714 |        17 |       156 |

## What is NOT claimed

- These rules score **accuracy 0.347 (Wilson CI 0.295-0.402, n=300) and kappa 0.172** against the phase-11 validation sample, whose reference labels are **AI-produced, not human ground truth** (see `validation_metrics.md` and `PROJECT_REPORT.md` Appendix B). `MENTIONED` is the no-rule-fired default and scores precision 0.197; `NEGATED` is wrong on all 22 sampled predictions. Read every status breakdown below as the distribution of a rule, not of reality.
- `IMPLEMENTED` means *the report states completion*, not that the system is independently confirmed to operate.
- Evidence exists for 199/270 bank-year cells only. The 71 cells without context are `NaN` for implementation, never 0.