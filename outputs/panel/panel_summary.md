# Bank x Year x Technology Panel

27 banks x 11 years x 25 technologies = 7,425 rows.

## 0 / 1 / missing accounting

| layer | 1 | 0 | missing | missing cells |
|---|---:|---:|---:|---|
| mentioned | 3,285 | 3,874 | 266 | 2 bank-years not collected (VBB 2016, PGB 2017) |
| implemented | 1,007 | 3,968 | 2,450 | 71 bank-years without context evidence |

Missing is never silently 0. A row is 0 only where the audit confirmed the report was read; where no report exists, or no context was exported, the cell is `NaN` and every downstream similarity computation drops it pairwise.

## Technology breadth per bank-year (mention layer)

|   year |   mean |   min |   max |
|-------:|-------:|------:|------:|
|   2016 |   5.31 |     0 |    10 |
|   2017 |   7.38 |     0 |    14 |
|   2018 |   8.59 |     0 |    17 |
|   2019 |  10.89 |     1 |    20 |
|   2020 |  11.85 |     3 |    20 |
|   2021 |  14.15 |     3 |    24 |
|   2022 |  13.26 |     0 |    22 |
|   2023 |  14.74 |     4 |    23 |
|   2024 |  16.56 |     5 |    24 |
|   2025 |  15.3  |     6 |    22 |
|   2026 |   4.11 |     0 |     9 |

## Technology breadth per bank-year (implementation layer)

|   year |   count |   mean |   min |   max |
|-------:|--------:|-------:|------:|------:|
|   2016 |      15 |   1.13 |     0 |     3 |
|   2017 |      17 |   2.47 |     0 |     6 |
|   2018 |      16 |   2.38 |     0 |     6 |
|   2019 |      20 |   3.05 |     0 |    10 |
|   2020 |      22 |   4.23 |     0 |    13 |
|   2021 |      22 |   4.68 |     0 |     9 |
|   2022 |      25 |   4.64 |     0 |    11 |
|   2023 |      23 |   6.3  |     0 |    14 |
|   2024 |      20 |   8.8  |     1 |    15 |
|   2025 |      19 |  11.37 |     1 |    17 |
|   2026 |       0 | nan    |   nan |   nan |

Breadth grows from a mean of 5.3 technologies in 2016 to 4.1 in 2026. Part of this is disclosure-volume growth rather than technology growth, which is why the temporal analysis tests convergence against a breadth-matched null.

## Top technologies by mention prevalence

|                                                 |   mentioned |
|:------------------------------------------------|------------:|
| ('T01', 'Ngân hàng số / Digital Banking')       |       0.878 |
| ('T25', 'Chuyển đổi số / Số hóa')               |       0.8   |
| ('T02', 'Internet Banking / Ngân hàng điện tử') |       0.787 |
| ('T13', 'Core Banking / Microservices / Agile') |       0.712 |
| ('T07', 'Thanh toán số / Không dùng tiền mặt')  |       0.702 |
| ('T03', 'Mobile Banking / Ứng dụng di động')    |       0.672 |
| ('T16', 'An ninh mạng / An toàn thông tin')     |       0.634 |
| ('T08', 'Trí tuệ nhân tạo (AI / GenAI)')        |       0.58  |
| ('T11', 'Dữ liệu lớn / Phân tích dữ liệu')      |       0.529 |
| ('T05', 'QR Code / VietQR')                     |       0.471 |

## Least prevalent

|                                                       |   mentioned |
|:------------------------------------------------------|------------:|
| ('T14', 'Internet vạn vật (IoT)')                     |       0.03  |
| ('T15', 'Blockchain / Chuỗi khối')                    |       0.129 |
| ('T04', 'Ngân hàng tự động / Chi nhánh số (STM/CDM)') |       0.214 |
| ('T09', 'Học máy / Machine Learning')                 |       0.254 |
| ('T10', 'Chatbot / Trợ lý ảo')                        |       0.261 |