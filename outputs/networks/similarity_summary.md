# Similarity Measures

5,385 bank-pair-year observations across 2 layers (3,458 mention / 1,927 implementation).

## Distribution by measure (mention layer)

|       |   jaccard |   idf_jaccard |    cosine |   weighted_jaccard |
|:------|----------:|--------------:|----------:|-------------------:|
| count | 3458      |     3458      | 3356      |          3458      |
| mean  |    0.4331 |        0.3746 |    0.6466 |             0.2738 |
| std   |    0.1936 |        0.1871 |    0.236  |             0.1458 |
| min   |    0      |        0      |    0      |             0      |
| 25%   |    0.3077 |        0.2451 |    0.4936 |             0.1686 |
| 50%   |    0.4375 |        0.3679 |    0.6987 |             0.2676 |
| 75%   |    0.5652 |        0.4977 |    0.8391 |             0.3806 |
| max   |    1      |        1      |    0.9888 |             0.7716 |

## Spearman agreement between measures (mention layer)

|                  |   jaccard |   idf_jaccard |   cosine |   weighted_jaccard |
|:-----------------|----------:|--------------:|---------:|-------------------:|
| jaccard          |     1     |         0.988 |    0.517 |              0.698 |
| idf_jaccard      |     0.988 |         1     |    0.515 |              0.68  |
| cosine           |     0.517 |         0.515 |    1     |              0.756 |
| weighted_jaccard |     0.698 |         0.68  |    0.756 |              1     |

## Mean Jaccard by year and layer

|   year |   implementation |   mention |
|-------:|-----------------:|----------:|
|   2016 |           0.0611 |    0.3142 |
|   2017 |           0.105  |    0.3618 |
|   2018 |           0.1101 |    0.3587 |
|   2019 |           0.0931 |    0.4098 |
|   2020 |           0.1389 |    0.4126 |
|   2021 |           0.1339 |    0.4659 |
|   2022 |           0.158  |    0.41   |
|   2023 |           0.1821 |    0.4832 |
|   2024 |           0.3036 |    0.5635 |
|   2025 |           0.4291 |    0.5377 |

## Pairs dropped for insufficient shared technologies

- mention layer: 0
- implementation layer: 47
- threshold: a pair needs >= 10 of 25 technologies observed in both banks.