"""Phase 12 - Publish the research report into outputs/.

The report's narrative is authored prose and lives in `docs/research_report_source.md`
under version control. This phase copies it to `outputs/research_report.md` and verifies
that the headline numbers it quotes still match the regenerated results, so the prose
cannot silently drift away from the data it describes.
"""
import logging, re, shutil, sys
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
SRC = ROOT / "docs/research_report_source.md"
DST = ROOT / "outputs/research_report.md"
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/12_report.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("report")


def main() -> None:
    if not SRC.exists():
        log.error("missing %s", SRC); sys.exit(2)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, DST)
    text = DST.read_text(encoding="utf-8")

    # --- verify the headline numbers against the regenerated results ---
    nl = pd.read_csv(ROOT / "outputs/metrics/temporal_null_model.csv")
    gl = pd.read_csv(ROOT / "outputs/metrics/network_metrics.csv")
    rr = pd.read_csv(ROOT / "outputs/robustness/robustness_results.csv")
    A = gl[gl.network == "A_mention"].sort_values("year").set_index("year")
    nlx = nl.set_index("year")
    NEWS = set(CFG["panel"]["news_only_years"])

    # Index by YEAR, never by position: 2026 is now the last row, and the report quotes
    # 2025 for the report-measured series and 2026 separately for the news-measured one.
    checks = {
        "weighted density 2016": (A.weighted_density.loc[2016], 0.314),
        "weighted density 2025": (A.weighted_density.loc[2025], 0.538),
        "weighted density 2026 (news)": (A.weighted_density.loc[2026], 0.273),
        "observed jaccard 2016": (nlx.observed_mean_jaccard.loc[2016], 0.314),
        "observed jaccard 2025": (nlx.observed_mean_jaccard.loc[2025], 0.538),
        "observed jaccard 2026 (news)": (nlx.observed_mean_jaccard.loc[2026], 0.2736),
        "null mean 2026": (nlx.null_mean.loc[2026], 0.2776),
        "max |excess|": (nl.excess.abs().max(), 0.006),
    }
    for k, (got, quoted) in checks.items():
        assert abs(got - quoted) < 0.002, f"{k}: results give {got:.4f}, report quotes {quoted}"

    # Both statistics the report quotes, checked separately: non-significance (p >= 0.05)
    # and the stricter "inside the 95% band". They differ by one year, and the report
    # states both rather than the more flattering one.
    nonsig = int((nl.p_empirical >= 0.05).sum())
    inside = int(((nl.observed_mean_jaccard >= nl.null_p2_5) &
                  (nl.observed_mean_jaccard <= nl.null_p97_5)).sum())
    assert nonsig == 10, f"report claims 10 of 11 years non-significant, got {nonsig}"
    assert inside == 9, f"report claims 9 of 11 years inside the band, got {inside}"
    assert nlx.excess.loc[2024] < 0, "report states 2024 falls below the null"
    assert nlx.excess.loc[2026] < 0, "report states 2026 falls below the null"
    # the 2026 regime break the report quantifies in RQ2 and F9
    r9 = rr[rr.check == "R9_source_regime"]
    assert len(r9) == 3, f"R9 must report 3 specifications, got {len(r9)}"
    assert NEWS == {2026}, f"report is written for 2026 as the news year, got {NEWS}"
    assert "no evidence of genuine convergence" in text.lower()
    # the report must not claim adoption, only disclosure (researcher decision Q1)
    assert not re.search(r"\bproves? adoption\b|\badoption similarity\b", text, re.I)

    log.info("published %s (%d lines); headline numbers verified against results",
             DST.name, text.count("\n") + 1)
    log.info("%d robustness specs; %d/11 years inside null band; R9 rows=%d",
             len(rr), inside, len(r9))


if __name__ == "__main__":
    main()
