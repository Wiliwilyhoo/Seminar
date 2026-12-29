"""Shared bootstrap for every notebook in the pipeline.

Notebooks differ from scripts in three ways that matter, and this module is the single
place each is handled so all 13 notebooks behave identically:

1. `__file__` does not exist in a notebook, so the project root cannot be derived from
   it. `find_root()` walks upward looking for `configs/config.yaml`, which makes a
   notebook runnable from `notebooks/`, from the project root, or from Jupyter started
   anywhere inside the tree.
2. Re-running a logging setup cell attaches a second handler, so every later message
   prints twice. `get_logger()` clears existing handlers first, making re-execution safe.
3. `sys.exit()` kills the kernel. Notebooks raise `PipelineError` instead, which stops
   the cell with a visible traceback and leaves the kernel alive.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import pandas as pd
import yaml

__all__ = ["PipelineError", "find_root", "load_config", "get_logger", "setup", "check",
           "report_workbook", "keyword_hits"]


class PipelineError(RuntimeError):
    """Raised instead of sys.exit() so a failure stops the cell, not the kernel."""


def find_root(start: Path | None = None) -> Path:
    """Walk upward from `start` (default: cwd) until configs/config.yaml is found."""
    here = (start or Path.cwd()).resolve()
    for cand in (here, *here.parents):
        if (cand / "configs" / "config.yaml").is_file():
            return cand
    raise PipelineError(
        f"Could not locate configs/config.yaml above {here}. "
        "Start Jupyter inside the project, or pass an explicit root to find_root()."
    )


def load_config(root: Path) -> dict:
    return yaml.safe_load((root / "configs/config.yaml").read_text(encoding="utf-8"))


def get_logger(name: str, root: Path, logfile: str) -> logging.Logger:
    """Logger writing to logs/<logfile> and to the notebook output.

    Existing handlers are removed first so re-running the cell does not duplicate
    every subsequent log line.
    """
    (root / "logs").mkdir(exist_ok=True)
    log = logging.getLogger(name)
    for h in list(log.handlers):
        log.removeHandler(h)
        h.close()
    log.setLevel(logging.INFO)
    log.propagate = False
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    fh = logging.FileHandler(root / "logs" / logfile, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    log.addHandler(fh)
    log.addHandler(sh)
    return log


def setup(name: str, logfile: str):
    """One-line bootstrap used by every notebook: -> (ROOT, CFG, log)."""
    root = find_root()
    cfg = load_config(root)
    return root, cfg, get_logger(name, root, logfile)


def check(condition: bool, message: str) -> None:
    """Assertion that survives `python -O` and reads clearly in a notebook traceback.

    Preferred over a bare `assert`, which `python -O` strips: the quality gates cannot
    be silently removed and the failure message is always shown.
    """
    if not condition:
        raise PipelineError(f"CHECK FAILED: {message}")


# --- Report inputs -----------------------------------------------------------------------
# Ten bank-years of 2024-2025 were first collected as sustainability reports. The annual
# reports were found later and counted in notebook 00 (researcher decision 2026-12-29).
# The original files in Data/ stay as they were; these two loaders apply the replacement,
# so that every notebook sees the same data. Do not read the two originals directly.

def report_workbook(root: Path, cfg: dict) -> dict[str, pd.DataFrame]:
    """All sheets of the keyword workbook, with the replaced bank-years swapped in."""
    book = pd.read_excel(root / cfg["sources"]["bctt_workbook"], sheet_name=None)
    folder = root / cfg["sources"]["replacements_dir"]
    for sheet, name in (("Data_Raw", "counts.csv"), ("Nguon_Bao_Cao", "sources.csv")):
        old, new = book[sheet], pd.read_csv(folder / name)
        check(list(new.columns) == list(old.columns), f"{name}: columns differ from sheet {sheet}")
        o, n = (pd.MultiIndex.from_frame(d[["Ma_CK", "Nam"]]) for d in (old, new))
        check(n.is_unique and n.isin(o).all(), f"{name}: every row must replace one existing bank-year")
        book[sheet] = pd.concat([old, new]).loc[lambda d: ~d.duplicated(["Ma_CK", "Nam"], keep="last")] \
            .set_index(["Ma_CK", "Nam"]).loc[o].reset_index()[list(old.columns)]
    return book


def keyword_hits(root: Path, cfg: dict, keep_unused: bool = False) -> pd.DataFrame:
    """Sentence-level hits. Where a bank-year has annual-report hits, only those are used.

    `keep_unused=True` returns every hit with a boolean column `used` and `is_new`; notebook 03
    needs it so that evidence ids (quoted by the 300 labelled records) never shift.
    """
    h = pd.concat([pd.read_csv(root / cfg["sources"]["keyword_hits"], low_memory=False),
                   pd.read_csv(root / cfg["sources"]["replacements_dir"] / "keyword_hits.csv")],
                  ignore_index=True)
    annual = h.doc_type.eq("annual_report")
    has_annual = annual.groupby([h.ticker, h.fiscal_year]).transform("any")
    used = annual | ~has_annual
    if keep_unused:
        return h.assign(used=used, is_new=h.doc_id.astype(str).str.startswith("nb00_"))
    return h[used].reset_index(drop=True)
