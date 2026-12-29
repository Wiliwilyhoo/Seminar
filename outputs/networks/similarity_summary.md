# Similarity Measures

5,385 bank-pair-year observations across 2 layers (3,458 mention / 1,927 implementation).

## Distribution by measure (mention layer)

|       |   jaccard |   idf_jaccard |    cosine |   weighted_jaccard |
|:------|----------:|--------------:|----------:|-------------------:|
| count | 3458      |     3458      | 3356      |          3458      |
| mean  |    0.4362 |        0.3781 |    0.6443 |             0.2743 |
| std   |    0.1975 |        0.1916 |    0.236  |             0.1461 |
| min   |    0      |        0      |    0      |             0      |
| 25%   |    0.3077 |        0.245  |    0.4897 |             0.169  |
| 50%   |    0.4444 |        0.3697 |    0.6938 |             0.2687 |
| 75%   |    0.5652 |        0.5    |    0.838  |             0.3807 |
| max   |    1      |        1      |    0.9888 |             0.7716 |

## Spearman agreement between measures (mention layer)

|                  |   jaccard |   idf_jaccard |   cosine |   weighted_jaccard |
|:-----------------|----------:|--------------:|---------:|-------------------:|
| jaccard          |     1     |         0.988 |    0.512 |              0.702 |
| idf_jaccard      |     0.988 |         1     |    0.512 |              0.685 |
| cosine           |     0.512 |         0.512 |    1     |              0.751 |
| weighted_jaccard |     0.702 |         0.685 |    0.751 |              1     |

## Mean Jaccard by year and layer

|   year |   implementation |   mention |
|-------:|-----------------:|----------:|
|   2016 |           0.0611 |    0.3142 |
|   2017 |           0.105  |    0.3618 |
|   2018 |           0.1101 |    0.3587 |
|   2019 |           0.0826 |    0.4098 |
|   2020 |           0.1389 |    0.4126 |
|   2021 |           0.1305 |    0.4659 |
|   2022 |           0.1522 |    0.41   |
|   2023 |           0.1603 |    0.4832 |
|   2024 |           0.2646 |    0.5722 |
|   2025 |           0.3943 |    0.5586 |

## Pairs dropped for insufficient shared technologies

- mention layer: 0
- implementation layer: 54
- threshold: a pair needs >= 10 of 25 technologies observed in both banks.