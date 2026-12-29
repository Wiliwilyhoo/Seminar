# Temporal Network Analysis, 2016-2025

## RQ1. How does the network change over time?

| metric                |   first |    last |   change |   kendall_tau |   p_value | verdict    |
|:----------------------|--------:|--------:|---------:|--------------:|----------:|:-----------|
| density               |  0.8677 |  1      |   0.1323 |        0.74   |    0.0041 | increasing |
| weighted_density      |  0.3142 |  0.5586 |   0.2444 |        0.8222 |    0.0004 | increasing |
| mean_strength         |  7.8548 | 14.5239 |   6.6691 |        0.8667 |    0.0001 | increasing |
| avg_clustering        |  0.3862 |  0.5695 |   0.1833 |        0.9111 |    0      | increasing |
| modularity            |  0.0487 |  0.0216 |  -0.027  |       -0.6444 |    0.0091 | decreasing |
| n_communities         |  4      |  2      |  -2      |       -0.692  |    0.0123 | decreasing |
| degree_centralisation |  0.1    |  0      |  -0.1    |       -0.74   |    0.0041 | decreasing |

Network A is near-complete throughout (density 0.868 -> 1.000): with Jaccard > 0 for almost every pair, an unweighted reading saturates. **Weighted density is therefore the informative measure**: 0.314 -> 0.559.

## RQ2. Is FinTech similarity rising?

Raw mean Jaccard rises monotonically: Kendall tau = 0.822, p = 0.0004 (increasing). But mean disclosure breadth rises in parallel (tau = 0.911, p = 0.0000, increasing), from 5.3 to 15.9 of 25 technologies, so the raw trend cannot be read as convergence on its own.

## RQ6. Is it genuine convergence? (breadth-matched null model)

For each year, 200 degree-preserving randomisations hold every bank's disclosure breadth and every technology's prevalence fixed, re-randomising only *which* technologies each bank mentions.

|   year |   n_banks |   mean_breadth |   observed_mean_jaccard |   null_mean |   null_sd |   null_p2_5 |   null_p97_5 |   excess |   z_score |   p_empirical |
|-------:|----------:|---------------:|------------------------:|------------:|----------:|------------:|-------------:|---------:|----------:|--------------:|
|   2016 |        26 |        5.30769 |                 0.31419 |     0.31224 |   0.00351 |     0.30624 |      0.31946 |  0.00196 |   0.55695 |         0.59  |
|   2017 |        26 |        7.38462 |                 0.36182 |     0.3594  |   0.00263 |     0.35522 |      0.36531 |  0.00242 |   0.92045 |         0.355 |
|   2018 |        27 |        8.59259 |                 0.35871 |     0.35704 |   0.00218 |     0.3533  |      0.36169 |  0.00167 |   0.76543 |         0.41  |
|   2019 |        27 |       10.8889  |                 0.40976 |     0.40405 |   0.0017  |     0.40121 |      0.40723 |  0.00571 |   3.35131 |         0     |
|   2020 |        27 |       11.8519  |                 0.41261 |     0.41021 |   0.00144 |     0.40766 |      0.41332 |  0.0024  |   1.6666  |         0.09  |
|   2021 |        27 |       14.1481  |                 0.46589 |     0.46534 |   0.00093 |     0.46364 |      0.4674  |  0.00054 |   0.58438 |         0.515 |
|   2022 |        27 |       13.2593  |                 0.41005 |     0.41055 |   0.00096 |     0.40905 |      0.41244 | -0.00051 |  -0.52843 |         0.63  |
|   2023 |        27 |       14.7407  |                 0.48324 |     0.48253 |   0.00111 |     0.48068 |      0.48516 |  0.00071 |   0.64179 |         0.515 |
|   2024 |        27 |       16.7778  |                 0.57219 |     0.57288 |   0.00064 |     0.57178 |      0.57427 | -0.00069 |  -1.07419 |         0.27  |
|   2025 |        27 |       15.8889  |                 0.55861 |     0.55943 |   0.00063 |     0.55837 |      0.56068 | -0.00082 |  -1.30073 |         0.215 |

**Excess similarity over the null**: Kendall tau = -0.644, p = 0.0091.
**Verdict: convergence beyond disclosure-volume growth is contradicted.**

## RQ3. Which banks become more central?

Top 5 risers and top 5 fallers by weighted-degree centrality:

| bank_id   |   first |   last |   change |   kendall_tau |   p_value | verdict              |
|:----------|--------:|-------:|---------:|--------------:|----------:|:---------------------|
| ACB       |  0.1355 | 0.6033 |   0.4678 |        0.8222 |    0.0004 | increasing           |
| PGB       |  0.0777 | 0.4837 |   0.406  |        0.8889 |    0.0002 | increasing           |
| LPB       |  0.2178 | 0.5963 |   0.3786 |        0.7333 |    0.0022 | increasing           |
| SHB       |  0.2667 | 0.617  |   0.3503 |        0.7778 |    0.0009 | increasing           |
| MBB       |  0.3013 | 0.6472 |   0.3459 |        0.8222 |    0.0004 | increasing           |
| NAB       |  0.4304 | 0.5328 |   0.1024 |        0.2444 |    0.3807 | no significant trend |
| VBB       |  0.395  | 0.4544 |   0.0594 |        0.2778 |    0.3585 | no significant trend |
| BAB       |  0.4395 | 0.4783 |   0.0388 |       -0.4667 |    0.0726 | no significant trend |
| VAB       |  0.3441 | 0.3637 |   0.0196 |        0.2889 |    0.2912 | no significant trend |
| TPB       |  0.3457 | 0.3582 |   0.0126 |        0.4667 |    0.0726 | no significant trend |

Banks with a statistically significant monotonic rise (p<0.05): ACB, PGB, LPB, SHB, MBB, OCB, VIB, TCB, VPB, EIB, NVB, SGB, SSB, ABB, MSB, CTG, HDB, KLB, STB, BID, VCB.
Significant decline: none.

## RQ4. Do stable technology clusters form?

Mean year-to-year community membership Jaccard: 0.554 (min 0.062, max 1.000).

|   year_from |   mean persistence to next year |
|------------:|--------------------------------:|
|        2016 |                           0.531 |
|        2017 |                           0.38  |
|        2018 |                           0.594 |
|        2019 |                           0.537 |
|        2020 |                           0.8   |
|        2021 |                           0.513 |
|        2022 |                           0.492 |
|        2023 |                           0.582 |
|        2024 |                           0.683 |

## RQ5. Which technologies generate the similarity?

Technology adoption (mention prevalence) by year:

| technology_id   |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |
|:----------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| T01             |   0.62 |   0.88 |   0.93 |   0.93 |   0.96 |   0.96 |   0.85 |   0.96 |   0.96 |   0.96 |
| T02             |   0.85 |   0.96 |   0.81 |   0.81 |   0.7  |   0.89 |   0.81 |   0.78 |   0.7  |   0.63 |
| T03             |   0.65 |   0.69 |   0.67 |   0.7  |   0.7  |   0.67 |   0.63 |   0.7  |   0.67 |   0.63 |
| T04             |   0.08 |   0.08 |   0.07 |   0.22 |   0.22 |   0.3  |   0.41 |   0.37 |   0.37 |   0.19 |
| T05             |   0.08 |   0.35 |   0.37 |   0.48 |   0.52 |   0.59 |   0.63 |   0.7  |   0.59 |   0.48 |
| T06             |   0.04 |   0.15 |   0.37 |   0.48 |   0.33 |   0.52 |   0.41 |   0.41 |   0.52 |   0.37 |
| T07             |   0.46 |   0.58 |   0.59 |   0.81 |   0.78 |   0.89 |   0.7  |   0.81 |   0.85 |   0.85 |
| T08             |   0.04 |   0.19 |   0.3  |   0.56 |   0.59 |   0.74 |   0.7  |   0.78 |   0.89 |   0.89 |
| T09             |   0    |   0.04 |   0.11 |   0.15 |   0.22 |   0.41 |   0.37 |   0.41 |   0.41 |   0.48 |
| T10             |   0    |   0.12 |   0.11 |   0.37 |   0.26 |   0.22 |   0.3  |   0.37 |   0.48 |   0.63 |
| T11             |   0.23 |   0.46 |   0.44 |   0.52 |   0.48 |   0.63 |   0.67 |   0.63 |   0.89 |   0.81 |
| T12             |   0.08 |   0.12 |   0.07 |   0.07 |   0.15 |   0.48 |   0.48 |   0.74 |   0.59 |   0.52 |
| T13             |   0.65 |   0.62 |   0.81 |   0.81 |   0.74 |   0.78 |   0.67 |   0.89 |   0.93 |   0.85 |
| T14             |   0    |   0    |   0    |   0.04 |   0    |   0.11 |   0    |   0.04 |   0.07 |   0    |
| T15             |   0    |   0    |   0.07 |   0.11 |   0.11 |   0.15 |   0.15 |   0.26 |   0.3  |   0.22 |
| T16             |   0.54 |   0.54 |   0.59 |   0.74 |   0.56 |   0.67 |   0.67 |   0.81 |   0.85 |   0.96 |
| T17             |   0    |   0    |   0    |   0.15 |   0.74 |   0.74 |   0.7  |   0.67 |   0.78 |   0.63 |
| T18             |   0.08 |   0.04 |   0.15 |   0.26 |   0.22 |   0.44 |   0.3  |   0.44 |   0.93 |   0.7  |
| T19             |   0.08 |   0.12 |   0.07 |   0.11 |   0.22 |   0.41 |   0.41 |   0.41 |   0.52 |   0.56 |
| T20             |   0.12 |   0.19 |   0.22 |   0.3  |   0.41 |   0.44 |   0.52 |   0.41 |   0.59 |   0.74 |
| T21             |   0.08 |   0.15 |   0.26 |   0.33 |   0.59 |   0.52 |   0.44 |   0.56 |   0.7  |   0.67 |
| T22             |   0    |   0.04 |   0.22 |   0.3  |   0.56 |   0.59 |   0.67 |   0.7  |   0.81 |   0.93 |
| T23             |   0.15 |   0.31 |   0.44 |   0.48 |   0.44 |   0.63 |   0.52 |   0.48 |   0.63 |   0.44 |
| T24             |   0.15 |   0.31 |   0.22 |   0.33 |   0.41 |   0.41 |   0.37 |   0.44 |   0.74 |   0.74 |
| T25             |   0.35 |   0.46 |   0.67 |   0.81 |   0.93 |   0.96 |   0.89 |   0.96 |   1    |   1    |

Highest co-mention rate in the final year (these drive measured similarity), with their discriminative rate alongside:

| technology_id   | technology_name                      |   prevalence |   co_mention_rate |   discriminative_rate | is_umbrella   |
|:----------------|:-------------------------------------|-------------:|------------------:|----------------------:|:--------------|
| T25             | Chuyển đổi số / Số hóa               |       1      |            1      |                0      | True          |
| T01             | Ngân hàng số / Digital Banking       |       0.963  |            0.9259 |                0.0741 | False         |
| T16             | An ninh mạng / An toàn thông tin     |       0.963  |            0.9259 |                0.0741 | False         |
| T22             | Hệ sinh thái số / Nền tảng số        |       0.9259 |            0.8547 |                0.1425 | False         |
| T08             | Trí tuệ nhân tạo (AI / GenAI)        |       0.8889 |            0.7863 |                0.2051 | False         |
| T07             | Thanh toán số / Không dùng tiền mặt  |       0.8519 |            0.7208 |                0.2621 | False         |
| T13             | Core Banking / Microservices / Agile |       0.8519 |            0.7208 |                0.2621 | False         |
| T11             | Dữ liệu lớn / Phân tích dữ liệu      |       0.8148 |            0.6581 |                0.3134 | False         |

Most *discriminative* technologies in the final year (these separate banks):

| technology_id   | technology_name                      |   prevalence |   co_mention_rate |   discriminative_rate |
|:----------------|:-------------------------------------|-------------:|------------------:|----------------------:|
| T05             | QR Code / VietQR                     |       0.4815 |            0.2222 |                0.5185 |
| T09             | Học máy / Machine Learning           |       0.4815 |            0.2222 |                0.5185 |
| T12             | Điện toán đám mây (Cloud)            |       0.5185 |            0.2593 |                0.5185 |
| T19             | Chữ ký số / Hợp đồng điện tử / OCR   |       0.5556 |            0.2991 |                0.5128 |
| T23             | Fintech / Công nghệ tài chính        |       0.4444 |            0.188  |                0.5128 |
| T02             | Internet Banking / Ngân hàng điện tử |       0.6296 |            0.3875 |                0.4843 |
| T03             | Mobile Banking / Ứng dụng di động    |       0.6296 |            0.3875 |                0.4843 |
| T06             | Ví điện tử / Mobile Money            |       0.3704 |            0.1282 |                0.4843 |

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
|   2024 |   0.7569 |        0.5221 |    0.5722 |             0.3446 |
|   2025 |   0.7879 |        0.5046 |    0.5586 |             0.38   |

## 2026

No annual report exists for 2026, so it is not part of this analysis. The news-measured 2026 supplement is in `outputs/news_2026/` (phase 09b).