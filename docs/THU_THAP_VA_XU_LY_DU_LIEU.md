# Thu thập và xử lý dữ liệu

Tài liệu này trả lời ba câu hỏi: dữ liệu của đề tài lấy từ đâu, dùng công cụ gì để lấy, và
được xử lý ra sao để thành mạng lưới tương đồng FinTech giữa 27 ngân hàng Việt Nam, 2016–2025.

## 1. Tóm tắt

Đề tài dùng hai nhóm dữ liệu có vai trò khác nhau:

| Nhóm | Nội dung | Cách lấy | Vai trò |
|---|---|---|---|
| **Báo cáo ngân hàng** | 268 báo cáo thường niên, 2016–2025 | Tải PDF có sẵn, trích chữ và đếm từ khóa | **Dựng mạng lưới** 2016–2025 |
| **Dữ liệu web** | Tin tức, thông cáo, tin tuyển dụng | Cào tự động | **Mục phụ**: tin tức 2026 được phân tích riêng; còn lại để đối chiếu |

Báo cáo năm 2026 chưa phát hành, nên **kết quả chính dừng ở 2025**. Tin tức 2026 là công cụ đo khác,
được để ở phụ lục riêng và không trộn vào chuỗi 2016–2025.

```
KẾT QUẢ CHÍNH, 2016–2025
PDF báo cáo ──► trích chữ / OCR ──► đếm từ khóa ──► bảng ngân hàng × năm × công nghệ
                                                    ──► độ tương đồng ──► mạng lưới

MỤC PHỤ
Google News 2026 ──► đếm từ khóa ──► phân tích riêng (notebook 09b)
Tin tuyển dụng, báo chí ──► làm sạch ──► đối chiếu
```

## 2. Dữ liệu lấy từ đâu

| File trong `Data/` | Quy mô | Nguồn | Code thu thập |
|---|---|---|---|
| `bctt_vn_27banks_fintech_keywords_2016_2025.xlsx` | 27 ngân hàng × 10 năm × 25 công nghệ | PDF báo cáo, chủ yếu từ Vietstock | Chưa tìm thấy; phần đếm đã viết lại ở notebook 00 |
| `keyword_hits_raw.csv` | 29.599 lần khớp từ khóa, kèm số trang và đoạn văn | PDF báo cáo | Chưa tìm thấy |
| `annual_report_replacements/` | 10 báo cáo thường niên 2024–2025 | PDF từ Vietstock | Notebook 00 |
| `fintech_raw_dataset.xlsx` | 2.170 tài liệu | 225 báo cáo (bộ dữ liệu Zenodo, record 20949551) và 1.945 tin Google News | Chưa tìm thấy |
| `fintech_banks_raw_2016_2026.csv` | 2.189 dòng tin | Google News RSS 2.032, RSS báo Việt Nam 157 | Chưa tìm thấy |
| `press_signals.csv` | 1.072 tin | Google News RSS 1.067, RSS báo Việt Nam 5 | `bank_job_scraper` |
| `jobs_cleaned.csv` | 592 tin tuyển dụng | Wayback Machine 486, trang tuyển dụng 106 | `bank_job_scraper` |
| `wayback_probe.csv` | 26 tên miền | Wayback Machine | `bank_job_scraper` |
| `fintech_keyword_report.csv` | 1.193 dòng | Tổng hợp từ tin tuyển dụng và báo chí | `bank_job_scraper` |
| `master_financial_statements_.../` | 27 file | Báo cáo tài chính đã chuẩn hóa | Chưa tìm thấy |

`bank_job_scraper` là công cụ cào riêng của nhóm, nằm ngoài thư mục đề tài, tại repo
<https://github.com/Wiliwilyhoo/Data-Dig->. "Chưa tìm thấy" nghĩa là dữ liệu có sẵn nhưng code tạo
ra nó không có trong dự án (xem mục 7).

## 3. Công cụ cào dữ liệu web

Mục này mô tả `bank_job_scraper`, viết bằng Python.

### 3.1. Thư viện

| Việc | Thư viện |
|---|---|
| Tải trang web | `curl_cffi` (gửi yêu cầu giống trình duyệt Chrome), dự phòng `httpx` |
| Trang cần trình duyệt thật | `seleniumbase`, không bật mặc định |
| Đọc HTML và RSS | `beautifulsoup4`, `lxml`, `xml.etree` |
| Lưu dữ liệu thô | SQLite |
| Làm sạch và xuất file | `pandas`, `pyarrow`, `openpyxl` |
| Cấu hình ngân hàng, từ khóa | `PyYAML` |

### 3.2. Ba kênh thu thập

**Tin báo chí** (`collectors/press.py`). Với mỗi cặp ngân hàng và năm, công cụ gửi truy vấn tới
Google News RSS, giới hạn đúng năm đó bằng `after:` và `before:`. Ví dụ:

```
"Techcombank" fintech OR "ngân hàng số" hợp tác OR triển khai after:2020-01-01 before:2021-01-01
```

Ngoài ra công cụ đọc RSS của 9 chuyên mục báo Việt Nam như CafeF, VnExpress, Tuổi Trẻ. Chỉ **tiêu đề và
đoạn tóm tắt** được lưu, không có toàn văn bài báo.

**Tin tuyển dụng đang đăng** (`collectors/live_boards.py`). Nguồn gồm UBank, VietnamWorks (qua API),
CareerViet, TopCV, ITviec và cổng tuyển dụng của ngân hàng.

**Tin tuyển dụng cũ** (`collectors/wayback.py`). Tin cũ đã bị gỡ khỏi web nên được lấy từ Wayback
Machine: tra chỉ mục CDX để biết có bản lưu nào, rồi tải HTML của bản lưu đó.

### 3.3. Khi trang web chặn hoặc lỗi

- Thứ tự thử: tải trực tiếp → bản lưu trên Wayback → trình duyệt thật (chỉ khi người dùng bật).
- Mỗi tên miền chỉ nhận một yêu cầu tại một thời điểm, có nghỉ giữa các lần.
- Lỗi tạm thời (429, 5xx) được thử lại với thời gian chờ tăng dần. Khi tải từ Wayback, công cụ dừng
  sau 3 lần 429 liên tiếp.
- Công cụ không tự giải CAPTCHA, không đổi IP và không tắt kiểm tra chứng chỉ bảo mật.
- Mọi trang tải về được lưu nguyên trạng vào SQLite, nên có thể dừng, chạy tiếp, hoặc xử lý lại mà
  không phải cào lại.

Code **không tự kiểm tra `robots.txt`**. Trước khi cào lại hoặc công bố dữ liệu, cần xem điều khoản
của từng trang.

### 3.4. Lệnh chạy

```bash
python run_scrape.py live  --sources ubank,vietnamworks,topcv,careerviet,itviec,bank_portals
python run_scrape.py press --from-year 2016 --to-year 2026
python run_scrape.py probe --from-year 2016 --to-year 2026
python run_scrape.py wayback --from-year 2016 --to-year 2026 --max-pages 500
python run_process.py --min-year 2016 --max-year 2026      # làm sạch, không cần mạng
```

## 4. Làm sạch dữ liệu web

`run_process.py` đọc kho thô và thực hiện các bước sau:

1. **Tách nội dung.** Lấy tiêu đề, công ty, địa điểm, mô tả. Ưu tiên dữ liệu có cấu trúc (JSON-LD),
   sau đó mới đọc từ HTML.
2. **Xác định ngày đăng.** Ưu tiên ngày do nguồn công bố. Nếu thiếu thì ước lượng từ "3 ngày trước",
   hạn nộp trừ 30 ngày, hoặc ngày Wayback lưu trang. Cột `date_source` ghi rõ cách xác định.
3. **Nhận diện ngân hàng.** So tên miền, tên công ty và bí danh. Loại công ty con và bên tuyển dụng
   trung gian.
4. **Lọc nội dung.** Tin tuyển dụng: chỉ giữ vị trí IT và vận hành. Tin báo chí: chỉ giữ bài có dấu
   hiệu tuyển dụng hoặc có từ khóa FinTech.
5. **Gắn nhãn FinTech.** So với từ điển 11 nhóm và danh sách nhà cung cấp. Từ dễ nhầm như "cake",
   "momo" chỉ được tính khi có ngữ cảnh tài chính.
6. **Loại trùng.** Trong cùng ngân hàng và năm, gộp hai tin nếu nội dung giống từ 80%, hoặc cùng tiêu
   đề và giống từ 65% (hệ số Jaccard trên cụm 3 từ), hoặc cùng tiêu đề và phần lớn nội dung nằm trong
   nhau.

Số lượng qua từng bước ở lần chạy tạo ra dữ liệu của đề tài:

| | Tin tuyển dụng | Tin báo chí |
|---|---:|---:|
| Trang thô đã đọc | 8.679 | 6.675 |
| Còn lại sau khi lọc | 870 | 1.084 |
| **Sau khi loại trùng** | **592** | **1.072** |

Phần lớn tin tuyển dụng bị loại (7.154) là vì không thuộc IT hay vận hành.

## 5. Xử lý báo cáo PDF

Đây là nguồn chính của đề tài. File dữ liệu cho biết kết quả của bước này:

| Chỉ số | Giá trị |
|---|---:|
| Báo cáo thu được | 268 / 270 (thiếu VBB 2016 và PGB 2017) |
| Nguồn | Vietstock 265, website Sacombank 2, SeABank 1 |
| Đọc chữ trực tiếp từ PDF | 198 |
| PDF dạng ảnh, phải nhận dạng chữ (OCR) | 70 |
| Tổng số trang | 27.581 |
| Tổng số từ | 13.903.298 |

Từ khóa được đếm theo từ điển 25 công nghệ, gồm tiếng Việt, tiếng Anh và viết tắt. Từ viết tắt như
"AI", "API" được so khớp phân biệt hoa thường để tránh đếm nhầm. Kết quả có hai dạng:

- **Số lần nhắc** cho mỗi ngân hàng, năm, công nghệ: phủ đủ 270 ô, dùng cho mạng chính.
- **Đoạn văn quanh từ khóa** kèm số trang: chỉ phủ 199/270 ô, dùng để đoán trạng thái triển khai.

Phần mềm trích chữ và OCR của bộ dữ liệu gốc không được ghi lại.

### 5.1. Mười báo cáo được thay

Bộ dữ liệu gốc dùng báo cáo phát triển bền vững cho 10 ô: VCB, BID, CTG năm 2024 và VCB, BID, CTG, TCB, VPB,
ACB, MSB năm 2025. Loại này ngắn hơn và chỉ nhắc công nghệ khi liên quan tới môi trường, xã hội, quản trị,
nên đã được thay bằng báo cáo thường niên tải từ Vietstock.

Notebook 00 đếm từ khóa cho 10 báo cáo này:

1. Đọc chữ từ PDF bằng PyMuPDF, chuẩn hóa Unicode.
2. Khớp nguyên từ theo từ điển 25 công nghệ. Từ dài được ưu tiên để không đếm hai lần.
3. Kiểm tra trên 30 báo cáo đã có số liệu, không dùng để chỉnh cách đếm: trùng 99,7% ô về có/không nhắc tới,
   98,3% ô về đúng số lần.

File gốc trong `Data/` không bị sửa. Số mới nằm ở `Data/annual_report_replacements/`. PDF không nằm trong
repo: notebook 00 dùng thư mục `Seminar/BaoCaoThuongNien_BoSung/` nếu có, nếu không thì tự tải về `downloads/`.

Đoạn văn quanh từ khóa cũng theo quy tắc này: ô nào có đoạn trích từ báo cáo thường niên thì chỉ dùng các đoạn đó.
Năm ô chỉ có đoạn trích từ báo cáo bền vững: BID 2023, MBB 2024, SHB 2024, TPB 2024, STB 2025. Số lần nhắc của năm ô
này vẫn lấy từ báo cáo thường niên.

## 6. Từ dữ liệu thô đến mạng lưới

Phần này chạy bằng các notebook trong `notebooks/`, theo thứ tự.

**Notebook 01: kiểm tra dữ liệu.** Xếp loại từng ô ngân hàng × năm. Quan trọng nhất là phân biệt
"không có báo cáo" với "đã đọc báo cáo và không thấy từ khóa nào".

| Trạng thái | Số ô |
|---|---:|
| Có từ khóa FinTech | 264 |
| Đọc được, không có từ khóa | 2 |
| Đọc được nhưng quá ngắn, chất lượng kém | 2 |
| Không có báo cáo | 2 |
| Chỉ có tin tức (năm 2026, không vào bảng chính) | 27 |

**Notebook 02: thống nhất từ điển.** Ba nguồn dùng ba bộ từ khóa khác nhau, được quy về cùng 25 công
nghệ thuộc 11 nhóm.

**Notebook 03: phân loại đoạn văn.** Chuẩn hóa Unicode, sửa lỗi OCR thường gặp và bỏ 28 dòng trùng,
còn 23.792 đoạn. Mỗi đoạn được gán một nhãn theo luật từ khóa:

| Nhãn | Dấu hiệu | Số đoạn |
|---|---|---:|
| Đã triển khai | "đã triển khai", "chính thức ra mắt" | 3.174 |
| Dự kiến | "sẽ", "kế hoạch", "lộ trình" | 3.513 |
| Nói chung | giải thưởng, mục lục, bối cảnh ngành | 1.650 |
| Phủ định | "chưa triển khai", "ngừng cung cấp" | 141 |
| Chỉ nhắc tới | không khớp luật nào | 15.311 |

Các cụm như "thanh toán **không** dùng tiền mặt" được loại trước để không bị hiểu nhầm là phủ định.

**Notebook 04: dựng bảng dữ liệu.** Kết quả là 27 ngân hàng × 10 năm × 25 công nghệ = 6.750 dòng. Mỗi
ô nhận một trong ba giá trị:

- `1`: có nhắc tới công nghệ (3.196 ô).
- `0`: đã đọc tài liệu và không thấy nhắc (3.504 ô).
- Trống: không có dữ liệu để kết luận (50 ô). **Không bao giờ được thay bằng 0.**

Tin tức 2026 (1.073 tin Google News trong `fintech_raw_dataset.xlsx`) được ghi ra file riêng
`outputs/news_2026/news_panel_2026.csv`. Tin tức chỉ phủ 17/25 công nghệ, 8 công nghệ còn lại để
trống.

**Notebook 05–06: đo độ tương đồng và dựng mạng.** Hai ngân hàng càng nhắc tới nhiều công nghệ chung
thì cạnh nối càng mạnh, đo bằng hệ số Jaccard:

```
J(A, B) = số công nghệ cả hai cùng nhắc / số công nghệ ít nhất một bên nhắc
```

Dùng có/không thay vì số lần nhắc vì báo cáo dài thì đếm được nhiều hơn: tương quan giữa số lần nhắc
và độ dài báo cáo là 0,75.

**Notebook 09b (mục phụ)**: phân tích riêng tin tức 2026.

**Notebook 07–14**: phân tích mạng, xu hướng theo thời gian, kiểm định, vẽ hình và dashboard. Chi tiết ở
[`methodology.md`](methodology.md), kết quả ở [`PROJECT_REPORT.md`](PROJECT_REPORT.md).

Tin tuyển dụng và `press_signals.csv` **không** tham gia dựng mạng, chỉ có trong sổ nguồn của
dashboard. Mạng "dùng chung nhà cung cấp" đã được cân nhắc nhưng không dựng, vì chỉ 30/592 tin tuyển
dụng nêu tên nhà cung cấp.

**Xem lại nguồn của từng con số.** Mở `outputs/dashboard/bank_explorer_standalone.html`, chọn ngân hàng
và năm để thấy báo cáo gốc, link nguồn và đoạn trích kèm số trang (có ở 199/268 báo cáo).

## 7. Giới hạn cần nêu khi trình bày

1. **Chưa tái lập được bước trích PDF và một phần tin tức.** Từ `Data/` trở đi chạy lại được toàn bộ,
   còn code tạo ra các file "Chưa tìm thấy" ở mục 2 thì chưa có. Đường dẫn trong dữ liệu cho thấy
   chúng được tạo trên máy khác.
2. **Dữ liệu đo việc công bố, không đo việc triển khai.** Ngân hàng viết báo cáo kỹ hơn sẽ có vẻ nhiều
   công nghệ hơn.
3. **Kết quả chính dừng ở 2025.** Tin tức 2026 không thay được báo cáo: mỗi tin chỉ dài trung bình
   36,5 từ, trong khi mỗi báo cáo dài khoảng 52.000 từ.
4. **Nhãn trạng thái triển khai chưa đáng tin.** Độ chính xác 0,363 trên 256 mẫu còn trong ngữ liệu
   (0,474 nếu chỉ xét các câu có luật khớp), và nhãn đối chiếu do AI gán, chưa có người kiểm tra.
   Điểm yếu thật là độ phủ: luật không nổ trên 64% ngữ liệu. Mạng chính không dùng nhãn này.
5. **Tin tuyển dụng lệch về các năm gần đây.** Giai đoạn 2016–2018 chỉ có 3 tin, riêng 2026 có 236.
   Không nên dùng để kết luận xu hướng theo thời gian.
6. **70 báo cáo qua OCR** có thể bị sót từ khóa do nhận dạng sai.
7. **10 báo cáo được đếm bằng công cụ viết lại** (mục 5.1), không phải công cụ gốc. Hai công cụ khớp nhau gần như
   hoàn toàn trên báo cáo có sẵn chữ, chưa thử được trên bản OCR.
8. **Từ điển có chỗ đếm nhầm.** Khẩu hiệu "Ngân hàng số 1" bị tính là "ngân hàng số", rõ nhất ở VCB 2022 (85/105
   lần). Mạng chính ít bị ảnh hưởng vì chỉ xét có hay không nhắc tới.
