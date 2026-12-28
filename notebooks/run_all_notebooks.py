"""Execute every pipeline notebook in order, in place.

    python run_all_notebooks.py                  # all notebooks
    python run_all_notebooks.py --from 05        # resume from a phase
    python run_all_notebooks.py --only 08        # one notebook
    python run_all_notebooks.py --no-save        # run without writing outputs back

Each notebook is executed with nbclient and saved WITH its outputs, so the committed
notebooks double as an execution record. A full run takes about 3 minutes; phase 13
(method comparison) is the long pole at ~70s and phase 08 (the null model) ~22s, since
both curveball implementations are vectorised. The timeout is set far above both.

This is the pipeline's entry point: it produces every file in outputs/.
Data/ is never written to.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

HERE = Path(__file__).resolve().parent
TIMEOUT = 3600          # per cell; phase 08's null-model cell is the long pole


def notebooks() -> list[Path]:
    """All NN_*.ipynb in numeric order, ignoring checkpoints."""
    return sorted(
        p for p in HERE.glob("[0-9][0-9]_*.ipynb")
        if ".ipynb_checkpoints" not in p.parts
    )


def run(nb_path: Path, save: bool) -> float:
    t0 = time.perf_counter()
    nb = nbformat.read(nb_path, as_version=4)
    client = NotebookClient(
        nb,
        timeout=TIMEOUT,
        kernel_name="python3",
        # run from notebooks/ so the sys.path.insert(cwd) bootstrap finds nbtools
        resources={"metadata": {"path": str(HERE)}},
        allow_errors=False,
    )
    try:
        client.execute()
    finally:
        if save:
            nbformat.write(nb, nb_path)
    return time.perf_counter() - t0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default=None, help="phase id to start at, e.g. 05")
    ap.add_argument("--only", default=None, help="run a single phase id")
    ap.add_argument("--no-save", action="store_true", help="do not write outputs back")
    a = ap.parse_args()

    todo = notebooks()
    if not todo:
        print("No notebooks found next to this script.", file=sys.stderr)
        return 2
    if a.only:
        todo = [p for p in todo if p.name.startswith(a.only)]
    elif a.start:
        todo = [p for p in todo if p.name[:2] >= a.start]
    if not todo:
        print("No notebook matched the selection.", file=sys.stderr)
        return 2

    t0 = time.perf_counter()
    for p in todo:
        print("=" * 70, flush=True)
        print(f"RUN  {p.name}", flush=True)
        try:
            dt = run(p, save=not a.no_save)
        except CellExecutionError as e:
            print(f"FAILED {p.name}\n{e}", file=sys.stderr)
            return 1
        print(f"  ok in {dt:.1f}s", flush=True)
    print("=" * 70, flush=True)
    print(f"all notebooks complete in {time.perf_counter() - t0:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
