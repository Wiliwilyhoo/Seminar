# Từ PDF đến kết luận: quy trình, dashboard và diễn giải nghiệp vụ

**Dự án:** Mạng tương đồng công bố FinTech của 27 NHTM Việt Nam, 2016–2025
**Tài liệu này dành cho:** người vận hành pipeline và người đọc kết quả để ra quyết định — không
giả định bạn đã đọc code.
**Tài liệu kỹ thuật đi kèm:** [`PROJECT_REPORT.md`](PROJECT_REPORT.md) (kiến trúc và phát hiện),
[`data_dictionary.md`](data_dictionary.md) (từng cột của từng file).

---

## Điều quan trọng nhất, nói ngay từ đầu

Nghiên cứu này đo **ngân hàng *nói* gì trong báo cáo thường niên**, không đo ngân hàng *làm* gì.

Đây không phải lời rào đón khiêm tốn. Nó là ranh giới quyết định mọi câu bạn được phép rút ra.
Một ngân hàng triển khai eKYC xuất sắc nhưng không viết vào báo cáo sẽ hiện ra là 0. Một ngân
hàng viết ba trang về blockchain mà không chạy gì cũng hiện ra là 1. Dữ liệu không phân biệt
được hai trường hợp đó, và không có phép xử lý nào sửa được điều này.

Vì vậy, **kết luận hợp lệ** có dạng: *"ngôn ngữ công bố FinTech của các ngân hàng Việt Nam đang
hội tụ"*. **Kết luận không hợp lệ**: *"các ngân hàng Việt Nam đang áp dụng cùng một bộ công nghệ"*.

---

# PHẦN A — PHÂN TÍCH NGHIỆP VỤ

## A1. Kết quả trung tâm: tăng trưởng thật, nhưng hội tụ là ảo giác

Nhìn thô, dữ liệu kể một câu chuyện rất hấp dẫn: độ tương đồng công bố trung bình giữa các cặp
ngân hàng **tăng 82%**, từ 0,3142 (2016) lên 0,5722 (2024). Đọc theo kiểu thông thường, ta sẽ
kết luận ngành ngân hàng Việt Nam đang hội tụ về một mô hình số hoá chung.

**Kết luận đó sai.** Và chỗ nó sai chính là giá trị lớn nhất của nghiên cứu này.

Lý do nằm ở cơ học của chỉ số Jaccard. Khi hai ngân hàng mỗi bên nhắc 5 trên 25 công nghệ, khả
năng trùng nhau rất thấp. Khi mỗi bên nhắc 17 trên 25, họ **buộc phải** trùng nhau nhiều — không
cần có chiến lược giống nhau, chỉ cần cả hai đều viết nhiều hơn. Mà bề rộng công bố trung bình
đã tăng **gấp hơn ba lần**:

| Năm | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Số công nghệ TB/ngân hàng | 5,31 | 7,38 | 8,59 | 10,89 | 11,85 | 14,15 | 13,26 | 14,74 | **16,78** | 15,89 |

Để tách "hội tụ thật" khỏi "hệ quả số học của việc viết dài hơn", pipeline dựng **null model
curveball**: xáo ngẫu nhiên ma trận ngân hàng × công nghệ **giữ nguyên cả hai biên** — mỗi ngân
hàng vẫn nhắc đúng số công nghệ như thật, mỗi công nghệ vẫn được đúng số ngân hàng nhắc. Chỉ
*ai ghép với ai* là ngẫu nhiên. 200 hoán vị mỗi năm.

Kết quả, và đây là con số đáng giá nhất trong toàn bộ dự án:

> **9 trên 10 năm, độ tương đồng quan sát được nằm gọn trong khoảng 95% của null.**
> Năm duy nhất vượt ngưỡng là **2019** (z = +3,35).
> Phần "vượt trội so với ngẫu nhiên" không những không tăng mà còn **giảm**
> (Kendall tau = −0,644, p = 0,0091), và chưa năm nào vượt quá **0,006** về trị tuyệt đối.

Dịch sang ngôn ngữ nghiệp vụ: **toàn bộ mức tăng 82% được giải thích bằng việc các ngân hàng
viết nhiều hơn về FinTech, chứ không phải viết giống nhau hơn.** Cấu trúc tương đồng thật — sau
khi trừ đi hiệu ứng khối lượng — gần như bằng không, và đang thu hẹp.

### Vì sao phát hiện này đáng tiền

Hầu hết nghiên cứu cùng chủ đề dừng ở con số 82% và công bố "bằng chứng hội tụ số hoá". Nghiên
cứu này chạy thêm một bước và cho thấy con số đó **không mang thông tin về chiến lược**. Nếu bạn
dùng kết quả để tư vấn, đây là khác biệt giữa một khuyến nghị đúng và một khuyến nghị dựa trên
artefact đo lường.

## A2. Ba công cụ độc lập, cùng một kết luận

Phase 13 kiểm tra lại bằng hai phương pháp **không dùng từ điển** — để loại trừ khả năng kết
luận chỉ là sản phẩm của cách chọn 25 công nghệ:

| Mô hình | Cách đo | Xu hướng thô | So với null |
|---|---|---|---|
| **M1 Jaccard** | trùng lặp trên trục 25 công nghệ | tăng (tau 0,689, p 0,005) | **1/10 năm** khác null |
| **M2 TF-IDF cosine** | tương đồng toàn văn, không từ điển | **phẳng** (p 0,484) | 10/10 năm **dưới** null |
| **M3 NMF topic** | 12 chủ đề tự rút từ văn bản | tăng (tau 0,556; p 0,029) | 10/10 năm **dưới** null |

Ba công cụ dùng ba giả định khác nhau, và **cả ba đều không tìm thấy hội tụ vượt ngẫu nhiên**.
Đáng chú ý nhất là M2: khi đo toàn văn thay vì đếm từ khoá, xu hướng tăng **biến mất hoàn toàn**.

Phân tích confound độ dài giải thích vì sao:

| Mô hình | Tương quan với độ dài văn bản |
|---|---:|
| M1 Jaccard | **+0,84** |
| M3 NMF | +0,68 |
| M2 TF-IDF | −0,14 |

M1 — chỉ số của dòng nghiên cứu chính thống — gần như là một **thước đo độ dài báo cáo trá hình**.
Đây là cảnh báo phương pháp luận có giá trị vượt ra ngoài phạm vi đề tài này.

## A3. Mạng không phân mảnh thành cụm chiến lược

| Năm | Mật độ | Modularity | Số cộng đồng |
|---|---:|---:|---:|
| 2016 | 0,868 | 0,0487 | 4 |
| 2021 | **1,000** | 0,0298 | 2 |
| 2024 | **1,000** | **0,0180** | 2 |
| 2025 | 1,000 | 0,0216 | 2 |

Từ 2021, mạng ở ngưỡng Jaccard thô là **đồ thị đầy đủ** — mọi ngân hàng kết nối với mọi ngân
hàng. Modularity rơi xuống khoảng 0,02, tức gần như **không có cấu trúc cụm**. Không tồn tại "nhóm
ngân hàng số" tách khỏi "nhóm truyền thống" trong ngôn ngữ công bố.

Tính bền của cộng đồng qua các năm chỉ ở mức Jaccard thành viên trung bình 0,55 (từ 0,06 đến 1,00), nghĩa là ngay cả hai
cụm còn lại cũng **không ổn định** — chúng tái tổ hợp mỗi năm, đúng kiểu người ta kỳ vọng ở
phân hoạch ngẫu nhiên chứ không phải ở liên minh chiến lược.

Chính vì mạng thô bão hoà, pipeline chuyển sang **ngưỡng suy từ null** (xem A5). Nhưng ngay cả
khi đó, hai cụm 2025 cũng không khớp với bất kỳ phân nhóm nào mà thị trường thường dùng:

- **Cụm 0** (11 NH): ABB, BAB, BID, NAB, OCB, PGB, SGB, TPB, VAB, VBB, VCB
- **Cụm 1** (16 NH): ACB, BVB, CTG, EIB, HDB, KLB, LPB, MBB, MSB, NVB, SHB, SSB, STB, TCB, VIB, VPB

BID và VCB, hai ngân hàng lớn có vốn nhà nước, nằm cùng cụm với SGB và PGB là những ngân
hàng nhỏ, trong khi CTG lại ở cụm kia. Cụm này **không phải** nhóm chiến lược; nó là nhóm "văn phong
báo cáo giống nhau".

## A4. Bề rộng công bố của từng ngân hàng

| Ngân hàng | 2017 | 2025 | Tăng |
|---|---:|---:|---:|
| MBB | 3 | 19 | **+16** |
| SSB | 7 | 22 | +15 |
| SHB | 4 | 19 | +15 |
| TCB | 10 | 24 | +14 |
| EIB | 7 | 20 | +13 |

**Chưa đủ căn cứ để gọi đây là "bắt kịp".** Nhìn bảng thì các ngân hàng tăng mạnh đều xuất phát
thấp, nhưng khi kiểm tra trên cả 27 ngân hàng:

- Điểm xuất phát và mức tăng không có liên hệ có ý nghĩa, dù tính từ 2016 (Spearman −0,11; p = 0,59)
  hay từ 2017 (−0,34; p = 0,09).
- Một phần liên hệ đó là số học: ai bắt đầu thấp thì còn nhiều chỗ để tăng.
- Khoảng cách giữa các ngân hàng **rộng ra**, không hẹp lại: độ lệch chuẩn tăng từ 2,8 công nghệ
  (2016) lên 5,1 (2025).

**Mức giảm 2024 → 2025 chưa đủ để kết luận ngành chững lại.** Trung bình giảm từ 16,8 xuống 15,9
công nghệ trên 27 ngân hàng, đều đo bằng báo cáo thường niên, và không có ý nghĩa thống kê (Wilcoxon,
p = 0,13). Giảm nhiều nhất là BID và OCB (−6), TPB và VAB (−5); tăng nhiều nhất là BVB (+7).

> Bản trước ghi TCB, MSB và VPB giảm mạnh năm 2025. Mức giảm đó chủ yếu do dùng báo cáo phát triển bền
> vững. Theo báo cáo thường niên: TCB 24 → 24, VPB 22 → 23, MSB 24 → 21.

Cuối bảng 2025 là **SGB 6, TPB 7, VAB 7**. TPB từng đạt 14/25 năm 2019 rồi giảm xuống 7, dù hai năm
gần nhất đều là báo cáo thường niên với độ dài gần bằng nhau. Dữ liệu không cho biết vì sao. Có thể
mở TPB trong dashboard để đối chiếu từng năm.

## A5. Ngưỡng tự động: một kết quả phụ có giá trị riêng

Thay vì cắt cạnh mạng ở một ngưỡng cố định (thông lệ là p75), pipeline lấy **phân vị 95 của
chính phân phối null năm đó**:

| Năm | 2016 | 2018 | 2020 | 2022 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|
| Ngưỡng suy ra | 0,636 | 0,625 | 0,667 | 0,739 | **0,870** | 0,833 |

Ngưỡng **tăng từ 0,636 lên 0,870**. Ý nghĩa nghiệp vụ: mức Jaccard 0,64 vốn là "giống bất thường"
năm 2016 thì đến 2024 chỉ còn là mức trung bình. **Một ngưỡng đóng băng là hai phép kiểm định
khác nhau ở hai đầu chuỗi thời gian** — và đó chính là lỗi mà phần lớn nghiên cứu mạng theo
chuỗi thời gian mắc phải mà không nhận ra.

## A6. Vòng đời công nghệ: nhìn từ tỷ lệ công bố

Tỷ lệ ngân hàng nhắc tới mỗi công nghệ (%), các mốc đáng chú ý:

| Công nghệ | 2016 | 2020 | 2025 | Diễn giải |
|---|---:|---:|---:|---|
| T25 Chuyển đổi số | 35 | 93 | **100** | bão hoà tuyệt đối — mất hết sức phân biệt |
| T01 Ngân hàng số | 62 | 96 | 96 | bão hoà |
| T16 An ninh mạng | 54 | 56 | **96** | tăng muộn, mạnh |
| T08 AI / GenAI | 4 | 59 | **89** | tăng dốc nhất |
| T22 Hệ sinh thái số | 0 | 56 | 93 | từ 0 lên gần bão hoà |
| T11 Dữ liệu lớn | 23 | 48 | 81 | tăng đều |
| T21 Ngân hàng mở / API | 8 | 59 | 67 | tăng, cao nhất 70 năm 2024 |
| T17 eKYC | 0 | **74** | 63 | **bùng nổ 2020 rồi giảm** |
| T02 Internet Banking | 85 | 70 | **63** | **suy giảm** — thuật ngữ cũ đi |
| T15 Blockchain | 0 | 11 | **22** | cao nhất 30 năm 2024, vẫn thấp |
| T14 IoT | 0 | 0 | **0** | gần như không có mặt |

Ba mẫu hình đáng để ý:

1. **T17 eKYC bùng nổ năm 2020 (0 → 74%) rồi giảm còn 63%.** Cú nhảy trùng khớp với quy định cho
   phép eKYC và với COVID. Việc giảm sau đó gần như chắc chắn là **chuyển từ "tin mới" sang "hạ
   tầng mặc định"** — khi một công nghệ thành bình thường, người ta thôi viết về nó. Đây là bằng
   chứng trực tiếp cho thấy công bố đo *sự chú ý*, không đo *sự tồn tại*.

2. **T02 Internet Banking suy giảm 85% → 63%.** Công nghệ không biến mất; **từ ngữ** biến mất,
   bị "ngân hàng số" nuốt. Cảnh báo cho mọi nghiên cứu dựa trên từ điển cố định.

3. **Blockchain và IoT chưa từng cất cánh** (22% và 0%). Trái ngược hoàn toàn với mức độ phủ sóng
   truyền thông của hai công nghệ này trong cùng giai đoạn. Ngân hàng Việt Nam **không** cam kết
   công khai với blockchain, dù có rất nhiều hội thảo về nó.

## A7. Tầm nhìn — ba điều dữ liệu này gợi ý cho 2027+

**1. Trần công bố đã chạm, nên chỉ số bề rộng sắp hết tác dụng.** Năm 2025 đã có ngân hàng đạt
24/25, và T25 ở 100%. Khi mọi ngân hàng nhắc mọi công nghệ, Jaccard trên trục công nghệ sẽ bằng
1,0 với mọi cặp và **không còn đo được gì**. Nghiên cứu tiếp theo phải chuyển từ *có nhắc không*
sang *nhắc sâu đến đâu* — độ dài đoạn, vị trí trong báo cáo, có số liệu kèm theo không.

**2. Ranh giới mới sẽ nằm ở tầng triển khai, không ở tầng nhắc tới.** Mạng B (implementation)
thưa hơn hẳn mạng A: mật độ 0,58 so với 1,00 năm 2023, và ở ngưỡng suy từ null thì **4/10 năm
có 0 cạnh**. Chỗ các ngân hàng còn thực sự khác nhau là ở chỗ họ dám tuyên bố *đã làm xong* cái
gì. Đó mới là nơi đáng đo tiếp.

**3. Không nên vá năm thiếu báo cáo bằng tin tức.** Báo cáo 2026 chưa phát hành. Thử đo năm này
bằng tin tức thì bề rộng chỉ còn **4,11** công nghệ, so với 15,89 trong báo cáo 2025 — không phải
vì ngân hàng thoái lui mà vì **đổi công cụ đo**. Dashboard theo dõi liên tục nào cũng gặp vấn đề
này trước mùa báo cáo. Cách xử lý ở đây: kết quả chính dừng ở 2025, tin tức 2026 để ở phụ lục
riêng (`outputs/news_2026/`).

## A8. Điều bạn phải nói kèm khi trình bày kết quả

| Giới hạn | Mức ràng buộc |
|---|---|
| Đo công bố, không đo vận hành | **Cao nhất** — chi phối mọi diễn giải |
| Độ chính xác bộ phân loại trạng thái: **0,363**, nhãn do **AI sinh, không phải người** | **Cao** |
| Kết quả dừng ở 2025; tin tức 2026 chỉ là phụ lục, không so sánh được | Trung bình, đã tách riêng |
| Chỉ kiểm soát hai biên; quy mô/sở hữu/nhà cung cấp vẫn lọt | Trung bình |
| 70 tài liệu qua OCR, chất lượng trích xuất thấp hơn | Trung bình |
| 10 báo cáo 2024–2025 được đếm bằng bộ đếm viết lại, không phải công cụ gốc | Thấp — khớp 99,7% về có/không trên 30 báo cáo thử |

Về con số 0,363: nó **không làm hỏng** các phát hiện F1–F7, vì mạng được dựng trên panel nhị phân
*có nhắc / không nhắc*, hoàn toàn không dùng `implementation_status`. Nhưng nó có nghĩa là mọi
câu nói về *trạng thái triển khai* đều phải kèm cảnh báo. Hai chế độ hỏng đã truy được tới code:
`MENTIONED` là nhánh mặc định nên precision chỉ 0,196 (36/102 dự đoán thực ra là `IMPLEMENTED`),
và `NEGATED` precision 0,000 vì bộ chắn phủ định không bắt được `không` phủ định một mệnh đề
khác.

**Nếu bị hỏi "0,363 thì bộ phân loại có dùng được không?", trả lời bằng việc tách con số ra.**
`MENTIONED` không phải một lớp — nó đúng bằng nhánh *không luật nào khớp* (15.314/15.314 bản ghi,
kiểm chứng bằng assertion trong notebook 11). Chấm nó như một lớp là trộn quyết định với việc từ
chối quyết định. Khi chỉ xét 154 bản ghi mà bộ luật thực sự ra quyết định: accuracy **0,474**,
kappa **0,294**. Và trong 102 bản không luật nào khớp, **59 bản thực sự có trạng thái** (36
IMPLEMENTED, 23 PLANNED). Kết luận đúng là: **bộ luật hỏng ở độ phủ, không hỏng ở độ chính xác** —
nó không nổ trên 64% ngữ liệu. Đó là lý do việc cần làm ở D1-2 là mở rộng cue list, không phải
tinh chỉnh luật sẵn có.

---

# PHẦN B — HƯỚNG DẪN CHẠY

## B1. Cài đặt

```bash
pip install -r requirements.txt
```

Lệnh này cài luôn JupyterLab. Nếu dùng VS Code, chọn đúng môi trường vừa cài làm kernel.

## B2. Chạy toàn bộ pipeline

```bash
jupyter lab
```

Mở từng notebook trong `notebooks/` và chọn **Run > Run All Cells**, theo thứ tự:

**01 → 09 → 09b → 10 → 14**

Notebook 12 cần file do 09b tạo ra, nên đừng bỏ qua 09b. Cả 15 notebook mất khoảng **2 phút**; lâu
nhất là notebook 13 (gần 1 phút). Muốn chạy lại một phần thì bắt đầu từ notebook đã sửa rồi chạy tiếp
các notebook phía sau.

> Mọi file trong `outputs/` đều tạo lại được, **trừ `outputs/fintech/validation_sample.csv`**: file này
> chứa 300 nhãn đã gán. Đừng xóa nó.

Pipeline có **gate tự kiểm**: mỗi notebook gọi `check()` ở các bất biến quan trọng. Nếu một
giả định bị vi phạm, notebook **dừng ngay** thay vì sinh ra số liệu sai. Ví dụ đã gặp thật: tắt
một công nghệ trong `configs/taxonomy_axis.csv` làm phase 04 dừng với
`CHECK FAILED: grid incomplete` — đúng như thiết kế.

## B3. Chạy và xem dashboard

Mở `notebooks/14_dashboard_data.ipynb` trong Jupyter và chạy hết các cell. Notebook sinh
`dashboard_data.json`, 2 file CSV, rồi nhúng dữ liệu vào trang HTML ở cell cuối.

Rồi nháy đúp vào [`outputs/dashboard/bank_explorer_standalone.html`](../outputs/dashboard/bank_explorer_standalone.html)
để mở bằng trình duyệt.

**File này tự chứa hoàn toàn** — khoảng 1 MB, dữ liệu nhúng thẳng trong HTML, không cần server, không
cần mạng. Gửi file cho ai là người đó xem được ngay.

### Dashboard có gì

| Thành phần | Nội dung |
|---|---|
| **Trang Banks** | chọn một trong 27 ngân hàng ở cột trái |
| Documents by year | bấm từng năm để mở báo cáo: loại, số trang, số từ, cách đọc, link gốc, các công nghệ được nhắc và đoạn trích kèm số trang |
| Technologies across the years | lưới công nghệ × năm; bấm một ô để mở báo cáo năm đó |
| Biểu đồ | số công nghệ theo năm, vị trí trong mạng, các ngân hàng giống nhất |
| Side sources | số tin tức, thông cáo, tin tuyển dụng theo năm; chỉ để đối chiếu |
| **Trang Methods** | chọn một trong 7 phương pháp, một ngân hàng và một năm |
| Results for (năm) | đổi theo năm đang chọn: tương đồng trung bình, thay đổi so với năm trước, so với ngẫu nhiên, lưới mọi cặp ngân hàng, cặp giống nhất |
| All years | tổng kết 2016–2025: xu hướng, đường theo năm có đánh dấu năm đang chọn. Các số ở đây không đổi khi bấm năm |
| All methods side by side | bảng so sánh cả 7 phương pháp |

Chọn phương pháp chỉ **hiển thị kết quả đã tính sẵn**, không chạy lại mô hình. So sánh với ngẫu
nhiên chỉ có ở Jaccard, TF-IDF và NMF. Đoạn trích có ở 199/268 báo cáo.

Sổ nguồn đầy đủ **3.983 dòng** (gồm 2.189 tin tức, 932 thông cáo, 592 tin tuyển dụng) nằm ở
[`outputs/dashboard/bank_source_register.csv`](../outputs/dashboard/bank_source_register.csv).
HTML chỉ nhúng 270 dòng báo cáo, một đoạn trích cho mỗi công nghệ và kết quả của 7 phương pháp
(khoảng 1 MB). Tin tức, thông cáo và tin tuyển dụng chỉ có số đếm theo năm.

### Sửa dashboard

Template là [`notebooks/dashboard_template.html`](../notebooks/dashboard_template.html),
có dòng `const DATA = window.__DASH__;`. Sửa template rồi chạy lại notebook 14.
**Không sửa file `_standalone.html`** — nó bị ghi đè mỗi lần build.

## B4. Sửa danh sách công nghệ hoặc từ khoá

Toàn bộ nằm trong hai file CSV, **không cần đụng vào code**:

### `configs/taxonomy_axis.csv` — trục 25 công nghệ

| Cột | Ý nghĩa |
|---|---|
| `technology_id` | T01–T25 |
| `enabled` | đặt `False` để loại một công nghệ khỏi phân tích |
| `provenance` | `QD810` / `FSB` / `LIT` — cơ sở quy phạm |
| `provenance_source` | trích dẫn đầy đủ |
| `provenance_locator` | cụm từ chính xác trong văn bản nguồn |

### `configs/keyword_overrides.csv` — thêm/bớt từ khoá

| Cột | Ý nghĩa |
|---|---|
| `term` | **phải viết CÓ DẤU** — bộ so khớp chuẩn hoá NFC chứ không bỏ dấu |
| `action` | `add` hoặc `drop` |
| `source_citation` | **bắt buộc** — notebook 02 dừng nếu thiếu |

Quy tắc bắt buộc trích dẫn là có chủ ý: không từ khoá nào vào được từ điển nếu không chỉ ra được
bài báo hoặc văn bản quy phạm đã dùng nó.

Sau khi sửa, chạy lại từ notebook 02 đến 14 theo thứ tự ở B2.

Nếu sửa làm hỏng một giả định, pipeline sẽ **dừng và nói rõ chỗ nào** — đó là cơ chế bảo vệ,
không phải lỗi.

## B5. Gán nhãn lại mẫu kiểm định

Mở `notebooks/11_validation_metrics.ipynb`, sửa cell tham số rồi chạy lại notebook:

```python
SCORE_MODE = True
LABELLER = "Nguyễn Văn A (human)"
REVIEW = True
```

| Biến | Tác dụng |
|---|---|
| `LABELLER` | điền tên để bật gán nhãn; đóng dấu vào cột `label_source`. Để trống thì chỉ xem tiến độ và chấm điểm |
| `REVIEW` | `True`: gán lại các bản ghi đã có nhãn; `False`: chỉ gán bản ghi còn trống |
| `SCORE_MODE` | giữ `True`. **`False` sẽ tạo mẫu trắng mới và ghi đè toàn bộ nhãn** |

Phần gán nhãn **mù** với dự đoán của máy (`implementation_status` không bao giờ hiện ra) và **lưu sau
mỗi bản ghi** — gõ `q` để dừng.

> Với `REVIEW = True`, nếu dừng giữa chừng thì lần sau phải làm lại từ bản ghi đầu tiên, và nhãn AI
> lượt 2 bị ghi đè (chỉ lượt 1 được giữ). Hãy sao lưu `outputs/fintech/validation_sample.csv` trước.

> Nhãn hiện tại trong file là **do AI sinh**, không phải người. Một lượt gán nhãn độc lập bởi
> người là việc còn thiếu quan trọng nhất của dự án.

## B6. Khi gặp sự cố

| Triệu chứng | Nguyên nhân & xử lý |
|---|---|
| `CHECK FAILED: ...` | Gate tự kiểm bắt được vi phạm giả định. Đọc thông báo — nó nói rõ bất biến nào hỏng. **Đây là tính năng.** |
| `ModuleNotFoundError` | Kernel đang dùng môi trường khác. Cài `requirements.txt` vào đúng môi trường của kernel, hoặc đổi kernel |
| Sửa notebook mà kết quả không đổi | Chưa chạy lại các notebook phía sau; mỗi notebook đọc file do notebook trước ghi |
| Dashboard trống | Chưa chạy hết notebook 14 (cell cuối dựng trang HTML) |
| Kernel treo | **Kernel > Restart Kernel** trong Jupyter rồi chạy lại notebook đó |
| Thiếu `outputs/visualizations/` | Thư mục này **gitignore**; chạy lại notebook 10 để sinh lại (khoảng 10 giây) |

---

# PHẦN C — QUY TRÌNH XỬ LÝ, TỪNG BƯỚC

## C0. Toàn cảnh

```
PDF báo cáo thường niên (Vietstock, website NH)
    ↓  trích văn bản (TEXT / OCR)
268 tài liệu · 27.581 trang · 13,90 triệu từ
    ↓  so khớp từ khoá, giữ cửa sổ ngữ cảnh
23.792 bản ghi bằng chứng (có trang, có trích dẫn)
    ↓  phân loại trạng thái bằng luật
5 trạng thái: IMPLEMENTED / PLANNED / MENTIONED / GENERIC / NEGATED
    ↓  tổng hợp theo ngân hàng × năm × công nghệ
Panel 6.750 ô, 0/1/NaN tường minh
    ↓  Jaccard theo cặp
Ma trận tương đồng × 10 năm × 3 tầng
    ↓  null model curveball 200 hoán vị  ← LÕI SUY LUẬN
Ngưỡng suy ra + kiểm định ý nghĩa
    ↓
Mạng, cộng đồng, centrality, 39 đặc tả bền vững, dashboard
```

## C1. Bước 1 — Thu thập dữ liệu

**Không cào web động.** Corpus là **PDF báo cáo thường niên tải sẵn**, chủ yếu từ **Vietstock**
(265/268 tài liệu), phần còn lại từ website ngân hàng (Sacombank, SeABank). Mỗi tài liệu giữ **URL gốc**, nên mọi con số truy ngược được về trang PDF cụ thể.

| Chỉ số | Giá trị |
|---|---:|
| Báo cáo thu được | **268** / 270 ô mong đợi |
| Thiếu | 2 (VBB 2016, PGB 2017 — không thu thập được) |
| Loại báo cáo | 268 thường niên (10 báo cáo 2024–2025 bổ sung sau, notebook 00) |
| Qua OCR | 70 (PDF scan) |
| Tổng số trang | 27.581 |
| Tổng số từ | 13.903.298 |

Chênh lệch khối lượng giữa các ngân hàng rất lớn và **cần nhớ khi đọc mọi kết quả**: HDBank
1.086.855 từ so với Saigonbank 120.620 từ — gấp **9 lần**. Đây chính là confound mà null model
phải khử.

Bốn nguồn phụ dùng để **đối chứng**, không đưa vào panel chính: 2.189 tin tức, 932 thông cáo,
592 tin tuyển dụng, cộng `wayback_probe.csv` kiểm tra tính sẵn có của URL. Riêng phụ lục tin tức
2026 (notebook 09b) dùng 1.073 tin trong `fintech_raw_dataset.xlsx`.

**Vì sao chọn báo cáo thường niên làm nguồn chính:** đây là văn bản **bắt buộc công bố, có kiểm
toán, định dạng ổn định, phát hành đều đặn hàng năm cho cả 27 ngân hàng**. Tin tức thiên lệch
theo độ nổi của ngân hàng; tin tuyển dụng thiên lệch theo quy mô nhân sự. Chỉ báo cáo thường
niên cho một mặt cắt **so sánh được** giữa 27 ngân hàng và 10 năm.

## C2. Bước 2 — Trích xuất văn bản

PDF có hai loại, xử lý khác nhau, và **cột `extraction_method` ghi rõ từng tài liệu**:

- **TEXT** (198 tài liệu): lớp văn bản có sẵn, trích trực tiếp
- **OCR** (70 tài liệu): PDF scan, phải nhận dạng ký tự

70 tài liệu OCR là một **giới hạn thật**, rải đều các năm (5–8 tài liệu mỗi năm). Kiểm định **R7** loại hết
chúng ra và chạy lại: **2/2 đặc tả vẫn giữ xu hướng tăng** (bỏ cả 70 ô: tau = +0,689, p = 0,005).
Xu hướng thô vì vậy không phải do chất lượng OCR.

## C3. Bước 3 — Xây từ điển và vì sao phải có provenance

Đây là chỗ nghiên cứu này khác phần lớn tài liệu cùng loại.

**Vấn đề:** corpus có sẵn ba bộ từ điển, và **chúng bất đồng với nhau** (tương quan 0,749,
Spearman 0,587 — tổng hit 22.158 so với 23.820). Chọn bộ nào là một quyết định có hậu quả, và
không bộ nào tự ghi xuất xứ của chính nó.

**Giải pháp:** mỗi công nghệ trong trục 25 phải gắn được vào một **nguồn quy phạm hoặc học thuật**:

| Nguồn | Số công nghệ | Là gì |
|---|---:|---|
| **QĐ 810/QĐ-NHNN** (11/5/2021) | **17** | Kế hoạch chuyển đổi số ngành Ngân hàng đến 2025, định hướng 2030 |
| **FSB (2017)** | 6 | *Financial Stability Implications from FinTech* — cây phân loại FinTech |
| **LIT** | 2 | Chỉ có cơ sở trong literature, không có trong văn bản quy phạm |

Cột `provenance_locator` ghi **cụm từ chính xác** trong văn bản nguồn — ví dụ T21 gắn với
`"API mo / ngan hang mo"` trong QĐ 810. Ai phản biện có thể mở đúng văn bản đó và kiểm.

Kiểm định **R10** loại 2 công nghệ nhóm `LIT` rồi chạy lại toàn bộ: kết luận **không đổi** (2/2
đặc tả giữ nguyên xu hướng). Nghĩa là kết quả **không phụ thuộc** vào hai công nghệ yếu cơ sở nhất.

### Thêm bớt từ khoá: cơ chế và giới hạn tự thú

`configs/keyword_overrides.csv` hiện có 4 mục, mỗi mục **bắt buộc có trích dẫn**:

| Từ khoá | Công nghệ | Nguồn | Hit | Thực sự mới? |
|---|---|---|---:|---|
| ngân hàng mở | T21 | QĐ 810 | 213 | **Không** — đã có sẵn, giữ lại làm test dedup |
| generative AI | T08 | Sustainability 17(22):10294 | 82 | Có |
| AI tạo sinh | T08 | Sustainability 17(22):10294 | 38 | Có |
| mô hình ngôn ngữ lớn | T09 | FSB (2017) | 35 | Có |

Nên `n_added_terms` tổng là **3**, không phải 4.

**Tự thú quan trọng:** công cụ quét từ khoá ứng viên chỉ nhìn vào **cửa sổ ngữ cảnh** quanh 40 từ
khoá gốc — tổng cộng 5,43 triệu ký tự trên 13,90 triệu từ, tức khoảng **6,5%** corpus, và phần
đó lại nằm quanh chính các từ đã biết. Vậy nên số đếm là **chặn dưới có thiên lệch**. Số `0`
nghĩa là *không thấy trong 6,5%*, **không** phải *không có trong báo cáo*. Cảnh báo này được ghi
thẳng vào header của file kết quả.

## C4. Bước 4 — Gán nhãn trạng thái

23.792 bản ghi bằng chứng được phân loại bằng **luật** thành 5 trạng thái:

| Trạng thái | Số bản ghi | Định nghĩa (áp cho *điều văn bản nói*, không phải điều ngân hàng làm) |
|---|---:|---|
| MENTIONED | 15.311 | được nhắc, không có tuyên bố về trạng thái |
| PLANNED | 3.513 | dự định, đang nghiên cứu, trong lộ trình |
| IMPLEMENTED | 3.174 | đã triển khai, đang vận hành, hoàn thành |
| GENERIC | 1.650 | nhắc chung chung, không có chủ thể ngân hàng (vd. giải thưởng) |
| NEGATED | 141 | phủ định, dừng, không còn |

**Vì sao dùng luật chứ không dùng model?** Hai lý do. Một là **truy vết**: mỗi nhãn chỉ ra được
luật nào kích hoạt, nên tranh luận được. Hai là **không có dữ liệu huấn luyện** — muốn train
model giám sát thì phải có nhãn người trước đã, mà đó chính là thứ đang thiếu.

**Kết quả kiểm định, nói thẳng:** 300 bản ghi phân tầng được gán nhãn mù (không nhìn dự đoán).
Mẫu rút trước khi thay 10 báo cáo ở phase 00, nên 44 đoạn không còn trong ngữ liệu; con số công bố
chấm trên **256 bản còn lại**: accuracy **0,363**, Wilson CI [0,307; 0,424], Cohen's kappa
**0,185**. Toàn mẫu 300 cho 0,347 / 0,172 — thay báo cáo không đổi kết luận. Chỉ xét 154 bản có
luật khớp: **0,474 / 0,294**. Ba tập chấm nằm trong
`outputs/fintech/validation_populations.csv`.

**Nhãn tham chiếu do AI sinh, không phải người.** Cột `label_source` ghi rõ điều này, và mọi con
số accuracy trích từ đây đều phải mang theo cảnh báo đó. Đây là **tự chấm điểm**, không phải kiểm
định độc lập.

Hai chế độ hỏng đã truy được tới code:

1. `MENTIONED` precision **0,197** — vì đây là **nhánh mặc định** khi không luật nào kích hoạt.
   40 trong 127 dự đoán thực ra là `IMPLEMENTED`.
2. `NEGATED` precision **0,000** (0/22) — bộ chắn phủ định bắt các cụm `không` cố định, nhưng
   không bắt được `không` đang phủ định một **mệnh đề khác**: `không còn giới hạn ở…`,
   `không chỉ… mà còn…`.

**Điều này ảnh hưởng tới đâu:** **không ảnh hưởng** F1–F7. Mạng được dựng trên panel nhị phân
*có nhắc / không nhắc*, hoàn toàn không dùng `implementation_status`. Nó chỉ ràng buộc các phát
biểu về *trạng thái triển khai*.

## C5. Bước 5 — Dựng panel: "thiếu không bao giờ là 0"

Panel có **6.750 dòng** = 27 ngân hàng × 10 năm × 25 công nghệ, với **0/1/NaN tường minh**:

| `coverage_state` | Số ô | Nghĩa |
|---|---:|---|
| FINTECH_FOUND | 6.600 | đọc được báo cáo, có tìm thấy |
| NO_FINTECH | 50 | đọc được báo cáo, không nhắc |
| NO_REPORT | 50 | không có báo cáo |
| DEGRADED | 50 | trích xuất hỏng |

Nguyên tắc **bất biến**: mỗi số `0` phải có bằng chứng rằng **báo cáo đã được đọc**. Ô không quan
sát được là `NaN`, **không phải 0**, và bị loại theo cặp khi tính tương đồng. Gate tự kiểm khẳng
định điều này: 0 ô có giá trị khi `observed=False`, 0 ô `NaN` khi `observed=True`.

Nghe như tiểu tiết, nhưng nó là khác biệt giữa "ngân hàng này không nhắc blockchain" và "chúng
tôi không đọc được báo cáo của ngân hàng này".

## C6. Bước 6 — Chỉ số tương đồng: vì sao Jaccard

Dùng **Jaccard** làm thước đo chính: `|giao| / |hợp|` trên tập công nghệ được nhắc.

**Vì sao:** dữ liệu là **nhị phân** (có nhắc / không nhắc), và Jaccard **bỏ qua các số 0 đồng
thời**. Hai ngân hàng cùng không nhắc IoT thì không nên được coi là giống nhau vì điều đó — gần
như cả ngành đều không nhắc. Hệ số tương quan thường sẽ tính các số 0 đó là bằng chứng tương
đồng, và sai.

Ba biến thể chạy song song trong **R1** để kiểm tra kết luận không phụ thuộc vào lựa chọn này:
**IDF-Jaccard** (hạ trọng số công nghệ phổ biến), **cosine**, **weighted Jaccard**. Cả 4/4 cho
cùng xu hướng.

Ngưỡng **tối thiểu 10 công nghệ chung** mới tính tương đồng — dưới mức đó ghi `NaN` thay vì tính
trên một nhúm đặc trưng.

## C7. Bước 7 — Null model curveball: lõi của toàn bộ suy luận

Đây là bước quan trọng nhất, nên giải thích kỹ.

**Câu hỏi:** độ tương đồng 0,5722 năm 2024 có *lớn* không?

Hỏi trống như vậy là vô nghĩa. Lớn **so với cái gì**? Phải có một mốc so sánh trả lời được: *nếu
các ngân hàng nhắc đúng số công nghệ như thật, và mỗi công nghệ được đúng số ngân hàng nhắc như
thật, nhưng ai-nhắc-cái-gì là hoàn toàn ngẫu nhiên — thì độ tương đồng sẽ là bao nhiêu?*

**Thuật toán curveball** (Strona et al. 2014) trả lời câu đó. Nó xáo ma trận nhị phân ngân hàng
× công nghệ mà **giữ nguyên cả hai biên**:

- **Tổng dòng** = số công nghệ mỗi ngân hàng nhắc → giữ nguyên **khối lượng công bố**
- **Tổng cột** = số ngân hàng nhắc mỗi công nghệ → giữ nguyên **độ phổ biến công nghệ**

**Vì sao phải giữ cả hai biên:** đây chính là hai confound lớn nhất. Giữ tổng dòng khử được việc
ngân hàng viết dài hơn. Giữ tổng cột khử được việc một số công nghệ phổ biến hơn. Cái còn lại —
nếu có — mới là **cấu trúc tương đồng thật**.

**Vì sao curveball chứ không phải hoán vị thường:** hoán vị ngẫu nhiên thông thường phá vỡ các
biên, nên so sánh với nó sẽ **luôn** cho kết quả "có ý nghĩa" — chỉ vì ma trận ngẫu nhiên không
còn giống dữ liệu thật ở những khía cạnh chẳng liên quan gì tới giả thuyết.

**Chi tiết kỹ thuật đáng ghi lại:** bản cài đặt đầu dùng hoán vị từng cặp ô, mất 0,439 giây mỗi
lượt → 16 phút cho riêng phase 06, và phase 08 **chạm timeout 3.600 giây**. Bản vectorised xáo
toàn bộ tập ô bất đồng của một cặp dòng trong một nước đi, nhanh hơn **172 lần**. Trước khi thay
vào phase 08 — nơi mang suy luận chính của bài — hai bản đã được kiểm **tương đương phân phối**,
không chỉ kiểm tốc độ: 120 lượt mỗi bản trên năm 2020, kiểm định KS hai mẫu cho **D = 0,058,
p = 0,9875** — cùng một phân phối. Biên được xác nhận bảo toàn qua 20 lượt rút.

## C8. Bước 8 — Nhị phân hoá bằng ngưỡng suy ra

Ma trận tương đồng là liên tục; muốn dựng mạng phải cắt thành có cạnh / không cạnh.

Thông lệ là cắt ở một phân vị cố định (p75). Pipeline này thay bằng **phân vị 95 của chính phân
phối null năm đó** — tức một cạnh chỉ tồn tại nếu hai ngân hàng giống nhau **hơn 95% các cặp
có cùng mức độ công bố** sẽ giống nhau do ngẫu nhiên.

Lưới ngưỡng vẫn chạy cả 4 họ để so sánh (**R3**, 17 đặc tả):

| Họ | Tham số | Đặc điểm |
|---|---|---|
| `percentile` | 50–90 | **cố định tỷ lệ cạnh theo định nghĩa** → mật độ không thể có xu hướng |
| `topk` | 3–6 | cũng cố định tỷ lệ cạnh |
| `absolute` | 0,3–0,6 | ngưỡng cứng, không thích ứng |
| **`null_model`** | **90/95/99** | **tỷ lệ cạnh tự do biến thiên** |

9/17 đặc tả R3 tăng, 8 "flat". Năm kết quả flat là `percentile`, vốn cố định tỷ lệ cạnh giữ lại
nên mật độ *không thể* có xu hướng — đó là **số học**. Ba kết quả flat còn lại là `null_model`, họ
**duy nhất** để tỷ lệ này tự do biến thiên: chúng cho thấy tỷ lệ cặp giống nhau hơn mức ngẫu
nhiên **không tăng**, khớp với kết luận ở A1.

> Một lỗi suýt âm thầm, ghi lại để ai đọc code không vấp lại: scheme được đặt tên `null_model`
> chứ không phải `null`, vì `pandas.read_csv` phân tích chuỗi `null` thành giá trị thiếu và
> **làm rỗng cả cột không báo lỗi**.

## C9. Bước 9 — Kiểm định bền vững: 39 đặc tả, 10 họ (gồm R0 baseline)

| Họ | Mối đe doạ được kiểm | Đặc tả | Số tăng |
|---|---|---:|---:|
| R1 measure | thước đo quyết định kết luận? | 4 | 4 |
| R2 construct | mention vs implementation? | 3 | 3 |
| R3 threshold | cách nhị phân hoá? | 17 | 9 |
| R4 missing | các ô thiếu dữ liệu? | 2 | 2 |
| R5 prevalence | đặc trưng bão hoà? | 4 | 4 |
| R6 taxonomy | trục 25 công nghệ? | 2 | 2 |
| R7 OCR | chất lượng trích xuất? | 2 | 2 |
| R8 volume | độ dài tài liệu? | 2 | 2 |
| R10 provenance | công nghệ không có cơ sở quy phạm? | 2 | 2 |

R9 (nối thêm năm tin tức 2026) nằm ở phụ lục, notebook 09b.

**Logic:** nếu một kết luận chỉ đúng với **một** lựa chọn phương pháp, nó không phải phát hiện
mà là artefact. Nên mọi lựa chọn đáng ngờ đều bị đảo và chạy lại.

Tổng cộng **30/38** đặc tả (không tính R0) giữ xu hướng tăng; cả 8 đặc tả còn lại đều là ngưỡng
cắt cạnh, xem C8 về cách đọc.

## C10. Bước 10 — Dashboard và sổ nguồn

Notebook 14 dựng sổ nguồn theo ngân hàng — **một dòng một tài liệu**, kèm năm, loại, phương pháp
trích xuất, số trang, số từ, số hit, tiêu đề, URL — rồi gói thành `dashboard_data.json`.
Cell cuối của notebook 14 nhúng JSON thẳng vào HTML để trang mở được bằng cách nháy đúp, không cần server.

Một lỗi đã gặp và cách gate bắt được: Agribank xuất hiện trong 140 dòng của `press_signals.csv` nhưng **không
thuộc 27 ngân hàng panel**, tạo ra ngân hàng thứ 28. Gate dừng với
`CHECK FAILED: register rows must cover 27 banks`. Đã lọc, kèm `log.warning` ghi rõ cái gì bị bỏ.

---

# PHẦN D — BRAINSTORM: HƯỚNG ĐI TIẾP

## D1. Việc cần làm ngay (nền tảng cho mọi thứ khác)

**1. Một người đọc độc lập gán lại 300 bản ghi.** Đây là hạng mục thiếu quan trọng nhất. Hiện
accuracy 0,363 là **AI tự chấm AI**. Có nhãn người thì mới báo cáo được kappa người-vs-AI và
kappa người-vs-luật, và mới biết 0,363 là luật kém hay là mẫu khó. Công cụ đã sẵn sàng:
đặt `LABELLER = "<tên> (human)"` trong notebook 11.

**2. Mở rộng `IMPL` và `NEG_GUARD` trong notebook 03.** Hai chế độ hỏng đã được định vị chính
xác (C4). `MENTIONED` cần thôi làm nhánh mặc định; `NEG_GUARD` cần phân tích phạm vi phủ định
thay vì so khớp cụm cố định.

## D2. Hướng mở rộng có giá trị cao

**3. Chuyển từ "có nhắc" sang "nhắc sâu bao nhiêu".** Trần công bố sắp chạm (A7). Thay biến nhị
phân bằng *cường độ*: số đoạn, vị trí trong báo cáo (thư Chủ tịch nặng hơn phụ lục), có kèm số
liệu định lượng không. Điều này cứu được chỉ số khỏi bão hoà và tiến gần hơn tới đo cam kết thật.

**4. Đối chiếu với dữ liệu vận hành thật.** Giới hạn gốc là công bố ≠ vận hành. Hướng vá: ghép
với số liệu quan sát được độc lập — số người dùng mobile banking, giá trị giao dịch số, chi phí
công nghệ trên báo cáo tài chính. Khoảng cách giữa *nói* và *làm* tự nó là một biến nghiên cứu
đáng giá, và có thể là biến thú vị nhất trong toàn bộ bài toán.

**5. Dựng mạng C — dùng chung nhà cung cấp.** Đã được cân nhắc và **không dựng**, vì cột vendor
trong `press_signals.csv` gần như rỗng ở 2025–2026. Nếu bổ sung được dữ liệu nhà cung cấp (hợp
đồng công bố, thông cáo đối tác), đây là mạng gần nhất với *hành vi* thay vì *ngôn từ*.

**6. Phân tầng theo đặc điểm ngân hàng.** Null hiện chỉ giữ hai biên. Thêm điều kiện theo quy mô
tài sản, sở hữu nhà nước, trạng thái niêm yết sẽ trả lời được: *các ngân hàng cùng quy mô có
giống nhau hơn mức ngẫu nhiên không?* Dữ liệu đã có sẵn trong
`master_financial_statements_27_banks_standardized`.

## D3. Mở rộng tham vọng hơn

**7. So sánh quốc tế.** Cùng phương pháp, áp cho ngân hàng Thái Lan hoặc Indonesia. Phát hiện
"hội tụ là artefact khối lượng" là một tuyên bố **phương pháp luận**, nên nếu nó lặp lại ở thị
trường khác thì giá trị tăng lên nhiều lần.

**8. Dùng từ điển động theo năm.** T02 Internet Banking suy giảm 85% → 63% vì **từ ngữ** đổi, chứ
không phải công nghệ biến mất (A6). Từ điển cố định đo sai sự dịch chuyển ngôn ngữ. Một trục
thích ứng theo thời gian — hoặc embedding thay cho từ khoá — sẽ tách được "công nghệ mất đi" khỏi
"cách gọi mất đi".

**9. Gắn sự kiện quy định vào chuỗi thời gian.** T17 eKYC nhảy từ 0 lên 74% đúng năm 2020 (A6).
Nếu lập niên biểu các văn bản quy phạm và kiểm định đứt gãy quanh từng mốc, có thể định lượng
được **quy định dẫn dắt công bố nhanh đến mức nào** — câu hỏi có giá trị chính sách trực tiếp.

**10. Mở rộng dashboard thành công cụ so sánh.** Trang Methods đã xem được mọi cặp ngân hàng theo từng phương pháp. Bước tiếp: chế độ so
hai ngân hàng cạnh nhau, highlight công nghệ chỉ một bên có, và hiển thị vị trí cặp đó trong
phân phối null. Chuyển dashboard từ *tra cứu* sang *phân tích*.

---

## Tra cứu nhanh

| Cần gì | Ở đâu |
|---|---|
| Xem dashboard | `outputs/dashboard/bank_explorer_standalone.html` |
| Chạy tất cả | `jupyter lab`, chạy lần lượt theo thứ tự ở B2 |
| Sửa danh sách công nghệ | `configs/taxonomy_axis.csv` |
| Thêm từ khoá | `configs/keyword_overrides.csv` (bắt buộc trích dẫn) |
| Panel chính | `outputs/panel/bank_technology_panel.parquet` |
| Kết quả null model | `outputs/metrics/temporal_null_model.csv` |
| 39 đặc tả bền vững | `outputs/robustness/robustness_results.csv` |
| Phụ lục tin tức 2026 | `outputs/news_2026/news_2026_summary.md` (notebook 09b) |
| Sổ nguồn đầy đủ | `outputs/dashboard/bank_source_register.csv` |
| Từng cột của từng file | [`data_dictionary.md`](data_dictionary.md) |
| Kiến trúc chi tiết | [`PROJECT_REPORT.md`](PROJECT_REPORT.md) |

*Mọi số liệu trong tài liệu này được rút trực tiếp từ `outputs/` sau lần chạy đầy đủ gần nhất
(2026-12-29, cả 15 notebook chạy không lỗi). Seed 42. `Data/` không bao giờ bị ghi.*
