# Method Comparison

Three measurement models on the same corpus of 199 bank-years (2016-2025), 200 null replicates per model-year, 25 rarefaction draws, seed 42.

| id | model | taxonomy used? | null model |
|---|---|---|---|
| M1 | Jaccard over 25 technologies | yes | curveball (breadth + prevalence preserved) |
| M2 | TF-IDF cosine over context text | **no** | pooled-term draw at the fixed token budget |
| M3 | NMF 12-topic mixture, cosine | **no** | pooled-term draw at the fixed token budget |

M2 and M3 use no taxonomy, so they cannot inherit an error in the 25-technology axis. That independence is the reason for including them.

## The confound, and what was done about it

Raw context length per bank-year rises monotonically (Kendall tau = +1.000) and spans 30 to 66,086 tokens across documents. Longer documents share more vocabulary by construction, so a rising *raw* text-similarity curve is the expected result under no convergence at all.

A null that resamples each document at its own length does **not** fix this - it leaves the length inequality standing. The correction therefore sits in the measurement: every document is rarefied to **200 tokens** drawn without replacement from its own text, the standard correction for unequal sampling effort. This retains **187 of 199** documents; the 12 shorter ones are dropped and counted here rather than quietly imputed.

## Budget sensitivity

The budget is a researcher choice, so the verdict is re-estimated across a grid. A conclusion that held only at one budget would not be a conclusion.

|   token_budget |   docs_retained |   min_banks_per_year |   tfidf_tau |   tfidf_p | tfidf_verdict   |   nmf_tau |   nmf_p | nmf_verdict   |
|---------------:|----------------:|---------------------:|------------:|----------:|:----------------|----------:|--------:|:--------------|
|            200 |             187 |                   11 |    -0.24444 |   0.38072 | flat            |   0.51111 | 0.04662 | increasing    |
|            300 |             180 |                   10 |    -0.24444 |   0.38072 | flat            |   0.6     | 0.01667 | increasing    |
|            500 |             167 |                    6 |    -0.28889 |   0.29125 | flat            |   0.51111 | 0.04662 | increasing    |
|           1000 |             142 |                    4 |    -0.28889 |   0.29125 | flat            |   0.42222 | 0.10831 | flat          |

## Raw level vs excess over null

| method          |   observed_first |   observed_last |   observed_tau |   observed_p | observed_verdict   | excess_sign   |   excess_tau |   excess_p | excess_verdict   |   years_differing_from_null |   n_years |
|:----------------|-----------------:|----------------:|---------------:|-------------:|:-------------------|:--------------|-------------:|-----------:|:-----------------|----------------------------:|----------:|
| M1_jaccard      |          0.35362 |         0.61662 |        0.68889 |      0.00469 | increasing         | above null    |     -0.51111 |    0.04662 | decreasing       |                           1 |        10 |
| M2_tfidf_cosine |          0.1713  |         0.16498 |       -0.2     |      0.48431 | flat               | below null    |      0.91111 |    3e-05   | increasing       |                          10 |        10 |
| M3_nmf_topic    |          0.25826 |         0.51188 |        0.55556 |      0.02861 | increasing         | below null    |      0.6     |    0.01667 | increasing       |                          10 |        10 |

**Reading the z-scores.** Only the *sign* of the excess and its *trend* are interpretable. The absolute magnitude is not: a multinomial null treats tokens as independent and ignores the phrase structure every real document has, which inflates |z| uniformly. A large negative z means banks' disclosure vocabulary is more distinctive than a term-shuffled baseline, not that the effect is enormous.

## Correlation with raw document length

| method          |   rho_observed_vs_tokens |   rho_excess_vs_tokens |
|:----------------|-------------------------:|-----------------------:|
| M1_jaccard      |                   0.8424 |                -0.7455 |
| M2_tfidf_cosine |                  -0.1394 |                 0.9636 |
| M3_nmf_topic    |                   0.6848 |                 0.7576 |

## Do the models rank bank pairs the same way?

Spearman rho between the pairwise similarity vectors, within each year, on the banks all three models observe.

|   year |   n_shared_banks |   n_pairs |   rho_M1_M2 |   rho_M1_M3 |   rho_M2_M3 |   mean_tokens_raw |   rarefy_sd_tfidf |
|-------:|-----------------:|----------:|------------:|------------:|------------:|------------------:|------------------:|
|   2016 |               11 |        55 |     -0.0271 |      0.2048 |      0.5894 |           1106.36 |            0.0039 |
|   2017 |               16 |       120 |      0.1825 |      0.2046 |      0.4432 |           1177    |            0.0037 |
|   2018 |               15 |       105 |      0.1702 |      0.1845 |      0.5105 |           1612.4  |            0.0036 |
|   2019 |               18 |       153 |      0.1875 |      0.1499 |      0.5862 |           1732.06 |            0.0023 |
|   2020 |               20 |       190 |      0.199  |      0.0569 |      0.4273 |           2578.85 |            0.0034 |
|   2021 |               21 |       210 |      0.1769 |      0.2083 |      0.6321 |           3684.29 |            0.003  |
|   2022 |               25 |       300 |      0.0335 |      0.0845 |      0.6336 |           3713.08 |            0.0022 |
|   2023 |               22 |       231 |     -0.2178 |     -0.0091 |      0.7152 |           5452.36 |            0.0025 |
|   2024 |               20 |       190 |      0.1733 |      0.1702 |      0.5366 |           8794.15 |            0.0033 |
|   2025 |               19 |       171 |      0.4297 |      0.1798 |      0.6828 |          13266.2  |            0.0027 |

## Per-year detail

| method          |   year |   n_banks |   observed |   null_mean |   null_sd |   null_p2_5 |   null_p97_5 |   excess |   z_score |   p_empirical |
|:----------------|-------:|----------:|-----------:|------------:|----------:|------------:|-------------:|---------:|----------:|--------------:|
| M1_jaccard      |   2016 |        11 |    0.35362 |     0.35177 |   0.00521 |     0.3433  |      0.36179 |  0.00185 |   0.35493 |         0.75  |
| M2_tfidf_cosine |   2016 |        11 |    0.1713  |     0.26506 |   0.00496 |     0.25535 |      0.27601 | -0.09376 | -18.9064  |         0     |
| M3_nmf_topic    |   2016 |        11 |    0.25826 |     0.81937 |   0.02198 |     0.77382 |      0.86049 | -0.56111 | -25.533   |         0     |
| M1_jaccard      |   2017 |        16 |    0.32139 |     0.32083 |   0.00363 |     0.31512 |      0.32822 |  0.00056 |   0.15433 |         0.9   |
| M2_tfidf_cosine |   2017 |        16 |    0.16479 |     0.24888 |   0.00399 |     0.24218 |      0.25713 | -0.08409 | -21.052   |         0     |
| M3_nmf_topic    |   2017 |        16 |    0.20983 |     0.80706 |   0.01787 |     0.77442 |      0.84121 | -0.59723 | -33.4201  |         0     |
| M1_jaccard      |   2018 |        15 |    0.42896 |     0.4241  |   0.00276 |     0.41982 |      0.42966 |  0.00486 |   1.76348 |         0.07  |
| M2_tfidf_cosine |   2018 |        15 |    0.16331 |     0.24144 |   0.00371 |     0.23511 |      0.24857 | -0.07813 | -21.035   |         0     |
| M3_nmf_topic    |   2018 |        15 |    0.18053 |     0.7941  |   0.01955 |     0.7553  |      0.83224 | -0.61357 | -31.3822  |         0     |
| M1_jaccard      |   2019 |        18 |    0.4578  |     0.44995 |   0.00245 |     0.44552 |      0.45425 |  0.00785 |   3.2054  |         0.01  |
| M2_tfidf_cosine |   2019 |        18 |    0.15275 |     0.22396 |   0.00334 |     0.21768 |      0.22996 | -0.07122 | -21.2939  |         0     |
| M3_nmf_topic    |   2019 |        18 |    0.16037 |     0.77459 |   0.01766 |     0.74373 |      0.8115  | -0.61422 | -34.7705  |         0     |
| M1_jaccard      |   2020 |        20 |    0.40583 |     0.4055  |   0.00154 |     0.40284 |      0.40875 |  0.00032 |   0.20991 |         0.815 |
| M2_tfidf_cosine |   2020 |        20 |    0.16182 |     0.22446 |   0.00316 |     0.21782 |      0.23003 | -0.06264 | -19.8404  |         0     |
| M3_nmf_topic    |   2020 |        20 |    0.21832 |     0.78172 |   0.01634 |     0.7501  |      0.81382 | -0.5634  | -34.485   |         0     |
| M1_jaccard      |   2021 |        21 |    0.4668  |     0.46652 |   0.00123 |     0.46432 |      0.46906 |  0.00028 |   0.22405 |         0.82  |
| M2_tfidf_cosine |   2021 |        21 |    0.14465 |     0.19719 |   0.00317 |     0.19104 |      0.20342 | -0.05254 | -16.5811  |         0     |
| M3_nmf_topic    |   2021 |        21 |    0.22216 |     0.79251 |   0.01709 |     0.75721 |      0.82586 | -0.57035 | -33.3741  |         0     |
| M1_jaccard      |   2022 |        25 |    0.40698 |     0.40737 |   0.0009  |     0.40586 |      0.40912 | -0.0004  |  -0.43995 |         0.605 |
| M2_tfidf_cosine |   2022 |        25 |    0.14042 |     0.18985 |   0.00268 |     0.18444 |      0.195   | -0.04943 | -18.4187  |         0     |
| M3_nmf_topic    |   2022 |        25 |    0.22096 |     0.77218 |   0.01547 |     0.74233 |      0.80316 | -0.55122 | -35.6229  |         0     |
| M1_jaccard      |   2023 |        22 |    0.49847 |     0.49812 |   0.00105 |     0.49643 |      0.50048 |  0.00036 |   0.34171 |         0.76  |
| M2_tfidf_cosine |   2023 |        22 |    0.1541  |     0.20535 |   0.00275 |     0.20018 |      0.211   | -0.05124 | -18.6145  |         0     |
| M3_nmf_topic    |   2023 |        22 |    0.27756 |     0.78242 |   0.01679 |     0.74872 |      0.81729 | -0.50486 | -30.0782  |         0     |
| M1_jaccard      |   2024 |        20 |    0.6517  |     0.65188 |   0.00056 |     0.65095 |      0.65323 | -0.00018 |  -0.32263 |         0.72  |
| M2_tfidf_cosine |   2024 |        20 |    0.16589 |     0.21659 |   0.00318 |     0.21129 |      0.22318 | -0.0507  | -15.9561  |         0     |
| M3_nmf_topic    |   2024 |        20 |    0.39236 |     0.79363 |   0.01764 |     0.75933 |      0.82769 | -0.40127 | -22.7493  |         0     |
| M1_jaccard      |   2025 |        19 |    0.61662 |     0.61657 |   0.00062 |     0.61563 |      0.61791 |  5e-05   |   0.07826 |         0.94  |
| M2_tfidf_cosine |   2025 |        19 |    0.16498 |     0.21099 |   0.00293 |     0.20518 |      0.21702 | -0.04601 | -15.6899  |         0     |
| M3_nmf_topic    |   2025 |        19 |    0.51188 |     0.81491 |   0.01599 |     0.78515 |      0.84587 | -0.30302 | -18.954   |         0     |
