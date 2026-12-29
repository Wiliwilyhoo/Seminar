# Hỏi đáp khi bảo vệ đề tài

Đề tài: mạng tương đồng công bố FinTech của 27 ngân hàng thương mại Việt Nam, 2016–2025.

Mỗi câu có phần trả lời ngắn để nói, và nơi để mở ra nếu thầy hỏi sâu hơn. Các số khớp với `outputs/` ngày
2026-12-29. PR là viết tắt của `PROJECT_REPORT.md`, HD là `HUONG_DAN_VA_PHAN_TICH.md`.

## Năm câu cần thuộc

1. **Đề tài đo gì?** Mức giống nhau về những công nghệ mà ngân hàng *nhắc tới trong báo cáo thường niên*.
2. **Kết quả?** Độ tương đồng tăng từ 0,314 (2016) lên 0,559 (2025), tăng 78%.
3. **Vì sao tăng?** Các ngân hàng nhắc nhiều công nghệ hơn: trung bình từ 5,3 lên 15,9 trên 25.
4. **Có phải hội tụ chiến lược không?** Chưa có bằng chứng. 9/10 năm không khác mức ngẫu nhiên.
5. **Giới hạn lớn nhất?** Đo việc *công bố*, không đo việc *triển khai*.

---

## A. Đề tài và ý nghĩa

**1. Câu hỏi nghiên cứu là gì?**
Theo thời gian, nội dung công bố về FinTech của các ngân hàng có giống nhau hơn không? Nếu có, mức giống nhau
đó có vượt quá phần đến từ việc ai cũng viết nhiều hơn không?
*Xem: PR §1.1.*

**2. Đóng góp mới là gì?**
Đề tài không dừng ở việc thấy chỉ số tăng, mà so nó với một mốc ngẫu nhiên. Nếu chỉ nhìn mức tăng 78% thì dễ
kết luận nhầm là các ngân hàng đang hội tụ.
*Xem: PR Phần VII.*

**3. Vì sao dùng mạng, không dùng bảng thống kê thường?**
Vì câu hỏi nói về quan hệ giữa các ngân hàng. Trong mạng, mỗi ngân hàng là một nút, mỗi cạnh là mức giống nhau
của một cặp. Nhờ đó thấy được ai giống nhiều ngân hàng khác và có hình thành nhóm hay không.

**4. Kết quả này có ích cho ai?**
Cho người đọc báo cáo ngân hàng, như nhà đầu tư, nhà nghiên cứu và cơ quan quản lý: báo cáo giống nhau hơn
không đồng nghĩa với chiến lược giống nhau. Đề tài không dùng để xếp hạng ngân hàng nào số hóa tốt hơn.

## B. Dữ liệu

**5. Dữ liệu lấy từ đâu?**
268 báo cáo thường niên của 27 ngân hàng, đủ 268/270 ô, gồm khoảng 13,9 triệu từ. Phần lớn (265) có nguồn từ
Vietstock. Thiếu VBB 2016 và PGB 2017.
*Xem: `THU_THAP_VA_XU_LY_DU_LIEU.md`, `outputs/audit/report_coverage.csv`.*

**6. Vì sao chọn báo cáo thường niên?**
Hầu như ngân hàng nào cũng có mỗi năm một bản, và nội dung bao quát toàn bộ hoạt động, nên so sánh được giữa
các ngân hàng và qua các năm. Tin tức thì tùy báo chí đưa nhiều hay ít.

**7. Hai báo cáo thiếu được xử lý thế nào?**
Để trống, không ghi là 0. Ghi 0 sẽ có nghĩa là "ngân hàng không nhắc công nghệ nào", điều mình không biết. Khi
bỏ hẳn hai năm 2016 và 2017, xu hướng vẫn tăng (τ = 0,786; p = 0,006).
*Xem: PR Phase 04 và Phase 09, kiểm định R4.*

**8. Vì sao không có kết quả 2026?**
Báo cáo năm 2026 chưa phát hành. Tin tức 2026 chỉ là phụ lục vì đo thứ khác: năm 2025, trên 19 ngân hàng có cả
hai nguồn, tin tức cho trung bình 3,7 từ khóa, còn báo cáo cho 18,2.
*Xem: notebook 09b.*

**9. Báo cáo dạng ảnh thì sao?**
70/268 báo cáo phải nhận dạng chữ (OCR), trung bình 27.297 từ, so với 60.568 từ ở báo cáo đọc được trực tiếp.
Vì vậy một số ngân hàng có thể bị đếm thiếu. Khi loại cả 70 báo cáo này, xu hướng vẫn tăng (τ = 0,689;
p = 0,005).
*Xem: PR Phase 09, kiểm định R7.*

**10. Em tự trích dữ liệu từ PDF à?**
Không hoàn toàn. Phần lớn số đếm kế thừa từ bộ dữ liệu có sẵn, chưa tìm thấy code gốc. Notebook 00 viết lại bộ
đếm và thử trên 30 báo cáo: trùng 99,7% về có/không, 98,3% về đúng số lần. Bài thử này chưa gồm báo cáo OCR.
Mười báo cáo năm 2024–2025 được đếm bằng bộ đếm mới.
*Xem: PR §2.4, notebook 00.*

**11. Vì sao thay 10 báo cáo?**
Dữ liệu ban đầu dùng báo cáo phát triển bền vững ở 10 ô, là loại báo cáo ngắn hơn và tập trung vào môi trường,
xã hội. So hai loại với nhau thì không công bằng: TCB 2025 chỉ có 12 công nghệ theo báo cáo bền vững, nhưng có
24 theo báo cáo thường niên. Kết luận chung không đổi sau khi thay.
*Xem: `outputs/report_replacement/comparison_old_new.csv`.*

## C. Phương pháp

**12. 25 công nghệ và bộ từ khóa lấy từ đâu?**
Có sẵn trong bộ dữ liệu, gồm 164 cụm từ tiếng Việt và tiếng Anh. Đề tài đối chiếu lại: 17 công nghệ có trong
Quyết định 810/QĐ-NHNN, 6 có trong phân loại của FSB, 2 chỉ dựa vào tài liệu nghiên cứu. Chỉ giữ 17 công nghệ
theo Quyết định 810 thì xu hướng vẫn tăng (τ = 0,867).
*Xem: PR §2.3, `configs/taxonomy_axis.csv`.*

**13. Jaccard là gì, vì sao chọn nó?**
Là số công nghệ cả hai ngân hàng cùng nhắc, chia cho số công nghệ mà ít nhất một bên nhắc. Ví dụ A nhắc 10, B
nhắc 12, trùng 8 thì Jaccard = 8 / (10 + 12 − 8) = 0,57. Chỉ số này không coi việc cả hai cùng *không* nhắc là
giống nhau.
*Xem: HD mục C6, notebook 05.*

**14. Đổi sang chỉ số khác thì sao?**
Bốn chỉ số (Jaccard, Jaccard trọng số IDF, cosine, Weighted Jaccard) đều cho xu hướng tăng. Tuy nhiên chúng
không xếp hạng các cặp giống nhau: tương quan giữa Jaccard và cosine chỉ là 0,51. Vì vậy em kết luận về xu
hướng chung, không kết luận chắc về từng cặp.

**15. "So với ngẫu nhiên" nghĩa là gì?**
Máy xáo lại việc ngân hàng nào nhắc công nghệ nào, nhưng giữ nguyên hai điều: mỗi ngân hàng vẫn nhắc đúng số
công nghệ đó, và mỗi công nghệ vẫn có đúng số ngân hàng nhắc. Làm 200 lần mỗi năm. Nếu số thật nằm trong
khoảng ngẫu nhiên thì mức giống nhau đã được giải thích bằng hai điều này.
*Xem: HD mục C7, notebook 08.*

**16. Kendall τ là gì?**
Đo xem một chuỗi có tăng đều theo thời gian không: +1 là năm nào cũng tăng, −1 là năm nào cũng giảm. Ở đây
τ = 0,822 (p = 0,0004). Vì chỉ có 10 năm và các năm liền nhau có liên quan, p nên hiểu là tham khảo.

**17. TF-IDF và NMF dùng làm gì?**
Để kiểm tra kết quả có phụ thuộc danh sách 25 công nghệ không, vì hai cách này đọc thẳng câu chữ. TF-IDF cho
thấy *không tăng* (τ = −0,200; p = 0,48). NMF có tăng (τ = 0,556; p = 0,029) nhưng yếu: chỉ giữ được ở 3/4 mức
kiểm tra. Cả hai chạy trên các đoạn trích, không phải toàn văn.
*Xem: notebook 13.*

**18. Vì sao không dùng học máy hiện đại như BERT?**
Dữ liệu chỉ có đoạn ngắn quanh từ khóa, không có toàn văn, nên mô hình ngôn ngữ khó phát huy. Cách đếm từ khóa
cũng dễ kiểm tra lại từng con số. Đây là hướng mở rộng khi có đủ toàn văn.

## D. Kết quả

**19. Tăng 78% mà lại nói không hội tụ, có mâu thuẫn không?**
Không. Khi mỗi ngân hàng chỉ nhắc 5/25 công nghệ thì ít trùng nhau, còn khi nhắc 16/25 thì buộc phải trùng
nhiều. Mức ngẫu nhiên cũng tăng gần y như vậy: năm 2025 số thật là 0,559, mức ngẫu nhiên cũng là 0,559.

**20. Năm 2019 có khác ngẫu nhiên, sao không coi là hội tụ?**
Chênh lệch rất nhỏ (0,410 so với 0,404), và chỉ xảy ra một năm trong mười. Phần chênh lệch này còn giảm dần
theo thời gian (τ = −0,644; p = 0,009).

**21. Vậy em đã chứng minh các ngân hàng không hội tụ?**
Chưa. Em chỉ nói *chưa tìm thấy bằng chứng*. Cách so sánh giữ nguyên độ phổ biến của từng công nghệ, nên nếu
mọi ngân hàng cùng đổ về vài công nghệ, phần đó đã bị tính vào mức ngẫu nhiên.
*Xem: PR §6.2 (2).*

**22. Có nhóm ngân hàng nào nổi lên không?**
Không có nhóm rõ. Năm 2025 thuật toán chia thành hai cụm (11 và 16 ngân hàng), nhưng chỉ số phân cụm rất thấp:
0,022, giảm từ 0,049 năm 2016. Cụm cũng thay đổi qua các năm nên không gọi là nhóm chiến lược.
*Xem: HD mục A3.*

**23. Ngân hàng nào nhắc nhiều công nghệ nhất, ít nhất?**
Năm 2025: TCB 24, VPB 23, SSB 22; ít nhất là SGB 6, TPB và VAB 7. Đây là số công nghệ *được viết trong báo
cáo*. TPB có 7 không có nghĩa là TPB yếu về công nghệ.

**24. Năm 2025 giảm so với 2024, ngành chững lại à?**
Chưa đủ căn cứ. Trung bình giảm từ 16,8 xuống 15,9 công nghệ, không có ý nghĩa thống kê (p = 0,13).

**25. Công nghệ nào tăng nhanh?**
AI tăng từ 4% số ngân hàng (2016) lên 89% (2025), hệ sinh thái số từ 0 lên 93%, an ninh mạng từ 54% lên 96%.
Internet Banking giảm từ 85% xuống 63%, có thể do ngân hàng chuyển sang dùng từ "ngân hàng số".
*Xem: HD mục A6, hình F04.*

## E. Câu hỏi khó về độ tin cậy

**26. Báo cáo dài hơn thì nhắc nhiều hơn, kết quả có bị lệch không?**
Có, và đó là lý do phải so với ngẫu nhiên. Số công nghệ được nhắc tương quan 0,66 với số từ của báo cáo. Vì
cách so sánh giữ nguyên số công nghệ của từng ngân hàng, ảnh hưởng của độ dài lên con số này đã được tính tới.

**27. Kết quả có bền không?**
Em thử 38 cách làm khác với kết quả gốc: đổi chỉ số, đổi ngưỡng, bỏ báo cáo OCR, bỏ từng công nghệ. Có 30 cách
cho xu hướng tăng, 8 cách đi ngang, không cách nào giảm. Tám cách đi ngang đều do cách cắt cạnh: 5 cách cố định
sẵn tỷ lệ cạnh, 3 cách so với ngẫu nhiên. Lưu ý: các phép thử này kiểm tra xu hướng thô, không thay cho phép so
với ngẫu nhiên.
*Xem: `outputs/robustness/robustness_report.md`.*

**28. Phần phân loại "đã triển khai" chính xác không?**
Không cao: 0,363 trên 256 câu mẫu còn trong ngữ liệu, và nhãn đối chiếu do AI gán, chưa có người gán lại.
Nhưng con số đó hiểu sai thì oan cho bộ luật. `MENTIONED` không phải một lớp — nó là nhánh *không luật nào
khớp*. Chỉ xét 154 câu mà bộ luật thực sự ra quyết định thì accuracy là **0,474**, kappa 0,294. Còn trong 102
câu không luật nào khớp, 59 câu thực sự có trạng thái. Nên lỗi nằm ở **độ phủ** — luật không nổ trên 64% ngữ
liệu — chứ không phải nó đoán sai. Vì vậy em chỉ để phần này ở mức bổ trợ. Kết quả chính chỉ dùng "có nhắc hay
không" nên không bị ảnh hưởng.
*Xem: PR §6.1, Phụ lục B, `outputs/fintech/validation_populations.csv`.*

**29. Đếm từ khóa có đếm nhầm không?**
Có. Ví dụ khẩu hiệu "Ngân hàng số 1" bị đếm thành "ngân hàng số", chiếm 85/105 lượt ở VCB năm 2022. Kết quả
chính ít bị ảnh hưởng vì chỉ xét có/không. Các phương pháp dùng số lượt thì bị lệch nhiều hơn.

**30. Kết quả này có suy ra cho mọi ngân hàng không?**
Không. Đề tài chỉ mô tả 27 ngân hàng được chọn trong giai đoạn 2016–2025.

**31. Có kết luận nhân quả nào không, ví dụ nhờ Quyết định 810?**
Không. Đề tài chỉ mô tả xu hướng. Chính sách chung có thể khiến nhiều ngân hàng cùng nhắc một công nghệ, nhưng
dữ liệu này không tách được ảnh hưởng đó.

**32. Em có dùng AI để làm không?**
Trả lời đúng thực tế: 300 nhãn đối chiếu do AI gán (đã ghi trong tài liệu), và AI có hỗ trợ viết code, viết
tài liệu. Nên kèm phần việc bạn tự làm, tự kiểm tra và tự quyết định.

**33. Nếu làm tiếp, em sẽ làm gì?**
(1) Nhờ người đọc gán lại 300 nhãn. (2) Lấy toàn văn báo cáo để đo nội dung nói sâu đến đâu. (3) Thêm biến quy
mô, sở hữu và chi phí công nghệ để giải thích vì sao hai ngân hàng giống nhau.
*Xem: HD Phần D.*

---

## Những câu không nên nói

| Đừng nói | Nên nói |
|---|---|
| Các ngân hàng *ứng dụng* FinTech ngày càng giống nhau | Các ngân hàng *công bố* về FinTech ngày càng giống nhau |
| Đã chứng minh không có hội tụ | Chưa tìm thấy bằng chứng hội tụ vượt mức ngẫu nhiên |
| TCB dẫn đầu về chuyển đổi số | Báo cáo của TCB nhắc tới nhiều công nghệ nhất |
| TCB, MSB, VPB giảm mạnh năm 2025 | Theo báo cáo thường niên: TCB 24 → 24, VPB 22 → 23, MSB 24 → 21 |
| Ngân hàng đi sau đang bắt kịp | Chưa đủ căn cứ (p = 0,59 tính từ 2016; p = 0,09 tính từ 2017) |
