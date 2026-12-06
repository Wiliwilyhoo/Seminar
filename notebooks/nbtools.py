"""Shared bootstrap for the notebook edition of the pipeline.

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

import yaml

__all__ = ["PipelineError", "find_root", "load_config", "get_logger", "setup", "check"]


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

    The script edition uses bare `assert`; notebooks use this so the quality gates
    cannot be silently stripped and the failure message is always shown.
    """
    if not condition:
        raise PipelineError(f"CHECK FAILED: {message}")
