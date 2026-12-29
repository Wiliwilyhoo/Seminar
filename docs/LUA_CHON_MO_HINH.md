# Vì sao dùng mô hình này, không phải mô hình khác

Tài liệu này trả lời một câu hỏi duy nhất: **mỗi phép đo trong pipeline được chọn trên cơ
sở nào, và phương án nào đã bị loại vì lý do gì.** Nó giải thích *bản chất* của từng mô
hình trước, rồi mới đối chiếu với ràng buộc của bài toán.

Phân công tài liệu: `methodology.md` cho công thức và biến từng bước; `PROJECT_REPORT.md`
cho kiến trúc, kết quả, giới hạn; tài liệu này cho **lập luận lựa chọn**. Mọi con số dưới
đây đều trích từ file kết quả, nguồn ghi ở cuối mỗi mục.

> **Số trong tài liệu này được kiểm tự động.** Chạy `python docs/check_model_doc.py` sau mỗi
> lần chạy lại pipeline: nó đối chiếu 50 khẳng định số trong tài liệu này với các file trong
> `outputs/`, và **exit khác 0 kèm tên đích danh chỗ lệch**, nên tài liệu không thể âm thầm
> sai lệch khỏi kết quả.

---

## Phần 0 — Bốn ràng buộc quyết định mọi lựa chọn phía sau

Không có mô hình nào "tốt nhất" một cách trừu tượng. Mô hình được chọn vì nó khớp với
*dạng dữ liệu thực tế đang có*. Bốn ràng buộc sau đây loại bỏ phần lớn phương án trước khi
bàn đến ưu nhược điểm.

| # | Ràng buộc | Hệ quả trực tiếp |
|---|---|---|
| R-1 | **Nguyên thuỷ của dữ liệu là có/không.** Panel ghi: ngân hàng này, năm này, có nhắc công nghệ này hay không | Mọi phép đo phải định nghĩa được trên vector nhị phân, hoặc phải giải trình vì sao dùng cường độ |
| R-2 | **Độ dài văn bản chênh lệch cực lớn và tăng đều theo thời gian.** Số lượt nhắc thô tương quan **+0,731** với độ dài báo cáo (Spearman, p ≈ 5·10⁻⁴⁶) | Bất kỳ phép đo nào nhạy với độ dài sẽ đo *năng lực viết báo cáo*, không đo công nghệ |
| R-3 | **Bề rộng công bố tăng gấp ba trong kỳ**: trung bình 5,3/25 công nghệ (2016) → 16,8/25 (2024) | Tương đồng **buộc phải tăng** vì số học. Mọi so sánh phải có mốc đối chứng giữ bề rộng cố định |
| R-4 | **Không có nhãn do người gán.** Không tồn tại ground truth tiếng Việt cho trạng thái triển khai FinTech | Không train được mô hình giám sát. Chấm điểm nào cũng là tự chấm, phải nói rõ |

Ràng buộc R-3 là ràng buộc nặng nhất, và nó là lý do **toàn bộ kết luận của nghiên cứu dựa
vào null model chứ không dựa vào đường xu hướng**.

*Nguồn: `outputs/panel/bank_technology_panel.csv`, `outputs/metrics/temporal_null_model.csv`.*

---

## Phần 1 — Thước đo tương đồng: vì sao Jaccard

### 1.1 Bản chất bốn thước đo đã tính

Cả bốn đều chạy song song trong `notebooks/05_similarity.ipynb`; khác nhau ở chỗ **chúng
coi cái gì là bằng chứng của sự giống nhau**.

**Jaccard** — trên vector nhị phân:

```
J(A,B) = |A ∩ B| / |A ∪ B|
```

Đếm số công nghệ *cả hai cùng nhắc*, chia cho số công nghệ *ít nhất một bên nhắc*. Điểm
cốt lõi: ô mà **cả hai cùng không nhắc** không vào tử số lẫn mẫu số — nó bị bỏ qua hoàn
toàn.

**IDF-Jaccard** — vẫn Jaccard, nhưng mỗi công nghệ mang trọng số nghịch với độ phổ biến:

```
w_k = log((N+1)/(n_k+1)) + 1          n_k = số ngân hàng nhắc công nghệ k trong năm đó
```

Ý tưởng: cùng nhắc một công nghệ hiếm thì "đáng giá" hơn cùng nhắc một công nghệ ai cũng
nhắc.

**Cosine** — góc giữa hai vector **cường độ** (`mentions_per_1k_words`):

```
cos(A,B) = (A · B) / (‖A‖ · ‖B‖)
```

Đo *hình dạng hồ sơ công bố*: ngân hàng nào cũng dồn 70% dung lượng vào thanh toán số thì
giống nhau, bất kể tổng lượng nhắc.

**Weighted Jaccard (Ruzicka)** — bản liên tục của Jaccard, cũng trên cường độ:

```
R(A,B) = Σ min(a_k, b_k) / Σ max(a_k, b_k)
```

### 1.2 Vì sao Jaccard là thước đo chính

Ba lý do, theo thứ tự quan trọng. Lưu ý: *đề bài có yêu cầu Jaccard, nhưng ba lý do dưới
đây độc lập với yêu cầu đó* — nếu đề bài không nói gì thì lựa chọn vẫn y hệt.

**(i) Nó khớp đúng nguyên thuỷ của dữ liệu (R-1).** Jaccard được định nghĩa trên tập hợp.
Panel là tập hợp. Không cần giả định thêm gì.

**(ii) Nó bỏ qua đồng-vắng mặt, và điều đó đúng về mặt nội dung.** Đây là lập luận quan
trọng nhất, và nó không phải chuyện kỹ thuật. Năm 2016, trung bình mỗi ngân hàng **không**
nhắc 19,7 trong 25 công nghệ; năm 2025 còn 9,1. Một phép đo tính cả đồng-vắng mặt sẽ kết
luận rằng hai ngân hàng cùng *không* nói gì về IoT là bằng chứng của chiến lược chung. Về
mặt nội dung, điều đó sai: **cùng im lặng không phải cùng một lựa chọn.** Và vì số ô vắng
mặt giảm hơn một nửa trong kỳ, sai lệch đó còn không đứng yên — nó sẽ tự tạo ra một đường
xu hướng.

**(iii) Nó bất biến với độ dài văn bản (R-2).** Jaccard chỉ hỏi *có/không*, nên một báo cáo
dài gấp đôi không tự động giống ai hơn. Số lượt nhắc thô tương quan +0,731 với độ dài báo
cáo; sau chuẩn hoá còn +0,138. Jaccard tránh được cả hai vì nó không dùng số lượt.

### 1.3 Vì sao không phải ba thước đo kia

| Thước đo | Vì sao không làm thước đo chính | Vai trò thực tế |
|---|---|---|
| **IDF-Jaccard** | Trọng số IDF tính **lại theo từng năm**, nên cùng một cặp ngân hàng không đổi hành vi vẫn đổi điểm chỉ vì ngành xung quanh đổi. Với chuỗi thời gian 10 năm, đó là một biến nhiễu gắn trực tiếp vào trục thời gian | Kiểm định độ nhạy. Spearman với Jaccard = **0,988** → kết luận không phụ thuộc việc có trọng số hay không |
| **Cosine** | Chạy trên cường độ, nên thừa hưởng đúng confound R-2. Nó cũng là thước đo *hình dạng*: hai ngân hàng cùng dồn dung lượng vào thanh toán số đạt điểm cao dù một bên nhắc 3 công nghệ, bên kia 20 | Thước đo bất đồng nhiều nhất (Spearman 0,512) → chính vì thế nó là kiểm định đáng giá nhất |
| **Weighted Jaccard** | Cùng lý do: nền tảng là cường độ | So sánh like-for-like với cosine (Spearman 0,751) |

**Vì sao vẫn báo cáo cả bốn.** Spearman giữa Jaccard và cosine chỉ **0,512** — hai thước đo
này xếp hạng các cặp ngân hàng *khác nhau đáng kể*. Giấu đi thì người đọc không biết kết
luận nào phụ thuộc lựa chọn thước đo. Trên thực tế, **cả bốn đều cho xu hướng tăng** (Kendall
tau +0,822 đến +0,911, p ≤ 0,0004), nên **phát hiện trung tâm không phụ thuộc thước đo** —
nhưng đó là điều phải *chứng minh*, không phải điều được *giả định*.

*Nguồn: `outputs/networks/similarity_long.csv`, `outputs/networks/similarity_summary.md`,
kiểm định R1 trong `outputs/robustness/robustness_results.csv`.*

---

## Phần 2 — Mốc đối chứng: vì sao curveball, và vì sao đây mới là lõi của nghiên cứu

### 2.1 Vấn đề mà không thước đo nào tự giải được

Ràng buộc R-3: bề rộng công bố tăng từ 5,3 lên 16,8 công nghệ. Hai ngân hàng cùng nhắc
16/25 công nghệ **không thể** có Jaccard thấp — chỉ còn 9 ô để khác nhau. Nói cách khác:

> Tương đồng tăng là **hệ quả số học** của việc công bố nhiều hơn. Một đường xu hướng đi
> lên **không** phải bằng chứng của hội tụ chiến lược.

Mọi thước đo ở Phần 1 đều dính vấn đề này. Nó không sửa được bằng cách đổi thước đo — phải
sửa bằng cách đổi **mốc so sánh**.

### 2.2 Bản chất của curveball

Câu hỏi cần trả lời: *nếu các ngân hàng công bố nhiều y như thật, và các công nghệ phổ biến
y như thật, nhưng việc ngân hàng nào nhắc công nghệ nào là hoàn toàn ngẫu nhiên — thì tương
đồng sẽ là bao nhiêu?*

Curveball hoán vị ma trận nhị phân ngân hàng × công nghệ sao cho **giữ nguyên đồng thời**:

- **tổng mỗi hàng** = bề rộng công bố của từng ngân hàng, và
- **tổng mỗi cột** = prevalence của từng công nghệ.

Chỉ *sự ghép cặp* bị phá. Nước đi cơ sở là đổi chéo trên một submatrix 2×2 dạng
`[[1,0],[0,1]]` → `[[0,1],[1,0]]`, giữ nguyên cả hai biên.

Lấy 200 lần hoán vị mỗi năm → phân phối tương đồng dưới giả thuyết không. **Hội tụ chỉ được
tuyên bố từ phần vượt trội so với phân phối này**, không bao giờ từ mức thô.

### 2.3 Vì sao không phải các null khác

| Phương án | Giữ gì | Vì sao không dùng |
|---|---|---|
| Hoán vị nhãn đơn thuần | không gì | Phá cả bề rộng lẫn prevalence → so với một thế giới không tồn tại. Luôn cho "hội tụ" |
| Erdős–Rényi (giữ mật độ) | tổng thể | Vẫn để mỗi ngân hàng có bề rộng bất kỳ → đúng confound R-3 không được xử lý |
| Chỉ giữ bề rộng hàng | một biên | Công nghệ phổ biến thật (T01: 89,6% ngân hàng) bị san phẳng, tạo tương đồng giả |
| Configuration model | bậc kỳ vọng | Chỉ giữ biên **trung bình**, không giữ chính xác từng hàng/cột |
| **Curveball** | **cả hai biên, chính xác** | **Được chọn** |
| Cell-swap (bản cũ) | cả hai biên | Cùng phân phối null, nhưng chậm hơn ~170 lần |

Curveball và cell-swap lấy mẫu **cùng một phân phối** — đã kiểm chứng trên năm 2020:
KS hai mẫu D = 0,058, p = 0,99; z-score +1,50 so với +1,58. Đổi sang curveball là quyết
định hiệu năng thuần tuý, không phải đổi phương pháp.

### 2.4 Kết quả, và vì sao nó làm đảo ngược cách đọc toàn bộ nghiên cứu

| Năm | Bề rộng TB | Jaccard thật | Null TB | Vượt trội | p |
|---|---:|---:|---:|---:|---:|
| 2016 | 5,3 | 0,3142 | 0,3122 | +0,0020 | 0,590 |
| 2019 | 10,9 | 0,4098 | 0,4041 | **+0,0057** | **0,000** |
| 2022 | 13,3 | 0,4101 | 0,4106 | −0,0005 | 0,630 |
| 2024 | 16,8 | 0,5722 | 0,5729 | −0,0007 | 0,270 |
| 2025 | 15,9 | 0,5586 | 0,5594 | −0,0008 | 0,215 |

Jaccard thô tăng **0,314 → 0,559**. Null tăng **0,312 → 0,559**. Phần vượt trội **không bao
giờ vượt quá 0,006**, và 9/10 năm nằm trong dải 95% của null. Xu hướng của chính phần vượt
trội là **âm** (Kendall tau = −0,644, p = 0,0091).

Kết luận: **mức tăng 78% của tương đồng công bố được giải thích gần như trọn vẹn bởi việc
các ngân hàng công bố nhiều hơn**, không phải bởi hội tụ chiến lược. Đây là phát hiện trung
tâm, và nó *chỉ hiện ra* khi có mốc đối chứng giữ hai biên. Không có curveball thì nghiên
cứu này sẽ báo cáo một kết luận ngược — và sai.

*Nguồn: `outputs/metrics/temporal_null_model.csv`, `notebooks/08_temporal_analysis.ipynb`.*

---

## Phần 3 — Ngưỡng cắt cạnh: vì sao suy ra thay vì chọn

Để dựng mạng nhị phân phải quyết định Jaccard bao nhiêu thì tính là một cạnh. Ba họ quy ước
đều đòi một con số do người đặt: `percentile` (phân vị nào?), `topk` (k bằng bao nhiêu?),
`absolute` (cắt ở đâu?). Mật độ mạng cực kỳ nhạy với con số đó, và không có cơ sở nào để
chọn.

**Hai quyết định đáp lại.** Thứ nhất: **mạng có trọng số là mạng chính** và nó không dùng
ngưỡng nào cả. Thứ hai: với mạng nhị phân, ngưỡng được **suy ra từ null** — lấy phân vị 95
của phân phối trọng số cạnh dưới curveball của *chính năm đó*. Một cạnh sống sót chỉ khi hai
ngân hàng giống nhau hơn 95% các cặp *công bố nhiều ngang vậy* khi ngẫu nhiên.

Vì sao điều này quan trọng: ngưỡng suy ra **tăng từ 0,636 (2016) lên 0,870 (2024)**. Mức
Jaccard 0,64 vốn là "giống bất thường" năm 2016 chỉ còn là mức trung bình năm 2024. Một
ngưỡng đóng băng là **hai phép kiểm định khác nhau** ở hai đầu chuỗi thời gian.

Phân vị 95 vẫn là quy ước, nên `null_alphas` quét {90, 95, 99} trong lưới 510 dòng, và cả
17 phương án nhị phân hoá được báo cáo như một dải độ nhạy — mỗi phương án kèm tên chế độ
hỏng của nó.

*Nguồn: `outputs/networks/threshold_grid.csv`, `configs/config.yaml`.*

---

## Phần 4 — Phân cụm và kiểm định xu hướng

### 4.1 Louvain

**Bản chất.** Tối ưu tham lam modularity Q — so số cạnh trong cụm với số cạnh kỳ vọng dưới
mô hình cấu hình. Chạy hai pha lặp: gán lại từng nút vào cụm làm tăng Q nhiều nhất, rồi gộp
cụm thành siêu nút.

**Vì sao chọn:** chạy trực tiếp trên đồ thị **có trọng số** (không cần nhị phân hoá, tức
không kéo theo lựa chọn ngưỡng), không cần biết trước số cụm, và xác định được với seed cố
định (42).

**Hai điều phải nêu kèm.** (i) Louvain **luôn trả về một phân hoạch**, kể cả trên đồ thị
không có cấu trúc cụm — nên bản thân việc có cụm không là bằng chứng gì; phải đọc kèm
modularity. (ii) **ID cụm là nhãn tuỳ ý, không so sánh được giữa các năm.** Notebook 10 in
cảnh báo này ngay trên hình, vì đây là lỗi đọc hình phổ biến nhất. So sánh xuyên năm được
làm bằng Jaccard của *tập thành viên* so với cụm kế nhiệm khớp nhất, không bằng ID.

Leiden sửa được lỗi cụm rời rạc của Louvain, nhưng với n = 27 nút thì vấn đề đó không phát
sinh, và nó thêm một dependency ngoài stdlib/networkx.

### 4.2 Mann-Kendall

**Bản chất.** Kendall tau giữa giá trị và năm: đếm số cặp năm thuận chiều trừ số cặp nghịch
chiều, chuẩn hoá. tau = +1 nghĩa là năm nào cũng tăng.

**Vì sao chọn:** phi tham số — không giả định tuyến tính, không giả định phân phối chuẩn,
bền với ngoại lai. Với **n = 10 điểm**, giả định phân phối của hồi quy OLS không kiểm chứng
được, nên dùng OLS ở đây là khẳng định một thứ không có cách nào xác minh.

**Giới hạn phải nêu kèm:** Mann-Kendall giả định các quan sát **độc lập**. Chuỗi thời gian
10 năm với các năm liền kề tương quan rõ ràng vi phạm điều này, nên **p-value chỉ nên đọc
như tham khảo, không như kiểm định chặt**. Đây là lý do kết luận nghiên cứu không bao giờ
treo vào một p-value đơn lẻ, mà treo vào null model ở Phần 2 và 39 đặc tả ở Phần 9.

---

## Phần 5 — Phân loại trạng thái: vì sao luật, không phải học máy

### 5.1 Lựa chọn bị R-4 quyết định

Phân loại 23.792 đoạn bằng chứng thành IMPLEMENTED / PLANNED / MENTIONED / GENERIC /
NEGATED. Hai lý do dùng luật từ khoá:

1. **Không có dữ liệu huấn luyện (R-4).** Muốn train mô hình giám sát thì cần nhãn người
   trước đã — mà đó chính là thứ đang thiếu. Đây không phải lựa chọn giữa hai phương án;
   phương án kia **không khả thi**.
2. **Truy vết được.** Mỗi nhãn chỉ ra được luật nào kích hoạt (`rules_fired`). Người phản
   biện tranh luận được với từng bản ghi. Một mô hình neural thì không.

### 5.2 Vì sao không BERT/PhoBERT

Dữ liệu chỉ là **đoạn ngắn quanh từ khoá**, không phải toàn văn — 283/300 bản ghi mẫu bắt
đầu giữa chừng một từ và bị cắt ở 250 ký tự. Mô hình ngôn ngữ mạnh ở chỗ khai thác ngữ
cảnh dài; ở đây ngữ cảnh dài không tồn tại. Thêm nữa, không có nhãn để fine-tune và không
có nhãn để đánh giá. Đây là hướng mở rộng **sau khi** thu hồi được toàn văn PDF, không phải
lựa chọn bỏ lỡ.

### 5.3 Bộ luật này hoạt động ra sao, nói thẳng

Accuracy **0,363**, kappa **0,185** (n = 256 bản ghi mẫu còn trong ngữ liệu). Nhãn đối
chứng do **AI gán, không phải người** — đây là **tự chấm**, không phải kiểm định độc lập.

Nhưng con số tổng thể đang trộn hai thứ khác nhau. `MENTIONED` **không phải một lớp dự
đoán**: nó đúng bằng nhánh "không luật nào khớp" — cả 15.314 bản ghi `MENTIONED` đều có
`rules_fired = none`, và notebook 11 khoá quan hệ này bằng assertion. Tách ra:

| Tập chấm | n | Accuracy | Kappa |
|---|---:|---:|---:|
| Ngữ liệu hiện dùng (công bố) | 256 | 0,363 | 0,185 |
| **Chỉ khi có luật khớp** | 154 | **0,474** | **0,294** |

Và trong 102 bản ghi mà không luật nào nổ, **59 bản thực sự mang trạng thái** (36
IMPLEMENTED, 23 PLANNED). Kết luận đúng: **bộ luật hỏng ở độ phủ, không hỏng ở độ chính
xác** — nó không nổ trên 64% ngữ liệu. Hệ quả cho việc sửa: mở rộng cue list `IMPLEMENTED`
/ `PLANNED` đáng giá hơn mọi nỗ lực tinh chỉnh luật sẵn có.

**Điều này không chạm tới kết quả mạng.** Panel nhị phân chỉ hỏi *có nhắc hay không* và
hoàn toàn không dùng `implementation_status`, nên F1–F7 không bị ảnh hưởng. Mọi con số tách
theo trạng thái triển khai thì phải kèm cảnh báo trên.

*Nguồn: `outputs/fintech/validation_populations.csv`, Phụ lục B của `PROJECT_REPORT.md`.*

---

## Phần 6 — Ba mô hình đo độc lập (phase 13)

### 6.1 Vì sao cần phase này

Phase 05 đo tương đồng **một** cách, trên trục 25 công nghệ do chính nghiên cứu này dựng.
Phản biện có quyền hỏi: *phát hiện này là tính chất của các ngân hàng, hay của công cụ đo?*

Câu trả lời phải đến từ các mô hình **không dùng taxonomy** — nếu chúng cho cùng kết luận,
kết luận đó không thể là sản phẩm của từ điển.

### 6.2 Bản chất hai mô hình không taxonomy

**M2 — TF-IDF cosine.** Mỗi văn bản thành vector trên từ vựng; trọng số mỗi từ = tần suất
trong văn bản × nghịch đảo số văn bản chứa nó. So bằng cosine. **Bản chất: trùng lặp từ
vựng.** Không có khái niệm chủ đề — "điện toán đám mây" và "cloud computing" là hai chiều
hoàn toàn khác nhau.

**M3 — NMF 12 chủ đề.** Phân rã ma trận văn bản × từ thành `V ≈ W · H` với mọi phần tử
không âm. `H` là 12 chủ đề (mỗi chủ đề một phân phối trên từ), `W` là tỷ lệ pha trộn chủ đề
của mỗi văn bản. So bằng cosine trên `W`. **Bản chất: trùng lặp chủ đề**, lỏng hơn M2 — hai
văn bản dùng từ khác nhau nhưng cùng chủ đề vẫn giống nhau.

Ràng buộc không âm là lý do chọn NMF thay vì SVD/LSA: hệ số âm trong "pha trộn chủ đề"
không diễn giải được. So với LDA, NMF xác định được với seed cố định và không cần giả định
phân phối Dirichlet mà cỡ mẫu này không kiểm chứng nổi.

### 6.3 Vấn đề phải xử lý trước: độ dài (R-2 lần nữa)

Độ dài context mỗi ô **tăng đơn điệu** qua các năm (Kendall tau của trung vị = **+1,000**),
chênh từ 30 đến 66.086 token. Văn bản dài hơn dùng chung nhiều từ hơn **theo cấu trúc**, nên
một đường cong tương đồng văn bản thô đi lên là kết quả **được kỳ vọng ngay cả khi không có
hội tụ nào**.

Lấy mẫu lại ở độ dài gốc **không** sửa được — nó để nguyên bất bình đẳng độ dài. Chỗ sửa
phải nằm ở phép đo: mỗi văn bản được **rarefy** về **200 token** rút không hoàn lại từ chính
nó — đúng phương pháp chuẩn trong sinh thái học cho nỗ lực lấy mẫu không đều. Giữ 187/199
văn bản; 12 văn bản quá ngắn bị **loại và đếm**, không imputed ngầm.

Kết luận không được phép phụ thuộc tham số, nên ngân sách token quét {200, 300, 500, 1000}:
TF-IDF cho cùng kết luận ở **cả 4** mức, NMF ở **3/4** (ở 1.000 token năm ít nhất chỉ còn 4
ngân hàng). Vì vậy mức tăng của NMF được báo cáo là **yếu**.

### 6.4 Kết quả

| Mô hình | Mức thô | tau | So với null | Số năm khác null |
|---|---|---:|---|---:|
| M1 Jaccard | 0,354→0,617 tăng | +0,689 | **trên** null | 1/10 |
| M2 TF-IDF | 0,171→0,165 flat | −0,200 | **dưới** null | 10/10 |
| M3 NMF | 0,258→0,512 tăng | +0,556 | **dưới** null | 10/10 |

Ba mô hình, ba công cụ độc lập, **cùng một kết luận**: không có bằng chứng hội tụ vượt mức
ngẫu nhiên. Đồng thời ba mô hình **xếp hạng các cặp ngân hàng rất khác nhau** — nên không
mô hình nào được trình bày như "đáp án", và `method_comparison_report.md` báo cáo cả mức
bất đồng.

*Nguồn: `outputs/method_comparison/`.*

---

## Phần 7 — Bảng tra nhanh

| Quyết định | Đã chọn | Phương án loại | Lý do quyết định |
|---|---|---|---|
| Thước đo tương đồng | **Jaccard** | cosine, IDF-Jaccard, Ruzicka | Khớp nguyên thuỷ nhị phân; bỏ qua đồng-vắng mặt; bất biến độ dài (R-1, R-2) |
| Mốc đối chứng | **Curveball 200 lần/năm** | hoán vị nhãn, ER, configuration | Chỉ nó giữ **chính xác cả hai biên** — bắt buộc vì R-3 |
| Ngưỡng cạnh | **Suy từ null, p95** | percentile, topk, absolute | Ba họ kia cần một con số không có cơ sở; ngưỡng thật biến thiên 0,636→0,870 |
| Mạng chính | **Có trọng số** | nhị phân hoá | Không cần ngưỡng nào cả |
| Phân cụm | **Louvain có trọng số** | Leiden, Girvan-Newman | Chạy thẳng trên trọng số; không cần biết trước số cụm; n=27 không cần Leiden |
| Kiểm định xu hướng | **Mann-Kendall** | OLS | n=10 không kiểm chứng nổi giả định của OLS |
| Phân loại trạng thái | **Luật từ khoá** | BERT/PhoBERT, học giám sát | Không có nhãn huấn luyện (R-4); luật truy vết được |
| Khoảng tin cậy | **Wilson** | xấp xỉ chuẩn | Đúng với n nhỏ và tỷ lệ gần 0/1 |
| Mô hình đối chứng | **TF-IDF + NMF** | chỉ dùng Jaccard | Không dùng taxonomy → không thừa hưởng sai sót từ điển |
| Chuẩn hoá độ dài | **Rarefy 200 token** | lấy mẫu ở độ dài gốc | Cái kia để nguyên bất bình đẳng độ dài (R-2) |

---

## Phần 8 — Điều tài liệu này không khẳng định

1. **Không khẳng định đây là bộ mô hình duy nhất đúng.** Nó khẳng định mỗi lựa chọn có lý
   do truy được, và các phương án chính đã được chạy thật chứ không bị bỏ qua.
2. **Không khẳng định đo được việc áp dụng công nghệ.** Ngữ liệu là văn bản báo cáo. Cạnh
   đo tương đồng **công bố**. Một ngân hàng mạnh về quan hệ nhà đầu tư và một ngân hàng
   mạnh về kỹ thuật là không phân biệt được ở đây.
3. **Không khẳng định bộ phân loại trạng thái đáng tin ở cấp bản ghi.** Nó không đáng tin
   (Phần 5.3) — đó là lý do kết quả mạng được dựng sao cho không phụ thuộc vào nó.
