# Network Analysis

Metrics on the weighted similarity network. Betweenness and closeness use distance `d = 1 - similarity`; degree/strength/eigenvector/PageRank/clustering use the similarity directly.

> **Reading centrality correctly.** A high-centrality bank has a FinTech *disclosure* portfolio resembling many peers'. That is a statement about position in this constructed network, not about technological capability. A pioneer disclosing a unique portfolio would be *peripheral* here.

## Network A - global metrics by year

|   year |   n_nodes |   n_edges |   density |   weighted_density |   mean_strength |   avg_clustering |   modularity |   n_communities |   n_components |   degree_centralisation |
|-------:|----------:|----------:|----------:|-------------------:|----------------:|-----------------:|-------------:|----------------:|---------------:|------------------------:|
|   2016 |        26 |       282 |  0.867692 |           0.314192 |         7.8548  |         0.386195 |     0.048687 |               4 |              2 |                0.1      |
|   2017 |        26 |       300 |  0.923077 |           0.361819 |         9.04547 |         0.425421 |     0.039535 |               3 |              2 |                0.04     |
|   2018 |        27 |       307 |  0.874644 |           0.358709 |         9.32644 |         0.447786 |     0.052978 |               3 |              2 |                0.093846 |
|   2019 |        27 |       343 |  0.977208 |           0.40976  |        10.6538  |         0.441451 |     0.040835 |               3 |              1 |                0.024615 |
|   2020 |        27 |       350 |  0.997151 |           0.412605 |        10.7277  |         0.448438 |     0.040068 |               2 |              1 |                0.003077 |
|   2021 |        27 |       351 |  1        |           0.465886 |        12.113   |         0.470499 |     0.029762 |               2 |              1 |                0        |
|   2022 |        27 |       325 |  0.925926 |           0.410046 |        10.6612  |         0.452426 |     0.020605 |               3 |              2 |                0.038462 |
|   2023 |        27 |       351 |  1        |           0.483241 |        12.5643  |         0.532981 |     0.034657 |               2 |              1 |                0        |
|   2024 |        27 |       351 |  1        |           0.563461 |        14.65    |         0.550597 |     0.01057  |               2 |              1 |                0        |
|   2025 |        27 |       351 |  1        |           0.53768  |        13.9797  |         0.552597 |     0.014666 |               2 |              1 |                0        |
|   2026 |        27 |       268 |  0.763533 |           0.27284  |         7.09383 |         0.295325 |     0.075393 |               5 |              3 |                0.172308 |

## Three most central banks per year (weighted degree, Network A)

|   year | top 3                                 |
|-------:|:--------------------------------------|
|   2016 | VCB (0.449); BAB (0.439); STB (0.439) |
|   2017 | HDB (0.464); LPB (0.437); BID (0.435) |
|   2018 | KLB (0.481); CTG (0.456); STB (0.447) |
|   2019 | ABB (0.495); BID (0.492); MSB (0.483) |
|   2020 | MSB (0.517); STB (0.513); BID (0.504) |
|   2021 | TCB (0.571); STB (0.571); HDB (0.563) |
|   2022 | STB (0.553); MBB (0.541); HDB (0.540) |
|   2023 | STB (0.596); MSB (0.594); CTG (0.590) |
|   2024 | EIB (0.681); MSB (0.672); TCB (0.672) |
|   2025 | EIB (0.650); MBB (0.644); SSB (0.634) |
|   2026 | LPB (0.407); CTG (0.401); ABB (0.400) |

## Centrality rank over time (1 = most central), Network A

| bank_id   |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:----------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| ABB       |     22 |     17 |     18 |      1 |     18 |     21 |     11 |     14 |     19 |     20 |      3 |
| ACB       |     24 |      6 |     20 |     17 |     27 |     18 |     10 |     13 |     15 |     15 |      5 |
| BAB       |      2 |     13 |     11 |     21 |     23 |     24 |     24 |     27 |     26 |     22 |     20 |
| BID       |     11 |      3 |      6 |      2 |      3 |      4 |      7 |     26 |     18 |      4 |      6 |
| BVB       |     23 |     19 |     25 |      5 |     13 |     23 |     19 |     24 |     27 |     23 |     14 |
| CTG       |      6 |     15 |      2 |     12 |     21 |     13 |     16 |      3 |     14 |     11 |      2 |
| EIB       |      9 |      7 |     15 |      9 |     15 |      8 |     27 |     10 |      1 |      1 |     24 |
| HDB       |      4 |      1 |     10 |     22 |      5 |      3 |      3 |      9 |      8 |      5 |     19 |
| KLB       |      8 |     23 |      1 |     15 |     22 |     14 |     14 |     16 |     13 |     12 |     25 |
| LPB       |     21 |      2 |     13 |     18 |     16 |     20 |      4 |     11 |     11 |      9 |      1 |
| MBB       |     18 |     24 |     22 |     20 |     24 |      6 |      2 |      4 |      6 |      2 |     23 |
| MSB       |      7 |      8 |      8 |      3 |      1 |     12 |      8 |      2 |      2 |     16 |     10 |
| NAB       |      5 |      5 |     16 |     19 |     19 |     25 |     17 |     18 |     21 |     18 |     16 |
| NVB       |     12 |      4 |      9 |      7 |      7 |     10 |      6 |      8 |     17 |      6 |      8 |
| OCB       |     20 |      9 |     12 |     13 |     20 |     17 |     13 |     15 |     10 |     17 |      4 |
| PGB       |     25 |    nan |     27 |     27 |     26 |     26 |     25 |     25 |     24 |     21 |     18 |
| SGB       |     26 |     26 |     26 |     26 |     25 |     27 |     21 |     20 |     25 |     27 |     26 |
| SHB       |     19 |     25 |     24 |     24 |      6 |      5 |     18 |     21 |      7 |      8 |      7 |
| SSB       |     10 |     11 |     19 |     11 |      8 |      9 |     12 |      6 |      4 |      3 |     26 |
| STB       |      3 |     12 |      3 |     16 |      2 |      2 |      1 |      1 |      5 |     10 |     17 |
| TCB       |     16 |     16 |      5 |      8 |     11 |      1 |      9 |      5 |      2 |     19 |     22 |
| TPB       |     14 |     22 |     17 |     25 |     17 |     22 |     22 |     17 |     22 |     26 |     11 |
| VAB       |     15 |     21 |     23 |     14 |     12 |     19 |     20 |     22 |     23 |     25 |     12 |
| VBB       |    nan |     10 |     21 |     23 |     10 |     16 |     23 |     23 |     20 |     24 |     12 |
| VCB       |      1 |     18 |     14 |      6 |      4 |     15 |     15 |     19 |     12 |     14 |     22 |
| VIB       |     17 |     20 |      4 |     10 |      9 |      7 |     26 |     12 |     16 |      7 |     15 |
| VPB       |     13 |     14 |      7 |      4 |     14 |     11 |      5 |      7 |      9 |     13 |      9 |

## Network comparison, same year

| network   |   n_nodes |   density |   weighted_density |   modularity |   n_communities |
|:----------|----------:|----------:|-------------------:|-------------:|----------------:|
| A_mention |        27 |  0.763533 |            0.27284 |     0.075393 |               5 |

## Community structure, Network A

|   year |   community |   size | members                                                                             |
|-------:|------------:|-------:|:------------------------------------------------------------------------------------|
|   2016 |           0 |      4 | BVB; LPB; OCB; SHB                                                                  |
|   2016 |           1 |      1 | SGB                                                                                 |
|   2016 |           2 |     11 | ABB; BAB; EIB; HDB; KLB; MSB; NAB; NVB; SSB; STB; VCB                               |
|   2016 |           3 |     10 | ACB; BID; CTG; MBB; PGB; TCB; TPB; VAB; VIB; VPB                                    |
|   2017 |           0 |     11 | ABB; BAB; BVB; EIB; LPB; MBB; NAB; NVB; SHB; VBB; VCB                               |
|   2017 |           1 |     14 | ACB; BID; CTG; HDB; KLB; MSB; OCB; SSB; STB; TCB; TPB; VAB; VIB; VPB                |
|   2017 |           2 |      1 | SGB                                                                                 |
|   2018 |           0 |     10 | BAB; BVB; KLB; LPB; NAB; NVB; SSB; VAB; VBB; VCB                                    |
|   2018 |           1 |     16 | ABB; ACB; BID; CTG; EIB; HDB; MBB; MSB; OCB; SGB; SHB; STB; TCB; TPB; VIB; VPB      |
|   2018 |           2 |      1 | PGB                                                                                 |
|   2019 |           0 |     14 | BID; CTG; HDB; MBB; MSB; NAB; OCB; SHB; SSB; STB; TCB; TPB; VIB; VPB                |
|   2019 |           1 |      2 | PGB; SGB                                                                            |
|   2019 |           2 |     11 | ABB; ACB; BAB; BVB; EIB; KLB; LPB; NVB; VAB; VBB; VCB                               |
|   2020 |           0 |     13 | BID; CTG; HDB; MBB; MSB; NVB; SHB; SSB; STB; TCB; TPB; VIB; VPB                     |
|   2020 |           1 |     14 | ABB; ACB; BAB; BVB; EIB; KLB; LPB; NAB; OCB; PGB; SGB; VAB; VBB; VCB                |
|   2021 |           0 |     14 | ACB; BID; CTG; EIB; HDB; MBB; NVB; SHB; SSB; STB; TCB; TPB; VIB; VPB                |
|   2021 |           1 |     13 | ABB; BAB; BVB; KLB; LPB; MSB; NAB; OCB; PGB; SGB; VAB; VBB; VCB                     |
|   2022 |           0 |      1 | EIB                                                                                 |
|   2022 |           1 |     15 | ABB; BID; CTG; HDB; LPB; MBB; MSB; NAB; NVB; SGB; SSB; STB; TCB; VIB; VPB           |
|   2022 |           2 |     11 | ACB; BAB; BVB; KLB; OCB; PGB; SHB; TPB; VAB; VBB; VCB                               |
|   2023 |           0 |     11 | ABB; BAB; BID; BVB; OCB; PGB; SHB; TPB; VAB; VBB; VCB                               |
|   2023 |           1 |     16 | ACB; CTG; EIB; HDB; KLB; LPB; MBB; MSB; NAB; NVB; SGB; SSB; STB; TCB; VIB; VPB      |
|   2024 |           0 |     16 | BID; CTG; EIB; HDB; KLB; LPB; MBB; MSB; NVB; OCB; SHB; SSB; STB; TCB; VIB; VPB      |
|   2024 |           1 |     11 | ABB; ACB; BAB; BVB; NAB; PGB; SGB; TPB; VAB; VBB; VCB                               |
|   2025 |           0 |     10 | ABB; BAB; NAB; OCB; PGB; SGB; TCB; TPB; VAB; VPB                                    |
|   2025 |           1 |     17 | ACB; BID; BVB; CTG; EIB; HDB; KLB; LPB; MBB; MSB; NVB; SHB; SSB; STB; VBB; VCB; VIB |
|   2026 |           0 |      8 | ACB; BID; CTG; NVB; SHB; STB; TPB; VPB                                              |
|   2026 |           1 |     11 | BAB; BVB; HDB; LPB; MSB; NAB; OCB; PGB; VAB; VBB; VIB                               |
|   2026 |           2 |      1 | SGB                                                                                 |
|   2026 |           3 |      1 | SSB                                                                                 |
|   2026 |           4 |      6 | ABB; EIB; KLB; MBB; TCB; VCB                                                        |
