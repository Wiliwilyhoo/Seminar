# FinTech Evidence Extraction Summary

Input `keyword_hits_raw.csv`: 29,599 hits. After exact-duplicate removal: 29,563 evidence records.

Coverage: 27 banks, 10 years, 199 of 270 bank-year cells, 310 documents, 23 of 25 technologies.

## Implementation status

| implementation_status   |   records |   share |
|:------------------------|----------:|--------:|
| MENTIONED               |     19486 |    65.9 |
| PLANNED                 |      4081 |    13.8 |
| IMPLEMENTED             |      3721 |    12.6 |
| GENERIC                 |      2119 |     7.2 |
| NEGATED                 |       156 |     0.5 |

## Status by year

|   year |   GENERIC |   IMPLEMENTED |   MENTIONED |   NEGATED |   PLANNED |
|-------:|----------:|--------------:|------------:|----------:|----------:|
|   2016 |        27 |            27 |         254 |         5 |        47 |
|   2017 |        33 |           100 |         318 |         1 |        88 |
|   2018 |        45 |            86 |         465 |         3 |        91 |
|   2019 |        71 |           157 |         726 |         5 |       112 |
|   2020 |       102 |           229 |         867 |        19 |       241 |
|   2021 |       156 |           310 |        1367 |        20 |       354 |
|   2022 |       202 |           334 |        1973 |         8 |       396 |
|   2023 |       337 |           529 |        2773 |        22 |       623 |
|   2024 |       678 |           724 |        4597 |        34 |       997 |
|   2025 |       468 |          1225 |        6146 |        39 |      1132 |

## Confidence distribution

|       |   confidence_score |
|:------|-------------------:|
| count |          29563     |
| mean  |              0.599 |
| std   |              0.148 |
| min   |              0.3   |
| 25%   |              0.5   |
| 50%   |              0.55  |
| 75%   |              0.7   |
| max   |              0.95  |

## Rules fired

| rules_fired       |   count |
|:------------------|--------:|
| none              |   19486 |
| PLAN              |    3837 |
| IMPL              |    2911 |
| GENERIC           |    2119 |
| IMPL+PLAN         |     591 |
| PLAN+GENERIC      |     244 |
| IMPL+GENERIC      |     162 |
| NEG               |     123 |
| IMPL+PLAN+GENERIC |      28 |
| NEG+IMPL          |      27 |
| NEG+PLAN          |      23 |
| NEG+GENERIC       |       9 |

## Status by technology category

| technology_category                    |   GENERIC |   IMPLEMENTED |   MENTIONED |   NEGATED |   PLANNED |
|:---------------------------------------|----------:|--------------:|------------:|----------:|----------:|
| Advanced Financial Technology          |        26 |            63 |         584 |         9 |       215 |
| Artificial Intelligence                |       108 |           620 |        2341 |        20 |       417 |
| Automation                             |         3 |           132 |         230 |         0 |        35 |
| Big Data and Analytics                 |        29 |           149 |         874 |        12 |       133 |
| Blockchain and Distributed Ledger      |        12 |            33 |          81 |         4 |        22 |
| Cloud Computing and Infrastructure     |        19 |           282 |         751 |         7 |       149 |
| Cybersecurity and Digital Identity     |       108 |           373 |        1897 |        16 |       184 |
| Digital Banking                        |       524 |           717 |        3627 |        27 |       761 |
| Digital Transformation (cross-cutting) |       754 |           558 |        2828 |        20 |       985 |
| Open Banking and Ecosystem             |       327 |           562 |        4157 |        24 |      1014 |
| Payment Technology                     |       209 |           232 |        2116 |        17 |       166 |

## What is NOT claimed

- These rules score **accuracy 0.347 (Wilson CI 0.295-0.402, n=300) and kappa 0.172** against the phase-11 validation sample, whose reference labels are **AI-produced, not human ground truth** (see `validation_metrics.md` and `PROJECT_REPORT.md` Appendix B). `MENTIONED` is the no-rule-fired default and scores precision 0.197; `NEGATED` is wrong on all 22 sampled predictions. Read every status breakdown below as the distribution of a rule, not of reality.
- `IMPLEMENTED` means *the report states completion*, not that the system is independently confirmed to operate.
- Evidence exists for 199/270 bank-year cells only. The 71 cells without context are `NaN` for implementation, never 0.