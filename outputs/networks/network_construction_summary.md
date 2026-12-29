# Network Construction

Primary network: **weighted**, no threshold. Edge weight = Jaccard similarity of the binary technology vectors. Diagonal 0, matrix symmetric.

## Networks built

| network | layer | bank-years | pairs | note |
|---|---|---:|---:|---|
| A_mention | mention | 268 | 3,458 | primary, full coverage |
| B_implementation | implementation | 199 | 1,927 | context-classified |
| A_matched199 | mention | 199 | 1,927 | sample-matched control for A vs B |
| C_vendor_couse | - | - | - | **not constructed**: 30/592 vendor rows, 5 vendors, 2025-26 only |

## Threshold sensitivity - density of Network A

|   year |   ('absolute', 0.3) |   ('absolute', 0.4) |   ('absolute', 0.5) |   ('absolute', 0.6) |   ('null_model', 90.0) |   ('null_model', 95.0) |   ('null_model', 99.0) |   ('percentile', 50.0) |   ('percentile', 60.0) |   ('percentile', 70.0) |   ('percentile', 75.0) |   ('percentile', 80.0) |   ('percentile', 90.0) |   ('topk', 3.0) |   ('topk', 4.0) |   ('topk', 5.0) |   ('topk', 6.0) |
|-------:|--------------------:|--------------------:|--------------------:|--------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|-----------------------:|----------------:|----------------:|----------------:|----------------:|
|   2016 |               0.535 |               0.369 |               0.255 |               0.089 |                  0.126 |                  0.062 |                  0.015 |                  0.514 |                  0.369 |                  0.283 |                  0.255 |                  0.255 |                  0.089 |           0.169 |           0.215 |           0.277 |           0.329 |
|   2017 |               0.683 |               0.449 |               0.24  |               0.068 |                  0.102 |                  0.049 |                  0.003 |                  0.471 |                  0.372 |                  0.289 |                  0.24  |                  0.24  |                  0.102 |           0.169 |           0.215 |           0.271 |           0.317 |
|   2018 |               0.692 |               0.47  |               0.256 |               0.097 |                  0.114 |                  0.06  |                  0.023 |                  0.47  |                  0.353 |                  0.268 |                  0.256 |                  0.256 |                  0.097 |           0.165 |           0.217 |           0.265 |           0.311 |
|   2019 |               0.783 |               0.598 |               0.35  |               0.125 |                  0.125 |                  0.054 |                  0.014 |                  0.501 |                  0.399 |                  0.35  |                  0.245 |                  0.205 |                  0.125 |           0.162 |           0.202 |           0.256 |           0.308 |
|   2020 |               0.744 |               0.567 |               0.359 |               0.14  |                  0.12  |                  0.06  |                  0.011 |                  0.516 |                  0.407 |                  0.359 |                  0.254 |                  0.199 |                  0.114 |           0.174 |           0.228 |           0.276 |           0.33  |
|   2021 |               0.801 |               0.692 |               0.467 |               0.222 |                  0.105 |                  0.054 |                  0.006 |                  0.507 |                  0.467 |                  0.308 |                  0.251 |                  0.222 |                  0.105 |           0.171 |           0.231 |           0.285 |           0.336 |
|   2022 |               0.769 |               0.507 |               0.311 |               0.188 |                  0.114 |                  0.043 |                  0.02  |                  0.464 |                  0.39  |                  0.311 |                  0.234 |                  0.188 |                  0.1   |           0.185 |           0.242 |           0.296 |           0.356 |
|   2023 |               0.823 |               0.613 |               0.49  |               0.293 |                  0.088 |                  0.051 |                  0.003 |                  0.51  |                  0.402 |                  0.313 |                  0.251 |                  0.202 |                  0.111 |           0.182 |           0.242 |           0.305 |           0.359 |
|   2024 |               0.909 |               0.789 |               0.695 |               0.45  |                  0.1   |                  0.054 |                  0.017 |                  0.504 |                  0.416 |                  0.305 |                  0.254 |                  0.214 |                  0.108 |           0.199 |           0.265 |           0.328 |           0.385 |
|   2025 |               0.929 |               0.798 |               0.655 |               0.41  |                  0.12  |                  0.048 |                  0.011 |                  0.51  |                  0.41  |                  0.311 |                  0.251 |                  0.217 |                  0.103 |           0.191 |           0.248 |           0.305 |           0.362 |

Density is highly threshold-dependent, which is exactly why no single cutoff is treated as the result. The weighted network carries the primary findings; the binary families below are reported as a sensitivity band.

## Fragmentation check (Network A)

|                      |   mean_components |   mean_isolates |   mean_density |
|:---------------------|------------------:|----------------:|---------------:|
| ('absolute', 0.3)    |               1.7 |             0.7 |          0.767 |
| ('absolute', 0.4)    |               2.4 |             1.4 |          0.585 |
| ('absolute', 0.5)    |               3.1 |             2.1 |          0.408 |
| ('absolute', 0.6)    |               7.4 |             6.1 |          0.208 |
| ('null_model', 90.0) |              11.7 |            10.4 |          0.111 |
| ('null_model', 95.0) |              14.6 |            13.2 |          0.054 |
| ('null_model', 99.0) |              22.9 |            20.9 |          0.012 |
| ('percentile', 50.0) |               2.7 |             1.7 |          0.497 |
| ('percentile', 60.0) |               3.3 |             2.3 |          0.399 |
| ('percentile', 70.0) |               4.6 |             3.4 |          0.31  |
| ('percentile', 75.0) |               6.2 |             5   |          0.249 |
| ('percentile', 80.0) |               6.5 |             5.2 |          0.22  |
| ('percentile', 90.0) |              12.1 |            10.9 |          0.105 |
| ('topk', 3.0)        |               1.4 |             0.4 |          0.177 |
| ('topk', 4.0)        |               1.4 |             0.4 |          0.231 |
| ('topk', 5.0)        |               1.4 |             0.4 |          0.286 |
| ('topk', 6.0)        |               1.4 |             0.4 |          0.339 |

Schemes that isolate nodes discard information about the least-similar banks; `topk` guarantees every bank keeps edges and so never isolates, at the cost of forcing edges where similarity is weak. Both failure modes are reported.