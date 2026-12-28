# Similarity Measures

5,736 bank-pair-year observations across 2 layers (3,809 mention / 1,927 implementation).

## Distribution by measure (mention layer)

|       |   jaccard |   idf_jaccard |    cosine |   weighted_jaccard |
|:------|----------:|--------------:|----------:|-------------------:|
| count | 3808      |     3808      | 3356      |          3458      |
| mean  |    0.4185 |        0.3599 |    0.6466 |             0.2738 |
| std   |    0.2    |        0.1916 |    0.236  |             0.1458 |
| min   |    0      |        0      |    0      |             0      |
| 25%   |    0.2857 |        0.2288 |    0.4936 |             0.1686 |
| 50%   |    0.4286 |        0.3538 |    0.6987 |             0.2676 |
| 75%   |    0.5556 |        0.4877 |    0.8391 |             0.3806 |
| max   |    1      |        1      |    0.9888 |             0.7716 |

## Spearman agreement between measures (mention layer)

|                  |   jaccard |   idf_jaccard |   cosine |   weighted_jaccard |
|:-----------------|----------:|--------------:|---------:|-------------------:|
| jaccard          |     1     |         0.986 |    0.517 |              0.698 |
| idf_jaccard      |     0.986 |         1     |    0.515 |              0.68  |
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
|   2026 |         nan      |    0.2736 |

## Pairs dropped for insufficient shared technologies

- mention layer: 1
- implementation layer: 47
- threshold: a pair needs >= 10 of 25 technologies observed in both banks.