# Method Comparison

Three measurement models on the same corpus of 199 bank-years (2016-2025), 200 null replicates per model-year, 25 rarefaction draws, seed 42.

| id | model | taxonomy used? | null model |
|---|---|---|---|
| M1 | Jaccard over 25 technologies | yes | curveball (breadth + prevalence preserved) |
| M2 | TF-IDF cosine over context text | **no** | pooled-term draw at the fixed token budget |
| M3 | NMF 12-topic mixture, cosine | **no** | pooled-term draw at the fixed token budget |

M2 and M3 use no taxonomy, so they cannot inherit an error in the 25-technology axis. That independence is the reason for including them.

## The confound, and what was done about it

Raw context length per bank-year rises monotonically (Kendall tau = +1.000) and spans 30 to 67,055 tokens across documents. Longer documents share more vocabulary by construction, so a rising *raw* text-similarity curve is the expected result under no convergence at all.

A null that resamples each document at its own length does **not** fix this - it leaves the length inequality standing. The correction therefore sits in the measurement: every document is rarefied to **200 tokens** drawn without replacement from its own text, the standard correction for unequal sampling effort. This retains **187 of 199** documents; the 12 shorter ones are dropped and counted here rather than quietly imputed.

## Budget sensitivity

The budget is a researcher choice, so the verdict is re-estimated across a grid. A conclusion that held only at one budget would not be a conclusion.

|   token_budget |   docs_retained |   min_banks_per_year |   tfidf_tau |   tfidf_p | tfidf_verdict   |   nmf_tau |   nmf_p | nmf_verdict   |
|---------------:|----------------:|---------------------:|------------:|----------:|:----------------|----------:|--------:|:--------------|
|            200 |             187 |                   11 |    -0.42222 |   0.10831 | flat            |   0.64444 | 0.00915 | increasing    |
|            300 |             178 |                    9 |    -0.46667 |   0.07255 | flat            |   0.68889 | 0.00469 | increasing    |
|            500 |             166 |                    6 |    -0.33333 |   0.21637 | flat            |   0.68889 | 0.00469 | increasing    |
|           1000 |             138 |                    4 |    -0.42222 |   0.10831 | flat            |   0.51111 | 0.04662 | increasing    |

## Raw level vs excess over null

| method          |   observed_first |   observed_last |   observed_tau |   observed_p | observed_verdict   | excess_sign   |   excess_tau |   excess_p | excess_verdict   |   years_differing_from_null |   n_years |
|:----------------|-----------------:|----------------:|---------------:|-------------:|:-------------------|:--------------|-------------:|-----------:|:-----------------|----------------------------:|----------:|
| M1_jaccard      |          0.35362 |         0.58181 |        0.68889 |      0.00469 | increasing         | above null    |     -0.53936 |    0.03114 | decreasing       |                           1 |        10 |
| M2_tfidf_cosine |          0.16571 |         0.15147 |       -0.37778 |      0.15574 | flat               | below null    |      0.95556 |    1e-05   | increasing       |                          10 |        10 |
| M3_nmf_topic    |          0.24324 |         0.50034 |        0.64444 |      0.00915 | increasing         | below null    |      0.64444 |    0.00915 | increasing       |                          10 |        10 |

**Reading the z-scores.** Only the *sign* of the excess and its *trend* are interpretable. The absolute magnitude is not: a multinomial null treats tokens as independent and ignores the phrase structure every real document has, which inflates |z| uniformly. A large negative z means banks' disclosure vocabulary is more distinctive than a term-shuffled baseline, not that the effect is enormous.

## Correlation with raw document length

| method          |   rho_observed_vs_tokens |   rho_excess_vs_tokens |
|:----------------|-------------------------:|-----------------------:|
| M1_jaccard      |                   0.8424 |                -0.7477 |
| M2_tfidf_cosine |                  -0.4667 |                 0.9879 |
| M3_nmf_topic    |                   0.7091 |                 0.7697 |

## Do the models rank bank pairs the same way?

Spearman rho between the pairwise similarity vectors, within each year, on the banks all three models observe.

|   year |   n_shared_banks |   n_pairs |   rho_M1_M2 |   rho_M1_M3 |   rho_M2_M3 |   mean_tokens_raw |   rarefy_sd_tfidf |
|-------:|-----------------:|----------:|------------:|------------:|------------:|------------------:|------------------:|
|   2016 |               11 |        55 |      0.0764 |      0.483  |      0.5611 |           1059    |            0.0034 |
|   2017 |               16 |       120 |      0.2312 |      0.0568 |      0.5813 |           1120.69 |            0.003  |
|   2018 |               15 |       105 |      0.1155 |      0.2576 |      0.5839 |           1542.67 |            0.0031 |
|   2019 |               18 |       153 |      0.238  |      0.3489 |      0.4305 |           2006.44 |            0.0036 |
|   2020 |               20 |       190 |      0.2841 |      0.142  |      0.5105 |           2466.5  |            0.0026 |
|   2021 |               21 |       210 |      0.1473 |      0.297  |      0.6218 |           3646.71 |            0.0029 |
|   2022 |               25 |       300 |      0.1188 |      0.1668 |      0.5495 |           4002.36 |            0.0029 |
|   2023 |               22 |       231 |     -0.142  |     -0.0012 |      0.6955 |           6750.82 |            0.0027 |
|   2024 |               20 |       190 |      0.0451 |      0.0764 |      0.627  |          12165.1  |            0.0034 |
|   2025 |               19 |       171 |      0.4312 |      0.2397 |      0.6516 |          16441.7  |            0.0034 |

## Per-year detail

| method          |   year |   n_banks |   observed |   null_mean |   null_sd |   null_p2_5 |   null_p97_5 |   excess |   z_score |   p_empirical |
|:----------------|-------:|----------:|-----------:|------------:|----------:|------------:|-------------:|---------:|----------:|--------------:|
| M1_jaccard      |   2016 |        11 |    0.35362 |     0.35177 |   0.00521 |     0.3433  |      0.36179 |  0.00185 |   0.35493 |         0.75  |
| M2_tfidf_cosine |   2016 |        11 |    0.16571 |     0.26156 |   0.0051  |     0.25213 |      0.27044 | -0.09585 | -18.8028  |         0     |
| M3_nmf_topic    |   2016 |        11 |    0.24324 |     0.83914 |   0.02219 |     0.79606 |      0.87422 | -0.59591 | -26.8599  |         0     |
| M1_jaccard      |   2017 |        16 |    0.32139 |     0.321   |   0.00338 |     0.31549 |      0.32801 |  0.00039 |   0.11613 |         0.93  |
| M2_tfidf_cosine |   2017 |        16 |    0.15922 |     0.24664 |   0.00423 |     0.23885 |      0.25475 | -0.08742 | -20.684   |         0     |
| M3_nmf_topic    |   2017 |        16 |    0.19959 |     0.8136  |   0.01838 |     0.78258 |      0.84745 | -0.61401 | -33.3981  |         0     |
| M1_jaccard      |   2018 |        15 |    0.42896 |     0.42395 |   0.00257 |     0.41963 |      0.42931 |  0.00501 |   1.94638 |         0.06  |
| M2_tfidf_cosine |   2018 |        15 |    0.15952 |     0.23425 |   0.00378 |     0.22754 |      0.24246 | -0.07473 | -19.7748  |         0     |
| M3_nmf_topic    |   2018 |        15 |    0.16908 |     0.81709 |   0.01877 |     0.77361 |      0.85164 | -0.64801 | -34.5282  |         0     |
| M1_jaccard      |   2019 |        18 |    0.4578  |     0.44968 |   0.00232 |     0.44599 |      0.45479 |  0.00813 |   3.50604 |         0     |
| M2_tfidf_cosine |   2019 |        18 |    0.15591 |     0.22884 |   0.00348 |     0.22252 |      0.23508 | -0.07293 | -20.986   |         0     |
| M3_nmf_topic    |   2019 |        18 |    0.1709  |     0.81343 |   0.01714 |     0.77999 |      0.84345 | -0.64253 | -37.4859  |         0     |
| M1_jaccard      |   2020 |        20 |    0.40583 |     0.40525 |   0.00149 |     0.40262 |      0.40872 |  0.00057 |   0.38411 |         0.675 |
| M2_tfidf_cosine |   2020 |        20 |    0.15771 |     0.21971 |   0.00333 |     0.21293 |      0.22483 | -0.06199 | -18.639   |         0     |
| M3_nmf_topic    |   2020 |        20 |    0.20775 |     0.80998 |   0.01678 |     0.77316 |      0.83981 | -0.60223 | -35.8973  |         0     |
| M1_jaccard      |   2021 |        21 |    0.4668  |     0.46667 |   0.00116 |     0.46478 |      0.46937 |  0.00013 |   0.11162 |         0.945 |
| M2_tfidf_cosine |   2021 |        21 |    0.14455 |     0.19811 |   0.00307 |     0.19338 |      0.20466 | -0.05356 | -17.4673  |         0     |
| M3_nmf_topic    |   2021 |        21 |    0.2162  |     0.82185 |   0.01691 |     0.78699 |      0.85206 | -0.60565 | -35.8111  |         0     |
| M1_jaccard      |   2022 |        25 |    0.40698 |     0.40743 |   0.00111 |     0.4058  |      0.40959 | -0.00046 |  -0.41412 |         0.65  |
| M2_tfidf_cosine |   2022 |        25 |    0.14185 |     0.19389 |   0.00264 |     0.18887 |      0.19899 | -0.05204 | -19.7233  |         0     |
| M3_nmf_topic    |   2022 |        25 |    0.2344  |     0.77826 |   0.01623 |     0.74457 |      0.80782 | -0.54386 | -33.5103  |         0     |
| M1_jaccard      |   2023 |        22 |    0.49847 |     0.49812 |   0.00102 |     0.49657 |      0.50045 |  0.00035 |   0.34365 |         0.755 |
| M2_tfidf_cosine |   2023 |        22 |    0.15624 |     0.20622 |   0.003   |     0.20068 |      0.21141 | -0.04998 | -16.6339  |         0     |
| M3_nmf_topic    |   2023 |        22 |    0.29599 |     0.79468 |   0.01628 |     0.76675 |      0.82602 | -0.49869 | -30.6241  |         0     |
| M1_jaccard      |   2024 |        20 |    0.63825 |     0.63879 |   0.0005  |     0.63803 |      0.63981 | -0.00053 |  -1.06891 |         0.275 |
| M2_tfidf_cosine |   2024 |        20 |    0.16055 |     0.20618 |   0.00269 |     0.20103 |      0.21141 | -0.04563 | -16.9407  |         0     |
| M3_nmf_topic    |   2024 |        20 |    0.40432 |     0.81455 |   0.01708 |     0.77947 |      0.844   | -0.41023 | -24.0238  |         0     |
| M1_jaccard      |   2025 |        19 |    0.58181 |     0.58168 |   0.00077 |     0.5805  |      0.58329 |  0.00013 |   0.17107 |         0.905 |
| M2_tfidf_cosine |   2025 |        19 |    0.15147 |     0.19974 |   0.00282 |     0.19475 |      0.20508 | -0.04827 | -17.1272  |         0     |
| M3_nmf_topic    |   2025 |        19 |    0.50034 |     0.82481 |   0.01709 |     0.79318 |      0.85998 | -0.32447 | -18.9882  |         0     |
