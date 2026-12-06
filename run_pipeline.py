"""Run the full pipeline end to end, in order, with a fixed seed.

    python run_pipeline.py              # all phases
    python run_pipeline.py --from 05    # resume from a phase
    python run_pipeline.py --only 08    # one phase

Each phase is an independent script reading the previous phase's files from
outputs/, so a phase can also be run on its own. Data/ is never written to.
"""
import argparse, logging, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PHASES = [
    ("01", "01_data_audit.py",            "Audit Data/, inventory, 270-cell coverage"),
    ("02", "02_fintech_taxonomy.py",      "Harmonise 3 dictionaries into 25 technologies"),
    ("03", "03_fintech_extraction.py",    "Classify evidence context, status + confidence"),
    ("04", "04_panel_construction.py",    "Bank x Year x Technology panel, 0/1/NaN"),
    ("05", "05_similarity.py",            "Jaccard + 3 alternative measures per year"),
    ("06", "06_network_construction.py",  "W_t, adjacency matrices, threshold grid"),
    ("07", "07_network_analysis.py",      "Centrality, cohesion, Louvain communities"),
    ("08", "08_temporal_analysis.py",     "Trends + breadth-matched null model (slow)"),
    ("09", "09_robustness.py",            "8 robustness checks, ~35 specifications"),
    ("10", "10_visualization.py",         "10 publication figures"),
    ("11", "11_validation_metrics.py",   "Stratified validation sample for labelling"),
    ("12", "12_research_report.py",      "Publish report; verify its headline numbers"),
]
(ROOT / "logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(ROOT / "logs/run_pipeline.log", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("pipeline")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default=None, help="phase id to start at")
    ap.add_argument("--only", default=None, help="run a single phase id")
    a = ap.parse_args()

    todo = PHASES
    if a.only:
        todo = [p for p in PHASES if p[0] == a.only]
    elif a.start:
        i = [p[0] for p in PHASES].index(a.start)
        todo = PHASES[i:]
    if not todo:
        log.error("no phase matched"); return 2

    t0 = time.time()
    for pid, script, desc in todo:
        log.info("=" * 70)
        log.info("PHASE %s  %s", pid, desc)
        t = time.time()
        r = subprocess.run([sys.executable, str(ROOT / "src" / script)],
                           cwd=ROOT, env={**__import__("os").environ,
                                          "PYTHONIOENCODING": "utf-8"})
        if r.returncode != 0:
            log.error("PHASE %s FAILED (exit %d) - stopping", pid, r.returncode)
            return r.returncode
        log.info("PHASE %s ok in %.1fs", pid, time.time() - t)
    log.info("=" * 70)
    log.info("pipeline complete in %.1fs", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
