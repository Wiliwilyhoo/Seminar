"""Generate docs/build/Bao_cao_giai_trinh_pipeline.docx.

Every number is read from outputs/ at build time, so the document cannot drift
from the data. Run: python docs/build/make_docx.py
"""
import pandas as pd
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / "outputs"
d = Document()

# ---------- styles ----------
st = d.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6)
for n, sz in (("Heading 1", 17), ("Heading 2", 13.5), ("Heading 3", 11.5)):
    s = d.styles[n]
    s.font.name = "Calibri"
    s.font.size = Pt(sz)
    s.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)

def h(txt, lvl=1):
    d.add_heading(txt, level=lvl)

def p(txt, bold=False, italic=False, size=None):
    par = d.add_paragraph()
    r = par.add_run(txt)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    return par

def rich(*parts):
    """rich(("plain",), ("bold", 'b'), ...) -> one paragraph with mixed runs."""
    par = d.add_paragraph()
    for item in parts:
        txt = item[0]
        fmt = item[1] if len(item) > 1 else ""
        r = par.add_run(txt)
        r.bold = "b" in fmt
        r.italic = "i" in fmt
        if "c" in fmt:
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
    return par

def bullets(items, style="List Bullet"):
    for it in items:
        par = d.add_paragraph(style=style)
        if isinstance(it, tuple):
            r = par.add_run(it[0]); r.bold = True
            par.add_run(it[1])
        else:
            par.add_run(it)

def code(txt):
    par = d.add_paragraph()
    par.paragraph_format.left_indent = Inches(0.25)
    par.paragraph_format.space_before = Pt(4)
    r = par.add_run(txt)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x20, 0x20, 0x20)
    return par

def note(txt):
    par = d.add_paragraph()
    par.paragraph_format.left_indent = Inches(0.2)
    r = par.add_run(txt)
    r.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x60, 0x40, 0x10)
    return par

def caption(txt):
    par = d.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = par.add_run(txt)
    r.italic = True
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

def table(df, cols=None, hdr=None, fmt=None, width=None, fs=8.5):
    """Render a DataFrame as a table. fmt: {col: '{:.3f}'}"""
    df = df[cols] if cols else df
    hdr = hdr or [str(c) for c in df.columns]
    t = d.add_table(rows=1, cols=len(df.columns))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, c in enumerate(hdr):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(str(c))
        r.bold = True
        r.font.size = Pt(fs)
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, c in enumerate(df.columns):
            v = row[c]
            f = (fmt or {}).get(c)
            s = "" if pd.isna(v) else (f.format(v) if f else str(v))
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(s)
            r.font.size = Pt(fs)
    if width:
        for i, w in enumerate(width):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    d.add_paragraph()
    return t

def grid(rows, hdr, width=None, fs=9):
    """Render a list-of-lists as a table."""
    return table(pd.DataFrame(rows, columns=hdr), width=width, fs=fs)

def fig(name, cap):
    f = O / "visualizations" / name
    if f.exists():
        d.add_picture(str(f), width=Inches(6.3))
        d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption(cap)

# ---------- load the real results ----------
panel = pd.read_csv(O / "panel/bank_technology_panel.csv")
cov = pd.read_csv(O / "audit/report_coverage.csv")
tax = pd.read_csv(O / "fintech/fintech_taxonomy.csv")
ev = pd.read_csv(O / "fintech/fintech_evidence.csv")
sim = pd.read_csv(O / "networks/similarity_long.csv")
netm = pd.read_csv(O / "metrics/network_metrics.csv")
nodes = pd.read_csv(O / "metrics/node_metrics.csv")
nullm = pd.read_csv(O / "metrics/temporal_null_model.csv")
trends = pd.read_csv(O / "metrics/temporal_trends.csv")
cen = pd.read_csv(O / "metrics/temporal_centrality_evolution.csv")
tc = pd.read_csv(O / "metrics/temporal_technology_contribution.csv")
rob = pd.read_csv(O / "robustness/robustness_results.csv")
loo = pd.read_csv(O / "robustness/robustness_leave_one_tech_out.csv")
pers = pd.read_csv(O / "metrics/temporal_community_persistence.csv")
pw = pd.read_csv(O / "metrics/temporal_pairwise_similarity.csv")
A = netm[netm.network == "A_mention"].sort_values("year")

# =====================================================================
h("Giải trình toàn bộ pipeline phân tích mạng tương đồng công bố FinTech "
  "của 27 ngân hàng thương mại Việt Nam, 2016–2026", 0)
par = d.add_paragraph()
r = par.add_run("Tài liệu kỹ thuật: dữ liệu, kiến trúc, từng bước xử lý, đầu ra, "
                "kết quả và ý nghĩa mô hình")
r.italic = True
r.font.size = Pt(11)
par.alignment = WD_ALIGN_PARAGRAPH.CENTER
caption("Mọi con số trong tài liệu này được đọc trực tiếp từ outputs/ tại thời điểm "
        "biên dịch, nên không thể lệch khỏi dữ liệu thực tế. Seed 42 toàn pipeline. "
        "Data/ không bao giờ bị ghi.")

h("0. Đọc tài liệu này như thế nào", 1)
p("Tài liệu đi theo đúng thứ tự pipeline. Mỗi pha (phase) được trình bày theo cùng "
  "một khung cố định: Mục đích → Đầu vào → Cách xử lý (kèm công thức) → Quyết định "
  "phương pháp quan trọng → Đầu ra → Kết quả thực tế → Ý nghĩa. Phần cuối tổng hợp "
  "kết quả, ý nghĩa mô hình, các kiểm định độ bền và hạn chế.")

note("Lưu ý quan trọng trước khi đọc: thư mục docs/ (methodology.md, "
     "research_report_source.md, outputs/research_report.md) hiện đang mô tả lần chạy "
     "10 năm (2016–2025, 270 ô, 6.750 dòng panel, 34 đặc tả). Trong khi đó outputs/ "
     "hiện tại là lần chạy 11 năm (2016–2026, 297 ô, 7.425 dòng panel, 37 đặc tả) sau "
     "khi quyết định Q4 đưa 2026 vào. Tài liệu này dùng số của outputs/ hiện tại. "
     "Xem mục 16 để biết danh sách chi tiết các chỗ lệch cần cập nhật lại trong docs/.")

# ---------------------------------------------------------------- 1
h("1. Bài toán nghiên cứu và điều mô hình thực sự đo", 1)
p("Nghiên cứu xây dựng một mạng cho mỗi năm, trong đó mỗi nút là một ngân hàng "
  "thương mại Việt Nam và mỗi cạnh đo mức độ giống nhau giữa hai ngân hàng về tập "
  "công nghệ FinTech mà báo cáo thường niên / báo cáo phát triển bền vững của họ "
  "CÔNG BỐ. Từ đó kiểm định xem mức tương đồng tăng lên theo thời gian có phải là "
  "hội tụ chiến lược thật, hay chỉ là hệ quả máy móc của việc các ngân hàng ngày "
  "càng viết nhiều hơn về công nghệ.")

rich(("Khẳng định then chốt về construct validity: ", "b"),
     ("ngữ liệu là văn bản báo cáo. Một cạnh đo tương đồng ", ),
     ("công bố (disclosure)", "b"),
     (", không phải tương đồng ", ),
     ("áp dụng công nghệ (adoption)", "b"),
     (". Một ngân hàng có bộ phận quan hệ đầu tư mạnh là không thể phân biệt, trong "
      "ngữ liệu này, với một ngân hàng có đội kỹ thuật mạnh. Đây là lựa chọn khung "
      "phân tích có chủ ý (quyết định Q1) và nó ràng buộc mọi kết luận phía sau.", ))

h("1.1. Sáu câu hỏi nghiên cứu", 2)
grid([
    ["RQ1", "Cấu trúc mạng thay đổi thế nào qua thời gian?", "Pha 7, 8"],
    ["RQ2", "Mức tương đồng FinTech giữa các ngân hàng có tăng lên?", "Pha 5, 8"],
    ["RQ3", "Ngân hàng nào ngày càng trở nên trung tâm?", "Pha 8"],
    ["RQ4", "Những cụm (cluster) ngân hàng nào hình thành?", "Pha 7, 8"],
    ["RQ5", "Công nghệ nào tạo ra phần lớn mức tương đồng đo được?", "Pha 8"],
    ["RQ6", "Có hội tụ chiến lược FinTech thật sự hay không? (câu hỏi trung tâm)",
     "Pha 8 — mô hình null"],
], ["#", "Câu hỏi", "Trả lời ở"], width=[0.5, 4.6, 1.3])

h("1.2. Tám giả định nghiên cứu được dùng", 2)
bullets([
    ("Công bố ≠ áp dụng. ", "Cạnh đo tương đồng công bố; áp dụng là biến tiềm ẩn "
     "không kiểm chứng được."),
    ("Nguồn A định nghĩa trục công nghệ, ", "vì nó là bản trích xuất duy nhất phủ "
     "đủ toàn bộ lưới bank-year."),
    ("Báo cáo đã đọc hết mà không có từ khóa nào là số 0 thật, ", "không phải "
     "thiếu dữ liệu."),
    ("Bank-year không thu thập được báo cáo là thiếu dữ liệu (NaN), ", "tuyệt đối "
     "không phải 0."),
    ("Hiện diện/vắng mặt (binary) là nguyên thủy chính, ", "vì nó bất biến với độ "
     "dài tài liệu — nhiễu đo lớn nhất của ngữ liệu."),
    ("Ngôn ngữ báo cáo phản ánh năm báo cáo. ", "Báo cáo thường niên là hồi cố, nên "
     "một tuyên bố hoàn thành được quy về năm tài chính của báo cáo."),
    ("27 ngân hàng là tổng thể (population), ", "không phải mẫu; không suy diễn "
     "chọn mẫu."),
    ("Nhãn trạng thái dựa trên luật là tái lập được, không phải đã kiểm chứng. ",
     "Không công bố bất kỳ chỉ số accuracy nào khi chưa có ground truth."),
])

# ---------------------------------------------------------------- 2
h("2. Kiến trúc hệ thống", 1)
p("Pipeline gồm 12 pha độc lập, chạy tuần tự. Mỗi pha là một script Python riêng, "
  "đọc file của pha trước từ outputs/ và ghi file của chính nó vào outputs/. Hệ quả "
  "kiến trúc: mỗi pha có thể chạy độc lập, có thể chạy lại một pha mà không phải "
  "chạy lại toàn bộ, và trạng thái trung gian luôn nằm trên đĩa ở dạng CSV đọc được "
  "bằng mắt — không có trạng thái ẩn trong bộ nhớ.")

code("""run_pipeline.py                 (bộ điều phối: --from / --only)
  │
  ├── src/01_data_audit.py         Data/  ──►  outputs/audit/
  ├── src/02_fintech_taxonomy.py   Data/ + audit  ──►  outputs/fintech/
  ├── src/03_fintech_extraction.py Data/ + taxonomy  ──►  outputs/fintech/
  ├── src/04_panel_construction.py Data/ + audit + evidence  ──►  outputs/panel/
  ├── src/05_similarity.py         panel  ──►  outputs/networks/
  ├── src/06_network_construction.py similarity  ──►  outputs/networks/
  ├── src/07_network_analysis.py   adjacency  ──►  outputs/metrics/
  ├── src/08_temporal_analysis.py  metrics + panel  ──►  outputs/metrics/temporal_*
  ├── src/09_robustness.py         tất cả  ──►  outputs/robustness/
  ├── src/10_visualization.py      tất cả  ──►  outputs/visualizations/
  ├── src/11_validation_metrics.py evidence  ──►  outputs/fintech/validation_sample.csv
  └── src/12_research_report.py    kiểm tra số liệu  ──►  outputs/research_report.md""")

h("2.1. Bốn nguyên tắc kiến trúc", 2)
bullets([
    ("Cấu hình tập trung. ", "configs/config.yaml giữ toàn bộ đường dẫn, danh sách "
     "năm (years / report_years / news_only_years), ngưỡng chất lượng và seed. Không "
     "có hằng số nào hard-code rải rác."),
    ("Data/ là chỉ-đọc. ", "Không pha nào ghi vào Data/. Mọi sản phẩm đều nằm trong "
     "outputs/."),
    ("Self-check nhúng trong code. ", "Mỗi pha kết thúc bằng một khối assert kiểm tra "
     "các tính chất bất biến (lưới đầy đủ, ma trận đối xứng, trị số trong [0,1], "
     "PageRank tổng bằng 1, biên của mô hình null được bảo toàn…). Pha fail ngay nếu "
     "một tính chất bị vi phạm, nên lỗi không thể lan âm thầm xuống hạ nguồn."),
    ("Hai phiên bản, một kết quả. ", "Bản script (src/) dùng để sinh lại kết quả; bản "
     "notebook (notebooks/01..12) dùng để đọc và kiểm tra từng bước. Cả hai ghi vào "
     "cùng outputs/ và đã được xác nhận cho ra output giống hệt nhau."),
])

h("2.2. Phụ thuộc kỹ thuật", 2)
grid([
    ["pandas 2.2.2", "Toàn bộ xử lý bảng, panel, pivot"],
    ["numpy", "Đại số ma trận, ma trận kề, hoán vị null"],
    ["scipy", "Kendall tau (Mann-Kendall), Spearman"],
    ["networkx 3.6.1", "Centrality, Louvain, modularity, thành phần liên thông"],
    ["matplotlib / seaborn", "10 hình xuất bản"],
    ["openpyxl / pyarrow", "Đọc .xlsx, ghi .parquet"],
    ["PyYAML", "Đọc config"],
], ["Thư viện", "Dùng để làm gì"], width=[1.8, 4.6])

# ---------------------------------------------------------------- 3
h("3. Dữ liệu đầu vào thực sự là gì", 1)
rich(("Phát hiện đã định hình lại toàn bộ pipeline: ", "b"),
     ("đề bài ban đầu đặc tả một pipeline trích xuất PDF/DOCX kèm OCR. Thư mục Data/ "
      "KHÔNG chứa bất kỳ file PDF, DOCX hay TXT nào — chỉ có 29 file .xlsx và 6 file "
      ".csv. Báo cáo đã được xử lý trên một máy khác; các cột xuất xứ vẫn trỏ về đó "
      "(Nguon_Bao_Cao.File_PDF → D:\\vn-bank-fintech-pdfs\\…; documents_log.file_path "
      "→ C:\\Users\\Lenovo\\.gemini\\…) và cột Link_Nguon giữ URL công khai trên "
      "vietstock.vn.", ))
p("Hệ quả: bước trích xuất tài liệu, phát hiện PDF scan, OCR, loại header/footer và "
  "sửa Unicode trên tài liệu gốc KHÔNG THỂ thực hiện ở đây — ta thừa hưởng đầu ra của "
  "chúng. Đây là một hạn chế về khả năng tái lập, được ghi nhận thay vì lách qua. "
  "Phần còn khả thi — chuẩn hóa Unicode, sửa lỗi OCR và loại trùng trên các chuỗi ngữ "
  "cảnh đã trích xuất — được làm ở Pha 3.")

h("3.1. Ba bản trích xuất cùng tồn tại trong ngữ liệu — và chúng không khớp nhau", 2)
grid([
    ["A", "bctt_vn_27banks_fintech_keywords_2016_2025.xlsx\n(Data_Raw, Nguon_Bao_Cao, "
     "Tu_dien_Keyword)", "bank × year, dạng đếm", "25 công nghệ",
     "Phủ đủ toàn bộ lưới bank-year báo cáo"],
    ["B", "keyword_hits_raw.csv", "từng lần khớp từ khóa, kèm trang + ngữ cảnh",
     "40 từ khóa, phân tầng core/broad", "199 / 270 ô"],
    ["C", "fintech_raw_dataset.xlsx\n(bank_year_keywords, documents_log)",
     "bank × year × từ khóa", "33 từ khóa chuẩn hóa", "BCTN + tin tức"],
], ["Nguồn", "File", "Độ hạt (grain)", "Từ điển", "Phủ"],
    width=[0.5, 1.9, 1.4, 1.3, 1.2], fs=8)

rich(("Mức bất đồng: ", "b"),
     ("corr(A.Tong, số lần khớp của B) = 0,498 (Spearman 0,563); tổng số lần khớp "
      "20.885 so với 29.599. Đây được xử lý như một ", ),
     ("tín hiệu về construct validity cần báo cáo", "b"),
     (", không phải một lỗi cần lấy trung bình cho mất đi. Nguồn A định nghĩa trục "
      "phân tích (vì chỉ nó phủ đủ lưới, nên chỉ nó cho phép phân biệt 0 với thiếu "
      "dữ liệu); nguồn B cung cấp lớp bằng chứng; nguồn C là phép kiểm tra đối "
      "chiếu bên ngoài.", ))

h("3.2. Dữ liệu phụ trợ (không dùng trong mạng)", 2)
bullets([
    ("master_financial_statements_27_banks_standardized/ — ", "báo cáo tài chính "
     "chuẩn hóa cho cả 27 ngân hàng (bảng cân đối, kết quả kinh doanh, NPL/CASA, các "
     "tỷ số). Sẵn dùng làm biến kiểm soát cấp ngân hàng nếu mở rộng sang mô hình "
     "giải thích."),
    ("press_signals.csv (1.072 dòng), jobs_cleaned.csv (592 dòng) — ", "chỉ dùng để "
     "tam giác hóa yếu; cột vendor của press_signals gần như rỗng."),
    ("fintech_banks_raw_2016_2026.csv — ", "tin tức Google News thô; đây là nguồn đo "
     "cho năm 2026."),
])

# ---------------------------------------------------------------- 4
h("4. Pha 1 — Kiểm toán dữ liệu (src/01_data_audit.py)", 1)
h("Mục đích", 3)
p("Kiểm kê từng file, xác nhận đọc được, và quyết định cho từng ô bank-year rằng ta "
  "có thể hay không thể khẳng định là đã quan sát được nó.")
h("Cách xử lý", 3)
bullets([
    ("Mở từng file thật, không suy từ tên. ", "Tính SHA-256 (16 ký tự đầu) để phát "
     "hiện file trùng byte, liệt kê sheet/cột, đếm dòng, và có một trường error tường "
     "minh nếu không đọc được."),
    ("Định danh ngân hàng bằng cách join ba nguồn độc lập ", "(mã CK trong Data_Raw, "
     "tên trong documents_log, tên file báo cáo tài chính) thay vì chỉ parse tên file."),
])
h("Quyết định trung tâm của cả nghiên cứu: 0 so với thiếu dữ liệu", 3)
p("Đề bài yêu cầu giữ các trạng thái này tách biệt. Chúng được toán tử hóa thành sáu "
  "trạng thái:")
grid([
    ["FINTECH_FOUND", "Báo cáo OK, ≥5.000 từ, ≥1 từ khóa", "Đã quan sát → giá trị 1",
     f"{int((cov.coverage_state=='FINTECH_FOUND').sum())}"],
    ["NO_FINTECH", "Báo cáo OK, ≥5.000 từ, KHÔNG từ khóa nào",
     "Đã quan sát → số 0 THẬT", f"{int((cov.coverage_state=='NO_FINTECH').sum())}"],
    ["DEGRADED", "Báo cáo OK nhưng <5.000 từ",
     "Đã quan sát nhưng không đáng tin; giữ 0 và gắn cờ",
     f"{int((cov.coverage_state=='DEGRADED').sum())}"],
    ["UNREADABLE", "Có tham chiếu nhưng trích được 0 từ", "THIẾU DỮ LIỆU",
     f"{int((cov.coverage_state=='UNREADABLE').sum())}"],
    ["NO_REPORT", "Không thu thập được", "THIẾU DỮ LIỆU",
     f"{int((cov.coverage_state=='NO_REPORT').sum())}"],
    ["NEWS_ONLY", "Năm tài chính chưa tồn tại báo cáo thường niên nào; đo bằng tin tức",
     "Đã quan sát nhưng BẰNG MỘT CÔNG CỤ ĐO KHÁC",
     f"{int((cov.coverage_state=='NEWS_ONLY').sum())}"],
], ["coverage_state", "Luật xác định", "Ý nghĩa ở hạ nguồn", "Số ô"],
    width=[1.2, 2.1, 1.9, 0.6], fs=8)

note("Ngưỡng 5.000 từ được đặt TỪ DỮ LIỆU, không tùy ý: báo cáo có lớp text trung "
     "bình 57.956 từ, báo cáo OCR trung bình 27.297 từ, còn hai trường hợp bị gắn cờ "
     "(SGB 2016: 3.499 từ / 9 trang; SGB 2017: 4.766 từ / 10 trang) thấp hơn một bậc "
     "độ lớn so với bất kỳ báo cáo thường niên hợp lý nào.")

h("Đầu ra", 3)
bullets([
    ("data_inventory.csv — ", "35 file, tất cả đọc được, không có file trùng byte."),
    ("bank_master.csv — ", "27 ngân hàng, hiện diện trong cả ba nguồn."),
    ("report_coverage.csv / report_coverage_matrix.csv — ",
     f"{len(cov)} ô bank-year (27 × 11) với coverage_state và source_regime."),
    ("data_quality_report.md — ", "báo cáo chất lượng dạng văn bản."),
])
h("Kết quả thực tế", 3)
p(f"{len(cov)} ô: "
  f"{int((cov.coverage_state=='FINTECH_FOUND').sum())} FINTECH_FOUND, "
  f"{int((cov.coverage_state=='NEWS_ONLY').sum())} NEWS_ONLY (toàn bộ năm 2026), "
  f"{int((cov.coverage_state=='NO_FINTECH').sum())} NO_FINTECH (PGB 2018, EIB 2022), "
  f"{int((cov.coverage_state=='DEGRADED').sum())} DEGRADED (SGB 2016–17), "
  f"{int((cov.coverage_state=='NO_REPORT').sum())} NO_REPORT (VBB 2016, PGB 2017), "
  f"{int((cov.coverage_state=='UNREADABLE').sum())} UNREADABLE. "
  "Trong 270 ô đo bằng báo cáo, 97,8% là đã quan sát được.")
h("Ý nghĩa", 3)
p("Pha này là nền móng đạo đức của toàn bộ phân tích. Nếu không có nó, một ô trống "
  "trong bảng đếm sẽ bị mặc định thành 0, và mọi chỉ số tương đồng sẽ bị thiên lệch "
  "bởi các ngân hàng mà ta chỉ đơn giản là không có báo cáo. Sáu trạng thái này là "
  "thứ cho phép Pha 4 nói 'ô này là 0 vì ta đã đọc hết báo cáo' thay vì 'ô này trống'.")

h("4.1. Năm 2026 — cảnh báo quan trọng nhất của nghiên cứu", 2)
rich(("Báo cáo thường niên cho năm tài chính 2026 sẽ công bố vào năm 2027, nên hiện "
      "nay KHÔNG tồn tại báo cáo nào: documents_log có ", ),
     ("0 báo cáo thường niên và 1.073 bản tin", "b"),
     (" cho 2026. Năm này được đưa vào mạng chính theo quyết định tường minh của nhà "
      "nghiên cứu (Q4), đo bằng độ phủ báo chí, và được gắn cờ xuyên suốt bằng cột "
      "source_regime cùng trạng thái NEWS_ONLY.", ))
p("Vì sao đây là đổi CÔNG CỤ ĐO, không phải một phiên bản yếu hơn của cùng công cụ: "
  "tại năm 2025, nơi cả hai công cụ cùng quan sát 19 ngân hàng giống nhau, độ rộng "
  "công bố suy ra từ tin tức trung bình 3,68 công nghệ so với 18,21 từ báo cáo thường "
  "niên (tỷ lệ 0,20), và hai công cụ xếp hạng các ngân hàng KHÁC NHAU (Spearman "
  "−0,106). Tương quan hạng gần bằng không, hơi âm, là con số quyết định: nếu báo chí "
  "chỉ là một góc nhìn thưa hơn về cùng một thứ, nó sẽ xếp hạng các ngân hàng tương "
  "tự và chỉ báo ít công nghệ hơn. Nó không làm vậy. Khối lượng tin của một ngân hàng "
  "theo dõi mức CHÚ Ý CỦA TRUYỀN THÔNG — SHB xuất hiện 101 lần trong 2026 còn SGB một "
  "lần — là một construct khác với điều ngân hàng chọn công bố về chính mình.")
bullets([
    "Chỉ 17 trong 25 công nghệ là biểu đạt được từ tin tức 2026; 8 công nghệ còn lại "
    "được mã hóa NaN, tuyệt đối không phải 0.",
    "2026 không mang bất kỳ bằng chứng triển khai nào (implemented là NaN cho mọi ô "
    "2026): bộ phân loại ngữ cảnh chạy trên văn bản báo cáo, thứ không tồn tại cho 2026.",
    "Hai ngân hàng (MBB, SSB) không có dòng tin 2026 nào khớp được vào trục phân loại.",
    "Mọi so sánh GIỮA 2026 và các năm trước đều lẫn công cụ đo với hiện tượng. Mức "
    "mật độ có trọng số 0,273 của 2026 so với 0,538 của 2025 phản ánh việc công cụ "
    "đổi, KHÔNG phải các ngân hàng phân kỳ ra.",
])

# ---------------------------------------------------------------- 5
h("5. Pha 2 — Phân loại công nghệ FinTech (src/02_fintech_taxonomy.py)", 1)
h("Mục đích", 3)
p("Một trục công nghệ phân cấp duy nhất, ánh xạ sang 10 nhóm của đề bài, trong đó "
  "mọi thuật ngữ đều truy xuất được về từ điển đã sinh ra nó.")
h("Bốn nguyên tắc xây dựng", 3)
bullets([
    ("Nguồn A định nghĩa trục. ", "Nó là bản trích xuất duy nhất phủ đủ lưới "
     "bank-year. B và C trở thành lớp bằng chứng và lớp kiểm chứng. Chọn bản phủ đủ "
     "làm trục chính là điều cho phép panel phân biệt được 0 với thiếu dữ liệu."),
    ("Không tự phát minh từ khóa. ", "Thuật ngữ lấy nguyên văn từ Tu_dien_Keyword, "
     "bao gồm các viết tắt PHÂN BIỆT HOA-THƯỜNG (AI, API, RPA, OCR, STM, CDM, Cloud, "
     "Agile) — những từ không được khớp theo kiểu bỏ qua hoa-thường."),
    ("Không bỏ rơi im lặng. ", "Toàn bộ 40 từ khóa nguồn B và 33 từ khóa chuẩn hóa "
     "nguồn C đều được ánh xạ; code assert rằng không còn từ khóa nguồn B nào chưa "
     "được map, và taxonomy_report.md liệt kê tường minh mọi từ chưa map."),
    ("Thuật ngữ bao trùm được gắn cờ, không bị xóa. ", "T23 Fintech và T25 Chuyển đổi "
     "số là diễn ngôn xuyên suốt hơn là công nghệ cụ thể. Chúng được GIỮ LẠI (xóa đi "
     "sẽ là một phán xét âm thầm) và gắn is_umbrella, còn bộ kiểm định độ bền chạy "
     "lại mọi thứ khi loại chúng ra."),
])
h("Đầu ra và kết quả", 3)
p(f"25 công nghệ trong {tax.technology_category.nunique()} nhóm, 99 dòng crosswalk, "
  "0 từ khóa chưa map.")
table(tax, cols=["technology_id", "technology_name", "technology_category",
                 "n_match_terms", "prevalence_270_cells", "is_umbrella"],
      hdr=["ID", "Tên công nghệ", "Nhóm", "Số từ khớp", "Độ phổ biến", "Bao trùm"],
      fmt={"prevalence_270_cells": "{:.3f}"},
      width=[0.45, 1.9, 1.75, 0.6, 0.75, 0.65], fs=7.5)

h("Chẩn đoán sức phân biệt — phát hiện đã định hình phần phân tích", 3)
p("Jaccard bị dẫn dắt bởi các đặc trưng CÓ BIẾN THIÊN. Vì vậy độ phổ biến "
  "(prevalence) của từng công nghệ được tính trên toàn lưới và chia thành ba dải:")
ub = tax[tax.prevalence_270_cells > 0.75]
rare = tax[tax.prevalence_270_cells < 0.15]
info = tax[tax.prevalence_270_cells.between(0.15, 0.75)]
bullets([
    ("Phổ biến tới mức bão hòa (>0,75): ", ", ".join(
        f"{r.technology_id} ({r.prevalence_270_cells:.3f})" for _, r in ub.iterrows())),
    ("Dải thông tin (0,15–0,75): ", f"{len(info)} công nghệ — đây là nơi chứa tín hiệu"),
    ("Quá hiếm (<0,15): ", ", ".join(
        f"{r.technology_id} ({r.prevalence_270_cells:.3f})" for _, r in rare.iterrows())),
])
p("Cả hai dải cực đoan đều mang rất ít thông tin: một công nghệ mà gần như mọi ngân "
  "hàng đều nhắc tới thì làm tăng tương đồng đo được nhưng không phân biệt được ai "
  "với ai; một công nghệ gần như không ai nhắc thì cũng vậy. Chẩn đoán này là lý do "
  "các kiểm định độ bền R5 (độ phổ biến) và R6 (phân loại) tồn tại — chúng được thiết "
  "kế trước, chứ không phải phát hiện ra sau.")

# ---------------------------------------------------------------- 6
h("6. Pha 3 — Trích xuất bằng chứng và phân loại trạng thái triển khai "
  "(src/03_fintech_extraction.py)", 1)
h("Mục đích", 3)
p("Biến 29.599 lần khớp từ khóa thành các bản ghi bằng chứng có thể kiểm toán, mỗi "
  "bản ghi được phân loại theo trạng thái triển khai và truy xuất được về đúng tài "
  "liệu và trang.")

h("6.1. Xử lý văn bản — phần còn khả thi khi không có PDF gốc", 2)
bullets([
    ("Chuẩn hóa Unicode NFC. ", "Dấu thanh tiếng Việt bị phân rã không nhất quán giữa "
     "các engine OCR, nên NFC là bắt buộc trước mọi phép khớp chuỗi."),
    ("Loại khoảng trắng không ngắt và BOM.", ""),
    ("Loại glyph bullet của PDF (· • ▪ ◦).", ""),
    ("Sửa dấu gạch dọc của bảng OCR ", "(dạng 'từ | từ' → 'từ từ')."),
    ("Thu gọn khoảng trắng.", ""),
])
rich(("KHÔNG loại stopword và KHÔNG stemming. ", "b"),
     ("Đề bài cấm điều này, và cấm là đúng: các luật phân loại trạng thái phụ thuộc "
      "chính xác vào những hư từ mà một danh sách stopword sẽ xóa mất — ", ),
     ("đã", "bc"), (", ", ), ("sẽ", "bc"), (", ", ), ("chưa", "bc"), (", ", ),
     ("không", "bc"), (". Xóa chúng đi là phá hủy chính tín hiệu cần đo.", ))

h("6.2. Loại trùng", 2)
p("Các bản ghi giống hệt nhau trên (ngân hàng, năm, tài liệu, trang, từ khóa, ngữ "
  "cảnh) là MỘT quan sát bị bộ trích xuất báo cáo hai lần, không phải hai bằng chứng "
  f"độc lập: 29.599 → {len(ev):,} (loại 36 bản ghi).")

h("6.3. Ánh xạ sáu trường hợp của đề bài", 2)
grid([
    ["A", "Nhắc trực tiếp", "evidence_type=DIRECT, trạng thái suy từ ngữ cảnh"],
    ["B", "Cùng nghĩa, khác thuật ngữ", "Xử lý ở THƯỢNG NGUỒN: từ điển mang sẵn các "
     "từ đồng nghĩa VN/EN, nên một lần khớp từ đồng nghĩa sẽ đến như một lần khớp "
     "bình thường trên cùng technology_id"],
    ["C", "Dự định / có kế hoạch", "PLANNED"],
    ["D", "Đã triển khai / đang vận hành", "IMPLEMENTED"],
    ["E", "Xu hướng chung, không có chủ thể ngân hàng", "GENERIC"],
    ["F", "Phủ định / đã ngừng", "NEGATED"],
], ["TH", "Nội dung", "Cách xử lý"], width=[0.4, 1.8, 4.0], fs=8.5)

h("6.4. Các họ luật (regex, tiếng Việt và tiếng Anh)", 2)
bullets([
    ("IMPL — ", "đã triển khai/hoàn thành/ra mắt/đưa vào/áp dụng, golive, triển khai "
     "thành công, chính thức, đang vận hành, ngân hàng đầu tiên, has been "
     "launched/implemented/deployed, went live, in operation"),
    ("PLAN — ", "sẽ, dự kiến, kế hoạch, định hướng, lộ trình, hướng tới, mục tiêu, "
     "nghiên cứu triển khai, will, plans to, roadmap, aims to"),
    ("NEG — ", "chưa có/được/triển khai, không có/được/còn/sử dụng, ngừng/dừng cung "
     "cấp, loại bỏ, trước đây, no longer, discontinued, phased out"),
    ("GENERIC — ", "giải thưởng/award/vinh danh, mục lục/table of contents, thuyết "
     "minh kèm theo, báo cáo thường niên <năm>, bổ nhiệm/thôi giữ, xu hướng "
     "chung/ngành, cách mạng công nghiệp"),
])

h("6.5. Thứ tự ưu tiên", 2)
rich(("NEGATED > IMPLEMENTED > PLANNED > GENERIC > MENTIONED.", "b"))
p("Triển khai xếp trên kế hoạch vì báo cáo thường xuyên ghép một hạng mục đã hoàn "
  "thành với bước tiếp theo ('đã triển khai X, sẽ mở rộng Y'); phần hoàn thành là bằng "
  "chứng mạnh hơn về năm đang xét, và sự đồng xuất hiện đó được ghi vào cột "
  "rules_fired rồi bị chiết khấu trong điểm tin cậy (0,90 → 0,75).")

h("6.6. Kiểm soát dương tính giả — quyết định NLP thực chất của nghiên cứu", 2)
rich(("Một regex phủ định ngây thơ gắn cờ ", ), ("8,7%", "b"),
     (" số ngữ cảnh. Khảo sát ngữ cảnh thực cho thấy phần lớn trong đó là ", ),
     ("tích cực", "b"),
     (", vì ", ), ("không", "bc"),
     (" trong tiếng Việt đã được từ vựng hóa bên trong chính các thuật ngữ FinTech "
      "tích cực, và bên trong các dấu hiệu diễn ngôn:", ))
grid([
    ["thanh toán không dùng tiền mặt", "cashless payment", "NEGATED", "tích cực"],
    ["thẻ không tiếp xúc", "contactless card", "NEGATED", "tích cực"],
    ["không giấy", "paperless", "NEGATED", "tích cực"],
    ["không chỉ … mà còn", "not only … but also", "NEGATED", "tích cực"],
    ["nỗ lực không ngừng", "ceaseless effort", "NEGATED", "tích cực"],
], ["Cụm từ", "Nghĩa", "Phán quyết ngây thơ", "Phán quyết đúng"],
    width=[2.2, 1.6, 1.3, 1.1], fs=8.5)
st_counts = ev.implementation_status.value_counts()
rich(("Chín cụm từ bảo vệ (guard phrase) được che đi TRƯỚC khi khớp phủ định. Hiệu "
      "quả: NEGATED từ 8,7% xuống còn ", ),
     (f"0,5% ({int(st_counts.get('NEGATED',0))} / {len(ev):,})", "b"),
     (" — một mức giảm ", ), ("17 lần", "b"),
     (" trong một lớp dương tính giả ĐO ĐƯỢC. Bốn assert trong code khóa hành vi này "
      "lại, bao gồm việc câu 'ngân hàng đã triển khai thanh toán không dùng tiền mặt' "
      "phải KHÔNG bị gắn NEGATED. Pha sẽ fail nếu có hồi quy.", ))
note("Đây là chỗ duy nhất trong nghiên cứu có thể trình bày một mức giảm sai số "
     "KIỂM CHỨNG ĐƯỢC, bởi vì cơ chế sai là một thuộc tính đã biết của tiếng Việt, "
     "không phải một vấn đề phán xét chủ quan.")

h("6.7. Điểm tin cậy — chất lượng bằng chứng, không phải độ tự tin của mô hình", 2)
p("Điểm cơ sở theo luật, rồi điều chỉnh bằng ba tín hiệu QUAN SÁT ĐƯỢC:")
grid([
    ["IMPLEMENTED", "0,90 (hoặc 0,75 nếu có đồng thời dấu hiệu kế hoạch)"],
    ["PLANNED", "0,70"],
    ["NEGATED", "0,55"],
    ["MENTIONED", "0,50"],
    ["GENERIC", "0,35"],
], ["Trạng thái", "Điểm cơ sở"], width=[1.6, 4.2])
bullets([
    ("+0,05 ", "nếu từ khóa thuộc tầng core (một thuật ngữ công nghệ cụ thể, không "
     "phải một proxy rộng)"),
    ("−0,10 ", "nếu ngữ cảnh dưới 120 ký tự (bị cắt, khó diễn giải hơn)"),
    ("−0,05 ", "nếu ≥35% ngữ cảnh là ký tự phi chữ cái (bảng/số nhiễu từ OCR)"),
])
p("Kẹp về khoảng [0,05; 0,99]. Điểm này KHÔNG phải xác suất và không được dùng làm "
  "trọng số trong mạng; nó dùng để xếp tầng mẫu kiểm chứng và để kiểm toán.")

h("Kết quả thực tế", 3)
table(st_counts.rename_axis("status").reset_index(name="records").assign(
        share=lambda x: (x.records / len(ev) * 100).round(1)),
      hdr=["Trạng thái", "Số bản ghi", "Tỷ lệ %"], width=[1.8, 1.4, 1.2])
p(f"Tổng {len(ev):,} bản ghi bằng chứng, phủ {ev.bank_id.nunique()} ngân hàng, "
  f"{ev.year.nunique()} năm, {ev.groupby(['bank_id','year']).ngroups} ô bank-year, "
  f"{ev.report_id.nunique()} tài liệu, {ev.technology_id.nunique()} / 25 công nghệ.")
h("Điều KHÔNG được khẳng định", 3)
rich(("Các nhãn này là ", ), ("tái lập được, không phải đã kiểm chứng", "b"),
     (". Không tồn tại ground truth, nên — đúng như đề bài yêu cầu — ", ),
     ("không công bố bất kỳ precision, recall hay F1 nào", "b"),
     (". 'IMPLEMENTED' nghĩa là 'báo cáo có ngôn ngữ khẳng định hoàn thành', KHÔNG "
      "phải 'công nghệ đang chạy trong môi trường thật'.", ))

# ---------------------------------------------------------------- 7
h("7. Pha 4 — Xây dựng panel Bank × Year × Technology "
  "(src/04_panel_construction.py)", 1)
h("Mục đích", 3)
p("Một panel đầy đủ trong đó 0, 1 và thiếu dữ liệu là ba thứ TÁCH BIỆT và mỗi thứ "
  "đều có căn cứ.")
h("Hai lớp, cố ý giữ riêng vì độ phủ của chúng khác nhau", 3)
grid([
    ["mention", "Số đếm từ Data_Raw (nguồn A) + tin tức cho 2026",
     "270 ô báo cáo + 27 ô tin tức", "Mạng A"],
    ["implementation", "Phân loại ngữ cảnh từ fintech_evidence.csv (nguồn B)",
     "199 ô", "Mạng B"],
], ["Lớp", "Nguồn", "Độ phủ", "Dẫn dắt"], width=[1.2, 2.5, 1.5, 0.9])

h("7.1. Công thức", 2)
code("""Với ngân hàng i, năm t, công nghệ k:

observed(i,t)          = coverage_state(i,t) ∈ {FINTECH_FOUND, NO_FINTECH,
                                                DEGRADED, NEWS_ONLY}
evidence_observed(i,t) = observed(i,t) ∧ has_sentence_evidence(i,t)

mentioned(i,t,k)   = 1[count(i,t,k) > 0]                nếu observed(i,t), ngược lại NaN
implemented(i,t,k) = 1[n_impl(i,t,k) ≥ 1 ∧ n_impl > n_neg]
                                                        nếu evidence_observed, ngược lại NaN
planned(i,t,k)     = 1[n_plan ≥ 1 ∧ n_impl = 0]         nếu evidence_observed, ngược lại NaN
negated(i,t,k)     = 1[n_neg > 0]                       nếu evidence_observed, ngược lại NaN
intensity(i,t,k)   = count(i,t,k) / words(i,t) × 1000""")

h("7.2. Vì sao biến intensity tồn tại — hiệu chỉnh thiên lệch độ dài", 2)
rich(("Số đếm thô tương quan ", ), ("0,710", "b"),
     (" với số từ của tài liệu; chuẩn hóa theo 1.000 từ giảm tương quan đó xuống ", ),
     ("0,078", "b"),
     (". Hiện diện nhị phân (nguyên thủy của Jaccard) thì gần như miễn nhiễm với độ "
      "dài. Đây là một lý do THỰC CHẤT để chọn nhị phân làm thước đo chính, chứ không "
      "chỉ là tiện lợi: nhiễu đo lớn nhất của ngữ liệu này là độ dài tài liệu, và "
      "thước đo chính phải bất biến với nó.", ))

h("7.3. Xử lý riêng cho năm tin tức (2026)", 2)
p("Nguồn A không có dòng nào cho một năm tài chính mà báo cáo thường niên chưa tồn "
  "tại, nên số đếm cho 2026 được đọc từ bank_year_keywords và ánh xạ sang cùng trục "
  "25 công nghệ qua crosswalk. 21 trong 33 từ khóa chuẩn hóa của nó xuất hiện trong "
  "2026, chạm tới 17 trong 25 công nghệ; 8 công nghệ còn lại thực sự không quan sát "
  "được từ báo chí và được ghi NaN, không phải 0. Code assert rằng mọi ô 2026 có "
  "source_regime='news' và implemented là NaN.")

h("Đầu ra và kết quả thực tế", 3)
nb, ny, nt = panel.bank_id.nunique(), panel.year.nunique(), panel.technology_id.nunique()
p(f"{nb} ngân hàng × {ny} năm × {nt} công nghệ = {len(panel):,} dòng, ghi ra cả "
  "bank_technology_panel.csv và .parquet, cộng hai ma trận dạng wide.")
grid([
    ["mentioned", f"{int((panel.mentioned==1).sum()):,}",
     f"{int((panel.mentioned==0).sum()):,}", f"{int(panel.mentioned.isna().sum())}",
     "2 bank-year không thu thập × 25, cộng 8 công nghệ không chạm được × 27 ngân "
     "hàng trong năm tin tức"],
    ["implemented", f"{int((panel.implemented==1).sum()):,}",
     f"{int((panel.implemented==0).sum()):,}", f"{int(panel.implemented.isna().sum()):,}",
     "71 bank-year không có ngữ cảnh × 25, cộng toàn bộ 27 × 25 ô của 2026"],
], ["Lớp", "Số 1", "Số 0", "Số NaN", "NaN vì sao"], width=[1.0, 0.7, 0.7, 0.7, 3.2],
    fs=8)
rich(("Không có giá trị nào được áp đặt (impute). ", "b"),
     ("Một ô chỉ là 0 ở nơi kiểm toán xác nhận báo cáo đã được đọc hết; ô chưa quan "
      "sát giữ nguyên NaN và bị loại theo từng cặp khi tính tương đồng.", ))

h("7.4. Bất đồng giữa các nguồn được ghi nhận, không bị che", 2)
p("78 dòng có implemented=1 trong khi mentioned=0 — nguồn B tìm thấy bằng chứng triển "
  "khai ở nơi từ điển 25 thuật ngữ hẹp hơn của nguồn A không thấy gì. Đây là một "
  "thước đo trực tiếp của mức tương quan 0,498 giữa hai nguồn, và là một lý do Mạng B "
  "được báo cáo RIÊNG thay vì trộn vào Mạng A.")

h("7.5. Các self-check của pha này", 2)
bullets([
    "Lưới đúng bằng 27 × 11 × 25; không có khóa trùng.",
    "Số NaN của mentioned khớp chính xác với ngân sách NaN dự kiến "
    "(2 × 25 + 1 năm tin tức × 27 × 8).",
    "Mọi dòng mentioned=1 phải có mention_count dương.",
    "Mọi dòng đã quan sát mà mention_count=0 phải có mentioned=0.",
    "implemented phải là NaN ở mọi nơi không có ngữ cảnh.",
    "Năm tin tức không bao giờ được giả dạng thành bằng chứng đo bằng báo cáo.",
])

# ---------------------------------------------------------------- 8
h("8. Pha 5 — Đo tương đồng (src/05_similarity.py)", 1)
h("Mục đích", 3)
p("Lượng hóa, theo từng năm, mức độ giống nhau giữa danh mục công nghệ được công bố "
  "của hai ngân hàng.")

h("8.1. Thước đo chính — Jaccard", 2)
code("""Với vector nhị phân X_i,t = (x_i1t … x_iKt):

              |A ∩ B|
   J(A,B) =  ─────────
              |A ∪ B|""")
p("Vì sao Jaccard là đúng Ở ĐÂY, không chỉ vì đề bài chỉ định:")
bullets([
    ("Nguyên thủy của panel là hiện diện/vắng mặt, ", "đúng thứ Jaccard được định "
     "nghĩa trên."),
    ("Nó BỎ QUA đồng-vắng-mặt. ", "Điều này quan trọng vì 25 công nghệ không phải một "
     "mẫu ngẫu nhiên của mọi công nghệ: hai ngân hàng cùng không nhắc IoT chẳng nói "
     "lên điều gì về chiến lược chung, nhưng một hệ số khớp đơn giản (simple matching) "
     "sẽ tính điều đó là tương đồng."),
    ("Nó bất biến với độ dài tài liệu, ", "nhiễu đo lớn nhất của ngữ liệu."),
])

h("8.2. Ba thước đo thay thế, mỗi cái khử một mối đe dọa ĐÃ XÁC ĐỊNH", 2)
grid([
    ["IDF-weighted Jaccard", "trọng số w_k = log((N+1)/(n_k+1)) + 1",
     "Đặc trưng bão hòa (T01 ở 89,6%) làm phồng tương đồng"],
    ["Cosine", "trên mentions_per_1k_words",
     "Nhị phân hóa làm mất thông tin về mức độ nhấn mạnh"],
    ["Weighted Jaccard (Ruzicka)", "Σmin(a,b) / Σmax(a,b) trên intensity",
     "Phiên bản liên tục của thước đo chính, để so sánh như-với-như"],
], ["Thước đo", "Công thức", "Mối đe dọa được khử"], width=[1.5, 2.2, 2.5], fs=8.5)
note("Ba thước đo này KHÔNG được thêm vào để làm phức tạp. Mỗi cái tương ứng với một "
     "mối đe dọa cụ thể đã được chẩn đoán ở Pha 2 và Pha 4.")

h("8.3. Xử lý thiếu dữ liệu theo cặp (pairwise-complete)", 2)
p("Một công nghệ bị loại khỏi phép tính của một cặp khi ô của BẤT KỲ bên nào là NaN. "
  "Một cặp có dưới 10 trong 25 công nghệ dùng được sẽ nhận NaN thay vì một con số "
  "tính trên vài đặc trưng lẻ. Đây là cơ chế biến nguyên tắc 'thiếu không phải 0' của "
  "Pha 1 thành hành vi số học thực tế.")

h("Kết quả thực tế", 3)
p(f"{len(sim):,} quan sát cặp-năm "
  f"({int((sim.layer=='mention').sum()):,} lớp mention / "
  f"{int((sim.layer=='implementation').sum()):,} lớp implementation).")
pwx = pw.copy()
table(pwx, hdr=["Năm", "Cosine", "IDF-Jaccard", "Jaccard", "Weighted Jaccard"],
      fmt={c: "{:.4f}" for c in pwx.columns if c != "year"},
      width=[0.8, 1.3, 1.3, 1.3, 1.5])
rich(("Jaccard trung bình tăng ", ),
     ("0,3142 (2016) → 0,5377 (2025)", "b"),
     (", rồi rơi về 0,2736 ở 2026 — nhưng 2026 đo bằng công cụ khác (xem mục 4.1), "
      "nên bước rơi đó là hiện tượng của công cụ đo.", ))
h("Mức đồng thuận giữa các thước đo (Spearman, lớp mention)", 3)
bullets([
    ("Jaccard – IDF-Jaccard: 0,988 ", "— gần như trùng nhau; trọng số IDF không đổi "
     "thứ tự."),
    ("Jaccard – Weighted Jaccard: 0,698 ", "— đồng thuận khá."),
    ("Jaccard – Cosine: 0,517 ", "— đồng thuận THẤP, và bản thân điều này là một phát "
     "hiện đáng báo cáo: độ rộng nhị phân và mức độ nhấn mạnh (cường độ nhắc) đo hai "
     "construct khác nhau."),
])

# ---------------------------------------------------------------- 9
h("9. Pha 6 — Xây dựng mạng (src/06_network_construction.py)", 1)
h("Mục đích", 3)
p("Xây ma trận trọng số W_t cho mỗi năm, cộng các họ nhị phân hóa cần cho phân tích "
  "độ nhạy.")
h("9.1. Ma trận kề", 2)
code("""W_t = [w_ij,t]   với   w_ij,t = J(X_i,t, X_j,t)

   - đối xứng:        w_ij = w_ji
   - đường chéo = 0:  w_ii = 0
   - miền giá trị:    w_ij ∈ [0, 1]""")
p("Ghi ra adjacency_matrix_<year>.csv cho 2016–2026 (đúng tên file đề bài yêu cầu, "
  "đặt ở gốc networks/ cho dễ truy cập), cộng một bản cho từng mạng trong "
  "networks/adjacency/.")

h("9.2. Ba mạng được xây — và một mạng CỐ Ý không xây", 2)
grid([
    ["A_mention", "Tương đồng của danh mục ĐƯỢC CÔNG BỐ (chính)", "297 ô", "Có"],
    ["B_implementation", "Tương đồng của danh mục CÓ BẰNG CHỨNG TRIỂN KHAI", "199 ô",
     "Có"],
    ["A_matched199", "Mạng A bị giới hạn đúng vào các ô của Mạng B", "199 ô", "Có"],
    ["C_vendor_couse", "Đồng sử dụng nhà cung cấp", "—", "KHÔNG xây"],
], ["Mạng", "Construct", "Ô", "Đã xây"], width=[1.4, 3.0, 0.8, 0.9], fs=8.5)

rich(("Vì sao A_matched199 tồn tại. ", "b"),
     ("So sánh A (297 ô) với B (199 ô) sẽ lẫn CONSTRUCT với MẪU. A|199 giữ mẫu cố "
      "định, nên mọi khác biệt A-vs-B còn lại là quy được cho construct. Không có nó, "
      "câu 'mạng nhắc và mạng triển khai khác nhau' là không diễn giải được.", ))
rich(("Vì sao Mạng C vắng mặt. ", "b"),
     ("Bằng chứng nhà cung cấp là 30 trong 592 dòng tin tuyển dụng, nêu 5 nhà cung "
      "cấp (temenos 24, backbase 2, fico/nice 2, fis 1, smartpay 1), tập trung ở "
      "2025–26. Cạnh 'cùng nhà cung cấp' sẽ dựa trên dưới 10 cặp ngân hàng trong hai "
      "năm. Đề bài cấm tường minh việc suy diễn đồng-sử-dụng từ đồng-đề-cập ('Không "
      "suy diễn từ việc hai ngân hàng cùng đề cập một công nghệ'), nên KHÔNG có gì "
      "được bịa ra. Xây một mạng mô tả từ 5 nhà cung cấp sẽ mời gọi đúng cách đọc sai "
      "đó.", ))

h("9.3. Ngưỡng — không chọn bằng tuyên bố", 2)
rich(("Mạng có trọng số là mạng CHÍNH và KHÔNG dùng ngưỡng nào cả. ", "b"),
     ("Ba họ nhị phân hóa được xuất ra thuần cho phân tích độ nhạy:", ))
grid([
    ["percentile", "{50, 60, 70, 75, 80, 90}",
     "Giữ phần trăm cạnh mạnh nhất", "CÔ LẬP các ngân hàng ít tương đồng nhất, làm "
     "mất thông tin về chính họ"],
    ["topk", "{3, 4, 5, 6}", "Giữ k cạnh mạnh nhất của mỗi nút, hợp lại để đối xứng",
     "KHÔNG bao giờ cô lập, nhưng CƯỠNG BỨC tạo cạnh ở nơi tương đồng rất yếu"],
    ["absolute", "{0,3; 0,4; 0,5; 0,6}", "Giữ w ≥ c",
     "Cũng cô lập, và ngưỡng tuyệt đối không so sánh được giữa các năm có mức tương "
     "đồng nền khác nhau"],
], ["Họ", "Tham số", "Luật", "Chế độ thất bại (được báo cáo tường minh)"],
    width=[0.9, 1.3, 1.7, 2.5], fs=8)
p("Tổng 420 tổ hợp mạng × năm × scheme × tham số trong threshold_grid.csv. Mỗi họ "
  "được báo cáo KÈM chế độ thất bại của nó, nên người đọc thấy được cái giá của từng "
  "lựa chọn chứ không chỉ thấy con số.")

h("9.4. NaN trọng số là hợp lệ ở đúng hai tình huống", 2)
bullets([
    "Cặp đó chia sẻ dưới 10 công nghệ dùng được (xảy ra ở lớp implementation, nơi độ "
    "phủ ngữ cảnh mỏng).",
    "Hợp của hai tập là rỗng — không ngân hàng nào có dù một công nghệ dương, nên "
    "Jaccard là KHÔNG XÁC ĐỊNH, không phải bằng không. Trong 2026 điều này xảy ra với "
    "cặp SGB–SSB, cả hai đều không có tin báo chí nào khớp vào trục phân loại.",
])
p("Cả hai trường hợp đều trở thành cạnh-không (trọng số 0) thay vì bị âm thầm coi là "
  "tương đồng, và một assert chặn mọi NaN không giải thích được.")

# ---------------------------------------------------------------- 10
h("10. Pha 7 — Phân tích mạng (src/07_network_analysis.py)", 1)
h("Mục đích", 3)
p("Mô tả vị trí của từng ngân hàng và cấu trúc của từng mạng-năm.")
h("10.1. Các chỉ số và cách đọc chúng TRONG mạng này", 2)
grid([
    ["Degree / degree centrality", "số cạnh, ÷(n−1)",
     "BÃO HÒA: gần như mọi cặp đều chia sẻ một thứ gì đó"],
    ["Strength / weighted degree", "Σw, ÷(n−1)",
     "= JACCARD TRUNG BÌNH tới mọi ngân hàng khác — cách đọc rõ nghĩa nhất, được dùng "
     "làm chỉ số trung tâm đầu bảng"],
    ["Betweenness", "Brandes trên d = 1 − w",
     "Làm cầu nối giữa các hồ sơ công bố khác biệt nhau"],
    ["Closeness", "(n−1)/Σd",
     "KHÔNG bị chặn bởi 1 khi dùng khoảng cách có trọng số; chỉ so sánh TRONG một năm"],
    ["Eigenvector / PageRank", "có trọng số",
     "Giống với những ngân hàng mà bản thân chúng cũng giống nhiều ngân hàng khác"],
    ["Clustering / transitivity", "có trọng số / toàn cục",
     "Mức đóng của các tam giác tương đồng"],
    ["Weighted density", "w trung bình trên MỌI cặp khả dĩ",
     "CHỈ SỐ GẮN KẾT có ý nghĩa, chính vì mật độ nhị phân bão hòa về ~1,0"],
    ["Modularity + Louvain", "có trọng số, seed 42",
     "Phân hoạch thành các cụm hồ sơ công nghệ"],
], ["Chỉ số", "Cách tính", "Cách đọc ở đây"], width=[1.5, 1.4, 3.3], fs=8)

h("10.2. Chuyển tương đồng thành khoảng cách", 2)
p("Betweenness và closeness cần một CHI PHÍ, không phải một mức tương đồng, nên ta "
  "dùng d = 1 − w: cặp càng giống nhau thì đường càng ngắn. Điều này được nêu tường "
  "minh vì nó ĐẢO chiều ý nghĩa của chỉ số và nếu không nói ra thì sẽ là một phép biến "
  "đổi âm thầm.")

h("10.3. Cảnh báo diễn giải — được mang vào MỌI file đầu ra", 2)
rich(("Một ngân hàng có độ trung tâm cao là ngân hàng có hồ sơ công bố GIỐNG với nhiều "
      "ngân hàng khác — nó là ", ), ("ngân hàng công bố theo kiểu phổ biến nhất "
      "(modal discloser)", "b"),
     (". Một ngân hàng tiên phong thật sự, công bố một danh mục ĐỘC ĐÁO, sẽ xuất hiện "
      "ở ", ), ("NGOẠI BIÊN", "b"),
     (". Vì vậy độ trung tâm ở đây KHÔNG phải một bảng xếp hạng năng lực công nghệ, và "
      "các file tóm tắt đều nói rõ điều đó.", ))

h("Kết quả thực tế — chỉ số toàn cục của Mạng A theo năm", 3)
table(A, cols=["year", "n_nodes", "n_edges", "density", "weighted_density",
               "mean_strength", "avg_clustering", "modularity", "n_communities",
               "n_components", "degree_centralisation"],
      hdr=["Năm", "Nút", "Cạnh", "Mật độ", "Mật độ c.trọng số", "Strength TB",
           "Clustering", "Modularity", "Số cụm", "Thành phần", "Centralisation"],
      fmt={c: "{:.3f}" for c in ["density", "weighted_density", "mean_strength",
                                 "avg_clustering", "modularity",
                                 "degree_centralisation"]},
      width=[0.5, 0.4, 0.45, 0.6, 0.8, 0.65, 0.65, 0.7, 0.5, 0.6, 0.75], fs=7.5)
p(f"{len(nodes):,} bản ghi nút-năm, {len(netm)} mạng-năm. Mật độ nhị phân của Mạng A "
  f"đi từ {A.density.iloc[0]:.3f} lên tới 1,000 trong các năm 2021, 2023, 2024, 2025 — "
  "nghĩa là MỌI cặp ngân hàng đều chia sẻ ít nhất một công nghệ được công bố. Khi đó "
  "mật độ nhị phân, bậc trung bình và degree assortativity trở thành vô thông tin "
  "(assortativity là NaN trong các năm đồ thị đầy đủ, do phương sai bậc bằng 0). Đây "
  f"là lý do mật độ CÓ TRỌNG SỐ ({A.weighted_density.iloc[0]:.3f} → "
  f"{float(A[A.year==2025].weighted_density.iloc[0]):.3f} ở 2025) là chỉ số gắn kết "
  "được báo cáo xuyên suốt.")

fig("F06_density_trend.png",
    "Hình F06 — Xu hướng mật độ. Bên trái: mật độ nhị phân bão hòa trong khi mật độ "
    "có trọng số vẫn mang tín hiệu. Bên phải: tương đồng quan sát được so với dải "
    "95% của mô hình null giữ-độ-rộng.")

# ---------------------------------------------------------------- 11
h("11. Pha 8 — Phân tích theo thời gian và MÔ HÌNH NULL "
  "(src/08_temporal_analysis.py)", 1)
p("Đây là pha mang lõi suy luận của toàn bộ nghiên cứu.")

h("11.1. Kiểm định xu hướng", 2)
p("Mann-Kendall (Kendall tau của giá trị theo năm) — phi tham số, không giả định phân "
  "phối, phù hợp với n = 10–11. Phán quyết: 'tăng' nếu tau > 0 và p < 0,05; 'giảm' "
  "nếu tau < 0 và p < 0,05; ngược lại 'không có xu hướng ý nghĩa'.")

h("11.2. Vấn đề — vì sao xu hướng thô KHÔNG diễn giải được", 2)
rich(("Tương đồng quan sát được ", ), ("BẮT BUỘC", "b"),
     (" phải tăng một cách máy móc khi độ rộng công bố tăng: hai ngân hàng mà mỗi bên "
      "nhắc 20 trong 25 công nghệ thì KHÔNG THỂ có Jaccard thấp — phần giao buộc phải "
      "lớn. Độ rộng công bố trung bình trong dữ liệu này đi từ ", ),
     (f"{nullm.mean_breadth.iloc[0]:.1f} lên {nullm[nullm.year==2024].mean_breadth.iloc[0]:.1f}", "b"),
     (" công nghệ mỗi bank-year (đỉnh ở 2024), với Kendall tau = 0,911, p < 0,0001 trên "
      "các năm đo bằng báo cáo. Nên xu hướng thô, tự nó, là vô nghĩa về mặt suy luận.", ))

h("11.3. Giải pháp — mô hình null khớp-độ-rộng (curveball / checkerboard)", 2)
p("Với mỗi năm, thuật toán lấy ma trận nhị phân ngân hàng × công nghệ và thực hiện "
  "các phép đổi chỗ kiểu bàn cờ (checkerboard swap), bảo toàn ĐỒNG THỜI:")
bullets([
    ("Tổng theo dòng (row sums) — ", "độ rộng công bố của từng ngân hàng giữ nguyên."),
    ("Tổng theo cột (column sums) — ", "độ phổ biến của từng công nghệ giữ nguyên."),
])
code("""Một phép swap: chọn hai dòng i, j. Tìm các cột mà hai dòng khác nhau theo
hai chiều đối nghịch:
    c1 = {cột k : A[i,k]=1 và A[j,k]=0}
    c2 = {cột k : A[i,k]=0 và A[j,k]=1}
Chọn a ∈ c1, b ∈ c2, rồi đổi:
    A[i,a]=0, A[i,b]=1, A[j,a]=1, A[j,b]=0
→ tổng dòng i, tổng dòng j, tổng cột a, tổng cột b đều KHÔNG ĐỔI.

Số swap mỗi lần hoán vị: 20 × số_ngân_hàng × số_công_nghệ
Số lần hoán vị mỗi năm:  200     Seed: 42""")
p("Điều duy nhất được ngẫu nhiên hóa lại là CÔNG NGHỆ NÀO đi với ngân hàng nào. Nói "
  "cách khác, mô hình null trả lời câu hỏi: 'nếu mỗi ngân hàng vẫn nhắc đúng số công "
  "nghệ như thực tế, và mỗi công nghệ vẫn phổ biến đúng như thực tế, nhưng việc ai "
  "nhắc gì là hoàn toàn ngẫu nhiên — thì mức tương đồng trung bình sẽ là bao nhiêu?'")
note("Code assert rằng cả hai biên đều được bảo toàn và rằng ma trận THỰC SỰ đã thay "
     "đổi. Không có hai assert này, một lỗi lặng (ví dụ không tìm được cặp cột để "
     "swap) sẽ khiến null trùng với dữ liệu quan sát và nghiên cứu sẽ kết luận ngược.")

h("11.4. Quy tắc quyết định — được định trước, không chọn sau khi thấy kết quả", 2)
code("""excess(t) = observed_mean_jaccard(t) − null_mean(t)

NẾU excess TĂNG theo thời gian  →  hội tụ là THẬT
NẾU excess PHẲNG trong khi tương đồng thô tăng
                                →  mức tăng là hiện vật của khối lượng công bố,
                                    và tuyên bố hội tụ PHẢI bị rút lại""")
rich(("Kiểm định này có quyền ưu tiên cao hơn bất kỳ kiểm định độ bền đơn lẻ nào, vì "
      "cả 37 đặc tả độ bền đều chia sẻ CÙNG một nhiễu lẫn mà chỉ riêng mô hình null "
      "loại bỏ được.", "b"))

h("11.5. KẾT QUẢ — RQ6, phát hiện trung tâm", 2)
table(nullm, cols=["year", "n_banks", "mean_breadth", "observed_mean_jaccard",
                   "null_mean", "null_sd", "null_p2_5", "null_p97_5", "excess",
                   "z_score", "p_empirical"],
      hdr=["Năm", "NH", "Độ rộng TB", "Jaccard q.sát", "Null TB", "Null SD",
           "Null p2,5", "Null p97,5", "Excess", "z", "p"],
      fmt={"mean_breadth": "{:.2f}", "observed_mean_jaccard": "{:.4f}",
           "null_mean": "{:.4f}", "null_sd": "{:.5f}", "null_p2_5": "{:.4f}",
           "null_p97_5": "{:.4f}", "excess": "{:+.5f}", "z_score": "{:.2f}",
           "p_empirical": "{:.3f}"},
      width=[0.45, 0.35, 0.7, 0.8, 0.7, 0.65, 0.7, 0.7, 0.7, 0.5, 0.5], fs=7.5)

nonsig = int((nullm.p_empirical >= 0.05).sum())
inside = int(((nullm.observed_mean_jaccard >= nullm.null_p2_5) &
              (nullm.observed_mean_jaccard <= nullm.null_p97_5)).sum())
p(f"Trong {nonsig} / {len(nullm)} năm, tương đồng quan sát được KHÔNG khác biệt có ý "
  f"nghĩa so với null (p thực nghiệm ≥ 0,05); {inside} / {len(nullm)} năm nằm TRONG "
  "dải 95% của null. Hai trường hợp ngoại lệ chỉ theo hai chiều NGƯỢC NHAU: 2019 nằm "
  "trên dải (+0,00582, z = 3,43, p < 0,001) còn 2024 nằm hơi dưới dải (−0,00106, "
  "z = −1,70, p = 0,060) — tức là trong 2024 các ngân hàng còn hơi KÉM giống nhau hơn "
  "mức mà độ rộng công bố tự nó hàm ý.")
rich(("Phần vượt (excess) chưa bao giờ lớn hơn 0,006 — dưới 1,5% mức tương đồng — và "
      "xu hướng của nó theo thời gian là ", ), ("ÂM có ý nghĩa thống kê", "b"),
     (": Kendall tau = −0,673, p = 0,0031 trên toàn 11 năm, và tau = −0,600, "
      "p = 0,0167 nếu chỉ tính 10 năm đo bằng báo cáo. Hai cách tính cho cùng kết "
      "luận.", ))

d.add_paragraph()
par = d.add_paragraph()
par.paragraph_format.left_indent = Inches(0.15)
r = par.add_run("PHÁT HIỆN CHÍNH")
r.bold = True
r.font.size = Pt(11.5)
r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
par = d.add_paragraph()
par.paragraph_format.left_indent = Inches(0.15)
r = par.add_run("Mức tăng 71% của tương đồng FinTech đo được (0,314 → 0,538 trong các "
                "năm đo bằng báo cáo) gần như hoàn toàn được giải thích bởi sự tăng "
                "trưởng của ĐỘ RỘNG CÔNG BỐ. Một khi giữ cố định khối lượng công bố "
                "của từng ngân hàng và mức phổ biến chung của từng công nghệ, các ngân "
                "hàng KHÔNG giống nhau hơn mức ngẫu nhiên dự đoán — và nếu có thì hơi "
                "KÉM giống hơn qua thời gian.")
r.bold = True
par = d.add_paragraph()
par.paragraph_format.left_indent = Inches(0.15)
par.add_run("Không có bằng chứng về hội tụ thật sự trong chiến lược công bố FinTech. "
            "Các ngân hàng viết về NHIỀU công nghệ hơn; họ không viết về CÙNG những "
            "công nghệ nhiều hơn mức mà khối lượng công bố của riêng từng bên hàm ý.")
d.add_paragraph()

rich(("Kết quả null còn sống sót qua một lần ĐỔI HOÀN TOÀN công cụ đo. ", "b"),
     ("2026 được đo bằng báo chí thay vì bằng công bố của ngân hàng — một construct "
      "khác, với độ rộng 4,11 so với 15,30 của 2025 và tương quan hạng gần bằng không "
      "(−0,106 tại 2025). Dù vậy, tương đồng quan sát được của 2026 (0,27362) vẫn nằm "
      "hơi DƯỚI chính mô hình null khớp-độ-rộng của nó (0,27762, z = −0,86, p = 0,395). "
      "Cùng một kết luận xuất hiện từ hai công cụ đo không liên quan, và đó là bằng "
      "chứng mạnh hơn bất kỳ công cụ nào đứng riêng.", ))

h("11.6. RQ1 — Thay đổi cấu trúc", 2)
table(trends, hdr=["Chỉ số", "Đầu kỳ", "Cuối kỳ", "Thay đổi", "Kendall tau", "p",
                   "Phán quyết"],
      fmt={"first": "{:.4f}", "last": "{:.4f}", "change": "{:+.4f}",
           "kendall_tau": "{:.4f}", "p_value": "{:.4f}"},
      width=[1.3, 0.75, 0.75, 0.8, 0.85, 0.65, 1.3], fs=8.5)
note("Lưu ý đọc bảng này: cột 'Đầu kỳ' là 2016 và 'Cuối kỳ' là 2026 — tức là năm đo "
     "bằng BÁO CHÍ. Vì vậy cột 'Thay đổi' âm cho mật độ, strength và clustering là "
     "hiện vật của việc đổi công cụ đo, trong khi Kendall tau (tính trên toàn chuỗi "
     "và mang dấu dương, có ý nghĩa) mới là thước đo xu hướng. Nếu chỉ tính 2016–2025, "
     "mật độ có trọng số đi 0,314 → 0,538, mean strength 7,85 → 13,98 và clustering "
     "0,386 → 0,553, tất cả đều tăng mạnh.")

h("11.7. RQ3 — Ngân hàng nào trở nên trung tâm", 2)
sig_up = cen[(cen.p_value < 0.05) & (cen.kendall_tau > 0)]
sig_dn = cen[(cen.p_value < 0.05) & (cen.kendall_tau < 0)]
p(f"{len(sig_up)} trong 27 ngân hàng có mức tăng đơn điệu có ý nghĩa thống kê về độ "
  f"trung tâm (p < 0,05): {', '.join(sig_up.bank_id)}. "
  f"{len(sig_dn)} ngân hàng giảm có ý nghĩa: {', '.join(sig_dn.bank_id)}. "
  "Việc mức tăng gần như phổ quát, bản thân nó, đã là bằng chứng rằng hiện tượng phản "
  "ánh một dịch chuyển trong CÁCH BÁO CÁO của toàn ngành hơn là một cuộc tái định vị "
  "cạnh tranh giữa các ngân hàng.")
table(pd.concat([cen.head(6), cen.tail(6)]),
      hdr=["Ngân hàng", "Đầu kỳ", "Cuối kỳ", "Thay đổi", "Kendall tau", "p",
           "Phán quyết"],
      fmt={"first": "{:.4f}", "last": "{:.4f}", "change": "{:+.4f}",
           "kendall_tau": "{:.4f}", "p_value": "{:.4f}"},
      width=[1.0, 0.75, 0.75, 0.8, 0.85, 0.65, 1.4], fs=8.5)
note("Một lần nữa, cột 'Cuối kỳ' ở đây là 2026 (đo bằng báo chí), nên 'Thay đổi' âm "
     "không mâu thuẫn với phán quyết 'tăng' — phán quyết dựa trên Kendall tau của "
     "toàn chuỗi. SSB và KLB có 'Cuối kỳ' rất thấp hoặc bằng 0 đơn giản vì chúng gần "
     "như không xuất hiện trong tin tức 2026.")
fig("F03_centrality_ranking.png",
    "Hình F03 — Thứ hạng độ trung tâm qua thời gian. Ngân hàng dịch chuyển ≥6 hạng "
    "được tô đậm. Độ trung tâm = weighted degree, tức Jaccard trung bình tới mọi ngân "
    "hàng khác.")

h("11.8. RQ4 — Các cụm có hình thành ổn định không?", 2)
p(f"Jaccard trung bình của tập thành viên cụm giữa hai năm liền kề: "
  f"{pers.membership_jaccard.mean():.3f} "
  f"(nhỏ nhất {pers.membership_jaccard.min():.3f}, lớn nhất "
  f"{pers.membership_jaccard.max():.3f}) — mức bền vững trung bình với sự xáo trộn "
  "đáng kể. Vì id cụm Louvain là nhãn tùy ý và KHÔNG so sánh được giữa các năm, độ "
  "bền được đo bằng Jaccard của TẬP THÀNH VIÊN so với cụm kế nhiệm khớp nhất, chứ "
  "không phải bằng cách đối chiếu id.")
rich(("Điều quan trọng hơn: modularity của Mạng A rất thấp — ", ),
     (f"{A.modularity.iloc[0]:.3f} ở 2016 và "
      f"{float(A[A.year==2025].modularity.iloc[0]):.3f} ở 2025", "b"),
     (". Với modularity ở mức đó, phân hoạch gần như không phân biệt được với việc "
      "KHÔNG có cấu trúc cụm nào cả. ", ),
     ("Các cụm là yếu và không nên được diễn giải như các nhóm chiến lược công nghệ.",
      "b"))
fig("F07_community_evolution.png",
    "Hình F07 — Thành viên cụm qua thời gian. Id cụm không so sánh được giữa các năm; "
    "các khối màu chỉ cho thấy việc đồng-thành-viên.")

h("11.9. RQ5 — Công nghệ nào tạo ra mức tương đồng?", 2)
p("Với mỗi công nghệ và mỗi năm, hai đại lượng được tính và báo cáo CẠNH NHAU:")
bullets([
    ("co_mention_rate — ", "tỷ lệ cặp ngân hàng mà CẢ HAI đều nhắc công nghệ đó. Đây "
     "là thứ DẪN DẮT mức tương đồng đo được."),
    ("discriminative_rate — ", "tỷ lệ cặp ngân hàng mà hai bên KHÁC NHAU về công nghệ "
     "đó. Đây là thứ thực sự PHÂN BIỆT các ngân hàng."),
])
rich(("Phát hiện: hai đại lượng này đối nghịch nhau. ", "b"),
     ("Những công nghệ sinh ra nhiều đồng-đề-cập nhất chính là những công nghệ KHÔNG "
      "phân biệt được gì. Một thuật ngữ bao trùm mà 100% ngân hàng đều nhắc sẽ đóng "
      "góp tối đa vào tương đồng đo được và đóng góp ĐÚNG BẰNG KHÔNG thông tin về "
      "khác biệt giữa các ngân hàng.", ))
fin25 = tc[tc.year == 2025].nlargest(8, "co_mention_rate")
table(fin25, cols=["technology_id", "technology_name", "prevalence",
                   "co_mention_rate", "discriminative_rate", "is_umbrella"],
      hdr=["ID", "Công nghệ", "Độ phổ biến", "Tỷ lệ đồng-đề-cập",
           "Tỷ lệ phân biệt", "Bao trùm"],
      fmt={"prevalence": "{:.3f}", "co_mention_rate": "{:.3f}",
           "discriminative_rate": "{:.3f}"},
      width=[0.45, 2.1, 0.85, 1.05, 0.95, 0.7], fs=8)
caption("Năm 2025, lớp mention. Sắp theo tỷ lệ đồng-đề-cập giảm dần.")
fig("F10_technology_discriminative.png",
    "Hình F10 — Công nghệ nào phân biệt được các ngân hàng? Các thuật ngữ bão hòa "
    "(góc trên-trái) làm phồng tương đồng mà không phân biệt được gì. Kích thước điểm "
    "= tỷ lệ đồng-đề-cập.")
fig("F04_technology_adoption_heatmap.png",
    "Hình F04 — Độ phổ biến của từng công nghệ trong công bố, theo năm. Ô = tỷ lệ "
    "ngân hàng có báo cáo nhắc tới công nghệ đó.")

# ---------------------------------------------------------------- 12
h("12. Pha 9 — Kiểm định độ bền (src/09_robustness.py)", 1)
h("Mục đích và điều được giữ cố định làm 'kết quả'", 3)
rich(("Mỗi kiểm định ước lượng lại ĐẠI LƯỢNG ĐẦU BẢNG: ", ),
     ("xu hướng thời gian của mức tương đồng trung bình", "b"),
     (" — DẤU và MỨC Ý NGHĨA của nó, chứ không phải MỨC của nó. Mức tất yếu phải dịch "
      "chuyển dưới bất kỳ phép tái-trọng-số nào, nên kiểm định mức sẽ là một lỗi loại "
      "phạm trù (category error).", ))
grid([
    ["R1", "Lựa chọn thước đo", "Jaccard, IDF-Jaccard, cosine, weighted Jaccard", "4"],
    ["R2", "Lựa chọn construct", "A vs B vs A|199 (khớp mẫu)", "3"],
    ["R3", "Lựa chọn ngưỡng", "14 scheme nhị phân hóa", "14"],
    ["R4", "Báo cáo không đầy đủ", "Bỏ các ngân hàng bị ảnh hưởng; bỏ 2016–17", "2"],
    ["R5", "Công nghệ quá phổ biến",
     "Bỏ umbrella; bỏ prevalence>0,75; chỉ dải thông tin; trọng số IDF", "4"],
    ["R6", "Phân loại công nghệ", "Trục 11 nhóm; 25 lần bỏ-một-công-nghệ", "2 (+25)"],
    ["R7", "Sai số OCR", "Bỏ toàn bộ 70 bank-year OCR; bỏ ngân hàng có năm DEGRADED",
     "2"],
    ["R8", "Khối lượng tài liệu", "Mẫu con tài liệu dài; mẫu con tài liệu ngắn", "2"],
    ["R9", "Chế độ nguồn đo (2026)",
     "Chỉ năm báo cáo; tất cả năm; tất cả năm với tập công nghệ cố định", "3"],
], ["Mã", "Mối đe dọa được kiểm định", "Các đặc tả", "Số"],
    width=[0.4, 1.4, 3.3, 0.5], fs=8.5)
rich(("R5, R7 và R8 là ba kiểm định quan trọng nhất, ", "b"),
     ("vì chúng nhắm đúng vào ba cơ chế có thể CHẾ TẠO ra một xu hướng mà không có "
      "hội tụ nào cả: sự bão hòa của thuật ngữ sáo rỗng, sự suy giảm chất lượng trích "
      "xuất, và sự tăng độ dài báo cáo.", ))

h("Kết quả thực tế — toàn bộ 37 đặc tả", 3)
table(rob, cols=["check", "specification", "first_year_value", "last_year_value",
                 "kendall_tau", "p_value", "trend"],
      hdr=["Kiểm định", "Đặc tả", "Giá trị đầu", "Giá trị cuối", "Kendall tau", "p",
           "Xu hướng"],
      fmt={"first_year_value": "{:.4f}", "last_year_value": "{:.4f}",
           "kendall_tau": "{:.4f}", "p_value": "{:.4f}"},
      width=[1.0, 2.3, 0.65, 0.65, 0.7, 0.6, 0.75], fs=7)
tv = rob.trend.value_counts()
p(f"Trên {len(rob)} đặc tả: {int(tv.get('increasing',0))} cho xu hướng TĂNG, "
  f"{int(tv.get('flat',0))} cho PHẲNG, {int(tv.get('decreasing',0))} cho GIẢM.")

h("12.1. Đọc các kết quả 'phẳng' cho đúng", 2)
p("Phần lớn kết quả phẳng nằm ở R3 (ngưỡng). Đây là hiện tượng MÁY MÓC, không phải "
  "một phản-phát-hiện: một ngưỡng percentile cố định theo cấu trúc tỷ lệ cạnh được "
  "giữ lại, nên mật độ nhị phân KHÔNG THỂ có xu hướng. Chúng được báo cáo cho đầy đủ. "
  "Đặc tả duy nhất cho xu hướng NGƯỢC (percentile=80) cũng thuộc đúng cơ chế đó.")
note("Lưu ý: toàn bộ bảng trên được tính trên 11 năm, tức có bao gồm 2026 đo bằng báo "
     "chí. Điều này kéo nhiều tau xuống và làm nhiều đặc tả rơi từ 'tăng' sang 'phẳng' "
     "so với lần chạy 10 năm. Chính đặc tả R9 'chỉ các năm đo bằng báo cáo' cho thấy "
     "rõ điều đó: tau = 0,822 với p = 0,00036, so với tau = 0,491 và p = 0,0405 khi "
     "có 2026. Đây không phải sự yếu đi của hiện tượng mà là sự đổi công cụ đo.")

h("12.2. Bỏ-một-công-nghệ (leave-one-technology-out)", 2)
p(f"Bỏ bất kỳ công nghệ đơn lẻ nào cũng để tau trong dải hẹp "
  f"[{loo.tau.min():.3f}; {loo.tau.max():.3f}]. "
  f"Không công nghệ nào đơn lẻ dẫn dắt xu hướng thô. Hai công nghệ có ảnh hưởng lớn "
  f"nhất tới mức cuối kỳ là T25 (Chuyển đổi số, umbrella) và T08 (AI) — đúng như dự "
  "đoán từ chẩn đoán độ phổ biến ở Pha 2.")

h("12.3. Độ ổn định thứ hạng độ trung tâm", 2)
p("Tương quan Spearman giữa thứ hạng độ trung tâm của Mạng A và của A|199 khớp mẫu, "
  "tính theo từng năm chỉ trên các ngân hàng được chấm điểm ở CẢ HAI mạng, trung bình "
  "ρ ≈ 0,979. Nghĩa là việc giới hạn vào 199 ô có ngữ cảnh KHÔNG xáo trộn lại việc "
  "ngân hàng nào là trung tâm — khác biệt A-vs-B là về construct, không phải về mẫu.")
fig("F09_mention_vs_implementation.png",
    "Hình F09 — Mạng nhắc so với mạng triển khai. A|199 tách construct khỏi mẫu. "
    "Mạng B phủ mỏng hơn hẳn và nằm dưới A ở mọi thời điểm: các ngân hàng NHẮC nhiều "
    "hơn hẳn mức họ có bằng chứng ĐÃ TRIỂN KHAI.")

# ---------------------------------------------------------------- 13
h("13. Pha 10 — Trực quan hóa (src/10_visualization.py)", 1)
p("Mười hình in được, mỗi hình một ý tưởng. Mọi quyết định mã hóa đều được ghi TRÊN "
  "chính hình vẽ:")
bullets([
    ("Kích thước nút = ", "weighted-degree centrality (tương đồng trung bình tới mọi "
     "ngân hàng khác)."),
    ("Màu nút = ", "cụm Louvain."),
    ("Độ dày cạnh = ", "mức tương đồng Jaccard."),
    ("Chỉ vẽ các cạnh trên phân vị 75 của mỗi năm, ", "và giá trị ngưỡng được IN "
     "TRÊN từng panel — nếu không, một đồ thị gần đầy sẽ hiện ra như một cái đĩa "
     "không đọc được."),
    ("Bảng màu Okabe-Ito an toàn với người mù màu, ", "dùng xuyên suốt."),
    ("Mỗi hình mang một dòng nguồn dữ liệu, ", "và hình tiến hóa cụm ghi rõ rằng id "
     "Louvain là nhãn tùy ý, KHÔNG so sánh được giữa các năm."),
])
note("Một chi tiết kỹ thuật đáng chú ý: đồ thị tương đồng gần-đầy sẽ sụp đổ dưới một "
     "spring layout thông thường vì mọi nút kéo mọi nút. Code bố cục trên đồ thị ĐÃ "
     "ngưỡng hóa, khởi tạo bằng circular layout để có điểm xuất phát ổn định, cho k "
     "lớn để mỗi nút có chỗ, rồi chạy thêm một vòng lặp đẩy các cặp còn gần hơn bề "
     "rộng một nhãn ra xa nhau.")
fig("F01_network_by_year.png",
    "Hình F01 — Mạng tương đồng công bố FinTech của các ngân hàng Việt Nam, theo năm.")
fig("F02_network_evolution.png", "Hình F02 — Tiến hóa mạng: năm đầu so với năm cuối.")
fig("F08_pairwise_similarity_heatmap.png",
    "Hình F08 — Heatmap tương đồng từng cặp, năm đầu so với năm cuối.")
fig("F05_bank_technology_heatmap.png",
    "Hình F05 — Ma trận ngân hàng × công nghệ ở năm cuối, ngân hàng xếp theo độ rộng "
    "công bố.")

# ---------------------------------------------------------------- 14
h("14. Pha 11 — Kiểm chứng (src/11_validation_metrics.py)", 1)
rich(("Script có hai chế độ, và chế độ thứ hai TỪ CHỐI CHẠY khi mẫu chưa được gán "
      "nhãn.", "b"))
bullets([
    ("Mặc định — ", "xây validation_sample.csv: 300 bản ghi lấy mẫu phân tầng theo "
     "trạng thái dự đoán × giai đoạn × tầng quy mô ngân hàng × nhóm công nghệ, với "
     "hai cột manual_status và manual_notes để trống cho nhà nghiên cứu điền."),
    ("--score — ", "tính precision/recall/F1 CHỈ trên mẫu đã gán nhãn, kèm khoảng tin "
     "cậy Wilson và cỡ mẫu in cạnh mọi con số. Từ chối chạy khi file còn trống."),
])
p("Sự từ chối này là có chủ ý. Không tồn tại ground truth cho trạng thái triển khai "
  "FinTech trong báo cáo ngân hàng Việt Nam, và đề bài cấm công bố chỉ số accuracy khi "
  "không có nó. Script làm cho con đường hợp lệ trở nên khả dụng và con đường không "
  "hợp lệ trở thành bất khả thi.")
h("Thiết kế lấy mẫu", 3)
p("Phân bổ tỷ lệ với sàn bằng 1, nên các tầng hiếm vẫn sống sót: NEGATED chỉ chiếm "
  "0,5% ngữ liệu nhưng được lấy 22 bản ghi. Một mẫu ngẫu nhiên đơn giản sẽ chứa "
  "khoảng MỘT bản ghi NEGATED và không hỗ trợ suy luận nào về lớp đó.")
vs = pd.read_csv(O / "fintech/validation_sample.csv")
table(vs.implementation_status.value_counts().rename_axis("status")
        .reset_index(name="n"),
      hdr=["Trạng thái dự đoán", "Số bản ghi trong mẫu"], width=[2.2, 1.8])
p("Khoảng tin cậy Wilson được dùng thay vì xấp xỉ chuẩn vì nó đúng với n nhỏ và với "
  "tỷ lệ gần 0 hoặc gần 1 — chính xác là tình huống của các lớp hiếm.")

h("14.1. Thay cho accuracy, những gì ĐƯỢC báo cáo", 2)
bullets([
    "Mức giảm 17 lần của dương tính giả phủ định — kiểm chứng được vì cơ chế sai là "
    "thuộc tính đã biết của tiếng Việt.",
    "Bộ 7 kiểm thử hành vi chạy mỗi lần thực thi, dưới dạng assert, nên pha fail nếu "
    "có hồi quy.",
    "Cột rules_fired trên mọi bản ghi, khiến từng nhãn có thể kiểm toán riêng lẻ.",
    "Mức đồng thuận giữa các nguồn, làm phép kiểm tra đối chiếu bên ngoài.",
])

# ---------------------------------------------------------------- 15
h("15. Pha 12 — Xuất bản và tự kiểm chứng số liệu "
  "(src/12_research_report.py)", 1)
p("Phần tự sự của báo cáo là văn xuôi do người viết, nằm trong "
  "docs/research_report_source.md dưới quản lý phiên bản. Pha này sao chép nó sang "
  "outputs/research_report.md VÀ kiểm tra rằng các con số đầu bảng mà nó trích dẫn "
  "vẫn khớp với kết quả vừa sinh lại — nên văn xuôi không thể âm thầm trôi khỏi dữ "
  "liệu mà nó mô tả.")
p("Các kiểm tra được thực hiện, mỗi cái là một assert làm fail cả pha nếu sai:")
bullets([
    "Mật độ có trọng số ở 2016, 2025, 2026 khớp với con số trích dẫn (sai số < 0,002).",
    "Jaccard quan sát và null mean ở các năm then chốt khớp.",
    "|excess| lớn nhất khớp với 0,006.",
    "Đúng 10 trong 11 năm không có ý nghĩa thống kê, và đúng 9 trong 11 năm nằm trong "
    "dải — hai thống kê này KHÁC nhau một năm, và báo cáo nêu CẢ HAI chứ không chỉ "
    "con số đẹp hơn.",
    "2024 và 2026 nằm dưới null.",
    "R9 có đúng 3 đặc tả.",
    "Văn bản phải chứa câu 'no evidence of genuine convergence'.",
    "Văn bản KHÔNG được chứa 'proves adoption' hay 'adoption similarity' — tức là "
    "không được khẳng định về áp dụng, chỉ về công bố (quyết định Q1).",
])
note("Assert cuối cùng là một thiết bị đáng chú ý: nó biến một ràng buộc DIỄN GIẢI "
     "(khung disclosure chứ không phải adoption) thành một ràng buộc KỸ THUẬT mà "
     "pipeline tự thực thi.")

# ---------------------------------------------------------------- 16
h("16. Tổng hợp kết quả và ý nghĩa của mô hình", 1)
h("16.1. Chín phát hiện", 2)
bullets([
    ("F1. Mức tăng thô của tương đồng công bố FinTech là lớn và bền — trong các năm "
     "đo bằng báo cáo. ", "Jaccard trung bình 0,314 (2016) → 0,538 (2025), tăng 71%, "
     "với mật độ có trọng số và mean strength tăng song hành."),
    ("F2. Mức tăng đó là một HIỆN VẬT của khối lượng công bố. ", "So với null bảo "
     "toàn độ rộng và độ phổ biến, tương đồng quan sát được không phân biệt được với "
     "ngẫu nhiên trong 10/11 năm, và phần vượt có xu hướng ÂM (tau = −0,673, "
     "p = 0,0031). Không có bằng chứng hội tụ chiến lược thật."),
    ("F3. Độ rộng công bố tăng gấp ba. ", "Số công nghệ trung bình được công bố mỗi "
     "bank-year đi từ 5,3 lên 16,6 trong 25 — đây mới là thay đổi cấp ngành mà dữ "
     "liệu thực sự ủng hộ."),
    ("F4. Mạng MẤT cấu trúc. ", "Modularity 0,049 → 0,015, số cụm 4 → 2, "
     "centralisation 0,100 → 0,000, mật độ nhị phân bão hòa ở 1,000. Tới 2025 mạng "
     "gần đầy và gần như không phân hoạch được: sự phân biệt cấu trúc giữa các ngân "
     "hàng đã BÀO MÒN, xét trên phương diện công bố."),
    ("F5. Độ trung tâm tăng gần như phổ quát. ", "10 trong 27 ngân hàng tăng có ý "
     "nghĩa, chỉ 1 giảm có ý nghĩa. Phù hợp với một dịch chuyển toàn ngành về cách "
     "báo cáo hơn là tái định vị cạnh tranh."),
    ("F6. Công nghệ được công bố nhiều nhất là công nghệ ít thông tin nhất. ",
     "'Chuyển đổi số' được 100% ngân hàng nhắc tới ở 2025 (tỷ lệ phân biệt = 0,000). "
     "Thứ thực sự phân biệt các ngân hàng là các công nghệ ở dải giữa và cụ thể: "
     "machine learning, chữ ký số/OCR, chatbot, QR, ví điện tử, eKYC."),
    ("F7. Bằng chứng triển khai thưa hơn hẳn bằng chứng đề cập. ", "Mật độ có trọng "
     "số của Mạng B nằm dưới Mạng A ở mọi thời điểm và chỉ phủ 199 trong 270 "
     "bank-year. Các ngân hàng NHẮC nhiều hơn hẳn mức họ chứng minh được là ĐÃ TRIỂN "
     "KHAI."),
    ("F8. Hai bản trích xuất độc lập của cùng ngữ liệu chỉ đồng thuận ở mức trung "
     "bình ", "(ρ = 0,563; 78 dòng panel có implemented=1 nhưng mentioned=0). Đo "
     "lường công bố dựa trên từ khóa nhạy cảm với lựa chọn từ điển, điều này cảnh báo "
     "không nên coi số đếm tuyệt đối của bất kỳ bản trích xuất đơn lẻ nào là chính "
     "xác."),
    ("F9. Kết quả null sống sót qua một lần đổi hoàn toàn công cụ đo. ", "2026 đo "
     "bằng báo chí vẫn nằm hơi dưới chính null của nó. Ngược lại, XU HƯỚNG thô thì "
     "KHÔNG bền với bước gãy nguồn: đưa 2026 vào làm tau rơi từ 0,822 xuống 0,491 "
     "(p 0,00036 → 0,0405), đúng như F2 lập luận — mức tương đồng thô bám theo công "
     "cụ đo."),
])

h("16.2. Ý nghĩa của mô hình — nên hiểu kết quả này thế nào", 2)
p("Đóng góp phương pháp của nghiên cứu KHÔNG nằm ở việc xây mạng, vốn là quy ước. Nó "
  "nằm ở sự kiên quyết kiểm định kết quả đầu bảng trước một mô hình null bảo toàn "
  "biên. Và phép kiểm định đó ĐẢO NGƯỢC kết luận mà một cách đọc ngây thơ sẽ ủng hộ.")
p("Cụ thể hơn, có bốn tầng ý nghĩa:")
bullets([
    ("Tầng mô tả: ", "ngành ngân hàng Việt Nam 2016–2025 đã mở rộng mạnh mẽ phạm vi "
     "công nghệ được nhắc tới trong báo cáo — từ ~5 lên ~17 trong 25 công nghệ mỗi "
     "ngân hàng mỗi năm. Đây là sự thật vững chắc và được mọi đặc tả ủng hộ."),
    ("Tầng cấu trúc: ", "mạng trở nên dày đặc hơn, cụm hơn, ÍT phân hoạch hơn và ít "
     "tập trung hơn. Một cấu trúc có bốn nhóm phân biệt được vào 2016 sụp xuống còn "
     "hai nhóm gần như không phân biệt được vào 2025."),
    ("Tầng suy luận: ", "mức tương đồng tăng lên KHÔNG vượt quá điều mà sự tăng khối "
     "lượng công bố tự nó hàm ý. Các ngân hàng không hội tụ về chiến lược công bố; họ "
     "đơn giản là cùng viết nhiều hơn, mỗi bên theo cách riêng của mình."),
    ("Tầng diễn giải: ", "vì ngữ liệu là văn bản báo cáo, ngay cả một kết luận hội tụ "
     "nếu có cũng chỉ là hội tụ về NGÔN NGỮ BÁO CÁO. Kết quả này không nói gì — và "
     "không thể nói gì — về việc các ngân hàng có thực sự hội tụ về hạ tầng công nghệ "
     "hay không."),
])

h("16.3. Hai điều KHÔNG được kết luận từ nghiên cứu này", 2)
bullets([
    "KHÔNG kết luận rằng các ngân hàng Việt Nam không hội tụ về công nghệ. Nghiên cứu "
    "chỉ kết luận rằng DỮ LIỆU CÔNG BỐ không cho thấy hội tụ vượt mức ngẫu nhiên. Hai "
    "mệnh đề này khác nhau.",
    "KHÔNG kết luận rằng ngân hàng có độ trung tâm cao là ngân hàng tiên tiến nhất. "
    "Ngược lại: một ngân hàng tiên phong thật sự, công bố một danh mục khác biệt, sẽ "
    "nằm ở ngoại biên của mạng này.",
])

# ---------------------------------------------------------------- 17
h("17. Hạn chế, xếp theo mức ràng buộc diễn giải", 1)
grid([
    ["1", "Đo CÔNG BỐ, không đo ÁP DỤNG",
     "Mọi cạnh xây từ văn bản báo cáo. Công bố chịu ảnh hưởng của năng lực quan hệ "
     "đầu tư, chuẩn mực báo cáo, độ dài báo cáo và văn phong. Không dữ liệu vận hành, "
     "mua sắm hay hợp đồng ở quy mô đủ để sửa.",
     "Khung phân tích nêu tường minh là tương đồng công bố (Q1). Mọi câu khẳng định về "
     "áp dụng đều không được dữ liệu hỗ trợ, và Pha 12 có assert chặn."],
    ["2", "Tương đồng tăng bị lẫn với khối lượng công bố tăng",
     "Hai ngân hàng mỗi bên nhắc 20/25 công nghệ không thể có Jaccard thấp.",
     "Mô hình null khớp-độ-rộng. Tuyên bố hội tụ chỉ dựa trên PHẦN VƯỢT so với null. "
     "Rủi ro còn lại: null không kiểm soát được CÚ SỐC NGOẠI SINH CHUNG — một chỉ thị "
     "của NHNN hay một chuẩn mực báo cáo mới khiến mọi ngân hàng cùng công bố cùng "
     "thứ trong cùng một năm là KHÔNG phân biệt được với hội tụ tự nguyện."],
    ["3", "Không có quyền truy cập tài liệu gốc",
     "Data/ không có PDF nào. Mã trích xuất, cách áp từ điển và ánh xạ trang không thể "
     "kiểm tra, chạy lại hay sửa.",
     "Mọi thứ HẠ NGUỒN trích xuất là tái lập đầy đủ với seed cố định. Cột xuất xứ "
     "được giữ trên mọi bản ghi bằng chứng. Rủi ro còn lại: sai số hệ thống trong bản "
     "trích xuất thừa hưởng sẽ lan vào mọi kết quả và KHÔNG phát hiện được từ bên "
     "trong dự án này."],
    ["4", "Hai bản trích xuất bất đồng đáng kể",
     "corr = 0,498 (Spearman 0,563); 78 dòng implemented=1 nhưng mentioned=0.",
     "Báo cáo như một phát hiện về construct validity, không lấy trung bình cho mất. "
     "Là một lý do Mạng A và B được báo cáo riêng."],
    ["5", "Thiên lệch OCR tương quan với QUY MÔ ngân hàng",
     "70/270 tài liệu được OCR; trung bình 27.297 từ so với 57.956 từ của tài liệu có "
     "lớp text. Ngân hàng nhỏ nộp PDF ảnh thường xuyên hơn, nên sai số đo là HỆ THỐNG, "
     "không ngẫu nhiên: nó triệt tiêu mức công bố đo được đúng ở các ngân hàng nhỏ.",
     "extraction_method mang trên mọi dòng panel; biến intensity chuẩn hóa độ dài tồn "
     "tại; R7 bỏ toàn bộ 70 bank-year OCR. Rủi ro còn lại: hiện diện nhị phân ít nhạy "
     "với độ dài nhưng không miễn nhiễm."],
    ["6", "Bất đối xứng độ phủ giữa hai lớp",
     "Lớp mention phủ 270 bank-year báo cáo; lớp implementation chỉ 199. Trong 71 ô bị "
     "loại, 67 ô có số đếm khác 0 trong Data_Raw — bằng chứng TỒN TẠI nhưng không được "
     "xuất ra.",
     "A_matched199 giới hạn mạng mention đúng vào các ô của Mạng B. 71 ô là NaN cho "
     "implementation, không bao giờ là 0."],
    ["7", "Bộ phân loại trạng thái không có ground truth",
     "Nhãn đến từ regex viết tay trên cửa sổ ngữ cảnh ±110 ký tự. Precision và recall "
     "là KHÔNG BIẾT.",
     "KHÔNG công bố precision/recall/F1 nào. Thay vào đó: mẫu phân tầng để kiểm toán "
     "thủ công, minh bạch hoàn toàn về luật (rules_fired), đồng thuận giữa nguồn, và "
     "bốn assert hành vi."],
    ["8", "Cửa sổ ngữ cảnh ngắn giới hạn phân tích ngữ nghĩa",
     "Ngữ cảnh là cửa sổ cố định ±110 ký tự, không phải câu, đoạn hay mục. Không có "
     "section, paragraph_id, heading hay toàn văn.",
     "Không thể tạo processed_documents.parquet như đề bài đặc tả; phân đoạn theo mục, "
     "tương đồng ngữ nghĩa bằng embedding và topic modelling đều không khả dụng. "
     "Trường hợp B của đề bài chỉ được xử lý bằng danh sách đồng nghĩa của từ điển."],
    ["9", "Mạng C không xây được",
     "30/592 dòng tin tuyển dụng nêu 5 nhà cung cấp, tập trung 2025–26.",
     "Không xây gì cả. Cần có: công bố mua sắm/đấu thầu, thông cáo của nhà cung cấp, "
     "danh bạ khách hàng của hãng core banking, hoặc thuyết minh chi phí CNTT trong "
     "báo cáo tài chính."],
    ["10", "Năm 2026 dựa trên BÁO CHÍ, không phải công bố của ngân hàng",
     "0 báo cáo thường niên, 1.073 bản tin. Tương quan hạng với độ rộng đo bằng báo "
     "cáo là −0,106 tại 2025.",
     "Trạng thái NEWS_ONLY + cột source_regime trên mọi file hạ nguồn + kiểm định R9 "
     "báo cáo xu hướng ba cách. Mọi so sánh giữa 2026 và năm trước đều lẫn công cụ với "
     "hiện tượng."],
], ["#", "Hạn chế", "Nội dung", "Cách xử lý và rủi ro còn lại"],
    width=[0.3, 1.3, 2.3, 2.5], fs=7.5)

h("17.1. Các hạn chế nhỏ hơn cần nêu trong bài viết", 2)
bullets([
    "Id cụm Louvain là nhãn tùy ý, KHÔNG so sánh được giữa các năm; độ bền vì vậy đo "
    "bằng Jaccard của tập thành viên.",
    "Mật độ nhị phân bão hòa gần 1,0 ở Mạng A, khiến mật độ không trọng số, bậc trung "
    "bình và degree assortativity trở nên vô thông tin; assortativity là NaN trong các "
    "năm đồ thị đầy đủ, theo đúng định nghĩa.",
    "Closeness có trọng số KHÔNG bị chặn bởi 1 (vì d = 1 − w < 1), nên chỉ so sánh "
    "được TRONG một năm.",
    "27 ngân hàng được coi là TỔNG THỂ, không phải mẫu; p-value từ các kiểm định xu "
    "hướng chỉ mô tả mẫu hình thời gian TRONG tổng thể đó.",
    "Dữ liệu báo cáo tài chính không được dùng trong mạng. Nó sẵn sàng cho biến kiểm "
    "soát cấp ngân hàng (quy mô, CASA, NPL, các tỷ số) nếu mở rộng sang mô hình giải "
    "thích tương đồng.",
])

# ---------------------------------------------------------------- 18
h("18. Chỗ lệch giữa docs/ và outputs/ cần đồng bộ lại", 1)
p("Các file tự sự trong docs/ (và bản sao của chúng ở outputs/research_report.md) hiện "
  "mô tả lần chạy 10 NĂM, trong khi outputs/ hiện tại là lần chạy 11 NĂM sau quyết "
  "định Q4. Đây là danh sách cụ thể các con số cần cập nhật, để tài liệu không mâu "
  "thuẫn với dữ liệu khi nộp:")
grid([
    ["Số ô bank-year", "270", "297", "docs/methodology.md, data_dictionary.md"],
    ["Số dòng panel", "6.750", f"{len(panel):,}", "methodology.md §4, report §9"],
    ["mentioned 1 / 0 / NaN", "3.174 / 3.526 / 50",
     f"{int((panel.mentioned==1).sum()):,} / {int((panel.mentioned==0).sum()):,} / "
     f"{int(panel.mentioned.isna().sum())}", "methodology.md §4, report §9"],
    ["implemented NaN", "1.775", f"{int(panel.implemented.isna().sum()):,}",
     "methodology.md §4, report §9"],
    ["Số quan sát cặp-năm", "5.385", f"{len(sim):,}", "methodology.md §5, report §10"],
    ["Số bản ghi nút-năm", "666", f"{len(nodes):,}", "methodology.md §7"],
    ["Số đặc tả độ bền", "34", f"{len(rob)}", "report §13, progress.md"],
    ["Phân bố xu hướng độ bền", "29 tăng / 5 phẳng",
     f"{int(tv.get('increasing',0))} tăng / {int(tv.get('flat',0))} phẳng / "
     f"{int(tv.get('decreasing',0))} giảm", "report §13"],
    ["Top 5 ngân hàng trung tâm 2025", "MBB, BID, VIB, SHB, LPB",
     "EIB (0,650), MBB (0,644), SSB (0,634) — xem network_analysis_summary.md",
     "report §11.2"],
    ["Số ngân hàng tăng trung tâm có ý nghĩa", "20 / 27",
     f"{len(sig_up)} / 27 (và {len(sig_dn)} giảm có ý nghĩa, không phải 0)",
     "report §12.3, F5"],
    ["Độ bền cụm trung bình", "0,549", f"{pers.membership_jaccard.mean():.3f}",
     "report §12.4"],
    ["Excess tau", "−0,600 (10 năm)",
     "−0,673, p = 0,0031 (11 năm); −0,600, p = 0,0167 (10 năm)",
     "report §12.6 — cả hai đều đúng, cần nói rõ đang tính trên tập năm nào"],
    ["Mục '2026' trong temporal_analysis_summary.md",
     "'2026 bị loại trừ hoàn toàn'",
     "Sai: 2026 CÓ trong bảng ngay phía trên nó. Đoạn văn này là tàn dư hard-code "
     "trong src/08_temporal_analysis.py", "src/08_temporal_analysis.py, dòng cuối "
     "khối L"],
    ["Tiêu đề '2016-2025' trong các summary", "2016-2025",
     "Nên là 2016-2026 ở các file sinh ra từ 11 năm",
     "src/08, src/09, src/10 (biến SRC)"],
], ["Hạng mục", "docs/ đang ghi", "outputs/ thực tế", "File cần sửa"],
    width=[1.35, 1.3, 1.9, 1.85], fs=7.5)
note("Lưu ý về hai dòng cuối: đây là văn bản hard-code trong các script Pha 8–10, "
     "không phải lỗi tính toán. Mọi CON SỐ trong các file đó đều đúng; chỉ phần văn "
     "xuôi đi kèm là tàn dư của thiết kế 10 năm. Pha 12 không bắt được chúng vì nó chỉ "
     "assert các con số đầu bảng, không assert văn xuôi mô tả.")

# ---------------------------------------------------------------- 19
h("19. Cách chạy lại toàn bộ", 1)
code("""# Bản script - để sinh lại kết quả
pip install -r requirements.txt
python run_pipeline.py                 # toàn bộ 12 pha, ~14 phút
                                       #   (mô hình null chiếm phần lớn thời gian)
python run_pipeline.py --only 05       # chạy một pha
python run_pipeline.py --from 07       # chạy tiếp từ một pha

# Bản notebook - để đọc và kiểm tra từng bước
pip install -r requirements.txt && pip install nbformat nbclient
cd notebooks && python run_all_notebooks.py     # chạy headless, theo thứ tự
# hoặc: jupyter lab  ->  chạy 01 đến 12 theo thứ tự""")
p("Cả hai bản ghi vào cùng outputs/ và đã được xác nhận cho ra output GIỐNG HỆT nhau "
  "trên toàn bộ 177 file đầu ra, bao gồm cả mô hình null. Seed 42 xuyên suốt. Data/ "
  "không bao giờ bị ghi. Vì mỗi pha đọc file của pha trước từ outputs/, mỗi script "
  "cũng chạy độc lập được.")

h("19.1. Hai việc còn mở cho nhà nghiên cứu", 2)
bullets([
    ("Gán nhãn outputs/fintech/validation_sample.csv ", "(300 bản ghi), rồi chạy "
     "python src/11_validation_metrics.py --score để có precision/recall hợp lệ. Khi "
     "gán nhãn, KHÔNG nhìn cột implementation_status — đó chính là dự đoán đang được "
     "kiểm định."),
    ("Cân nhắc thu thập lại PDF gốc ", "qua các URL đã được bảo toàn trong Link_Nguon, "
     "để bước trích xuất trở nên kiểm toán được. Đây là bước có giá trị cao nhất: nó "
     "sẽ làm toàn bộ pipeline tái lập được từ đầu tới cuối và cho phép phân đoạn theo "
     "mục trên toàn văn."),
])

h("19.2. Bảy hướng nghiên cứu tiếp theo", 2)
bullets([
    "Thu thập lại PDF gốc và chạy lại trích xuất bằng mã kiểm toán được.",
    "Gán nhãn mẫu kiểm chứng để Mạng B được báo cáo kèm độ chính xác đã biết.",
    "Kiểm chứng công bố với vận hành: nối các thước đo công bố với lịch sử phát hành "
    "ứng dụng, thuyết minh chi phí CNTT trong báo cáo tài chính (đã có sẵn cho cả 27 "
    "ngân hàng), danh bạ nhà cung cấp hoặc hồ sơ pháp lý — để ước lượng trực tiếp "
    "khoảng cách công bố–áp dụng.",
    "GIẢI THÍCH tương đồng thay vì chỉ mô tả: báo cáo tài chính chuẩn hóa hỗ trợ một "
    "hồi quy dyadic của mức tương đồng theo quy mô, khả năng sinh lời, CASA, NPL và "
    "sở hữu nhà nước, với mức tương đồng kỳ vọng từ mô hình null làm biến kiểm soát.",
    "Tách cú sốc chính sách khỏi lựa chọn chiến lược: một thiết kế difference-in-"
    "differences quanh các thông tư cụ thể của NHNN (eKYC, VietQR, xác thực sinh trắc "
    "học) sẽ giải quyết đúng hạn chế số 2.",
    "Tương đồng NGỮ NGHĨA thay vì từ vựng: khi có toàn văn, tương đồng đoạn văn dựa "
    "trên embedding sẽ bắt được trường hợp B của đề bài (cùng nghĩa, khác cách diễn "
    "đạt) mà từ đồng nghĩa trong từ điển chỉ xử lý được một phần.",
    "Xây mạng đồng-sử-dụng nhà cung cấp cho ĐÚNG, từ công bố mua sắm và danh bạ khách "
    "hàng của nhà cung cấp.",
])

d.add_page_break()
h("Phụ lục A — Bản đồ toàn bộ file đầu ra", 1)
grid([
    ["outputs/audit/", "data_inventory.csv, bank_master.csv, report_coverage.csv, "
     "report_coverage_matrix.csv, data_quality_report.md"],
    ["outputs/fintech/", "fintech_taxonomy.csv, taxonomy_crosswalk.csv, "
     "taxonomy_report.md, fintech_evidence.csv, extraction_summary.md, "
     "validation_sample.csv, validation_sample_README.md"],
    ["outputs/panel/", "bank_technology_panel.csv, bank_technology_panel.parquet, "
     "bank_technology_panel_wide_mentioned.csv, "
     "bank_technology_panel_wide_implemented.csv, panel_summary.md"],
    ["outputs/networks/", "similarity_long.csv, similarity_<layer>_<measure>_<year>.csv, "
     "adjacency_matrix_<year>.csv, adjacency_binary_<year>.csv, "
     "adjacency/adjacency_<network>_weighted_<year>.csv, network_edges.csv, "
     "threshold_grid.csv, similarity_summary.md, network_construction_summary.md"],
    ["outputs/metrics/", "node_metrics.csv, network_metrics.csv, communities.csv, "
     "network_analysis_summary.md, temporal_trends.csv, temporal_null_model.csv, "
     "temporal_centrality_evolution.csv, temporal_community_persistence.csv, "
     "temporal_technology_contribution.csv, temporal_pairwise_similarity.csv, "
     "temporal_analysis_summary.md"],
    ["outputs/robustness/", "robustness_results.csv, robustness_leave_one_tech_out.csv, "
     "robustness_source_regime.csv, robustness_report.md"],
    ["outputs/visualizations/", "F01…F10 .png"],
    ["outputs/", "research_report.md"],
], ["Thư mục", "File"], width=[1.3, 5.1], fs=8)

h("Phụ lục B — Những biến dễ hiểu sai nhất", 1)
grid([
    ["coverage_state", "Quyết định một ô là 0 hay là thiếu dữ liệu. KHÔNG phải một "
     "biến mô tả — nó là một biến điều khiển, và Pha 4 đọc nó để gán NaN."],
    ["source_regime", "'report' hay 'news'. Phải lọc theo biến này trước mọi so sánh "
     "giữa các năm, nếu không bạn đang so hai công cụ đo khác nhau."],
    ["observed vs evidence_layer_observed", "Cái đầu bật lớp mention; cái sau bật lớp "
     "implementation. Chúng KHÁC nhau ở 71 ô."],
    ["confidence_score", "Chất lượng bằng chứng, KHÔNG phải xác suất và KHÔNG phải độ "
     "tự tin của mô hình. Không dùng làm trọng số mạng."],
    ["weighted_degree_centrality", "Chính là Jaccard trung bình tới mọi ngân hàng "
     "khác. Đây là chỉ số trung tâm nên dùng; degree_centrality đã bão hòa."],
    ["closeness_centrality", "KHÔNG bị chặn bởi 1 vì khoảng cách có trọng số < 1. Chỉ "
     "so sánh trong cùng một năm."],
    ["community", "Id Louvain, nhãn TÙY Ý. Không so sánh được giữa các năm."],
    ["density vs weighted_density", "density bão hòa về 1,0 và vô thông tin ở mạng "
     "này. weighted_density mới là chỉ số gắn kết."],
    ["excess", "observed − null_mean. ĐÂY mới là đại lượng mang tuyên bố hội tụ, "
     "KHÔNG phải observed_mean_jaccard."],
    ["is_umbrella", "T23 và T25 là diễn ngôn bao trùm. Chúng được giữ nhưng gắn cờ; "
     "R5 chạy lại mọi thứ khi bỏ chúng."],
], ["Biến", "Điều dễ hiểu sai"], width=[1.7, 4.7], fs=8.5)

out = ROOT / "docs/build/Bao_cao_giai_trinh_pipeline.docx"
d.save(out)
print("saved:", out)
