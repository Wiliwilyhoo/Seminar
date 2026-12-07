# Temporal Network Analysis, 2016-2025

## RQ1. How does the network change over time?

| metric                |   first |   last |   change |   kendall_tau |   p_value | verdict              |
|:----------------------|--------:|-------:|---------:|--------------:|----------:|:---------------------|
| density               |  0.8677 | 0.7635 |  -0.1042 |        0.4045 |    0.093  | no significant trend |
| weighted_density      |  0.3142 | 0.2728 |  -0.0414 |        0.4909 |    0.0405 | increasing           |
| mean_strength         |  7.8548 | 7.0938 |  -0.761  |        0.5273 |    0.0264 | increasing           |
| avg_clustering        |  0.3862 | 0.2953 |  -0.0909 |        0.5636 |    0.0165 | increasing           |
| modularity            |  0.0487 | 0.0754 |   0.0267 |       -0.3818 |    0.121  | no significant trend |
| n_communities         |  4      | 5      |   1      |       -0.3239 |    0.2044 | no significant trend |
| degree_centralisation |  0.1    | 0.1723 |   0.0723 |       -0.4045 |    0.093  | no significant trend |

Network A is near-complete throughout (density 0.868 -> 0.764): with Jaccard > 0 for almost every pair, an unweighted reading saturates. **Weighted density is therefore the informative measure**: 0.314 -> 0.273.

## RQ2. Is FinTech similarity rising?

Raw mean Jaccard rises monotonically: Kendall tau = 0.491, p = 0.0405 (increasing). But mean disclosure breadth rises in parallel (tau = 0.564, p = 0.0165, increasing), from 5.3 to 4.1 of 25 technologies, so the raw trend cannot be read as convergence on its own.

## RQ6. Is it genuine convergence? (breadth-matched null model)

For each year, 200 degree-preserving randomisations hold every bank's disclosure breadth and every technology's prevalence fixed, re-randomising only *which* technologies each bank mentions.

|   year |   n_banks |   mean_breadth |   observed_mean_jaccard |   null_mean |   null_sd |   null_p2_5 |   null_p97_5 |   excess |   z_score |   p_empirical |
|-------:|----------:|---------------:|------------------------:|------------:|----------:|------------:|-------------:|---------:|----------:|--------------:|
|   2016 |        26 |        5.30769 |                 0.31419 |     0.3124  |   0.00368 |     0.30612 |      0.3197  |  0.00179 |   0.48668 |         0.585 |
|   2017 |        26 |        7.38462 |                 0.36182 |     0.35966 |   0.00269 |     0.3544  |      0.36575 |  0.00216 |   0.80313 |         0.375 |
|   2018 |        27 |        8.59259 |                 0.35871 |     0.35751 |   0.002   |     0.35381 |      0.36096 |  0.0012  |   0.59778 |         0.595 |
|   2019 |        27 |       10.8889  |                 0.40976 |     0.40394 |   0.0017  |     0.40097 |      0.40772 |  0.00582 |   3.43191 |         0     |
|   2020 |        27 |       11.8519  |                 0.41261 |     0.41055 |   0.00139 |     0.40792 |      0.41382 |  0.00205 |   1.47233 |         0.135 |
|   2021 |        27 |       14.1481  |                 0.46589 |     0.46547 |   0.00108 |     0.46372 |      0.46764 |  0.00041 |   0.38369 |         0.7   |
|   2022 |        27 |       13.2593  |                 0.41005 |     0.41058 |   0.00096 |     0.40906 |      0.41261 | -0.00054 |  -0.56077 |         0.585 |
|   2023 |        27 |       14.7407  |                 0.48324 |     0.4824  |   0.00105 |     0.48055 |      0.48436 |  0.00084 |   0.80504 |         0.415 |
|   2024 |        27 |       16.5556  |                 0.56346 |     0.56452 |   0.00063 |     0.56352 |      0.5658  | -0.00106 |  -1.69956 |         0.06  |
|   2025 |        27 |       15.2963  |                 0.53768 |     0.53832 |   0.00076 |     0.53706 |      0.53985 | -0.00064 |  -0.83399 |         0.435 |
|   2026 |        27 |        4.11111 |                 0.27362 |     0.27762 |   0.00464 |     0.27022 |      0.28795 | -0.004   |  -0.86228 |         0.395 |

**Excess similarity over the null**: Kendall tau = -0.673, p = 0.0031.
**Verdict: convergence beyond disclosure-volume growth is contradicted.**

## RQ3. Which banks become more central?

Top 5 risers and top 5 fallers by weighted-degree centrality:

| bank_id   |   first |   last |   change |   kendall_tau |   p_value | verdict              |
|:----------|--------:|-------:|---------:|--------------:|----------:|:---------------------|
| ACB       |  0.1355 | 0.3802 |   0.2447 |        0.5636 |    0.0165 | increasing           |
| ABB       |  0.2099 | 0.4    |   0.1902 |        0.5636 |    0.0165 | increasing           |
| LPB       |  0.2178 | 0.407  |   0.1892 |        0.4909 |    0.0405 | increasing           |
| PGB       |  0.0777 | 0.2625 |   0.1848 |        0.7333 |    0.0022 | increasing           |
| OCB       |  0.2182 | 0.3894 |   0.1712 |        0.4909 |    0.0405 | increasing           |
| BAB       |  0.4395 | 0.2536 |  -0.1859 |       -0.5273 |    0.0264 | decreasing           |
| VCB       |  0.4487 | 0.2237 |  -0.225  |        0.2    |    0.4454 | no significant trend |
| EIB       |  0.388  | 0.155  |  -0.2331 |        0.3091 |    0.2183 | no significant trend |
| KLB       |  0.3889 | 0.1139 |  -0.275  |        0.3091 |    0.2183 | no significant trend |
| SSB       |  0.388  | 0      |  -0.388  |        0.4545 |    0.0602 | no significant trend |

Banks with a statistically significant monotonic rise (p<0.05): ACB, ABB, LPB, PGB, OCB, SHB, SGB, NVB, VPB, MBB.
Significant decline: BAB.

## RQ4. Do stable technology clusters form?

Mean year-to-year community membership Jaccard: 0.531 (min 0.062, max 1.000).

|   year_from |   mean persistence to next year |
|------------:|--------------------------------:|
|        2016 |                           0.531 |
|        2017 |                           0.38  |
|        2018 |                           0.594 |
|        2019 |                           0.537 |
|        2020 |                           0.8   |
|        2021 |                           0.513 |
|        2022 |                           0.492 |
|        2023 |                           0.628 |
|        2024 |                           0.575 |
|        2025 |                           0.314 |

## RQ5. Which technologies generate the similarity?

Technology adoption (mention prevalence) by year:

| technology_id   |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:----------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| T01             |   0.62 |   0.88 |   0.93 |   0.93 |   0.96 |   0.96 |   0.85 |   0.96 |   0.96 |   0.96 |   0.63 |
| T02             |   0.85 |   0.96 |   0.81 |   0.81 |   0.7  |   0.89 |   0.81 |   0.78 |   0.7  |   0.56 | nan    |
| T03             |   0.65 |   0.69 |   0.67 |   0.7  |   0.7  |   0.67 |   0.63 |   0.7  |   0.67 |   0.63 | nan    |
| T04             |   0.08 |   0.08 |   0.07 |   0.22 |   0.22 |   0.3  |   0.41 |   0.37 |   0.37 |   0.19 |   0.04 |
| T05             |   0.08 |   0.35 |   0.37 |   0.48 |   0.52 |   0.59 |   0.63 |   0.7  |   0.59 |   0.41 |   0.44 |
| T06             |   0.04 |   0.15 |   0.37 |   0.48 |   0.33 |   0.52 |   0.41 |   0.41 |   0.56 |   0.41 |   0.15 |
| T07             |   0.46 |   0.58 |   0.59 |   0.81 |   0.78 |   0.89 |   0.7  |   0.81 |   0.81 |   0.85 |   0.41 |
| T08             |   0.04 |   0.19 |   0.3  |   0.56 |   0.59 |   0.74 |   0.7  |   0.78 |   0.89 |   0.89 |   0.67 |
| T09             |   0    |   0.04 |   0.11 |   0.15 |   0.22 |   0.41 |   0.37 |   0.41 |   0.33 |   0.48 | nan    |
| T10             |   0    |   0.12 |   0.11 |   0.37 |   0.26 |   0.22 |   0.3  |   0.37 |   0.52 |   0.56 |   0.04 |
| T11             |   0.23 |   0.46 |   0.44 |   0.52 |   0.48 |   0.63 |   0.67 |   0.63 |   0.89 |   0.78 |   0.07 |
| T12             |   0.08 |   0.12 |   0.07 |   0.07 |   0.15 |   0.48 |   0.48 |   0.74 |   0.56 |   0.63 |   0.11 |
| T13             |   0.65 |   0.62 |   0.81 |   0.81 |   0.74 |   0.78 |   0.67 |   0.89 |   0.93 |   0.81 |   0.11 |
| T14             |   0    |   0    |   0    |   0.04 |   0    |   0.11 |   0    |   0.04 |   0.07 |   0.04 | nan    |
| T15             |   0    |   0    |   0.07 |   0.11 |   0.11 |   0.15 |   0.15 |   0.26 |   0.3  |   0.15 |   0.11 |
| T16             |   0.54 |   0.54 |   0.59 |   0.74 |   0.56 |   0.67 |   0.67 |   0.81 |   0.85 |   0.96 |   0.04 |
| T17             |   0    |   0    |   0    |   0.15 |   0.74 |   0.74 |   0.7  |   0.67 |   0.78 |   0.59 |   0.04 |
| T18             |   0.08 |   0.04 |   0.15 |   0.26 |   0.22 |   0.44 |   0.3  |   0.44 |   0.89 |   0.63 |   0.26 |
| T19             |   0.08 |   0.12 |   0.07 |   0.11 |   0.22 |   0.41 |   0.41 |   0.41 |   0.48 |   0.48 | nan    |
| T20             |   0.12 |   0.19 |   0.22 |   0.3  |   0.41 |   0.44 |   0.52 |   0.41 |   0.56 |   0.67 | nan    |
| T21             |   0.08 |   0.15 |   0.26 |   0.33 |   0.59 |   0.52 |   0.44 |   0.56 |   0.74 |   0.74 |   0.11 |
| T22             |   0    |   0.04 |   0.22 |   0.3  |   0.56 |   0.59 |   0.67 |   0.7  |   0.81 |   0.89 |   0.15 |
| T23             |   0.15 |   0.31 |   0.44 |   0.48 |   0.44 |   0.63 |   0.52 |   0.48 |   0.63 |   0.33 | nan    |
| T24             |   0.15 |   0.31 |   0.22 |   0.33 |   0.41 |   0.41 |   0.37 |   0.44 |   0.67 |   0.67 | nan    |
| T25             |   0.35 |   0.46 |   0.67 |   0.81 |   0.93 |   0.96 |   0.89 |   0.96 |   1    |   1    |   0.74 |

Highest co-mention rate in the final year (these drive measured similarity), with their discriminative rate alongside:

| technology_id   | technology_name                     |   prevalence |   co_mention_rate |   discriminative_rate | is_umbrella   |
|:----------------|:------------------------------------|-------------:|------------------:|----------------------:|:--------------|
| T25             | Chuyển đổi số / Số hóa              |       0.7407 |            0.5413 |                0.3989 | True          |
| T08             | Trí tuệ nhân tạo (AI / GenAI)       |       0.6667 |            0.4359 |                0.4615 | False         |
| T01             | Ngân hàng số / Digital Banking      |       0.6296 |            0.3875 |                0.4843 | False         |
| T05             | QR Code / VietQR                    |       0.4444 |            0.188  |                0.5128 | False         |
| T07             | Thanh toán số / Không dùng tiền mặt |       0.4074 |            0.1567 |                0.5014 | False         |
| T18             | Sinh trắc học / Biometrics / VNeID  |       0.2593 |            0.0598 |                0.3989 | False         |
| T06             | Ví điện tử / Mobile Money           |       0.1481 |            0.0171 |                0.2621 | False         |
| T22             | Hệ sinh thái số / Nền tảng số       |       0.1481 |            0.0171 |                0.2621 | False         |

Most *discriminative* technologies in the final year (these separate banks):

| technology_id   | technology_name                     |   prevalence |   co_mention_rate |   discriminative_rate |
|:----------------|:------------------------------------|-------------:|------------------:|----------------------:|
| T05             | QR Code / VietQR                    |       0.4444 |            0.188  |                0.5128 |
| T07             | Thanh toán số / Không dùng tiền mặt |       0.4074 |            0.1567 |                0.5014 |
| T01             | Ngân hàng số / Digital Banking      |       0.6296 |            0.3875 |                0.4843 |
| T08             | Trí tuệ nhân tạo (AI / GenAI)       |       0.6667 |            0.4359 |                0.4615 |
| T18             | Sinh trắc học / Biometrics / VNeID  |       0.2593 |            0.0598 |                0.3989 |
| T25             | Chuyển đổi số / Số hóa              |       0.7407 |            0.5413 |                0.3989 |
| T06             | Ví điện tử / Mobile Money           |       0.1481 |            0.0171 |                0.2621 |
| T22             | Hệ sinh thái số / Nền tảng số       |       0.1481 |            0.0171 |                0.2621 |

## Pairwise similarity evolution, all four measures

|   year |   cosine |   idf_jaccard |   jaccard |   weighted_jaccard |
|-------:|---------:|--------------:|----------:|-------------------:|
|   2016 |   0.542  |        0.2489 |    0.3142 |             0.2008 |
|   2017 |   0.5298 |        0.284  |    0.3618 |             0.2203 |
|   2018 |   0.5503 |        0.2878 |    0.3587 |             0.2306 |
|   2019 |   0.54   |        0.3441 |    0.4098 |             0.2395 |
|   2020 |   0.6095 |        0.3548 |    0.4126 |             0.2654 |
|   2021 |   0.7014 |        0.4112 |    0.4659 |             0.2881 |
|   2022 |   0.6443 |        0.3748 |    0.41   |             0.2563 |
|   2023 |   0.7423 |        0.4323 |    0.4832 |             0.3079 |
|   2024 |   0.7515 |        0.513  |    0.5635 |             0.3432 |
|   2025 |   0.8155 |        0.4794 |    0.5377 |             0.3767 |
|   2026 | nan      |        0.2141 |    0.2736 |           nan      |

## 2026

No report-based data exists for 2026 (it appears only in news and job-ad sources), so 2026 is excluded entirely rather than shown as a partial year.