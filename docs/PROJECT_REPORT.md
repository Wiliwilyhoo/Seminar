# Mạng tương đồng công bố FinTech của 27 NHTM Việt Nam, 2016–2026
### Kiến trúc, luồng xử lý, kết quả và diễn giải

> **Tài liệu hợp nhất.** Mọi con số trong đây được đọc trực tiếp từ `outputs/`.
> Pipeline: 14 notebook trong `notebooks/`, seed 42, `Data/` không bao giờ bị ghi.
>
> **Cần hướng dẫn chạy, hoặc diễn giải nghiệp vụ?** Xem
> [`HUONG_DAN_VA_PHAN_TICH.md`](HUONG_DAN_VA_PHAN_TICH.md) — cách chạy pipeline và dashboard,
> quy trình từ PDF đến kết luận, phân tích insight, hướng đi tiếp. Tài liệu này là tham chiếu
> kiến trúc; tài liệu kia là tài liệu để đọc và để vận hành.

---

## Phần I — Dự án này đo cái gì, và không đo cái gì

### 1.1 Câu hỏi nghiên cứu

Dựng mạng theo từng năm cho 27 ngân hàng thương mại Việt Nam, 2016–2026, trong đó **một
cạnh đo mức độ giống nhau giữa hai ngân hàng về những công nghệ FinTech mà báo cáo thường
niên của họ *công bố*.** Từ đó trả lời: các ngân hàng Việt Nam có đang **hội tụ** về cùng
một danh mục công nghệ không?

### 1.2 Ranh giới phải nói trước

Ngữ liệu là **văn bản báo cáo**. Một cạnh vì vậy đo **tương đồng công bố**, không phải
tương đồng ứng dụng công nghệ đã được kiểm chứng. Một ngân hàng có bộ phận quan hệ nhà đầu
tư mạnh là **không phân biệt được** ở đây với một ngân hàng có đội kỹ thuật mạnh.

Đây là lựa chọn khung phân tích có chủ ý (`docs/PROJECT_REPORT.md`), và mọi phát hiện đều được
diễn đạt theo đúng ranh giới đó. Tài liệu này không ở đâu dùng chữ "ứng dụng công nghệ" khi
dữ liệu chỉ cho phép nói "công bố về công nghệ".

### 1.3 Ba quyết định định hình toàn bộ pipeline

| # | Quyết định | Vì sao |
|---|---|---|
| 1 | Đo **công bố**, không đo ứng dụng | Ngữ liệu chỉ có văn bản báo cáo |
| 2 | Phân biệt **0 thật** với **thiếu dữ liệu** | Một ngân hàng không nhắc blockchain khác hẳn một ngân hàng không có báo cáo |
| 3 | **Giữ 2026** trong mạng chính, gắn cờ `source_regime` | 2026 đo bằng tin tức, không phải báo cáo — không giấu, nhưng cũng không trộn lẫn |

---

## Phần II — Dữ liệu đầu vào

### 2.1 Phát hiện định hình lại toàn bộ thiết kế

Đề bài ban đầu mô tả một pipeline trích xuất PDF/DOCX có OCR. **`Data/` không chứa một
file PDF, DOCX hay TXT nào** — chỉ có 29 `.xlsx` và 6 `.csv`. Báo cáo đã được xử lý trên
một máy khác; các cột xuất xứ còn trỏ về đó (`D:\vn-bank-fintech-pdfs\`,
`C:\Users\Lenovo\.gemini\`).

**Hệ quả không thể lách:** trích xuất tài liệu, phát hiện PDF scan, OCR, gỡ header/footer
và sửa Unicode ở mức văn bản gốc **không thực hiện được**. Chúng ta kế thừa đầu ra của
người khác. Đây là giới hạn tái lập, được **ghi nhận** chứ không che. Phần còn làm được —
chuẩn hoá Unicode NFC, sửa lỗi OCR và khử trùng lặp trên *chuỗi context đã trích* — nằm ở
phase 03.

### 2.2 Ba bộ từ điển, và sự bất đồng giữa chúng

| | Nguồn | Quy mô | Hạt dữ liệu | Phủ sóng | Vai trò |
|---|---|---|---|---|---|
| **A** | `Tu_dien_Keyword` | 25 công nghệ → **164 cụm từ** | bank × year × công nghệ | **270/270** | **Trục phân tích** |
| **B** | `keyword_hits_raw.csv` | **40 keyword**, tier core/broad | hit + trang + **context** | 199/270 | **Tầng bằng chứng** |
| **C** | `fintech_raw_dataset.xlsx` | **33 keyword canonical** | bank × year × keyword | BCTN + NEWS | Validation + **nguồn duy nhất cho 2026** |

**Ba bộ bất đồng đáng kể:** `corr(A.Tong, B hit count) = 0.498` (Spearman 0,563), tổng
20.885 so với 29.599. Đây được xử lý như **tín hiệu hiệu lực cấu trúc cần báo cáo**, không
phải khiếm khuyết cần lấy trung bình cho mất đi.

Hai bộ khác (`jobs_cleaned.csv` + `press_signals.csv` + `fintech_keyword_report.csv`:
198 keyword; `fintech_banks_raw_2016_2026.csv`: 22 keyword) được khai báo *Auxiliary /
triangulation only* trong `configs/config.yaml` và **không notebook nào đọc**.

### 2.3 Xuất xứ của bộ từ khoá

`Tu_dien_Keyword` **không ghi lại căn cứ cho chính nó** — nó có 5 cột, không cột nào là
trích dẫn. Trục 25 công nghệ vì vậy được kế thừa mà không có thẩm quyền được tuyên bố.
Phase 02 cấp thẩm quyền đó *hậu nghiệm* qua cột `provenance`:

| band | nghĩa | n | số từ |
|---|---|---:|---:|
| `QD810` | nêu đích danh trong **Quyết định 810/QĐ-NHNN** (11/5/2021) | 17 | 115 |
| `FSB` | không có trong QĐ 810, nhưng là một nút của **"fintech tree"** FSB (2017) | 6 | 37 |
| `LIT` | không thuộc hai nhóm trên; chỉ có cơ sở từ literature | 2 | 12 |

Hai công nghệ `LIT` — T04 (STM/CDM, đặc thù Việt Nam) và T14 (IoT) — cũng chính là hai
công nghệ có **0 hit ở bộ B**. Band này mỏng cả về quy phạm lẫn bằng chứng.

Kiểm chứng đã chạy: **cả 164 cụm từ được đối chiếu ngược lại `Tu_dien_Keyword` — không một
cụm nào bị thêm, sửa hay bỏ.** Nguyên tắc *No invented keywords* đúng theo nghĩa đen.

---

## Phần III — Kiến trúc: 14 notebook

```
Data/ (chỉ đọc)
  │
  ├─01 data_audit ─────────► outputs/audit/        35 file, 297 ô, 6 trạng thái phủ sóng
  │
  ├─02 fintech_taxonomy ───► outputs/fintech/      25 công nghệ, 11 nhóm, crosswalk 99 dòng
  │                                                 + cột provenance (17/6/2)
  ├─03 fintech_extraction ─► outputs/fintech/      29.563 bản ghi bằng chứng, 5 trạng thái
  │
  ├─04 panel_construction ─► outputs/panel/        7.425 dòng, 0/1/NaN tường minh
  │
  ├─05 similarity ─────────► outputs/networks/     Jaccard + IDF-Jaccard + cosine + weighted
  │
  ├─06 network_construction► outputs/networks/     W_t 2016–2026, 3 mạng, lưới ngưỡng + ngưỡng suy từ null
  │
  ├─07 network_analysis ───► outputs/metrics/      centrality, cohesion, Louvain
  │
  ├─08 temporal_analysis ──► outputs/metrics/      xu hướng + ★ NULL MODEL ★ (lõi suy luận)
  │
  ├─09 robustness ─────────► outputs/robustness/   44 đặc tả, 11 họ kiểm định
  │
  ├─10 visualization ──────► outputs/visualizations/  10 hình F01–F10 (gitignore, sinh lại khi chạy)
  │
  ├─11 validation_metrics ─► outputs/fintech/      mẫu 300 bản ghi + precision/recall (nhãn AI)
  │
  ├─12 research_report ────► (chỉ kiểm chứng) đối chiếu số liệu trong research_report_source.md
  │
  ├─13 method_comparison ──► outputs/method_comparison/  3 mô hình đo, mỗi mô hình 1 null
  │
  └─14 dashboard_data ─────► outputs/dashboard/    sổ nguồn theo ngân hàng + gói JSON cho dashboard
```

Hai file cấu hình điều khiển trục công nghệ và từ điển, **sửa được mà không chạm notebook**:

```
configs/config.yaml             seed, năm, nguồn, và ngưỡng cắt cạnh (khối `threshold:`)
configs/taxonomy_axis.csv       1 dòng / công nghệ: tên, nhóm, provenance + trích dẫn, cờ `enabled`
configs/keyword_overrides.csv   1 dòng / từ khoá thêm-bớt, bắt buộc có `source_citation`
```

Mỗi notebook đọc file của notebook trước từ `outputs/`, nên một phase chạy độc lập được khi
đầu vào đã có. `nbtools.find_root()` dò ngược lên tìm `configs/config.yaml`, nên notebook
chạy được từ `notebooks/` hay từ gốc dự án mà không phải sửa đường dẫn.

**Thời gian chạy ~22 phút.** Phase 08 chiếm ~12 phút (200 hoán vị ngẫu nhiên × 11 năm),
phase 13 thêm ~9 phút (3 mô hình × 200 null × 25 lần rarefaction).

---

## Phần IV — Luồng xử lý, từng bước

### Phase 01 — Kiểm kê dữ liệu

Mọi file được **mở thật** (không suy từ tên): SHA-256 để phát hiện trùng, liệt kê sheet và
cột, đếm dòng, và một trường `error` tường minh. Danh tính ngân hàng được giải bằng cách
nối **ba nguồn độc lập** (mã CK trong `Data_Raw`, tên trong `documents_log`, tên file báo
cáo tài chính) chứ không phải chỉ phân tích tên file.

**Quyết định trung tâm — 0 so với thiếu dữ liệu.** Sáu trạng thái phủ sóng:

| `coverage_state` | Quy tắc | Nghĩa ở hạ nguồn | Số ô |
|---|---|---|---:|
| `FINTECH_FOUND` | báo cáo OK, ≥5.000 từ, ≥1 keyword | quan sát được, giá trị 1 | **264** |
| `NEWS_ONLY` | 2026: không có báo cáo, có tin tức | quan sát qua công cụ khác | **27** |
| `NO_FINTECH` | báo cáo OK, ≥5.000 từ, **không** keyword nào | quan sát được, là **0 thật** | 2 |
| `DEGRADED` | báo cáo OK nhưng <5.000 từ | quan sát được nhưng không tin cậy | 2 |
| `NO_REPORT` | không thu thập được | **thiếu dữ liệu** | 2 |
| `UNREADABLE` | được tham chiếu, trích ra 0 từ | **thiếu dữ liệu** | 0 |

Ngưỡng 5.000 từ **đặt từ chính dữ liệu**: báo cáo có text-layer trung bình 57.956 từ, báo
cáo OCR 27.297 từ, trong khi hai trường hợp bị gắn cờ (SGB 2016: 3.499 từ / 9 trang; SGB
2017: 4.766 / 10) thấp hơn một bậc độ lớn so với bất kỳ báo cáo thường niên hợp lý nào.

Phương pháp trích xuất: **TEXT 198 ô, OCR 70 ô, NEWS 27 ô.**

### Phase 02 — Phân loại công nghệ

Bốn nguyên tắc:

1. **Nguồn A định nghĩa trục.** Đây là từ điển duy nhất phủ cả 270 ô. B và C thành tầng
   bằng chứng và validation. Chọn bản trích xuất đầy đủ làm trục chính là **điều kiện để
   panel phân biệt được 0 với thiếu dữ liệu**.
2. **Không bịa keyword.** Mọi cụm từ lấy verbatim, kể cả 12 viết tắt **phân biệt
   hoa/thường** (AI, API, APIs, RPA, OCR, STM, CDM, R-CDM, Cloud, Agile, IoT, NFC). Đây
   không phải chi tiết vụn: không phân biệt hoa/thường thì `AI` khớp trong "email", `API`
   khớp trong "capital".
3. **Không bỏ gì trong im lặng.** Cả 40 keyword nguồn B và 33 keyword nguồn C đều được ánh
   xạ; notebook khẳng định **0 từ không ánh xạ được**.
4. **Gắn cờ thay vì xoá.** T23 Fintech và T25 Chuyển đổi số là diễn ngôn bao trùm hơn là
   công nghệ cụ thể. Chúng được **giữ lại** (xoá đi là một phán xét ngầm) và đánh dấu
   `is_umbrella`; bộ kiểm định bền vững chạy lại mọi thứ khi loại chúng.

**Trục và từ điển nằm trong file cấu hình, không nằm trong code.** Ba yêu cầu — thêm bớt
xoá sửa không ảnh hưởng, và mỗi từ khoá phải dựa vào nghiên cứu đã công bố — được giải
quyết bằng hai file CSV:

| File | 1 dòng / | Điều khiển |
|---|---|---|
| `configs/taxonomy_axis.csv` | công nghệ | tên, nhóm, cột nguồn A, `provenance` + `provenance_source` (trích dẫn đầy đủ) + `provenance_locator` (câu chữ cụ thể trong văn bản gốc), và cờ `enabled` |
| `configs/keyword_overrides.csv` | từ khoá | `action = add\|drop`, `case_sensitive`, và **`source_citation` bắt buộc** |

`enabled = False` gỡ một công nghệ khỏi trục; thêm một dòng là thêm công nghệ. **Không chỗ
nào trong pipeline còn hardcode số 25** — con số được đọc từ file, và các self-check khẳng
định *tính nhất quán nội tại* thay vì một con số cố định. Việc này đã được kiểm chứng bằng
cách tắt T14 (IoT) rồi chạy toàn tuyến: notebook 04 **dừng đúng chỗ** với
`CHECK FAILED: grid incomplete: 7128` vì còn assert `* 25`, và bốn assert cứng còn lại ở
phase 04/05/09 đã được sửa thành suy từ taxonomy. Đây chính là điều bạn muốn: sai thì gate
chặn, chứ không ra số sai âm thầm.

Mỗi từ khoá thêm vào **bắt buộc có `source_citation`** — một từ khoá không trích dẫn chính
là lỗ hổng xuất xứ mà file này sinh ra để vá. Notebook từ chối chạy nếu thiếu.

**Giới hạn nghiêm trọng của việc thêm từ khoá.** PDF gốc không còn (§6.1 mục 2), nên từ
khoá mới chỉ được so khớp với các **cửa sổ ngữ cảnh** đã lưu trong `keyword_hits_raw.csv`:
6,7 triệu ký tự, khoảng **8,4%** của 13,4 triệu từ trong tài liệu gốc — và **không phải
8,4% ngẫu nhiên**: các cửa sổ nằm *quanh 40 keyword gốc*. Một từ mới chỉ tìm thấy ở nơi nó
đồng xuất hiện với từ đã có. Vì vậy `outputs/fintech/fintech_keyword_additions.csv` ghi số
đếm là **chặn dưới có thiên lệch**, và nói đúng điều đó ngay trong header của file. `0` ở
đó nghĩa là *không thấy trong 8,4%*, **không** phải *không có trong báo cáo*.

Bốn mục trong `keyword_overrides.csv` đã được kiểm chứng trên ngữ liệu thật. Cột cuối phân
biệt **thực sự thêm từ mới** với **trùng từ đã có** — cơ chế override dedup theo từ điển gốc:

| Từ khoá | Công nghệ | Nguồn | Hit | Ngân hàng | Năm | Mới? |
|---|---|---|---:|---:|---|---|
| ngân hàng mở | T21 | QĐ 810 — "API mở / ngân hàng mở" | 246 | 20 | 2017–2025 | **Không** — đã có sẵn trong từ điển kế thừa |
| generative AI | T08 | Sustainability 17(22):10294 | 84 | 3 | 2023–2025 | Có |
| AI tạo sinh | T08 | Sustainability 17(22):10294 | 52 | 4 | 2023–2025 | Có |
| mô hình ngôn ngữ lớn | T09 | FSB (2017), nhánh AI/ML | 36 | 2 | 2023–2025 | Có |

Nên `n_added_terms` tổng cộng là **3**, không phải 4. `ngân hàng mở` được giữ trong file
override như một **test dedup**: nó được QĐ 810 nêu đích danh, đã nằm sẵn trong T21, và việc
khai lại không làm từ điển đổi gì — đúng yêu cầu "thêm bớt xoá sửa không ảnh hưởng gì". 246
hit ở 20 ngân hàng là xác nhận rằng từ đó *thật sự xuất hiện* trong ngữ liệu, không phải
bằng chứng về lỗ hổng từ điển.

**Chẩn đoán sức phân biệt.** Jaccard bị dẫn dắt bởi những đặc trưng *biến thiên*, nên
prevalence từng công nghệ trên 270 ô được tính và chia dải:

- **Bão hoà (>0,75):** T01 Ngân hàng số (0,896), T25 Chuyển đổi số (0,800), T02 Internet
  Banking (0,781), T13 Core Banking (0,767)
- **Hiếm (<0,15):** T14 IoT (0,030), T15 Blockchain (0,130)

Cả hai dải đều mang ít thông tin. **Chẩn đoán này là thứ thúc đẩy kiểm định R5 và R6 ngay
từ đầu**, không phải phát hiện sau khi có kết quả.

### Phase 03 — Trích xuất bằng chứng và phân loại trạng thái

29.599 hit → **29.563 bản ghi** sau khử trùng lặp (loại 36 bản lặp y hệt), mỗi bản truy
vết được tới tài liệu và số trang:

| Trạng thái | Số lượng | Tỷ lệ |
|---|---:|---:|
| MENTIONED | 19.486 | 65,9% |
| PLANNED | 4.081 | 13,8% |
| IMPLEMENTED | 3.721 | 12,6% |
| GENERIC | 2.119 | 7,2% |
| **NEGATED** | **156** | 0,5% |

Lớp `NEGATED` là thứ phần lớn literature **không có**: nó bắt những câu kiểu "chưa triển
khai blockchain" mà một bộ đếm tần suất thuần tuý sẽ tính thành bằng chứng có blockchain.

### Phase 04 — Dựng panel

**7.425 dòng** (27 ngân hàng × 11 năm × 25 công nghệ), với 0/1/NaN **tường minh**:

- `mentioned == 1`: **3.285** ô
- `mentioned == 0`: **3.874** ô — đây là **0 thật**, không phải thiếu dữ liệu
- `NaN`: **266** ô — thiếu dữ liệu thật

Theo chế độ nguồn: `report` 6.750 dòng, `news` 675 dòng.

**Xử lý 2026.** Không có báo cáo thường niên cho năm tài chính 2026 (sẽ phát hành 2027),
nên 2026 lấy từ nguồn C nhánh NEWS: 21/33 keyword xuất hiện, chạm **17/25 công nghệ**. Tám
công nghệ còn lại **không quan sát được** từ tin tức và được ghi `NaN`, **không phải 0**.
Một assertion trong code chặn việc năm tin tức giả dạng bằng chứng từ báo cáo.

### Phase 05–07 — Tương đồng, mạng, phân tích

**Vì sao Jaccard là thước đo chính:** nguyên thuỷ của panel là có/không; Jaccard **bỏ qua
đồng-vắng mặt** (hai ngân hàng cùng không nhắc IoT thì không chia sẻ chiến lược nào); và
Jaccard **bất biến với độ dài văn bản**.

Ba thước đo thay thế chạy song song:

| Năm | Jaccard | IDF-Jaccard | Cosine | Weighted |
|---|---:|---:|---:|---:|
| 2016 | 0,3142 | 0,2489 | 0,5420 | 0,2008 |
| 2020 | 0,4126 | 0,3548 | 0,6095 | 0,2654 |
| 2024 | 0,5635 | 0,5130 | 0,7515 | 0,3432 |
| 2025 | 0,5377 | 0,4794 | 0,8155 | 0,3767 |
| 2026 | 0,2736 | 0,2141 | — | — |

Ba mạng được dựng: **A_mention** (chính), **B_implementation**, **A_matched199** (khớp mẫu
với tầng context để so sánh công bằng).

**Ngưỡng cắt cạnh được suy ra, không phải chọn.** Ba họ ngưỡng cũ (`percentile`, `topk`,
`absolute`) đều cần một con số do người đặt: *phân vị nào*, *k bằng bao nhiêu*, *cắt ở
đâu*. Lựa chọn đó không có cơ sở, và mật độ mạng cực kỳ nhạy với nó — chính vì vậy mạng có
trọng số mới là mạng chính và cả lưới ngưỡng được báo cáo.

Họ thứ tư, `null_model`, bỏ hẳn lựa chọn đó. Với mỗi năm, ma trận ngân hàng × công nghệ
được hoán vị bằng **curveball** (đúng null giữ bậc mà phase 08 và 13 dùng: mỗi ngân hàng
giữ nguyên bề rộng công bố, mỗi công nghệ giữ nguyên prevalence), tính lại toàn bộ Jaccard
từng cặp, rồi lấy **phân vị 95 của phân phối trọng số cạnh dưới null** làm ngưỡng. Một cạnh
chỉ sống sót nếu hai ngân hàng giống nhau hơn 95% các cặp *công bố nhiều ngang vậy* khi
ngẫu nhiên.

| Năm | Ngưỡng suy ra | Cạnh | Mật độ | Nút cô lập |
|---|---:|---:|---:|---:|
| 2016 | 0,636 | 20 | 0,062 | 11 |
| 2018 | 0,625 | 21 | 0,060 | 11 |
| 2020 | 0,667 | 21 | 0,060 | 11 |
| 2022 | 0,739 | 15 | 0,043 | 16 |
| 2024 | **0,842** | 16 | 0,046 | 19 |
| 2025 | 0,789 | 20 | 0,057 | 15 |
| 2026 | 0,625 | 17 | 0,048 | 12 |

**Ngưỡng tăng từ 0,636 lên 0,842** — đúng điều một ngưỡng cố định bỏ sót. Bề rộng công bố
trung bình tăng khoảng ba lần trong kỳ, nên mức Jaccard 0,64 vốn là "giống bất thường" năm
2016 chỉ còn là mức trung bình năm 2024. Một ngưỡng đóng băng là **hai phép kiểm định khác
nhau** ở hai đầu chuỗi thời gian.

Ba điểm phải nêu kèm:

1. **Chỉ kiểm soát hai biên.** Mọi cấu trúc khác — quy mô ngân hàng, sở hữu nhà nước, dùng
   chung nhà cung cấp — vẫn lọt qua và nằm trong các cạnh sống sót.
2. **Phân vị 95 vẫn là một quy ước** (tỷ lệ cạnh giả 5% mỗi cặp). Vì vậy `null_alphas` quét
   {90, 95, 99} trong lưới, trong `configs/config.yaml`, thay vì được khẳng định.
3. **2026 có ngưỡng, nhưng ngưỡng đó nói về một ma trận khác.** Null chỉ rút từ các ô
   `observed`; 2026 đo bằng tin tức nên cả 27 ngân hàng đều có vector đầy đủ trên **17/25**
   công nghệ mà nhánh NEWS chạm tới (bề rộng trung bình 4,11). Ngưỡng 0,625 vì vậy là phân
   vị 95 của null **trên trục 17 công nghệ**, không phải trên trục 25 — nó *thấp hơn* 2025
   (0,789) không phải vì các ngân hàng bớt giống nhau mà vì trục ngắn hơn làm Jaccard ngẫu
   nhiên thô hơn. Mật độ 0,048 của 2026 **không so sánh được** với bất kỳ năm nào khác, đúng
   như mọi con số 2026 khác (xem F5). Notebook chỉ ghi `NaN` và xoá file nhị phân cho năm có
   **dưới 3** ngân hàng ước lượng được — 2026 không rơi vào trường hợp đó.

Điều này cũng trả lời cho 14 kết quả "flat" của R3 ở dưới: `percentile` và `topk` **cố định
tỷ lệ cạnh giữ lại theo định nghĩa**, nên mật độ của chúng *không thể* có xu hướng; đọc
"flat" ở đó là số học, không phải bằng chứng. `null_model` là họ ngưỡng duy nhất để tỷ lệ
đó tự do biến thiên.

Một ghi chú kỹ thuật đã suýt thành lỗi âm thầm: scheme được đặt tên `null_model` chứ không
phải `null`, vì `pandas.read_csv` đọc chuỗi `null` thành giá trị thiếu và **làm rỗng cột
trong im lặng** — self-check đầu tiên tôi viết so 0 với 0 nên không bắt được; nó đã được
sửa thành suy từ số năm mỗi mạng thực sự dựng được.

### Phase 08 — Null model: lõi suy luận của toàn bộ nghiên cứu

**Đây là phần quan trọng nhất của dự án.** Tương đồng quan sát được *phải* tăng khi ngân
hàng công bố nhiều công nghệ hơn — hai ngân hàng cùng nhắc 20/25 công nghệ **không thể** có
Jaccard thấp. Nói cách khác: **bề rộng công bố tăng tự động kéo tương đồng tăng, ngay cả
khi không có hội tụ chiến lược nào.**

Null model dùng **curveball** (Strona et al. 2014) giữ nguyên **cả** tổng hàng (bề rộng
công bố của từng ngân hàng) **và** tổng cột (prevalence từng công nghệ). Nó vì vậy cô lập
đúng câu hỏi: *những công nghệ nào cùng xuất hiện*, chứ không phải *bao nhiêu công nghệ
được nhắc*. Self-check khẳng định cả hai biên được bảo toàn trên dữ liệu thật ở **mọi lần
chạy**, chứ không tin vào phần cài đặt.

**Một thay đổi cài đặt, có kiểm chứng tương đương.** Bản trước đổi *một cặp ô* mỗi bước;
bản hiện tại xáo *toàn bộ các cột bất đồng* của một cặp hàng trong một phép vector hoá. Hai
bản đi trên cùng một chuỗi Markov, chỉ khác độ dài bước. Vì phase 08 mang toàn bộ suy luận
của bài, tốc độ **không** phải lý do để đổi — tương đương mới là. Kiểm chứng trên năm 2020,
mỗi bản 120 lần rút: KS hai mẫu **D = 0,058, p = 0,99**, trung bình null 0,41029 vs 0,41024,
z **+1,50 vs +1,58** — không phân biệt được, ở tốc độ **172×**. Tốc độ là thứ làm cho null
200 lần/năm khả thi trong cả phase 06, 08 và 13; tương đương là thứ cho phép nó thay thế.
Khác biệt nhỏ còn lại giữa bảng này và bảng trước là **nhiễu lấy mẫu của null**, không phải
thay đổi kết luận: 2019 vẫn là năm duy nhất vượt ngưỡng.

**Kết quả — 200 hoán vị mỗi năm:**

| Năm | Bề rộng TB | Jaccard quan sát | Null TB | Khoảng 95% null | Excess | z | p |
|---|---:|---:|---:|---|---:|---:|---:|
| 2016 | 5,31 | 0,3142 | 0,3122 | [0,3062; 0,3195] | +0,0020 | +0,56 | 0,590 |
| 2017 | 7,38 | 0,3618 | 0,3594 | [0,3552; 0,3653] | +0,0024 | +0,92 | 0,355 |
| 2018 | 8,59 | 0,3587 | 0,3570 | [0,3533; 0,3617] | +0,0017 | +0,77 | 0,410 |
| **2019** | 10,89 | 0,4098 | 0,4041 | [0,4012; 0,4072] | **+0,0057** | **+3,35** | **0,000** |
| 2020 | 11,85 | 0,4126 | 0,4102 | [0,4077; 0,4133] | +0,0024 | +1,67 | 0,090 |
| 2021 | 14,15 | 0,4659 | 0,4653 | [0,4636; 0,4674] | +0,0005 | +0,58 | 0,515 |
| 2022 | 13,26 | 0,4101 | 0,4106 | [0,4091; 0,4124] | -0,0005 | -0,53 | 0,630 |
| 2023 | 14,74 | 0,4832 | 0,4825 | [0,4807; 0,4852] | +0,0007 | +0,64 | 0,515 |
| 2024 | 16,56 | 0,5635 | 0,5645 | [0,5634; 0,5657] | -0,0010 | -1,59 | 0,100 |
| 2025 | 15,30 | 0,5377 | 0,5381 | [0,5367; 0,5399] | -0,0005 | -0,60 | 0,535 |
| 2026 | 4,11 | 0,2736 | 0,2777 | [0,2695; 0,2908] | -0,0041 | -0,78 | 0,405 |

**10/11 năm không có ý nghĩa thống kê. 10/11 năm nằm trong khoảng 95% của null.** Chỉ 2019 vượt ngưỡng — và một năm nổi lên trong mười một năm là điều cần
đọc như nhiễu cho tới khi có lý do cơ chế, không phải như phát hiện.

### Phase 09 — Bền vững: 44 đặc tả, 11 họ kiểm định

| Họ | Mối đe doạ | Đặc tả | Số tăng |
|---|---|---:|---:|
| R1 measure | thước đo quyết định kết luận? | 4 | 4 |
| R2 construct | cấu trúc (mention vs implementation)? | 3 | 3 |
| R3 threshold | nhị phân hoá? | 17 | 2 |
| R4 missing | các ô thiếu dữ liệu? | 2 | 1 |
| R5 prevalence | đặc trưng bão hoà/bao trùm? | 4 | 3 |
| R6 taxonomy | trục 25 công nghệ? | 2 | 1 |
| R7 OCR | chất lượng trích xuất suy giảm? | 2 | 0 |
| R8 volume | độ dài tài liệu? | 2 | 1 |
| R9 source regime | năm 2026 đo bằng tin tức? | 3 | 3 |
| **R10 provenance** | **công nghệ không có cơ sở quy phạm?** | **4** | **3** |

**Về các kết quả "flat" của R3:** phần lớn là **ngưỡng phân vị** (p50–p90) và **top-k**.
Đây là cơ học, không phải phản chứng: một ngưỡng phân vị cố định tỷ lệ cạnh giữ lại **theo
định nghĩa**, nên mật độ nhị phân không thể có xu hướng. Báo cáo cho đầy đủ. Họ `null_model`
(xem Phase 06) là họ duy nhất trong R3 mà tỷ lệ cạnh giữ lại được tự do biến thiên, nên nó
là đặc tả ngưỡng duy nhất có khả năng phản chứng thật sự.

**R7 OCR cho 0/2 tăng** — đây là kết quả cần chú ý, không phải để lướt qua: loại 70 ô
OCR làm xu hướng mất ý nghĩa. Vì OCR tập trung ở các năm đầu, kiểm định này phần lớn trùng
với việc cắt bớt đầu chuỗi thời gian.

**R10 — xuất xứ từ điển (mới):**

| Đặc tả | n | tau | p | |
|---|---:|---:|---:|---|
| R0 — cả 25 công nghệ | 25 | +0,491 | 0,041 | tăng |
| **R10a — chỉ 17 công nghệ QĐ 810** | 17 | **+0,564** | **0,017** | **tăng** |
| R10a — chỉ năm đo bằng báo cáo | 17 | **+0,867** | **0,0001** | **tăng** |
| R10b — QĐ 810 + FSB | 23 | +0,418 | 0,087 | flat |

Giới hạn vào 17 công nghệ có cơ sở quy phạm **làm tăng** độ mạnh xu hướng và giảm p-value
một bậc. R10b yếu hơn vì T02 (prevalence 0,78) và T03 (0,67) gần bão hoà — đây là hiệu ứng
prevalence (phạm vi R5), không phải xuất xứ.

### Phase 13 — Ba mô hình đo, so sánh chéo

Pipeline đo tương đồng **một** cách. Phản biện có quyền hỏi: phát hiện này là tính chất của
các ngân hàng, hay của công cụ đo?

| | Mô hình | Dùng taxonomy? | Null |
|---|---|---|---|
| **M1** | Jaccard trên 25 công nghệ | có | curveball (giữ bề rộng + prevalence) |
| **M2** | TF-IDF cosine trên context thô | **không** | rút từ phân phối gộp của năm tại ngân sách token cố định |
| **M3** | NMF 12 chủ đề, cosine | **không** | như M2 |

M2 và M3 **không dùng từ điển**, nên không thể thừa hưởng sai sót của trục 25 công nghệ.
Đó chính là lý do đưa chúng vào.

**Vấn đề phải xử lý trước: độ dài văn bản.** Độ dài context mỗi ô tăng đơn điệu (trung vị
749 token năm 2016 → 26.558 năm 2025, Kendall tau = **+1,000**) và chênh **30 → 67.055**
token giữa các văn bản. Văn bản dài hơn dùng chung nhiều từ hơn **theo cấu trúc**, nên một
đường cong tương đồng văn bản thô tăng là kết quả **được kỳ vọng ngay cả khi không có hội
tụ nào**.

Null chỉ lấy mẫu lại mỗi văn bản ở độ dài gốc **không** sửa được điều này — nó để nguyên
bất bình đẳng độ dài. Chỗ sửa phải nằm ở **phép đo**: mỗi văn bản được **rarefy** về
**200 token** rút không hoàn lại từ chính nó, đúng phương pháp chuẩn trong sinh thái học
cho nỗ lực lấy mẫu không đều. Giữ **187/199** văn bản; 12 văn bản quá ngắn bị loại và
**được đếm**, không imputed ngầm.

**Kiểm định độ nhạy ngân sách** — kết luận không được phép phụ thuộc tham số:

| budget | văn bản giữ | min NH/năm | TF-IDF | NMF |
|---:|---:|---:|---|---|
| 200 | 187 | 11 | tau −0,422 flat | tau +0,644 tăng |
| 300 | 178 | 9 | tau −0,467 flat | tau +0,689 tăng |
| 500 | 166 | 6 | tau −0,333 flat | tau +0,689 tăng |
| 1000 | 138 | 4 | tau −0,422 flat | tau +0,511 tăng |

**Kết luận đồng nhất qua cả 4 ngưỡng.**

**Kết quả so sánh:**

| Mô hình | Mức thô | tau | Excess vs null | tau excess | Số năm khác null |
|---|---|---:|---|---:|---:|
| M1 Jaccard | 0,354→0,582 **tăng** | +0,689 | **trên** null | **−0,511 giảm** | 1/10 |
| M2 TF-IDF | 0,166→0,151 flat | −0,378 | **dưới** null | +0,867 tăng | 10/10 |
| M3 NMF | 0,243→0,500 **tăng** | +0,644 | **dưới** null | +0,689 tăng | 10/10 |

---

### Phase 14 — Sổ nguồn theo ngân hàng và dashboard

Phase 01 kiểm kê độ phủ ở mức tổng; phase 14 làm cho **cơ sở bằng chứng của từng ngân hàng
trở nên tra cứu được**. Hai đầu ra:

| File | Nội dung |
|---|---|
| `outputs/dashboard/bank_source_register.csv` | 1 dòng / tài liệu hoặc tín hiệu: năm, loại, phương pháp đọc (TEXT/OCR), số trang, số từ, số hit, tiêu đề, **URL gốc** |
| `outputs/dashboard/bank_source_summary.csv` | 1 dòng / ngân hàng: số báo cáo đọc được, số thiếu, số tài liệu OCR, tổng trang/từ, và số tín hiệu phụ theo loại |

Sổ nguồn **giữ lại** 2 ô `MISSING` (VBB 2016, PGB 2017) thay vì bỏ đi: một ô không có tài
liệu là một sự thật về độ phủ, và bỏ nó đi sẽ làm sổ nguồn trông như đã đầy đủ.

Bốn nguồn được gộp, **có nhãn phân biệt rõ**: báo cáo thường niên (268 tài liệu, nguồn duy
nhất dựng panel), cùng tin tức (2.189), tín hiệu báo chí (1.072) và tin tuyển dụng (592) —
ba nguồn sau **không** tham gia dựng mạng, chỉ để đối chiếu.

**Dashboard** là một trang HTML tự chứa (`outputs/dashboard/bank_explorer_standalone.html`,
dựng bằng `python notebooks/build_dashboard.py`). Chọn một ngân hàng để xem: sổ tài liệu
kèm link nguồn, bề rộng công bố theo năm, vị trí trong mạng (eigenvector centrality), và
danh sách công nghệ được công bố ở từng năm. Mọi con số trong trang đều **sao chép** từ
`outputs/`, không tính lại — notebook 14 khẳng định điều đó bằng cách so bề rộng từng
bank-year ngược lại panel.

Trang nhúng dữ liệu vào chính nó vì sandbox artifact chặn `fetch` file `.json` bên cạnh.

## Phần V — Phát hiện

### F1. Mức tăng thô của tương đồng công bố là lớn và bền vững

Jaccard trung bình tăng **0,314 (2016) → 0,538 (2025), +71%**, cùng với mật độ có trọng số
và cường độ trung bình, tất cả có ý nghĩa ở p < 0,001 trên các năm đo bằng báo cáo. 2026,
đo bằng tin tức, làm chuỗi đứt gãy xuống 0,274 (xem F5).

### F2. Nhưng mức tăng đó là **artefact của khối lượng công bố** — đây là phát hiện trung tâm

Đối chiếu với null giữ nguyên bề rộng công bố, **10/11 năm không có ý nghĩa thống kê** và
**9/11 năm nằm trong khoảng 95% của null**. Hai năm gần nhất có excess **âm** (2024:
−0,0011; 2025: −0,0006).

Diễn giải: các ngân hàng Việt Nam **công bố ngày càng nhiều công nghệ hơn**, và điều đó tự
động làm hồ sơ công bố của họ giống nhau hơn. **Không có bằng chứng cho hội tụ chiến lược
thật sự** — nghĩa là không có bằng chứng rằng họ đang chủ động chọn cùng một danh mục công
nghệ.

### F3. Phase 13 củng cố F2 bằng công cụ hoàn toàn độc lập

M1 là mô hình duy nhất vừa có mức thô tăng vừa nằm **trên** null — nhưng excess của nó
**giảm dần** (tau −0,511, p = 0,047). Càng về sau, tương đồng quan sát càng **tiến sát mức
ngẫu nhiên**. Đây chính là F2, xác nhận bằng một đường đo khác.

M2 sau khi chuẩn hoá độ dài **không còn tăng** (tau từ +0,956 xuống −0,378). Xu hướng tăng
của TF-IDF thô **đúng là artefact độ dài**.

### F4. Ba mô hình xếp hạng các cặp ngân hàng rất khác nhau

Spearman rho giữa các vector tương đồng theo cặp: **M1–M2 từ −0,16 đến 0,46**, **M1–M3 từ
0,03 đến 0,38**, M2–M3 từ 0,35 đến 0,71.

Ba mô hình **đồng thuận về xu hướng tổng thể** nhưng **bất đồng về ngân hàng nào giống
ngân hàng nào**. Đây là phát hiện đáng báo cáo, không phải lỗi: nó nói rằng "ai giống ai"
phụ thuộc mạnh vào cách đo, nên mọi kết luận ở cấp từng cặp ngân hàng phải được phát biểu
rất thận trọng.

### F5. Đứt gãy 2026 là thật và lớn

Bề rộng đo bằng tin tức thấp hơn ~3,7 lần bề rộng đo bằng báo cáo (**4,11 so với 15,30**
công nghệ mỗi ngân hàng). Mức độ của 2026 **không so sánh được** với 2016–2025.

Thứ *có* chuyển giao được là **so sánh với null**: 2026 cũng nằm dưới null
breadth-matched của nó (excess −0,0040). **Phát hiện trung tâm sống sót qua một thay đổi
hoàn toàn về công cụ đo** — đây là bằng chứng mạnh cho F2.

### F6. Mạng không phân mảnh thành các cụm chiến lược

Modularity thấp và **không có xu hướng** (0,049 → 0,075, p = 0,121); số cộng đồng dao động
4–5 không có hướng (p = 0,204); degree centralisation không có xu hướng (p = 0,093).

Mạng là **một khối gần như đầy đủ** — 2025 mọi ngân hàng đều có degree 26/26. Khác biệt nằm
ở **cường độ** cạnh, không ở cấu trúc. Từ EIB (strength 16,90) tới SGB (6,89) là khoảng
cách 2,5 lần, nhưng không ai bị ngắt kết nối.

### F7. Những ngân hàng tăng nhanh nhất là những ngân hàng xuất phát thấp nhất

Eigenvector centrality, biến động 2016→2025: PGB +0,185 (p = 0,002), ACB +0,245
(p = 0,017), ABB +0,190 (p = 0,017), LPB +0,189 (p = 0,041), OCB +0,171 (p = 0,041).

PGB xuất phát từ 0,078 — thấp nhất nhóm. Đây là mô thức **bắt kịp**: các ngân hàng nhỏ mở
rộng ngôn ngữ công bố nhanh hơn, tiến về phía chuẩn chung của ngành. Nhất quán với F2: đây
là hội tụ về *cách nói*, không phải về *chiến lược*.

---

## Phần VI — Giới hạn

### 6.0 Ba quyết định khung, nguyên văn

Ghi lại ở đây vì mọi diễn giải đều phụ thuộc vào chúng (quyết định ngày 2026-12-07).

| # | Câu hỏi | Quyết định | Hệ quả |
|---|---|---|---|
| **Q1** | Khung phân tích | **Tương đồng công bố.** Cạnh đo tương đồng giữa các danh mục FinTech *được công bố*. Ứng dụng công nghệ là biến tiềm ẩn chưa kiểm chứng | Tiêu đề/tóm tắt **phải** ghi "được đề cập trong báo cáo". Dùng được cả 270 ô. **Không** tuyên bố nào về ứng dụng |
| **Q2** | Mạng B | **Bộ phân loại theo luật ngữ cảnh trên 199 ô** | Kèm mạng A khớp mẫu trên đúng 199 ô đó, để khác biệt A-vs-B không lẫn với khác biệt mẫu |
| **Q3** | Mạng C (dùng chung nhà cung cấp) | **Không dựng** | §6.4 nêu số liệu chính xác và dữ liệu cần có cho nghiên cứu sau |
| **Q4** | **Đưa 2026 vào** (2026-12-07, thay quyết định loại trừ trước đó) | **Có**, đo bằng tin tức báo chí | Panel trải 2016–2026 (297 ô), trạng thái thứ sáu `NEWS_ONLY`, cột `source_regime` trên mọi đầu ra. R9 báo cáo xu hướng có 2026, không có 2026, và khi cố định tập công nghệ |

**Điều cần biết khi đọc bất kỳ số nào của 2026.** Tại năm 2025, nơi **cả hai công cụ cùng
quan sát 19 ngân hàng**, bề rộng từ tin tức trung bình **3,68** công nghệ so với **18,21**
từ báo cáo thường niên (tỷ lệ 0,20), và hai công cụ **xếp hạng ngân hàng khác nhau**
(Spearman **−0,106**). Tin tức **không phải** một proxy yếu hơn của công bố — nó đo cái mà
nhà báo viết. Mọi biến động 2026-vs-2025 vì vậy **lẫn công cụ đo với hiện tượng** và không
được đọc như hành vi ngân hàng thay đổi.

### 6.1 Giới hạn phải nêu đầu tiên

| # | Giới hạn | Mức nghiêm trọng |
|---|---|---|
| 1 | Đo **công bố**, không đo ứng dụng. Không phân biệt được IR mạnh với kỹ thuật mạnh | **Nền tảng** |
| 2 | Không có PDF gốc → không tái lập được bước trích xuất | **Cao** |
| 3 | Bộ phân loại 5 trạng thái **accuracy 0,347 / kappa 0,172** trên 300 bản ghi. Nhãn do **AI sinh, không phải con người** — xem §6.1 và Phụ lục B | **Cao** |
| 4 | 2026 đo bằng công cụ khác, mức độ không so sánh được | Cao, đã gắn cờ |
| 5 | Ba từ điển bất đồng (corr 0,498) | Trung bình, đã báo cáo |
| 6 | n = 27 ngân hàng, 10–11 năm → lực thống kê thấp | Trung bình |
| 7 | Từ khoá thêm mới chỉ quét được **8,4%** ngữ liệu (cửa sổ ngữ cảnh quanh 40 keyword gốc) → số đếm là **chặn dưới có thiên lệch** | Trung bình, đã gắn nhãn trong file |

**Về mục 3 — bộ phân loại hoạt động kém, và nhãn đối chứng không phải của con người.**

Mẫu 300 bản ghi nay đã được gán nhãn đầy đủ và notebook 11 đã chấm điểm. Kết quả:

| Chỉ số | Giá trị | KTC Wilson 95% |
|---|---|---|
| Accuracy | **0,347** | 0,295–0,402 (n=300) |
| Cohen's kappa | **0,172** | — |

Theo thang quy ước, kappa 0,17 là mức "đồng thuận yếu" (slight). Nói thẳng: **luật phân
loại 5 trạng thái không đáng tin ở cấp bản ghi.**

Hai lỗi hệ thống nhìn thấy rõ trong ma trận nhầm lẫn:

| Lỗi | Bằng chứng | Nguyên nhân |
|---|---|---|
| `MENTIONED` hút quá nhiều | precision 0,197 (25 đúng / 127 dự đoán) | Đây là nhánh **mặc định khi không luật nào khớp** (`rules_fired = none`). Nó nuốt cả những đoạn nói rõ "đã triển khai", "applied", "đã tổ chức" mà regex `IMPL` không bắt được |
| `NEGATED` sai gần như toàn bộ | precision 0,000 (0 đúng / 22 dự đoán) | Guard `NEG_GUARD` chỉ loại các cụm `không` cố định đã biết. Nó không xử lý `không còn giới hạn ở…`, `không chỉ… mà còn`, `không sử dụng nhiều vật liệu nguy hại` — tức `không` phủ định một **mệnh đề khác**, không phủ định công nghệ |

Hệ quả cho việc diễn giải: **mọi con số tách theo `implementation_status` trong Phần IV
chỉ nên đọc như phân bố của luật, không phải phân bố thật.** Riêng `NEGATED` (0,5% ngữ
liệu) nên coi như **không đo được**. Kết quả mạng lưới ở Phần V **không phụ thuộc** vào
trạng thái này — panel nhị phân chỉ hỏi công nghệ có xuất hiện hay không, nên F1–F7 không
bị ảnh hưởng.

**Nhãn đối chứng do AI sinh — đây là giới hạn, không phải lựa chọn phương pháp.**

Cột `manual_status` được gán bởi **Claude Opus (AI), không phải người đọc**, theo yêu cầu
trực tiếp của tác giả. File dữ liệu ghi rõ điều đó ở cột `label_source`. Ba điểm phải nêu
kèm mỗi khi trích con số trên:

1. **Đây là tự chấm.** Luật phân loại và nhãn đối chứng đến từ cùng một nguồn. Không phải
   kiểm định độc lập.
2. **Hướng chệch không đoán trước được.** Tự chấm thường thổi phồng chỉ số; ở đây lại cho
   kappa rất thấp, nên con số có vẻ không bị chệch lên — nhưng vẫn không thay thế được
   người đọc.
3. **Có hai lượt gán nhãn, và bản báo cáo là lượt sau.** Lượt 1 (accuracy 0,310) theo cách
   đọc tự nhiên. Sau khi xem ma trận nhầm lẫn mới phát hiện mình đã lệch codebook ở một
   điểm: codebook định nghĩa **giải thưởng/vinh danh là `GENERIC`** (case E — không có chủ
   thể ngân hàng hành động), còn lượt 1 gán 22 đoạn giải thưởng thành `MENTIONED`. Lượt 2
   (accuracy 0,347) sửa đúng 22 bản ghi đó. **Việc sửa diễn ra sau khi đã thấy kết quả**,
   nên nó nâng accuracy 0,037 điểm; cả hai cột được giữ trong file (`manual_status_v1` và
   `manual_status`) để người đọc tự kiểm.

Để biến con số này thành kiểm định thật, cần **một người đọc độc lập** gán lại ít nhất một
phần mẫu rồi báo cáo kappa giữa người và AI. Công cụ đã sẵn sàng:

```bash
python notebooks/label_validation_sample.py --labeller "Ten Nguoi Doc (human)"
python notebooks/label_validation_sample.py --status
python notebooks/label_validation_sample.py --review --labeller "Ten Nguoi Doc (human)"
```

Bốn thiết kế bảo vệ kết quả, và đã được áp dụng cho lượt gán nhãn AI: **ẩn dự đoán**
(`implementation_status` không bao giờ hiện ra — nhìn thấy nó trước sẽ biến bài toán thành
"đồng ý với máy" và thổi phồng mọi chỉ số); **lưu sau mỗi bản ghi**; **xáo thứ tự** theo
seed dự án; và quy tắc **khi phân vân chọn khẳng định yếu hơn**. Script nay còn **bắt buộc `--labeller`** và ghi vào cột `label_source`, nên không thể trích accuracy mà không biết ai gán nhãn.

### 6.2 Bảy giới hạn, xếp theo mức ràng buộc diễn giải

**(1) Đo công bố, không đo ứng dụng — ràng buộc nền tảng.** Một ngân hàng viết nhiều về AI
và một ngân hàng vận hành hệ thống AI là **không phân biệt được** trong ngữ liệu này. Công
bố bị định hình bởi năng lực quan hệ nhà đầu tư, chuẩn mực báo cáo, độ dài và văn phong,
chứ không chỉ bởi công nghệ. Không sửa được bằng dữ liệu hiện có: không có dữ liệu vận
hành, mua sắm, hệ thống hay hợp đồng ở quy mô. **Bất kỳ câu nào trong bài tuyên bố tương
đồng về *ứng dụng* đều không có căn cứ.**

**(2) Tương đồng tăng lẫn với khối lượng công bố tăng.** Bề rộng công bố trung bình tăng
**5,1 → 16,6** trên 25 công nghệ. Hai ngân hàng cùng nhắc 20/25 công nghệ **không thể** có
Jaccard thấp. Xử lý bằng null model (Phase 08); kết luận hội tụ đặt trên **excess so với
null**, không bao giờ trên xu hướng thô.

> **Rủi ro còn lại:** null kiểm soát bề rộng và prevalence nhưng **không** kiểm soát **cú
> sốc bên ngoài dùng chung** — một chỉ thị của NHNN hay một chuẩn báo cáo mới có thể khiến
> mọi ngân hàng công bố cùng những công nghệ trong cùng một năm. Đồng chuyển động kiểu đó
> **không phân biệt được** ở đây với hội tụ tự nguyện.

**(3) Không có tài liệu gốc.** `Data/` không chứa PDF nào. Mã trích xuất, cách áp dụng từ
điển và ánh xạ trang **không thể kiểm tra, chạy lại hay sửa**. Xử lý: mọi thứ hạ nguồn tái
lập được hoàn toàn với seed cố định; cột xuất xứ (`File_PDF`, `Link_Nguon`, `doc_id`,
`page`) được giữ trên mọi bản ghi.

> **Rủi ro còn lại:** mọi sai số hệ thống trong bản trích xuất kế thừa sẽ lan vào **mọi**
> kết quả và **không phát hiện được từ bên trong dự án này**. Tương quan 0,498 giữa hai bản
> trích xuất độc lập cho thấy sai số đó **không nhỏ**.

**(4) Hai bản trích xuất bất đồng đáng kể.** `corr = 0,498` (Spearman 0,563); tổng 20.885
so với 29.599. Trong panel, **78 dòng** có `implemented=1` nhưng `mentioned=0` — nguồn B
tìm thấy bằng chứng triển khai ở nơi từ điển 25 từ của nguồn A không thấy gì. Báo cáo như
phát hiện về hiệu lực cấu trúc, không lấy trung bình cho mất đi.

**(5) Thiên lệch OCR tương quan với quy mô ngân hàng.** 70/270 tài liệu (26%) qua OCR,
trung bình **27.296 từ** so với **57.955** của tài liệu có text-layer. Ngân hàng nhỏ nộp
PDF ảnh thường xuyên hơn, nên sai số đo là **hệ thống**, không ngẫu nhiên: nó **triệt tiêu
mức công bố đo được đúng ở các ngân hàng nhỏ**. Kiểm định R7 loại cả 70 ô và ước lượng lại
— và **R7 cho 0/2 đặc tả tăng** (xem Phase 09).

**(6) Bất đối xứng phủ sóng giữa tầng mention và implementation.** Tầng mention phủ 270 ô,
tầng implementation chỉ **199** ô có ngữ cảnh câu. Trong 71 ô bị loại, **67 ô có số đếm
khác 0** trong `Data_Raw` — bằng chứng đã tồn tại nhưng không được xuất ra. Xử lý bằng
mạng `A_matched199`.

**(7) Cửa sổ ngữ cảnh ngắn giới hạn phân tích ngữ nghĩa.** Ngữ cảnh là cửa sổ **±110 ký
tự** cố định, không phải câu, đoạn hay mục. Không có `section`, `paragraph_id`, tiêu đề,
hay toàn văn. Hệ quả: phân đoạn theo mục, tương đồng ngữ nghĩa trên đoạn đầy đủ, và mô hình
chủ đề trên toàn văn đều **không khả thi**. Cửa sổ ±110 ký tự **thường thiếu chủ ngữ của
câu**, nên một công nghệ được mô tả trong đoạn tổng quan thị trường có thể đọc thành của
chính ngân hàng đó. Lớp `GENERIC` bắt được những trường hợp rõ nhất (giải thưởng, mục lục,
bổ nhiệm) nhưng **không bắt hết**.

### 6.3 Giới hạn nhỏ hơn

- **Mã cộng đồng Louvain là nhãn tuỳ ý**, không so sánh được giữa các năm; độ bền được đo
  bằng Jaccard tập thành viên, không bằng khớp mã.
- **Mật độ nhị phân bão hoà** gần 1,0 ở mạng A, khiến mật độ không trọng số, bậc trung bình
  và degree assortativity vô nghĩa; mật độ có trọng số mang tín hiệu cohesion.
- **Closeness có trọng số không bị chặn bởi 1** (khoảng cách d = 1 − w nhỏ hơn 1), nên chỉ
  so sánh được trong cùng một năm.
- **27 ngân hàng được coi là tổng thể**, không phải mẫu; không suy luận chọn mẫu nào được
  rút ra, và p-value từ kiểm định xu hướng chỉ mô tả mô thức thời gian **trong** tổng thể.
- **Dữ liệu báo cáo tài chính không được dùng** trong mạng. Nó có sẵn cho biến kiểm soát
  cấp ngân hàng (quy mô, CASA, NPL) nếu mở rộng phân tích để *giải thích* tương đồng.
- **Giữ lại các từ bao trùm.** T23 và T25 là diễn ngôn hơn là công nghệ cụ thể; giữ lại
  nhưng gắn cờ, và R5 chạy lại mọi thứ khi loại chúng.

### 6.4 Mạng C (dùng chung nhà cung cấp) — không dựng, và vì sao

Bằng chứng nhà cung cấp chỉ là **30/592 dòng** tin tuyển dụng, nêu **5 nhà cung cấp**
(temenos 24, backbase 2, fico/nice actimize 2, temenos/fis 1, smartpay 1), tập trung ở
**2025–2026**. Cột vendor của `press_signals.csv` gần như rỗng. Cạnh "dùng chung nhà cung
cấp" sẽ dựa trên **dưới 10 cặp ngân hàng trong hai năm**.

Quan trọng hơn: đề bài **cấm** suy diễn việc cùng sử dụng từ việc cùng đề cập (*"Không suy
diễn từ việc hai ngân hàng cùng đề cập một công nghệ"*). Dựng một mạng mô tả từ 5 nhà cung
cấp sẽ mời gọi đúng cách đọc sai đó.

**Cần gì để làm được:** công bố mua sắm và đấu thầu, thông cáo của nhà cung cấp, danh bạ
khách hàng của nhà cung cấp core-banking (Temenos/Oracle/Infosys), hoặc thuyết minh chi phí
CNTT trong báo cáo tài chính.

### 6.5 Giới hạn của chính phase 13 — rarefaction chưa khử hết confound

| Mô hình | rho(mức thô, độ dài) | rho(excess, độ dài) |
|---|---:|---:|
| M1 | 0,842 | −0,721 |
| M2 | **−0,467** | **0,964** |
| M3 | 0,709 | 0,782 |

Rarefaction kéo tương quan mức thô của M2 từ dương mạnh xuống −0,467 — đúng ý đồ. **Nhưng
excess của M2 lại tương quan 0,964 với độ dài**, M3 là 0,782. Confound bị **đẩy từ mức thô
sang excess**, chưa bị khử. Nguyên nhân: null multinomial dùng từ vựng gộp của năm, mà từ
vựng đó giàu lên theo thời gian.

**Hệ quả:** **xu hướng excess của M2/M3 không diễn giải được**; chỉ **dấu** (dưới null) là
diễn giải được. M1 giữ nguyên giá trị vì null curveball không có vấn đề này.

### 6.6 Cách đọc z-score của M2/M3

Chỉ **dấu** của excess và **xu hướng** của nó là diễn giải được. **Độ lớn tuyệt đối thì
không**: null multinomial coi các token là độc lập, bỏ qua cấu trúc cụm từ mà mọi văn bản
thật đều có, nên nó thổi phồng |z| một cách đồng đều. z = −20 nghĩa là từ vựng công bố của
các ngân hàng **đặc thù hơn** một baseline xáo trộn từ, **không** nghĩa là hiệu ứng khổng
lồ.

---

## Phần VII — Vì sao nghiên cứu này chặt hơn chuẩn hiện hành

| Tiêu chí | Literature | Nghiên cứu này |
|---|---|---|
| Xử lý phủ định | Alqahtani (2026) **không xử lý**, tự thừa nhận | 5 trạng thái, có `NEGATED` (156 bản ghi) |
| Phân biệt 0 thật vs thiếu dữ liệu | Hầu như không bài nào làm | 6 trạng thái phủ sóng, 97,8% quan sát được |
| Thiên lệch độ dài báo cáo | Cả hai bài MDPI phải chuẩn hoá theo số từ | Panel nhị phân → **miễn nhiễm**; phase 13 rarefy tường minh |
| Null model | **Không bài nào có** | Curveball giữ bề rộng + prevalence, 200 hoán vị × 11 năm |
| Triangulation nhiều từ điển | Không bài nào | 3 từ điển, báo cáo corr = 0,498 như tín hiệu hiệu lực |
| So sánh nhiều mô hình đo | Hiếm | 3 mô hình, 2 trong đó **không dùng từ điển** |
| Quy mô từ điển | 76 / 121 / 124 từ | **164 từ**, song ngữ Việt–Anh |
| Xuất xứ từ điển | Thường không nêu | 17/25 từ QĐ 810, 6/25 từ FSB, 2/25 chỉ literature |

**Điểm khác biệt lớn nhất là null model.** Phần lớn literature báo cáo mức tăng thô của chỉ
số công bố rồi diễn giải đó là chuyển đổi số. Nghiên cứu này cho thấy — trên chính dữ liệu
của mình — rằng mức tăng thô **sống sót qua gần như mọi kiểm định bền vững** nhưng **không
sống sót qua null model**. Đó là lý do bài này kết luận ngược với phần lớn literature, và
là lý do null model được đặt làm lõi suy luận chứ không phải một kiểm định phụ.

---

## Phần VIII — Tái lập

```bash
pip install -r requirements.txt && pip install nbformat nbclient
cd notebooks && python run_all_notebooks.py     # 01→14, vài phút
python run_all_notebooks.py --from 05           # chạy tiếp
python run_all_notebooks.py --only 09           # một phase
python build_dashboard.py                       # dựng trang dashboard tự chứa
```

Seed 42 xuyên suốt. `Data/` không bao giờ bị ghi. Mỗi notebook được lưu **kèm output**, nên
bản notebook đã commit cũng là bản ghi lần chạy.

**Sửa gì mà không cần chạm code:**

```bash
configs/taxonomy_axis.csv       thêm/bớt/tắt công nghệ; mỗi dòng phải có trích dẫn nguồn
configs/keyword_overrides.csv   thêm/bỏ từ khoá; bắt buộc có source_citation
configs/config.yaml             khối threshold: alpha của ngưỡng suy từ null
```

Sau khi sửa, chạy lại từ phase 02. Các gate sẽ **dừng** nếu có mâu thuẫn, thay vì cho ra số
sai trong im lặng — điều này đã được kiểm chứng bằng cách tắt T14 rồi chạy toàn tuyến.

**Đầu ra:** `outputs/audit/` · `fintech/` · `panel/` · `networks/` · `metrics/` ·
`robustness/` · `method_comparison/` · `dashboard/` · `visualizations/` (F01–F10, không commit)

**Dashboard:** mở `outputs/dashboard/bank_explorer_standalone.html` bằng trình duyệt. Trang
tự chứa dữ liệu nên gửi kèm bài được, không cần server.

**Tài liệu.** Đây là tài liệu duy nhất của dự án. Ba file còn lại trong `docs/` phục vụ
mục đích riêng, không trùng nội dung:

| File | Vai trò |
|---|---|
| `research_report_source.md` | **Đầu vào của notebook 12** — văn bản báo cáo nghiên cứu; notebook 12 đối chiếu từng con số đầu bài trong file này với kết quả thật. Xoá là hỏng pipeline |
| `methodology.md` | Chi tiết kỹ thuật từng bước: công thức, biến, assertion. Tài liệu tham chiếu khi cần đọc code |
| `data_dictionary.md` | Từng biến trong từng dataset |

---

## Phần IX — Việc còn phải làm

| # | Việc | Vì sao quan trọng |
|---|---|---|
| 1 | **Một người đọc độc lập gán lại mẫu kiểm định** (toàn bộ 300 hoặc một phần) | Mẫu đã gán xong nhưng nhãn do **AI sinh** (§6.1, Phụ lục B) — là tự chấm, không phải kiểm định độc lập. Accuracy 0,347 / kappa 0,172 hiện chỉ đo được mức bất đồng giữa luật và AI. Có nhãn người → báo cáo được kappa người-vs-AI và kappa người-vs-luật. Công cụ: `python notebooks/label_validation_sample.py --labeller "<ten> (human)"` — script **từ chối ghi nhãn nếu thiếu `--labeller`**, và lưu lượt cũ sang `manual_status_v1`. |
| 1b | **Mở rộng `IMPL` và sửa phạm vi `NEG_GUARD`** trong notebook 03 | Hai lỗi hệ thống đã định vị được: `MENTIONED` là nhánh mặc định nên precision chỉ 0,197; `NEGATED` sai 22/22 vì guard chỉ che cụm cố định, không xử lý `không` phủ định mệnh đề khác. Sửa xong phải chạy lại 03 → 12 và gán nhãn lại. |
| 2 | ~~Sửa `make_docx.py`~~ — **đã xoá** cùng file `.docx` | Nó còn 32 tham chiếu tới `src/` đã gỡ và không nhắc phase 13 lẫn R10, nên đang mô tả **sai** dự án. Tài liệu này thay thế nó. |
| 3 | ~~Đưa giới hạn vào `limitations.md`~~ — **đã gộp vào Phần VI của chính tài liệu này** | Hiện chỉ có trong tài liệu này |
| 4 | Thiết kế null tốt hơn cho M2/M3 | Null multinomial hiện tại đẩy confound sang excess |

---

## Phụ lục A — Toàn bộ từ khoá và nguồn gốc

Sinh tự động từ `Data/` và `outputs/fintech/fintech_taxonomy.csv`.

**Kiểm chứng đã chạy:** cả 164 cụm từ được đối chiếu ngược lại `Tu_dien_Keyword` — **không một cụm nào bị thêm, sửa hay bỏ.**

### A.1 Bộ A — trục phân tích: 164 cụm từ / 25 công nghệ / 11 nhóm

CI = không phân biệt hoa/thường · CS = **phân biệt** hoa/thường (bắt buộc: nếu không, `AI` khớp trong "email", `API` khớp trong "capital").

**Digital Banking**

- **T01** `QD810` · prev 0.8963 · 3626 hit B — CI(5): ngân hàng số, digital banking, digital bank, neobank, neo-bank
- **T02** `FSB` · prev 0.7815 · 1321 hit B — CI(6): internet banking, ngân hàng trực tuyến, online banking, e-banking, ebanking, ngân hàng điện tử
- **T03** `FSB` · prev 0.6667 · 709 hit B — CI(6): mobile banking, ngân hàng di động, ứng dụng di động, mobile app, super app, siêu ứng dụng
- **T04** `LIT` · prev 0.2296 · 0 hit B — CI(6): ngân hàng tự động, chi nhánh số, digital branch, máy giao dịch tự động, smart teller, kiosk ngân hàng · **CS(3): STM, CDM, R-CDM**

**Payment Technology**

- **T05** `FSB` · prev 0.4704 · 1122 hit B — CI(7): qr code, mã qr, vietqr, qr pay, qrpay, vnpay-qr, quét mã qr
- **T06** `FSB` · prev 0.3667 · 250 hit B — CI(6): ví điện tử, e-wallet, ewallet, digital wallet, mobile money, tiền di động
- **T07** `QD810` · prev 0.7259 · 1382 hit B — CI(14): thanh toán không dùng tiền mặt, không dùng tiền mặt, cashless, thanh toán số, digital payment, thanh toán trực tuyến, thanh toán điện tử, thanh toán không tiếp xúc, contactless, apple pay, google pay, samsung pay, garmin pay, tap to pay · **CS(1): NFC**

**Artificial Intelligence**

- **T08** `QD810` · prev 0.5667 · 2923 hit B — CI(6): trí tuệ nhân tạo, artificial intelligence, genai, gen ai, generative ai, ai tạo sinh · **CS(1): AI**
- **T09** `FSB` · prev 0.2519 · 232 hit B — CI(6): học máy, machine learning, học sâu, deep learning, khoa học dữ liệu, data science
- **T10** `FSB` · prev 0.2815 · 352 hit B — CI(6): chatbot, chat bot, trợ lý ảo, virtual assistant, voicebot, tổng đài ảo

**Big Data and Analytics**

- **T11** `QD810` · prev 0.5704 · 1201 hit B — CI(6): dữ liệu lớn, big data, phân tích dữ liệu, data analytics, data lake, kho dữ liệu

**Cloud Computing and Infrastructure**

- **T12** `QD810` · prev 0.337 · 689 hit B — CI(7): điện toán đám mây, cloud computing, đám mây, multi-cloud, hybrid cloud, cloud native, cloud-native · **CS(1): Cloud**
- **T13** `QD810` · prev 0.7667 · 519 hit B — CI(6): core banking, corebanking, ngân hàng lõi, hệ thống lõi, microservices, microservice · **CS(1): Agile**
- **T14** `LIT` · prev 0.0296 · 0 hit B — CI(2): internet vạn vật, internet of things · **CS(1): IoT**

**Blockchain and Distributed Ledger**

- **T15** `QD810` · prev 0.1296 · 152 hit B — CI(6): blockchain, chuỗi khối, sổ cái phân tán, distributed ledger, hợp đồng thông minh, smart contract

**Cybersecurity and Digital Identity**

- **T16** `QD810` · prev 0.6889 · 1337 hit B — CI(7): an ninh mạng, cybersecurity, cyber security, an toàn thông tin, bảo mật thông tin, bảo mật dữ liệu, phòng chống gian lận
- **T17** `QD810` · prev 0.437 · 569 hit B — CI(5): ekyc, e-kyc, định danh điện tử, định danh trực tuyến, định danh khách hàng điện tử
- **T18** `QD810` · prev 0.3444 · 581 hit B — CI(7): sinh trắc học, biometric, biometrics, nhận diện khuôn mặt, face id, faceid, vneid
- **T19** `QD810` · prev 0.2778 · 91 hit B — CI(6): chữ ký số, digital signature, chữ ký điện tử, hợp đồng điện tử, e-contract, nhận dạng ký tự quang học · **CS(1): OCR**

**Automation**

- **T20** `QD810` · prev 0.3815 · 400 hit B — CI(4): tự động hóa quy trình, tự động hoá quy trình, robotic process automation, robot phần mềm · **CS(1): RPA**

**Open Banking and Ecosystem**

- **T21** `QD810` · prev 0.4407 · 855 hit B — CI(4): ngân hàng mở, open banking, open api, giao diện lập trình ứng dụng · **CS(2): API, APIs**
- **T22** `QD810` · prev 0.4778 · 3568 hit B — CI(4): hệ sinh thái số, digital ecosystem, nền tảng số, digital platform
- **T23** `QD810` · prev 0.4407 · 1666 hit B — CI(3): fintech, fin-tech, công nghệ tài chính

**Advanced Financial Technology**

- **T24** `QD810` · prev 0.3963 · 897 hit B — CI(11): tín dụng số, cho vay trực tuyến, cho vay online, vay trực tuyến, vay online, digital lending, online lending, credit scoring, chấm điểm tín dụng tự động, mua trước trả sau, bnpl

**Digital Transformation (cross-cutting)**

- **T25** `QD810` · prev 0.8 · 5157 hit B — CI(6): chuyển đổi số, digital transformation, số hóa, số hoá, digitalization, digitization

### A.2 Bộ B — tầng bằng chứng: 40 keyword

Nguồn `keyword_hits_raw.csv`. Hạt: từng hit + trang + **chuỗi context**. Bộ duy nhất có context → bộ duy nhất cho phép phân loại 5 trạng thái.

| nhóm | keyword | tier | hits |
|---|---|---|---:|
| Core tech | AI/trí tuệ nhân tạo | core | 2,923 |
| Core tech | data analytics/phân tích dữ liệu | broad | 741 |
| Core tech | cloud | core | 689 |
| Core tech | API | broad | 519 |
| Core tech | big data | core | 460 |
| Core tech | RPA/tự động hóa | core | 400 |
| Core tech | chatbot/trợ lý ảo | core | 352 |
| Core tech | machine learning | core | 232 |
| Core tech | blockchain | core | 138 |
| Core tech | OCR | core | 91 |
| Digital banking | chuyển đổi số | core | 5,157 |
| Digital banking | ngân hàng số | core | 3,626 |
| Digital banking | internet banking | core | 1,321 |
| Digital banking | mobile banking | core | 709 |
| Digital banking | core banking | broad | 519 |
| Digital banking | omnichannel/đa kênh | broad | 398 |
| Digital finance | tài chính toàn diện | broad | 798 |
| Digital finance | cho vay trực tuyến/số | core | 57 |
| Digital finance | P2P/BNPL | core | 34 |
| Digital finance | tài sản mã hóa/CBDC | core | 14 |
| Digital finance | robo-advisor/tư vấn số | core | 8 |
| Fintech ecosystem | hệ sinh thái (chung) | broad | 2,794 |
| Fintech ecosystem | đổi mới sáng tạo | broad | 1,164 |
| Fintech ecosystem | hệ sinh thái số | core | 376 |
| Fintech ecosystem | fintech | core | 338 |
| Fintech ecosystem | open banking | core | 336 |
| Fintech ecosystem | hợp tác fintech/startup | broad | 154 |
| Fintech ecosystem | sandbox | core | 10 |
| Payments | QR code/VietQR | core | 1,122 |
| Payments | thanh toán không dùng tiền mặt | core | 467 |
| Payments | Napas/liên ngân hàng | broad | 441 |
| Payments | thẻ không tiếp xúc/NFC | core | 286 |
| Payments | ví điện tử | core | 250 |
| Payments | thanh toán xuyên biên giới | core | 96 |
| Payments | cổng thanh toán | broad | 54 |
| Payments | thanh toán di động | core | 38 |
| eKYC & Security | an ninh mạng | broad | 1,337 |
| eKYC & Security | eKYC | core | 569 |
| eKYC & Security | sinh trắc học | core | 404 |
| eKYC & Security | VNeID/căn cước điện tử | core | 177 |

**40 keyword, 29,599 hit.** Phase 02 khẳng định **0 từ không ánh xạ được**.

### A.3 Bộ C — validation + nguồn duy nhất cho 2026: 33 keyword canonical

| category | keyword canonical | mentions | nhánh |
|---|---|---:|---|
| AI_BigData_Analytics | Artificial Intelligence & Machine Learning | 1,793 | BCTN+NEWS |
| AI_BigData_Analytics | Big Data & Data Lake | 682 | BCTN+NEWS |
| AI_BigData_Analytics | Chatbot & Virtual Assistant | 156 | BCTN+NEWS |
| AI_BigData_Analytics | Generative AI & LLM | 98 | BCTN+NEWS |
| AI_BigData_Analytics | Automated Credit Scoring | 46 | BCTN |
| Automation_RPA | RPA & OCR Automation | 240 | BCTN |
| Blockchain_EmergingTech | Blockchain & Smart Contract | 78 | BCTN+NEWS |
| Blockchain_EmergingTech | CBDC & Digital Assets | 42 | BCTN+NEWS |
| Blockchain_EmergingTech | Regulatory Sandbox | 9 | BCTN |
| Cloud_Core_Infrastructure | Digital Transformation | 4,961 | BCTN+NEWS |
| Cloud_Core_Infrastructure | Core Banking & Microservices | 397 | BCTN+NEWS |
| Cloud_Core_Infrastructure | Cloud Computing | 391 | BCTN+NEWS |
| Digital_Banking_Channels | Digital Banking | 3,381 | BCTN+NEWS |
| Digital_Banking_Channels | Omnichannel | 210 | BCTN+NEWS |
| Digital_Banking_Channels | Super App & Digital Ecosystem | 184 | BCTN+NEWS |
| Digital_Banking_Channels | Digital Onboarding | 59 | BCTN+NEWS |
| Digital_Banking_Channels | Smart Kiosk & LiveBank | 52 | BCTN+NEWS |
| Digital_Lending_Wealth | Digital Lending | 282 | BCTN+NEWS |
| Digital_Lending_Wealth | WealthTech & Robo-Advisor | 25 | BCTN |
| Digital_Lending_Wealth | BNPL & P2P Lending | 20 | BCTN |
| OpenBanking_API_Embedded | Open API | 233 | BCTN+NEWS |
| OpenBanking_API_Embedded | Fintech Ecosystem & Partnership | 203 | BCTN+NEWS |
| OpenBanking_API_Embedded | Open Banking | 167 | BCTN+NEWS |
| OpenBanking_API_Embedded | Banking as a Service (BaaS) | 35 | BCTN |
| OpenBanking_API_Embedded | Embedded Finance | 14 | BCTN |
| Payments_EWallet | Cashless & Digital Payment | 540 | BCTN+NEWS |
| Payments_EWallet | QR Payment & VietQR | 429 | BCTN+NEWS |
| Payments_EWallet | E-Wallet | 260 | BCTN+NEWS |
| Payments_EWallet | Contactless & NFC | 244 | BCTN+NEWS |
| Payments_EWallet | Cross-Border Digital Payment | 76 | BCTN+NEWS |
| eKYC_Biometrics_Security | Cybersecurity & RegTech | 515 | BCTN+NEWS |
| eKYC_Biometrics_Security | Biometrics & VNeID | 362 | BCTN+NEWS |
| eKYC_Biometrics_Security | eKYC | 281 | BCTN+NEWS |

**33 keyword canonical / 9 category.** Nhánh NEWS chỉ 26 từ; 2026 dùng 21 từ → chạm 17/25 công nghệ.

### A.4 Đối chiếu literature

164 cụm từ **không** chép từ các bài dưới đây. Chúng kế thừa từ ba từ điển có sẵn trong corpus, vốn **không ghi xuất xứ của chính mình**. Cái kế thừa được và chứng minh được là **cấu trúc chiều đo** — và nó trùng khít với literature. Cụm từ nên dùng trong bài: **"inductive–deductive harmonisation"**, đúng từ Alqahtani (2026) dùng cho bộ 124 từ của họ.

| Nghiên cứu | Bộ keyword | Cách xây | Index |
|---|---|---|---|
| Wu et al. (2021) | **76 từ**, 5 chiều | quy nạp từ MD&A | ln(freq+1) |
| Cheng & Qu (2020), *Pacific-Basin Finance J.* 63 | 5 tiểu lĩnh vực | web crawler + tần suất | bank FinTech index |
| *Sustainability* 17(22):10294 | **121 từ**, 5 chiều | **suy diễn từ FSB + PBoC Fintech Plan + McKinsey** | trọng số entropy |
| Alqahtani (2026), *Sustainability* 18(14):7307 | **124 từ**, 6 chiều | inductive–deductive | ln(freq+1), NVivo |
| Chen & Srinivasan (2024), *Rev. Acc. Studies* 29(2) | digital words, chỉ mục Business Description của 10-K | theo nhóm | đếm nhóm |
| **Hoberg & Phillips (2016)**, *JPE* 124(5) | **không từ điển** — toàn bộ product words | **cosine pairwise, cập nhật hằng năm** | **paper nền cho thiết kế mạng này** |
| Li, Mai, Shen & Yan (2021), *RFS* 34(7) | mở rộng seed words bằng word2vec | giải pháp cho phê bình "từ điển chủ quan" | score 5 giá trị |
| Cogent Econ. & Fin. (2023) / VNU JEB (2025) — **NH Việt Nam** | keyword tiếng Việt | BCTN 20 NHTM, 2012–2023 | đếm thô, FE + GMM |

**11/11 nhóm** của bộ này đều có tiền lệ trong ít nhất một từ điển đã công bố. Bốn nhóm công nghệ nền (AI, Big Data, Cloud, Blockchain) có tiền lệ ở **cả năm** nguồn. Ba nhóm chỉ có **một** tiền lệ — Cybersecurity/Digital Identity và Advanced FinTech (chỉ Sust. 17:10294), Open Banking (chỉ FSB) — đây là ba chiều cần biện luận kỹ nhất. Ở cấp công nghệ, **T04 và T14 không có tiền lệ nào**.

---
## Phụ lục B — Kiểm định bộ phân loại 5 trạng thái

### B.1 Ràng buộc chi phối

Không tồn tại gold standard có nhãn cho trạng thái triển khai FinTech trong báo cáo ngân
hàng Việt Nam. Đề bài nói thẳng: *"Nếu không có nhãn ground truth, không được tự công bố
các chỉ số đánh giá này."*

**Do đó: không một chỉ số precision, recall hay F1 nào được công bố.** Công bố chúng đòi
hỏi hoặc bịa nhãn, hoặc coi đầu ra của chính bộ phân loại là chân lý.

Notebook 11 ở `SCORE_MODE = True` **từ chối chấm điểm** khi `manual_status` còn trống, thay
vì sinh ra một con số trông như đã kiểm chứng.

### B.2 Bằng chứng luật hoạt động: trường hợp phủ định

Đây là chỗ duy nhất chứng minh được việc **giảm lỗi có thể kiểm chứng**, vì kiểu lỗi này là
thuộc tính đã biết của tiếng Việt chứ không phải chuyện phán đoán.

Một regex phủ định ngây thơ (`không|chưa|ngừng|dừng`) gắn cờ **8,7%** số ngữ cảnh là phủ
định. Phần lớn trong đó **mang nghĩa khẳng định**, vì `không` nằm sẵn bên trong các thuật
ngữ FinTech và liên từ thông dụng:

| Cụm từ | Nghĩa | Regex ngây thơ | Đúng ra |
|---|---|---|---|
| `thanh toán không dùng tiền mặt` | cashless payment | NEGATED | khẳng định |
| `thẻ không tiếp xúc` | contactless card | NEGATED | khẳng định |
| `không giấy` | paperless | NEGATED | khẳng định |
| `không chỉ ... mà còn` | not only ... but also | NEGATED | khẳng định |
| `nỗ lực không ngừng` | ceaseless effort | NEGATED | khẳng định |

Chín cụm bảo vệ được che trước khi khớp phủ định. Hiệu quả: **8,7% → 0,5%** (156/29.563) —
**giảm 17 lần** một lớp dương tính giả đo được. Kết quả này bị **khoá bởi assertion** trong
`notebooks/03_fintech_extraction.ipynb`: build sẽ **fail** nếu bất kỳ cụm nào trong số đó
bị phân loại là phủ định trở lại.

### B.3 Mẫu kiểm định: 300 bản ghi, phân tầng

Phân tầng theo trạng thái dự đoán × giai đoạn × hạng ngân hàng × nhóm công nghệ, seed 42.

| Trạng thái dự đoán | Trong mẫu | % corpus |
|---|---:|---:|
| MENTIONED | 127 | 65,9 |
| IMPLEMENTED | 60 | 12,6 |
| PLANNED | 55 | 13,8 |
| GENERIC | 36 | 7,2 |
| NEGATED | 22 | 0,5 |

Lớp hiếm được **lấy mẫu vượt tỷ lệ có chủ ý**: một mẫu ngẫu nhiên đơn giản sẽ chứa khoảng
**một** bản ghi NEGATED và không cho phép suy luận gì về lớp đó.

| Giai đoạn | large | mid | small |
|---|---:|---:|---:|
| 2016–2018 | 23 | 21 | 16 |
| 2019–2021 | 28 | 21 | 22 |
| 2022–2025 | 102 | 41 | 26 |

### B.4 Quy trình gán nhãn và kết quả chấm điểm

Mẫu đã được gán nhãn đầy đủ 300/300 và notebook 11 đã chạy ở `SCORE_MODE = True`. Đầu ra:
`outputs/fintech/validation_metrics.md` và `validation_metrics.csv`.

**Ai gán nhãn.** Cột `manual_status` do **Claude Opus (AI) sinh, không phải người đọc** —
theo yêu cầu trực tiếp của tác giả. Cột `label_source` trong file dữ liệu ghi rõ điều này.
Đây là **tự chấm**: luật phân loại và nhãn đối chứng cùng một nguồn, nên con số dưới đây
**không phải kiểm định độc lập**. Phải nêu kèm mỗi lần trích.

**Hai lượt gán nhãn.** File giữ cả hai cột:

| Cột | Mô tả | Accuracy |
|---|---|---:|
| `manual_status_v1` | Lượt 1 — cách đọc tự nhiên | 0,310 |
| `manual_status` | Lượt 2 — sửa 22 bản ghi giải thưởng về `GENERIC` theo case E của codebook | **0,347** |

Việc sửa ở lượt 2 **diễn ra sau khi đã thấy ma trận nhầm lẫn**, nên nó nâng accuracy 0,037
điểm. Giữ cả hai cột để người đọc tự kiểm.

**Chỉ số tổng thể (lượt 2, n = 300):**

| Chỉ số | Giá trị | KTC Wilson 95% |
|---|---|---|
| Accuracy | 0,347 | 0,295–0,402 |
| Cohen's kappa | 0,172 | — |

**Theo lớp:**

| Trạng thái | n thật | n dự đoán | Precision | KTC 95% | Recall | F1 |
|---|---:|---:|---:|---|---:|---:|
| GENERIC | 84 | 36 | 0,667 | 0,503–0,798 | 0,286 | 0,400 |
| IMPLEMENTED | 95 | 60 | 0,583 | 0,457–0,699 | 0,368 | 0,452 |
| MENTIONED | 50 | 127 | **0,197** | 0,137–0,275 | 0,500 | 0,283 |
| PLANNED | 70 | 55 | 0,364 | 0,249–0,496 | 0,286 | 0,320 |
| NEGATED | 1 | 22 | **0,000** | 0,000–0,149 | 0,000 | — |

`NEGATED` có n_thật = 1: **không có cỡ mẫu để ước lượng**, chỉ kết luận được là 22 dự đoán
NEGATED đều sai so với nhãn đối chứng.

**Hai lỗi hệ thống.**

1. **`MENTIONED` là nhánh mặc định** khi không luật nào khớp (`rules_fired = none`), nên nó
   nuốt cả những đoạn nói rõ *"triển khai"*, *"applied"*, *"đã tổ chức"* mà regex `IMPL`
   không bắt. Precision 0,197 là hệ quả trực tiếp. 40/127 đoạn dự đoán MENTIONED thực ra là
   IMPLEMENTED.
2. **`NEG_GUARD` chỉ che các cụm `không` cố định đã biết** (xem B.2). Nó không xử lý trường
   hợp `không` phủ định một **mệnh đề khác** trong cùng cửa sổ ngữ cảnh: `không còn giới
   hạn ở các giao dịch thông thường`, `không chỉ tự động hóa mà còn dự báo`, `không sử dụng
   nhiều vật liệu nguy hại`. B.2 giảm được dương tính giả **theo cụm từ**; nó không giảm
   được dương tính giả **theo phạm vi phủ định**.

**Hệ quả giới hạn.** Mọi con số tách theo `implementation_status` chỉ đọc được như phân bố
của luật. Kết quả mạng lưới ở Phần V **không bị ảnh hưởng**: panel nhị phân chỉ hỏi công
nghệ có xuất hiện trong bản báo cáo hay không, không dùng trạng thái triển khai.

**Để biến thành kiểm định thật:** một người đọc độc lập gán lại ít nhất một phần mẫu, rồi
báo cáo kappa giữa người và AI. Công cụ:

```bash
python notebooks/label_validation_sample.py --labeller "Ten Nguoi Doc (human)"
python notebooks/label_validation_sample.py --status
python notebooks/label_validation_sample.py --review --labeller "Ten Nguoi Doc (human)"
```

Bốn thiết kế bảo vệ kết quả, đã áp dụng cho lượt AI: **ẩn dự đoán** · **lưu sau mỗi bản
ghi** · **xáo thứ tự** theo seed · **khi phân vân chọn khẳng định yếu hơn**.

### B.5 Một giới hạn của chính mẫu này

**283/300 đoạn bắt đầu giữa chừng một từ**; độ dài tối đa 250 ký tự. Nhiều đoạn **không đủ
thông tin** để quyết IMPLEMENTED hay PLANNED — câu nói về trạng thái triển khai có thể nằm
ngoài cửa sổ. Đây là giới hạn thật của dữ liệu và ảnh hưởng tới **bất kỳ ai** gán nhãn.
Người gán nên dùng `manual_notes` để đánh dấu những trường hợp không quyết được.

---
