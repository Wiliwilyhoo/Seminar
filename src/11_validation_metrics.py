"""Phase 11 - Validation.

Two modes:

  (default)  Build outputs/fintech/validation_sample.csv - a 300-record stratified
             sample with blank `manual_status` / `manual_notes` columns for the
             researcher to label.

  --score    Compute precision/recall/F1 on the labelled sample ONLY, with Wilson
             confidence intervals and the sample size printed alongside every number.
             Refuses to run while the file is unlabelled.

The refusal is deliberate. No ground truth exists for FinTech implementation status in
Vietnamese bank reports, and the brief forbids publishing accuracy metrics without it.
This script makes the legitimate path available and the illegitimate one impossible.
"""
import argparse, logging, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "outputs/fintech"
SAMPLE = OUT / "validation_sample.csv"
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/11_validation.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("validation")
SEED = CFG["seed"]
N = 300


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval - correct for small n and proportions near 0/1,
    unlike the normal approximation."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - h) / d), min(1.0, (c + h) / d))


def build() -> None:
    ev = pd.read_csv(OUT / "fintech_evidence.csv")
    ev["period"] = pd.cut(ev.year, [2015, 2018, 2021, 2025],
                          labels=["2016-2018", "2019-2021", "2022-2025"])
    # bank tier by total evidence volume - a proxy for size/report richness, so the
    # sample cannot consist only of large banks' well-typeset recent reports
    vol = ev.groupby("bank_id").size()
    ev["bank_tier"] = ev.bank_id.map(
        pd.qcut(vol, 3, labels=["small", "mid", "large"]).to_dict())

    strata = ["implementation_status", "period", "bank_tier", "technology_category"]
    g = ev.groupby(strata, observed=True)
    # proportional allocation with a floor of 1, so rare strata (NEGATED 0.5%) survive
    alloc = (g.size() / len(ev) * N).apply(np.floor).clip(lower=1).astype(int)
    rng = np.random.default_rng(SEED)
    parts = []
    for key, n_take in alloc.items():
        d = g.get_group(key)
        parts.append(d.sample(min(int(n_take), len(d)), random_state=SEED))
    s = pd.concat(parts).drop_duplicates("evidence_id")
    if len(s) > N:
        s = s.sample(N, random_state=SEED)

    cols = ["evidence_id", "bank_id", "bank_name", "year", "period", "bank_tier",
            "technology_id", "technology_name", "technology_category", "keyword",
            "tier", "evidence_text", "report_id", "page_number",
            "implementation_status", "confidence_score", "rules_fired"]
    s = s[cols].sort_values(["implementation_status", "bank_id", "year"])
    s["manual_status"] = ""     # <- researcher fills: IMPLEMENTED/PLANNED/MENTIONED/GENERIC/NEGATED
    s["manual_notes"] = ""
    s.to_csv(SAMPLE, index=False, encoding="utf-8-sig")

    L = ["# Validation Sample", "",
         f"{len(s)} records, stratified by predicted status x period x bank tier x "
         f"technology category, seed {SEED}.", "",
         "## Allocation by predicted status", "",
         s.implementation_status.value_counts().to_frame("sampled").join(
             (ev.implementation_status.value_counts() / len(ev) * 100)
             .round(1).rename("corpus %")).to_markdown(), "",
         "Rare classes are deliberately oversampled relative to the corpus: a simple "
         "random sample would contain roughly one NEGATED record and support no inference "
         "about that class.", "",
         "## Allocation by period and bank tier", "",
         pd.crosstab(s.period, s.bank_tier).to_markdown(), "",
         "## How to label", "",
         "1. Open `validation_sample.csv`.",
         "2. Read `evidence_text` and fill `manual_status` with one of "
         "`IMPLEMENTED` / `PLANNED` / `MENTIONED` / `GENERIC` / `NEGATED`.",
         "3. **Do not look at the `implementation_status` column while labelling** - it is "
         "the prediction under test. Hide or delete it in your editor if helpful.",
         "4. Run `python src/11_validation_metrics.py --score`.", "",
         "Metrics are computed on the labelled sample only, with Wilson intervals and the "
         "sample size beside every figure, so they cannot be mistaken for corpus-wide "
         "performance.",
         ]
    (OUT / "validation_sample_README.md").write_text("\n".join(L), encoding="utf-8")
    assert s.evidence_id.is_unique and 200 <= len(s) <= N
    assert s.implementation_status.nunique() == ev.implementation_status.nunique(), \
        "every status class must appear in the sample"
    assert (s.manual_status == "").all(), "sample must ship unlabelled"
    log.info("built %s with %d records across %d strata",
             SAMPLE.name, len(s), len(alloc))
    log.info("self-checks passed")


def score() -> None:
    if not SAMPLE.exists():
        log.error("no sample found - run without --score first"); sys.exit(2)
    s = pd.read_csv(SAMPLE, dtype={"manual_status": str, "manual_notes": str})
    # an all-blank column reads back as float NaN, hence the fillna
    lab = s[s.manual_status.fillna("").astype(str).str.strip() != ""].copy()
    if lab.empty:
        log.error(
            "REFUSING TO SCORE: `manual_status` is empty for all %d records.\n"
            "No ground truth exists for this task, so accuracy metrics cannot be "
            "computed or published until the sample is hand-labelled. See "
            "docs/fintech_extraction_validation.md section 5.", len(s))
        sys.exit(1)

    lab["manual_status"] = lab.manual_status.str.strip().str.upper()
    valid = {"IMPLEMENTED", "PLANNED", "MENTIONED", "GENERIC", "NEGATED"}
    bad = set(lab.manual_status) - valid
    if bad:
        log.error("unrecognised labels: %s (expected %s)", bad, valid); sys.exit(2)

    y_true, y_pred = lab.manual_status, lab.implementation_status
    cm = pd.crosstab(y_true, y_pred, rownames=["manual"], colnames=["predicted"])
    rows = []
    for c in sorted(valid):
        tp = int(((y_pred == c) & (y_true == c)).sum())
        fp = int(((y_pred == c) & (y_true != c)).sum())
        fn = int(((y_pred != c) & (y_true == c)).sum())
        prec = tp / (tp + fp) if tp + fp else np.nan
        rec = tp / (tp + fn) if tp + fn else np.nan
        f1 = 2 * prec * rec / (prec + rec) if prec and rec and (prec + rec) else np.nan
        pl, ph = wilson(tp, tp + fp)
        rl, rh = wilson(tp, tp + fn)
        rows.append(dict(status=c, n_manual=int((y_true == c).sum()),
                         n_predicted=int((y_pred == c).sum()),
                         true_positives=tp, false_positives=fp, false_negatives=fn,
                         precision=prec, precision_ci_low=pl, precision_ci_high=ph,
                         recall=rec, recall_ci_low=rl, recall_ci_high=rh, f1=f1))
    m = pd.DataFrame(rows).round(4)
    acc = float((y_true == y_pred).mean())
    al, ah = wilson(int((y_true == y_pred).sum()), len(lab))
    # Cohen's kappa against chance agreement
    po = acc
    pe = sum((y_true == c).mean() * (y_pred == c).mean() for c in valid)
    kappa = (po - pe) / (1 - pe) if pe < 1 else np.nan

    m.to_csv(OUT / "validation_metrics.csv", index=False, encoding="utf-8-sig")
    L = ["# Validation Metrics", "",
         f"**Computed on {len(lab)} hand-labelled records only**, out of "
         f"{len(s)} sampled and 29,563 in the corpus. These are sample estimates with "
         "wide intervals, not corpus-wide performance.", "",
         f"- Overall accuracy: **{acc:.3f}** (95% Wilson CI {al:.3f}-{ah:.3f}, n={len(lab)})",
         f"- Cohen's kappa vs chance: **{kappa:.3f}**", "",
         "## Per-class metrics with Wilson 95% intervals", "",
         m.to_markdown(index=False), "",
         "## Confusion matrix", "", cm.to_markdown(), "",
         "## False positives and false negatives", "",
         "Misclassified records, for error analysis:", "",
         lab[y_true != y_pred][["evidence_id", "bank_id", "year", "technology_id",
                                "implementation_status", "manual_status",
                                "rules_fired", "evidence_text"]]
            .head(40).to_markdown(index=False), "",
         "## Caveat", "",
         f"Classes with few labelled records have uninformative intervals. Any class with "
         f"n_manual below 20 should not be reported as a point estimate: "
         f"{', '.join(m[m.n_manual < 20].status) or 'none'}.",
         ]
    (OUT / "validation_metrics.md").write_text("\n".join(L), encoding="utf-8")
    log.info("scored %d labelled records: accuracy=%.3f kappa=%.3f", len(lab), acc, kappa)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--score", action="store_true",
                    help="score the hand-labelled sample instead of building it")
    a = ap.parse_args()
    score() if a.score else build()
