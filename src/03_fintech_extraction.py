"""Phase 3 - Evidence extraction and implementation-status classification.

Input : keyword_hits_raw.csv  (29,599 hits, 199 of 270 bank-years, with page+context)
Output: outputs/fintech/fintech_evidence.csv  (+ status_rules.md, extraction_summary.md)

The brief's six cases (A-F) map to `evidence_type` / `implementation_status`:
  A direct mention            -> status from context; evidence_type=DIRECT
  B described by a synonym    -> handled upstream by the taxonomy crosswalk (dictionary
                                 carries VN/EN synonyms, so a synonym hit arrives as a
                                 normal hit on the same technology_id)
  C intended / planned        -> PLANNED
  D implemented / operating   -> IMPLEMENTED
  E generic trend, no bank    -> GENERIC   (sector/boilerplate/award/ToC, no bank subject)
  F negated or discontinued   -> NEGATED

Language note that drives the rule design: Vietnamese `không` is lexicalised inside
several POSITIVE FinTech terms - `thanh toán không dùng tiền mặt` (cashless),
`thẻ không tiếp xúc` (contactless), `không giấy` (paperless) - and inside the
discourse markers `không chỉ` (not only) and `không ngừng` (ceaselessly). A naive
negation regex misclassifies all of these. They are excluded explicitly.
"""
import logging, re, sys, unicodedata
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/fintech"; OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/03_extraction.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("extract")
SEED = CFG["seed"]

# --- false-negation guards: `không` occurring inside these is NOT a negation ---
NEG_GUARD = [
    "không dùng tiền mặt", "không tiền mặt", "không tiếp xúc", "không giấy",
    "không chỉ", "không ngừng", "không gian", "không những", "không thể thiếu",
]
# --- genuine negation / discontinuation ---
NEG = re.compile(
    r"(?:\bchưa\s+(?:có|được|triển khai|hoàn thành|áp dụng|thực hiện|đáp ứng)"
    r"|\bkhông\s+(?:có|được|còn|đáp ứng|phù hợp|sử dụng|triển khai|áp dụng)"
    r"|\bngừng\s+(?:cung cấp|sử dụng|triển khai|hoạt động)"
    r"|\bdừng\s+(?:cung cấp|sử dụng|triển khai)"
    r"|\bloại bỏ\b|\bthay thế cho\b|\btrước đây\b"
    r"|\bno longer\b|\bdiscontinued\b|\bphased out\b)")

# --- implementation evidence: completed / operating, often with a date or metric ---
IMPL = re.compile(
    r"(?:\bđã\s+(?:triển khai|hoàn thành|ra mắt|đưa vào|áp dụng|golive|go-live|"
    r"vận hành|chính thức|nâng cấp|xây dựng|số hóa|triển khai thành công|đạt)"
    r"|\bgolive\b|\bgo-?live\b"
    r"|\btriển khai thành công\b|\bhoàn thành việc\b"
    r"|\bđưa vào (?:hoạt động|vận hành|sử dụng|khai thác)\b"
    r"|\bchính thức (?:triển khai|ra mắt|vận hành|áp dụng|cung cấp)\b"
    r"|\bđang\s+(?:vận hành|triển khai|áp dụng|sử dụng|khai thác)\b"
    r"|\bvận hành\b|\bra mắt\b"
    r"|\bngân hàng đầu tiên\b|\bmột trong (?:\d+|những) ngân hàng đầu tiên\b"
    r"|\bhas (?:been )?(?:launched|implemented|deployed|completed|rolled out)\b"
    r"|\bsuccessfully (?:launched|implemented|deployed)\b"
    r"|\bwent live\b|\bin operation\b)")

# --- forward-looking: plan / intention / roadmap, no completion ---
PLAN = re.compile(
    r"(?:\bsẽ\b|\bdự kiến\b|\bkế hoạch\b|\bđịnh hướng\b|\bsắp tới\b|\blộ trình\b"
    r"|\btrong thời gian tới\b|\bchuẩn bị\b|\bhướng tới\b|\btầm nhìn\b"
    r"|\bmục tiêu\b|\bnghiên cứu (?:triển khai|xây dựng|ứng dụng)\b"
    r"|\btiếp tục (?:triển khai|đẩy mạnh|hoàn thiện)\b"
    r"|\bwill\b|\bplan(?:s|ned|ning)? to\b|\bexpect(?:s|ed)? to\b"
    r"|\baim(?:s|ing)? to\b|\broadmap\b|\btarget(?:s|ing)?\b)")

# --- generic / non-attributable: sector rhetoric, awards, ToC, org charts ---
GENERIC = re.compile(
    r"(?:\bgiải thưởng\b|\bawards?\b|\bvinh danh\b|\btrao giải\b|\bdanh hiệu\b"
    r"|\bxu hướng (?:chung|toàn cầu|ngành)\b|\bbối cảnh\b|\bcách mạng công nghiệp\b"
    r"|\bmục lục\b|\btable of contents\b|\btrang \d+\b|\bchương [IVX]+\b"
    r"|\bthuyết minh kèm theo\b|\bbáo cáo thường niên \d{4}\b"
    r"|\bthôi giữ\b|\bbổ nhiệm\b|\bmiễn nhiệm\b|\btừ nhiệm\b"
    r"|\btoàn ngành\b|\bchính phủ\b|\bngân hàng nhà nước (?:yêu cầu|chỉ đạo|định hướng)\b)")


def norm(s: str) -> str:
    """NFC-normalise Vietnamese, collapse whitespace, repair common OCR artefacts."""
    s = unicodedata.normalize("NFC", str(s))
    s = s.replace(" ", " ").replace("﻿", "")
    s = re.sub(r"[·•▪◦]", " ", s)          # bullet glyphs from PDF layout
    s = re.sub(r"(\w)\s*[|¦]\s*(\w)", r"\1 \2", s)   # OCR table pipes
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def classify(ctx: str) -> tuple[str, str, float, str]:
    """-> (implementation_status, evidence_type, confidence, rules_fired)

    Priority: NEGATED > IMPLEMENTED > PLANNED > GENERIC > MENTIONED.
    Implementation outranks planning because reports routinely pair a completed
    item with the next step ("đã triển khai X, sẽ mở rộng Y"); the completion is
    the stronger evidence about the focal year.
    """
    t = ctx.lower()
    guarded = t
    for g in NEG_GUARD:
        guarded = guarded.replace(g, " ")
    fired = []
    neg = bool(NEG.search(guarded)); impl = bool(IMPL.search(t))
    plan = bool(PLAN.search(t));     gen = bool(GENERIC.search(t))
    if neg:   fired.append("NEG")
    if impl:  fired.append("IMPL")
    if plan:  fired.append("PLAN")
    if gen:   fired.append("GENERIC")
    r = "+".join(fired) or "none"

    if neg and not impl:
        return "NEGATED", "NEGATED_CONTEXT", 0.55, r
    if impl:
        # a completion marker plus a plan marker is still completion, slightly discounted
        return "IMPLEMENTED", "DIRECT", (0.75 if plan else 0.90), r
    if plan:
        return "PLANNED", "FORWARD_LOOKING", 0.70, r
    if gen:
        return "GENERIC", "NON_ATTRIBUTABLE", 0.35, r
    return "MENTIONED", "DIRECT", 0.50, r


def main() -> None:
    kh = pd.read_csv(ROOT / CFG["sources"]["keyword_hits"], low_memory=False)
    tax = pd.read_csv(OUT / "fintech_taxonomy.csv")
    xw = pd.read_csv(OUT / "taxonomy_crosswalk.csv")
    bm = pd.read_csv(ROOT / "outputs/audit/bank_master.csv")

    n0 = len(kh)
    k2t = (xw[xw.source == "keyword_hits_raw"]
           .set_index("source_term").technology_id.to_dict())
    kh["technology_id"] = kh.keyword.map(k2t)
    unmapped = kh.technology_id.isna().sum()
    log.info("hits=%d unmapped_keyword_rows=%d", n0, unmapped)

    kh["context_norm"] = kh.context.map(norm)
    kh["matched_norm"] = kh.matched_text.map(norm)

    # Deduplicate identical evidence: same bank-year-doc-page-keyword-context is one
    # observation repeated by the extractor, not independent evidence.
    before = len(kh)
    kh = kh.drop_duplicates(
        ["ticker", "fiscal_year", "doc_id", "page", "keyword", "context_norm"])
    log.info("dedup: %d -> %d (removed %d exact repeats)", before, len(kh), before - len(kh))

    cls = kh.context_norm.map(classify)
    kh["implementation_status"] = [c[0] for c in cls]
    kh["evidence_type"] = [c[1] for c in cls]
    base = pd.Series([c[2] for c in cls], index=kh.index)
    kh["rules_fired"] = [c[3] for c in cls]

    # Confidence = evidence quality, not model self-assurance. Three observable
    # quality signals adjust the rule-based base score:
    #   +0.05 keyword is `core` (a specific technology term, not a broad proxy)
    #   -0.10 context shorter than 120 chars (truncated, less interpretable)
    #   -0.05 context is >=35% non-alphabetic (OCR table/number soup)
    nonalpha = kh.context_norm.str.count(r"[^0-9A-Za-zÀ-ỹ\s]") / \
               kh.context_norm.str.len().clip(lower=1)
    conf = (base
            + (kh.tier == "core").astype(float) * 0.05
            - (kh.context_norm.str.len() < 120).astype(float) * 0.10
            - (nonalpha >= 0.35).astype(float) * 0.05)
    kh["confidence_score"] = conf.clip(0.05, 0.99).round(3)
    kh["context_ocr_noise_ratio"] = nonalpha.round(3)

    ev = kh.merge(bm[["bank_id", "bank_name"]], left_on="ticker",
                  right_on="bank_id", how="left") \
           .merge(tax[["technology_id", "technology_name", "technology_category",
                       "is_umbrella"]], on="technology_id", how="left")
    ev = ev.sort_values(["ticker", "fiscal_year", "technology_id", "page"]).reset_index(drop=True)
    ev.insert(0, "evidence_id", [f"E{i:06d}" for i in range(1, len(ev) + 1)])
    ev = ev.rename(columns={"fiscal_year": "year", "doc_id": "report_id",
                            "doc_type": "report_type", "page": "page_number",
                            "context_norm": "evidence_text",
                            "matched_norm": "matched_text_norm",
                            "group": "source_group"})
    ev["source_file"] = CFG["sources"]["keyword_hits"]

    cols = ["evidence_id", "bank_id", "bank_name", "year", "technology_id",
            "technology_name", "technology_category", "is_umbrella",
            "keyword", "matched_text_norm", "tier", "evidence_text",
            "implementation_status", "evidence_type", "confidence_score",
            "rules_fired", "context_ocr_noise_ratio", "report_id", "report_type",
            "page_number", "source_group", "source_file"]
    ev[cols].to_csv(OUT / "fintech_evidence.csv", index=False, encoding="utf-8-sig")

    st = ev.implementation_status.value_counts()
    L = ["# FinTech Evidence Extraction Summary", "",
         f"Input `keyword_hits_raw.csv`: {n0:,} hits. After exact-duplicate removal: "
         f"{len(ev):,} evidence records.", "",
         f"Coverage: {ev.bank_id.nunique()} banks, {ev.year.nunique()} years, "
         f"{ev.groupby(['bank_id','year']).ngroups} of 270 bank-year cells, "
         f"{ev.report_id.nunique()} documents, {ev.technology_id.nunique()} of 25 technologies.",
         "", "## Implementation status", "",
         st.to_frame("records").assign(
             share=(st / len(ev) * 100).round(1)).to_markdown(), "",
         "## Status by year", "",
         pd.crosstab(ev.year, ev.implementation_status).to_markdown(), "",
         "## Confidence distribution", "",
         ev.confidence_score.describe().round(3).to_markdown(), "",
         "## Rules fired", "",
         ev.rules_fired.value_counts().head(12).to_markdown(), "",
         "## Status by technology category", "",
         pd.crosstab(ev.technology_category, ev.implementation_status).to_markdown(), "",
         "## What is NOT claimed", "",
         "- These rules are **unvalidated against ground truth**; the labels are "
         "reproducible, not verified. Phase 4 hand-labels a stratified sample and reports "
         "agreement on that sample only.",
         "- `IMPLEMENTED` means *the report states completion*, not that the system is "
         "independently confirmed to operate.",
         f"- Evidence exists for {ev.groupby(['bank_id','year']).ngroups}/270 bank-year "
         "cells only. The 71 cells without context are `NaN` for implementation, never 0.",
         ]
    (OUT / "extraction_summary.md").write_text("\n".join(L), encoding="utf-8")

    # ---- self-checks ----
    assert ev.evidence_id.is_unique
    assert ev.technology_id.notna().all(), "every record must carry a technology"
    assert ev.confidence_score.between(0.05, 0.99).all()
    assert ev[["bank_id", "year", "report_id", "page_number"]].notna().all().all(), \
        "traceability fields must never be null"
    # the negation guards must work: a cashless/contactless context is not NEGATED
    for probe in ["ngân hàng đã triển khai thanh toán không dùng tiền mặt",
                  "ra mắt thẻ không tiếp xúc contactless",
                  "nỗ lực không ngừng để chuyển đổi số"]:
        assert classify(probe)[0] != "NEGATED", f"false negation on: {probe}"
    assert classify("chưa triển khai hệ thống blockchain")[0] == "NEGATED"
    assert classify("đã chính thức ra mắt ekyc")[0] == "IMPLEMENTED"
    assert classify("sẽ nghiên cứu triển khai blockchain")[0] == "PLANNED"
    assert classify("giải thưởng ngân hàng số tốt nhất")[0] == "GENERIC"
    log.info("status: %s", st.to_dict())
    log.info("self-checks passed -> %d evidence records", len(ev))


if __name__ == "__main__":
    main()
