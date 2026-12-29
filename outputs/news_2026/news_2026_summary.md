# News supplement, 2026

Side analysis. The main results use bank reports for 2016-2025 only; nothing here enters them.

## News network

- 27 banks; 17 of 25 technologies can be seen in the news keywords, the rest are missing, not zero.
- Mean breadth: 4.11 technologies per bank.
- Weighted density: 0.2728. Not comparable with report years.
- Banks without any usable coverage: SSB, SGB.

|     |   breadth |   weighted_degree_centrality |   community |
|:----|----------:|-----------------------------:|------------:|
| LPB |         4 |                     0.406975 |           1 |
| CTG |         6 |                     0.400717 |           0 |
| ABB |         5 |                     0.400046 |           4 |
| OCB |         3 |                     0.389423 |           1 |
| ACB |         6 |                     0.380189 |           0 |

## Against the breadth-matched null

|   observed |   null_mean |   p2_5 |   p97_5 |   excess |       z |   p_empirical |
|-----------:|------------:|-------:|--------:|---------:|--------:|--------------:|
|     0.2736 |      0.2772 | 0.2697 |  0.2871 |  -0.0036 | -0.7716 |          0.44 |

## News against reports, 2025

On 19 banks seen by both: 18.21 dictionary keywords in reports, 3.68 in news, Spearman -0.106. News does not stand in for reports.

## R9: appending the news year to the main trend

| specification                                      |   first_value |   last_value |   kendall_tau |   p_value |
|:---------------------------------------------------|--------------:|-------------:|--------------:|----------:|
| MAIN: reports only, 2016-2025                      |       0.31419 |      0.55861 |       0.82222 |   0.00036 |
| with news-measured 2026 appended                   |       0.31419 |      0.27362 |       0.49091 |   0.04053 |
| with 2026, only the 17 news-reachable technologies |       0.25161 |      0.27362 |       0.56364 |   0.01654 |
