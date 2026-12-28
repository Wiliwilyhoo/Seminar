"""Inline the phase-14 data bundle into the dashboard page.

The viewer is a single self-contained HTML file: the artifact sandbox blocks fetch of a
sibling .json, so the data has to travel inside the page rather than beside it.

    python notebooks/build_dashboard.py

Reads  outputs/dashboard/bank_explorer.html   (the template, with window.__DASH__ unset)
       outputs/dashboard/dashboard_data.json  (written by notebook 14)
Writes outputs/dashboard/bank_explorer_standalone.html

Re-running is safe and idempotent: the template is never modified, and any previously
injected payload in the output is replaced rather than appended.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MARKER = "const DATA = window.__DASH__;"


def main() -> int:
    here = Path(__file__).resolve().parent
    root = next((p for p in [here, *here.parents] if (p / "configs/config.yaml").is_file()), here.parent)
    d = root / "outputs/dashboard"
    tpl, data_f = d / "bank_explorer.html", d / "dashboard_data.json"

    for f in (tpl, data_f):
        if not f.is_file():
            print(f"missing {f.relative_to(root)} - run notebook 14 first", file=sys.stderr)
            return 1

    data = json.loads(data_f.read_text(encoding="utf-8"))
    html = tpl.read_text(encoding="utf-8")
    if MARKER not in html:
        print(f"template no longer contains {MARKER!r}", file=sys.stderr)
        return 1

    # </script> inside a JSON string would close the host <script> element early
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = html.replace(MARKER, f"const DATA = {payload};", 1)

    # the template's own <title>/<meta> stay; only the data line changes
    dest = d / "bank_explorer_standalone.html"
    dest.write_text(out, encoding="utf-8")

    kb = dest.stat().st_size / 1024
    print(f"wrote {dest.relative_to(root)}  ({kb:,.0f} KB, "
          f"{len(data['banks'])} banks, {len(data['register'])} register rows)")

    # self-check: the payload must round-trip out of the page we just wrote
    m = re.search(r"const DATA = (\{.*?\});\n", out, re.S)
    assert m, "injected payload is not re-readable"
    back = json.loads(m.group(1).replace("<\\/", "</"))
    assert back["meta"] == data["meta"], "meta drifted during injection"
    assert len(back["banks"]) == len(data["banks"]), "bank count drifted during injection"
    assert MARKER not in out, "template marker still present"
    print("self-checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
