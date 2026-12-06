"""Phase 2 - FinTech taxonomy.

Harmonises the THREE dictionaries that already exist in the corpus into one
hierarchy mapped onto the brief's 10 categories, and emits a crosswalk so every
downstream number is traceable to the source that produced it.

Sources harmonised:
  A) Tu_dien_Keyword          25 technologies, VN+EN+case-sensitive abbreviations
                              -> the ONLY dictionary with complete 27x10 coverage,
                                 so it defines the canonical technology axis
  B) keyword_hits_raw         40 keywords in 6 groups, with a core/broad tier
  C) fintech_raw bank_year    33 canonical keywords in 9 categories

Outputs: outputs/fintech/fintech_taxonomy.csv, taxonomy_crosswalk.csv,
         taxonomy_report.md
"""
import logging, sys
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/fintech"; OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/02_taxonomy.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("taxonomy")

# ---------------------------------------------------------------------------
# Mapping of the 25 canonical technologies onto the brief's 10 categories.
# `umbrella=True` marks cross-cutting rhetoric rather than a specific technology:
# these are the most prevalent and least discriminative features, and the
# robustness suite re-runs every network with them excluded.
# ---------------------------------------------------------------------------
MAP = {
    # col                     (tech_id, category,                         umbrella)
    "Ngan_hang_so":           ("T01", "Digital Banking",                  False),
    "Internet_Banking":       ("T02", "Digital Banking",                  False),
    "Mobile_Banking":         ("T03", "Digital Banking",                  False),
    "Ngan_hang_tu_dong":      ("T04", "Digital Banking",                  False),
    "QR_Code":                ("T05", "Payment Technology",               False),
    "Vi_dien_tu":             ("T06", "Payment Technology",               False),
    "Thanh_toan_so":          ("T07", "Payment Technology",               False),
    "AI_Tri_tue_nhan_tao":    ("T08", "Artificial Intelligence",          False),
    "Machine_Learning":       ("T09", "Artificial Intelligence",          False),
    "Chatbot_Tro_ly_ao":      ("T10", "Artificial Intelligence",          False),
    "Big_Data":               ("T11", "Big Data and Analytics",           False),
    "Cloud_Dam_may":          ("T12", "Cloud Computing and Infrastructure", False),
    "Core_Banking_Hien_dai":  ("T13", "Cloud Computing and Infrastructure", False),
    "IoT":                    ("T14", "Cloud Computing and Infrastructure", False),
    "Blockchain":             ("T15", "Blockchain and Distributed Ledger", False),
    "An_ninh_mang":           ("T16", "Cybersecurity and Digital Identity", False),
    "eKYC":                   ("T17", "Cybersecurity and Digital Identity", False),
    "Sinh_trac_hoc":          ("T18", "Cybersecurity and Digital Identity", False),
    "Chu_ky_so_OCR":          ("T19", "Cybersecurity and Digital Identity", False),
    "RPA_Tu_dong_hoa":        ("T20", "Automation",                       False),
    "Open_Banking_API":       ("T21", "Open Banking and Ecosystem",       False),
    "He_sinh_thai_so":        ("T22", "Open Banking and Ecosystem",       False),
    "Fintech":                ("T23", "Open Banking and Ecosystem",       True),
    "Tin_dung_so":            ("T24", "Advanced Financial Technology",    False),
    "Chuyen_doi_so":          ("T25", "Digital Transformation (cross-cutting)", True),
}

# Crosswalk: canonical technology -> keywords in source B (keyword_hits_raw).
# Only genuine semantic matches; an empty list means source B has no counterpart,
# which is itself a documented coverage gap rather than a silent drop.
XW_B = {
    "T01": ["ngân hàng số"], "T02": ["internet banking"], "T03": ["mobile banking"],
    "T04": [], "T05": ["QR code/VietQR"],
    "T06": ["ví điện tử"],
    "T07": ["thanh toán không dùng tiền mặt", "thanh toán di động",
            "thẻ không tiếp xúc/NFC", "cổng thanh toán",
            "thanh toán xuyên biên giới", "Napas/liên ngân hàng"],
    "T08": ["AI/trí tuệ nhân tạo"], "T09": ["machine learning"],
    "T10": ["chatbot/trợ lý ảo"],
    "T11": ["big data", "data analytics/phân tích dữ liệu"],
    "T12": ["cloud"], "T13": ["core banking"], "T14": [],
    "T15": ["blockchain", "tài sản mã hóa/CBDC"],
    "T16": ["an ninh mạng"], "T17": ["eKYC"],
    "T18": ["sinh trắc học", "VNeID/căn cước điện tử"],
    "T19": ["OCR"], "T20": ["RPA/tự động hóa"],
    "T21": ["open banking", "API"],
    "T22": ["hệ sinh thái số", "hệ sinh thái (chung)", "omnichannel/đa kênh"],
    "T23": ["fintech", "hợp tác fintech/startup", "sandbox", "đổi mới sáng tạo"],
    "T24": ["cho vay trực tuyến/số", "P2P/BNPL", "robo-advisor/tư vấn số",
            "tài chính toàn diện"],
    "T25": ["chuyển đổi số"],
}

# Crosswalk: canonical technology -> canonical keywords in source C.
XW_C = {
    "T01": ["Digital Banking"], "T02": [], "T03": [],
    "T04": ["Smart Kiosk & LiveBank"], "T05": ["QR Payment & VietQR"],
    "T06": ["E-Wallet"],
    "T07": ["Cashless & Digital Payment", "Contactless & NFC",
            "Cross-Border Digital Payment"],
    "T08": ["Artificial Intelligence & Machine Learning", "Generative AI & LLM"],
    "T09": [], "T10": ["Chatbot & Virtual Assistant"],
    "T11": ["Big Data & Data Lake"], "T12": ["Cloud Computing"],
    "T13": ["Core Banking & Microservices"], "T14": [],
    "T15": ["Blockchain & Smart Contract", "CBDC & Digital Assets"],
    "T16": ["Cybersecurity & RegTech"], "T17": ["eKYC", "Digital Onboarding"],
    "T18": ["Biometrics & VNeID"], "T19": ["RPA & OCR Automation"],
    "T20": ["RPA & OCR Automation"], "T21": ["Open Banking", "Open API",
                                             "Banking as a Service (BaaS)",
                                             "Embedded Finance"],
    "T22": ["Super App & Digital Ecosystem", "Omnichannel",
            "Fintech Ecosystem & Partnership"],
    "T23": ["Regulatory Sandbox"],
    "T24": ["Digital Lending", "BNPL & P2P Lending", "Automated Credit Scoring",
            "WealthTech & Robo-Advisor"],
    "T25": ["Digital Transformation"],
}


def split_terms(v) -> list[str]:
    if pd.isna(v):
        return []
    return [t.strip() for t in str(v).split(",") if t.strip()]


def main() -> None:
    xl = pd.ExcelFile(ROOT / CFG["sources"]["bctt_workbook"])
    dic, dr = xl.parse("Tu_dien_Keyword"), xl.parse("Data_Raw")
    kh = pd.read_csv(ROOT / CFG["sources"]["keyword_hits"], low_memory=False)
    byk = pd.ExcelFile(ROOT / CFG["sources"]["fintech_raw"]).parse("bank_year_keywords")

    # observed prevalence: share of the 270 bank-year cells where the tech appears.
    tech_cols = list(MAP)
    prev = (dr[tech_cols].apply(pd.to_numeric, errors="coerce").fillna(0) > 0).mean()

    tiers = kh.groupby("keyword").tier.agg(lambda s: s.mode().iat[0]).to_dict()
    hit_n = kh.groupby("keyword").size().to_dict()

    rows = []
    for col, (tid, cat, umb) in MAP.items():
        d = dic[dic.Cot_Du_Lieu == col]
        if d.empty:
            raise ValueError(f"{col} missing from Tu_dien_Keyword")
        d = d.iloc[0]
        vn_en = split_terms(d.Tu_Khoa_Khong_Phan_Biet_Hoa_Thuong)
        abbr = split_terms(d.Tu_Khoa_Viet_Tat_Phan_Biet_Hoa_Thuong)
        vn = [t for t in vn_en if any(ord(c) > 127 for c in t)]
        en = [t for t in vn_en if not any(ord(c) > 127 for c in t)]
        b = XW_B[tid]
        c = XW_C[tid]
        rows.append(dict(
            technology_id=tid, technology_name=d.Mo_Ta,
            technology_category=cat,
            source_a_column=col, source_a_group=d.Nhom,
            Vietnamese_keywords="; ".join(vn), English_keywords="; ".join(en),
            abbreviations="; ".join(abbr),
            synonyms="; ".join(vn_en),
            related_terms="; ".join(sorted(set(b) | set(c))),
            definition=f"{d.Mo_Ta} - matched by {len(vn_en)} case-insensitive terms"
                       f"{' + ' + str(len(abbr)) + ' case-sensitive abbreviations' if abbr else ''}.",
            n_match_terms=len(vn_en) + len(abbr),
            is_umbrella=umb,
            prevalence_270_cells=round(float(prev[col]), 4),
            xwalk_keyword_hits="; ".join(b),
            xwalk_fintech_raw="; ".join(c),
            evidence_hits_source_b=int(sum(hit_n.get(k, 0) for k in b)),
            tier_source_b="; ".join(sorted({tiers[k] for k in b if k in tiers})),
        ))
    tax = pd.DataFrame(rows).sort_values("technology_id")
    tax.to_csv(OUT / "fintech_taxonomy.csv", index=False, encoding="utf-8-sig")

    # long crosswalk, one row per (technology, source, source term)
    xw = []
    for tid, terms in XW_B.items():
        xw += [dict(technology_id=tid, source="keyword_hits_raw", source_term=t)
               for t in terms]
    for tid, terms in XW_C.items():
        xw += [dict(technology_id=tid, source="fintech_raw_dataset", source_term=t)
               for t in terms]
    for col, (tid, *_ ) in MAP.items():
        xw.append(dict(technology_id=tid, source="Tu_dien_Keyword", source_term=col))
    xwdf = pd.DataFrame(xw)
    xwdf.to_csv(OUT / "taxonomy_crosswalk.csv", index=False, encoding="utf-8-sig")

    # --- unmapped source terms must be visible, not dropped ---
    unmapped_b = sorted(set(kh.keyword) - {t for v in XW_B.values() for t in v})
    unmapped_c = sorted(set(byk.keyword_canonical) - {t for v in XW_C.values() for t in v})

    L = ["# FinTech Taxonomy Report", "",
         f"25 canonical technologies in {tax.technology_category.nunique()} categories, "
         "harmonised from three dictionaries already present in the corpus.", "",
         "## Why source A defines the axis", "",
         "`Tu_dien_Keyword` (25 technologies) is the only dictionary whose extraction covers "
         "all 270 bank-year cells. Sources B and C cover 199 and a partly news-based universe "
         "respectively, so they serve as *evidence* and *validation* layers rather than the "
         "panel axis.", "",
         "## Technologies", "",
         tax[["technology_id", "technology_name", "technology_category",
              "n_match_terms", "prevalence_270_cells", "is_umbrella",
              "evidence_hits_source_b"]].to_markdown(index=False), "",
         "## Category sizes", "",
         tax.technology_category.value_counts().to_markdown(), "",
         "## Discriminative power", "",
         "Jaccard similarity is driven by features that *vary*. Prevalence near 1.0 or 0.0 "
         "carries little information:", "",
         "| band | technologies |", "|---|---|",
         f"| ubiquitous (>0.75) | {', '.join(tax[tax.prevalence_270_cells>0.75].technology_id)} |",
         f"| informative (0.15-0.75) | {', '.join(tax[tax.prevalence_270_cells.between(0.15,0.75)].technology_id)} |",
         f"| rare (<0.15) | {', '.join(tax[tax.prevalence_270_cells<0.15].technology_id)} |", "",
         "The robustness suite therefore runs (i) IDF-weighted Jaccard, (ii) a "
         "prevalence-trimmed arm dropping ubiquitous and rare features, and (iii) an arm "
         f"excluding the {int(tax.is_umbrella.sum())} umbrella technologies "
         f"({', '.join(tax[tax.is_umbrella].technology_id)}).", "",
         "## Crosswalk coverage", "",
         f"- Technologies with a source-B counterpart: {sum(1 for v in XW_B.values() if v)}/25",
         f"- Technologies with a source-C counterpart: {sum(1 for v in XW_C.values() if v)}/25",
         f"- Technologies with no evidence-layer counterpart (panel-only): "
         f"{', '.join(t for t in XW_B if not XW_B[t] and not XW_C[t]) or 'none'}", "",
         "### Source terms not mapped to any canonical technology", "",
         f"- `keyword_hits_raw` ({len(unmapped_b)}): {', '.join(unmapped_b) or 'none'}",
         f"- `fintech_raw_dataset` ({len(unmapped_c)}): {', '.join(unmapped_c) or 'none'}", "",
         "Nothing is discarded silently: unmapped terms are listed above and remain in the "
         "raw evidence table, they simply do not load onto a panel axis.",
         ]
    (OUT / "taxonomy_report.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    assert len(tax) == 25 and tax.technology_id.is_unique
    assert set(tax.source_a_column) == set(tech_cols)
    assert tax.n_match_terms.min() >= 2, "every technology needs >=2 match terms"
    assert not unmapped_b, f"unmapped source-B keywords: {unmapped_b}"
    assert xwdf.duplicated().sum() == 0
    log.info("taxonomy: 25 technologies, %d categories, %d crosswalk rows",
             tax.technology_category.nunique(), len(xwdf))
    log.info("unmapped: B=%d C=%d", len(unmapped_b), len(unmapped_c))
    log.info("self-checks passed")


if __name__ == "__main__":
    main()
