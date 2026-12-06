# FinTech Extraction Validation

## The constraint that governs this document

No labelled gold standard exists for FinTech implementation status in Vietnamese bank
reports. The brief is explicit: *"Nếu không có nhãn ground truth, không được tự công bố các
chỉ số đánh giá này."*

**Therefore: no precision, recall or F1 is reported here.** Doing so would require either
inventing labels or treating the classifier's own output as truth. What follows is what
*can* be evidenced without ground truth, plus a ready-to-label sample so the researcher can
produce those metrics legitimately.

---

## 1. What the classifier does

Rule-based classification of 29,563 evidence records into five statuses, from ±110-character
context windows. Full rule families are in `docs/methodology.md` Step 3. Every record
carries `rules_fired`, so **each label is individually auditable** — a reviewer can see
exactly which regex family produced it.

| Status | Records | Share |
|---|---:|---:|
| MENTIONED | 19,486 | 65.9% |
| PLANNED | 4,081 | 13.8% |
| IMPLEMENTED | 3,721 | 12.6% |
| GENERIC | 2,119 | 7.2% |
| NEGATED | 156 | 0.5% |

---

## 2. Evidence the rules work: the negation case

This is the one place where a *verifiable* error reduction can be demonstrated, because the
failure mode is a known property of Vietnamese rather than a matter of judgement.

A naive negation regex (`không|chưa|ngừng|dừng`) flags **8.7%** of contexts as negated.
Inspection of real contexts shows most are **positive**, because `không` is lexicalised
inside common FinTech terms and discourse markers:

| Phrase | Meaning | Naive verdict | Correct verdict |
|---|---|---|---|
| `thanh toán không dùng tiền mặt` | cashless payment | NEGATED | positive |
| `thẻ không tiếp xúc` | contactless card | NEGATED | positive |
| `không giấy` | paperless | NEGATED | positive |
| `không chỉ ... mà còn` | not only ... but also | NEGATED | positive |
| `nỗ lực không ngừng` | ceaseless effort | NEGATED | positive |

Nine guard phrases are masked before negation matching. Effect: **8.7% → 0.5%**
(156 of 29,563). This is a **17× reduction in a measurable false-positive class**, and it
is locked by assertions in `src/03_fintech_extraction.py` that fail the build if any of
these phrases is ever classified as negated again.

## 3. Behavioural test suite (runs on every execution)

| Input | Required label | Tests |
|---|---|---|
| `ngân hàng đã triển khai thanh toán không dùng tiền mặt` | **not** NEGATED | guard beats negation |
| `ra mắt thẻ không tiếp xúc contactless` | **not** NEGATED | lexicalised `không` |
| `nỗ lực không ngừng để chuyển đổi số` | **not** NEGATED | discourse marker |
| `chưa triển khai hệ thống blockchain` | NEGATED | genuine negation detected |
| `đã chính thức ra mắt ekyc` | IMPLEMENTED | completion marker |
| `sẽ nghiên cứu triển khai blockchain` | PLANNED | forward-looking marker |
| `giải thưởng ngân hàng số tốt nhất` | GENERIC | award is not evidence of use |

These are assertions, not aspirations: the phase fails if any regresses.

## 4. Inter-source agreement as an external check

The corpus contains two independent extractions, which functions as a crude external
validity check — neither is ground truth, but systematic agreement is informative and
systematic disagreement is a warning.

- `corr(Data_Raw.Tong, keyword_hits count) = 0.498` (Spearman **0.563**)
- Totals: 20,885 (source A, 25 terms) vs 29,599 (source B, 40 terms)
- **78** panel rows are `implemented=1` while `mentioned=0`: source B found implementation
  evidence where source A's narrower dictionary found nothing

**Reading.** Moderate positive agreement on *relative* ordering, poor agreement on levels.
Consistent with two dictionaries of different breadth over partly different document sets
(source B includes sustainability reports), rather than with either being broken. It also
means absolute mention counts should not be read as precise quantities — another reason the
analysis uses binary presence.

## 5. Stratified sample for manual labelling

`outputs/fintech/validation_sample.csv` holds a 300-record sample stratified by bank size
tier, period, technology category and predicted status, drawn with seed 42. Columns
`manual_status` and `manual_notes` are left blank for the researcher.

**How to use it.** Label `manual_status` from `evidence_text` **without looking at**
`implementation_status`. Then run:

```
python src/11_validation_metrics.py
```

That script computes precision, recall, F1 and a confusion matrix **on the labelled sample
only**, and prints the sample size and Wilson confidence intervals alongside, so the
metrics cannot be mistaken for corpus-wide performance. It refuses to run on an unlabelled
file.

**Stratification rationale.** Status classes are badly unbalanced (NEGATED 0.5%), so a
simple random sample would contain roughly one negated record and support no inference
about that class. Stratifying by predicted status oversamples the rare classes; stratifying
by period and bank tier guards against the rules working well only for large banks' recent,
well-typeset reports.

## 6. Known weaknesses the rules do not solve

1. **Missing sentence subject.** A ±110-character window often omits who is acting, so a
   technology described in a market-overview passage can read as the bank's own. `GENERIC`
   catches the clearest instances (awards, contents pages, appointments) but not all.
2. **Retrospective vs prospective ambiguity.** `tiếp tục triển khai` ("continue deploying")
   implies both an existing deployment and further work. It is classified `PLANNED`, which
   understates implementation.
3. **Subsidiary attribution.** Evidence about a subsidiary or ecosystem partner (e.g. Cake
   under VPB) is attributed to the parent bank, since the report is the parent's.
4. **No cross-sentence resolution.** A negation in the preceding sentence is invisible to a
   single-window classifier.
5. **Case B of the brief is only partly handled.** Same-meaning-different-wording relies on
   the dictionary's synonym lists; without full text there is no embedding-based semantic
   matching.

## 7. What may and may not be claimed

**May be claimed.** The labels are deterministic, reproducible from the inputs, individually
auditable via `rules_fired`, and demonstrably free of the known Vietnamese negation false
positives.

**May not be claimed.** That they are accurate. Until the sample in §5 is labelled, every
use of `implemented` must be read as *"the report contains language asserting completion"*,
not *"the technology is in production"*. The research report states this wherever Network B
appears.
