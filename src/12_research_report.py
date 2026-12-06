"""Phase 12 - Publish the research report into outputs/.

The report's narrative is authored prose and lives in `docs/research_report_source.md`
under version control. This phase copies it to `outputs/research_report.md` and verifies
that the headline numbers it quotes still match the regenerated results, so the prose
cannot silently drift away from the data it describes.
"""
import logging, re, shutil, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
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
    A = gl[gl.network == "A_mention"].sort_values("year")

    checks = {
        "weighted density 2016": (A.weighted_density.iloc[0], 0.314),
        "weighted density 2025": (A.weighted_density.iloc[-1], 0.538),
        "observed jaccard 2016": (nl.observed_mean_jaccard.iloc[0], 0.314),
        "observed jaccard 2025": (nl.observed_mean_jaccard.iloc[-1], 0.538),
        "max |excess|": (nl.excess.abs().max(), 0.006),
    }
    for k, (got, quoted) in checks.items():
        assert abs(got - quoted) < 0.002, f"{k}: results give {got:.4f}, report quotes {quoted}"

    # Both statistics the report quotes, checked separately: non-significance (p >= 0.05)
    # and the stricter "inside the 95% band". They differ by one year (2024), and the
    # report states both rather than the more flattering one.
    nonsig = int((nl.p_empirical >= 0.05).sum())
    inside = int(((nl.observed_mean_jaccard >= nl.null_p2_5) &
                  (nl.observed_mean_jaccard <= nl.null_p97_5)).sum())
    assert nonsig == 9, f"report claims 9 of 10 years non-significant, got {nonsig}"
    assert inside == 8, f"report claims 8 of 10 years inside the band, got {inside}"
    assert nl.excess.iloc[-2] < 0, "report states 2024 falls below the null"
    n_specs, n_same = len(rr), int((rr.trend == "increasing").sum())
    assert (n_specs, n_same) == (34, 29), \
        f"report quotes 29/34 robustness specs, got {n_same}/{n_specs}"
    assert "no evidence of genuine convergence" in text.lower()
    # the report must not claim adoption, only disclosure (researcher decision Q1)
    assert not re.search(r"\bproves? adoption\b|\badoption similarity\b", text, re.I)

    log.info("published %s (%d lines); headline numbers verified against results",
             DST.name, text.count("\n") + 1)
    log.info("%d/%d robustness specs increasing; %d/10 years inside null band",
             n_same, n_specs, inside)


if __name__ == "__main__":
    main()
