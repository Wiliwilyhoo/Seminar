# FinTech Taxonomy Report

25 canonical technologies in 11 categories, harmonised from three dictionaries already present in the corpus.

## Why source A defines the axis

`Tu_dien_Keyword` (25 technologies) is the only dictionary whose extraction covers all 270 bank-year cells. Sources B and C cover 199 and a partly news-based universe respectively, so they serve as *evidence* and *validation* layers rather than the panel axis.

## Technologies

| technology_id   | technology_name                            | technology_category                    |   n_match_terms |   prevalence_270_cells | is_umbrella   | provenance   |   evidence_hits_source_b |
|:----------------|:-------------------------------------------|:---------------------------------------|----------------:|-----------------------:|:--------------|:-------------|-------------------------:|
| T01             | Ngân hàng số / Digital Banking             | Digital Banking                        |               5 |                 0.8963 | False         | QD810        |                     3626 |
| T02             | Internet Banking / Ngân hàng điện tử       | Digital Banking                        |               6 |                 0.7815 | False         | FSB          |                     1321 |
| T03             | Mobile Banking / Ứng dụng di động          | Digital Banking                        |               6 |                 0.6667 | False         | FSB          |                      709 |
| T04             | Ngân hàng tự động / Chi nhánh số (STM/CDM) | Digital Banking                        |               9 |                 0.2296 | False         | LIT          |                        0 |
| T05             | QR Code / VietQR                           | Payment Technology                     |               7 |                 0.4704 | False         | FSB          |                     1122 |
| T06             | Ví điện tử / Mobile Money                  | Payment Technology                     |               6 |                 0.3667 | False         | FSB          |                      250 |
| T07             | Thanh toán số / Không dùng tiền mặt        | Payment Technology                     |              15 |                 0.7259 | False         | QD810        |                     1382 |
| T08             | Trí tuệ nhân tạo (AI / GenAI)              | Artificial Intelligence                |               9 |                 0.5667 | False         | QD810        |                     2923 |
| T09             | Học máy / Machine Learning                 | Artificial Intelligence                |               7 |                 0.2519 | False         | FSB          |                      232 |
| T10             | Chatbot / Trợ lý ảo                        | Artificial Intelligence                |               6 |                 0.2815 | False         | FSB          |                      352 |
| T11             | Dữ liệu lớn / Phân tích dữ liệu            | Big Data and Analytics                 |               6 |                 0.5704 | False         | QD810        |                     1201 |
| T12             | Điện toán đám mây (Cloud)                  | Cloud Computing and Infrastructure     |               8 |                 0.337  | False         | QD810        |                      689 |
| T13             | Core Banking / Microservices / Agile       | Cloud Computing and Infrastructure     |               7 |                 0.7667 | False         | QD810        |                      519 |
| T14             | Internet vạn vật (IoT)                     | Cloud Computing and Infrastructure     |               3 |                 0.0296 | False         | LIT          |                        0 |
| T15             | Blockchain / Chuỗi khối                    | Blockchain and Distributed Ledger      |               6 |                 0.1296 | False         | QD810        |                      152 |
| T16             | An ninh mạng / An toàn thông tin           | Cybersecurity and Digital Identity     |               7 |                 0.6889 | False         | QD810        |                     1337 |
| T17             | Định danh điện tử (eKYC)                   | Cybersecurity and Digital Identity     |               5 |                 0.437  | False         | QD810        |                      569 |
| T18             | Sinh trắc học / Biometrics / VNeID         | Cybersecurity and Digital Identity     |               7 |                 0.3444 | False         | QD810        |                      581 |
| T19             | Chữ ký số / Hợp đồng điện tử / OCR         | Cybersecurity and Digital Identity     |               7 |                 0.2778 | False         | QD810        |                       91 |
| T20             | Tự động hóa quy trình (RPA)                | Automation                             |               5 |                 0.3815 | False         | QD810        |                      400 |
| T21             | Ngân hàng mở / Open API                    | Open Banking and Ecosystem             |               6 |                 0.4407 | False         | QD810        |                      855 |
| T22             | Hệ sinh thái số / Nền tảng số              | Open Banking and Ecosystem             |               4 |                 0.4778 | False         | QD810        |                     3568 |
| T23             | Fintech / Công nghệ tài chính              | Open Banking and Ecosystem             |               3 |                 0.4407 | True          | QD810        |                     1666 |
| T24             | Tín dụng số / Cho vay trực tuyến           | Advanced Financial Technology          |              11 |                 0.3963 | False         | QD810        |                      897 |
| T25             | Chuyển đổi số / Số hóa                     | Digital Transformation (cross-cutting) |               6 |                 0.8    | True          | QD810        |                     5157 |

## Provenance of the axis

`Tu_dien_Keyword` states no authority for its own 25 technologies, so each is mapped after the fact onto the source that names it: `QD810` = named verbatim in Quyet dinh 810/QD-NHNN (SBV digital transformation plan to 2025); `FSB` = absent from QD 810 but a node of the FSB (2017) fintech tree; `LIT` = prior literature only. Robustness check R10 re-runs the network on each band.

| provenance   |   count |
|:-------------|--------:|
| QD810        |      17 |
| FSB          |       6 |
| LIT          |       2 |

LIT band: T04 Ngân hàng tự động / Chi nhánh số (STM/CDM) (prevalence 0.2296, 0 source-B hits), T14 Internet vạn vật (IoT) (prevalence 0.0296, 0 source-B hits)

## Category sizes

| technology_category                    |   count |
|:---------------------------------------|--------:|
| Digital Banking                        |       4 |
| Cybersecurity and Digital Identity     |       4 |
| Payment Technology                     |       3 |
| Artificial Intelligence                |       3 |
| Cloud Computing and Infrastructure     |       3 |
| Open Banking and Ecosystem             |       3 |
| Big Data and Analytics                 |       1 |
| Blockchain and Distributed Ledger      |       1 |
| Automation                             |       1 |
| Advanced Financial Technology          |       1 |
| Digital Transformation (cross-cutting) |       1 |

## Discriminative power

Jaccard similarity is driven by features that *vary*. Prevalence near 1.0 or 0.0 carries little information:

| band | technologies |
|---|---|
| ubiquitous (>0.75) | T01, T02, T13, T25 |
| informative (0.15-0.75) | T03, T04, T05, T06, T07, T08, T09, T10, T11, T12, T16, T17, T18, T19, T20, T21, T22, T23, T24 |
| rare (<0.15) | T14, T15 |

The robustness suite therefore runs (i) IDF-weighted Jaccard, (ii) a prevalence-trimmed arm dropping ubiquitous and rare features, and (iii) an arm excluding the 2 umbrella technologies (T23, T25).

## Crosswalk coverage

- Technologies with a source-B counterpart: 23/25
- Technologies with a source-C counterpart: 21/25
- Technologies with no evidence-layer counterpart (panel-only): T14

### Source terms not mapped to any canonical technology

- `keyword_hits_raw` (0): none
- `fintech_raw_dataset` (0): none

Nothing is discarded silently: unmapped terms are listed above and remain in the raw evidence table, they simply do not load onto a panel axis.