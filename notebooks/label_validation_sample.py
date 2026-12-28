"""Blind, resumable labelling helper for outputs/fintech/validation_sample.csv.

The accuracy of the five-state classifier is unmeasured until a human reads these 300
evidence strings and records what each one actually says. This script makes that job
survivable; it does not do the job.

  python notebooks/label_validation_sample.py              # label unlabelled records
  python notebooks/label_validation_sample.py --review     # revisit what you labelled
  python notebooks/label_validation_sample.py --status     # progress only, no prompts

Design choices that protect the result:

* BLIND. `implementation_status` - the prediction under test - is never shown. Seeing it
  first turns the exercise into agreement-with-the-machine and inflates every metric.
* SAVE AFTER EVERY RECORD. Stop with Ctrl-C or `q` at any point; nothing is lost and the
  next run resumes where you left off.
* ORDER IS SHUFFLED under the project seed, so a tiring labeller does not systematically
  degrade one stratum (the file is sorted by predicted class).
* NOTES ARE OPTIONAL but worth writing when a call is genuinely ambiguous: they are the
  audit trail for anyone who disputes a label later.
* PROVENANCE IS RECORDED. `--labeller NAME` stamps the `label_source` column, so an
  accuracy figure can never be quoted without knowing who produced the reference labels.
  Existing labels are never silently overwritten: re-labelling an already-labelled record
  requires `--review`, and the previous pass is preserved in `manual_status_v1`.

Definitions, applied to WHAT THE TEXT CLAIMS, not to what the bank probably does:

  IMPLEMENTED  the text says the technology is live, deployed, in operation, completed
  PLANNED      the text says it is intended, under study, in a roadmap, coming
  MENTIONED    the technology is named in a substantive way, but with no claim about
               its status at this bank
  GENERIC      boilerplate, a table of contents, a glossary, an industry-trend aside,
               AND AWARDS / RECOGNITION / RANKINGS - the keyword appears but carries no
               claim about an action by this bank. (Awards are the easiest case to get
               wrong: "won best digital bank" names no deployment, so it is GENERIC, not
               MENTIONED. This is the brief's case E.)
  NEGATED      the text says the bank does NOT have it, has stopped it, or has not yet
               started it

When torn between two labels, pick the WEAKER claim (PLANNED over IMPLEMENTED,
GENERIC over MENTIONED). A validation set that flatters the classifier is worthless.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

VALID = ["IMPLEMENTED", "PLANNED", "MENTIONED", "GENERIC", "NEGATED"]
KEYS = {"1": "IMPLEMENTED", "2": "PLANNED", "3": "MENTIONED",
        "4": "GENERIC", "5": "NEGATED"}

def find_root(start: Path | None = None) -> Path:
    here = (start or Path(__file__).resolve().parent)
    for cand in (here, *here.parents):
        if (cand / "configs" / "config.yaml").is_file():
            return cand
    sys.exit("Could not locate configs/config.yaml above this script.")

def progress(df: pd.DataFrame) -> tuple[int, int]:
    done = int((df.manual_status.fillna("").astype(str).str.strip() != "").sum())
    return done, len(df)

def show_status(df: pd.DataFrame) -> None:
    done, total = progress(df)
    print(f"\nLabelled {done}/{total} ({done / total:.0%})")
    if done:
        lab = df[df.manual_status.fillna("").astype(str).str.strip() != ""]
        print("\nYour labels so far:")
        print(lab.manual_status.str.strip().str.upper()
              .value_counts().to_string())
        print("\nScoring needs enough of each class to be informative. Rare classes "
              "were oversampled for exactly this reason - do not skip them.")
    else:
        print("\nNo labels yet. Accuracy of the five-state classifier is therefore "
              "UNMEASURED, and no precision/recall figure may be published.")

def render(r: pd.Series, i: int, n: int) -> None:
    print("\n" + "=" * 78)
    print(f"[{i}/{n}]  {r.evidence_id}   {r.bank_id} {r.year}   "
          f"page {r.page_number}")
    print(f"technology : {r.technology_id} {r.technology_name}")
    print(f"keyword    : {r.keyword}")
    print("-" * 78)
    text = str(r.evidence_text)
    for start in range(0, len(text), 76):
        print("  " + text[start:start + 76])
    print("-" * 78)

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--review", action="store_true",
                    help="revisit records you have already labelled")
    ap.add_argument("--labeller", metavar="NAME",
                    help="who is labelling; written to the label_source column. "
                         "Required when writing labels.")
    ap.add_argument("--status", action="store_true",
                    help="print progress and exit")
    a = ap.parse_args()

    root = find_root()
    cfg = yaml.safe_load((root / "configs/config.yaml").read_text(encoding="utf-8"))
    path = root / "outputs/fintech/validation_sample.csv"
    if not path.is_file():
        sys.exit(f"{path} not found - run notebook 11 with SCORE_MODE = False first.")

    df = pd.read_csv(path, dtype={"manual_status": str, "manual_notes": str})
    if a.status:
        show_status(df)
        return

    if not a.labeller:
        print("Refusing to write labels without --labeller NAME.\n"
              "Accuracy figures are meaningless unless the reference labels carry "
              "provenance.\nExample: --labeller \"Tran Thi Yen (human)\"", file=sys.stderr)
        return
    # keep the previous pass before a re-label so the change stays auditable
    if a.review and "manual_status_v1" not in df.columns:
        df["manual_status_v1"] = df.manual_status

    filled = df.manual_status.fillna("").astype(str).str.strip() != ""
    todo = df.index[filled if a.review else ~filled]
    # shuffle so fatigue does not fall on one stratum; the file is ordered by class
    todo = pd.Index(pd.Series(todo).sample(frac=1,
                                           random_state=cfg["seed"]).tolist())

    show_status(df)
    if len(todo) == 0:
        print("\nNothing left to label. Set SCORE_MODE = True in notebook 11 to score.")
        return

    print(f"\n{len(todo)} record(s) to go.")
    print("Keys: 1=IMPLEMENTED  2=PLANNED  3=MENTIONED  4=GENERIC  5=NEGATED")
    print("      s=skip  n=add a note  q=save and quit   (saved after every record)\n")
    print("When torn, pick the WEAKER claim. Do not try to help the classifier.")

    n = len(todo)
    for i, idx in enumerate(todo, 1):
        r = df.loc[idx]
        render(r, i, n)
        if a.review:
            print(f"  your current label: {r.manual_status}")
        while True:
            ans = input("label [1-5/s/n/q] > ").strip().lower()
            if ans == "q":
                df.to_csv(path, index=False, encoding="utf-8-sig")
                done, total = progress(df)
                print(f"\nSaved. {done}/{total} labelled. Re-run to continue.")
                return
            if ans == "s":
                break
            if ans == "n":
                df.loc[idx, "manual_notes"] = input("  note > ").strip()
                continue
            if ans in KEYS:
                df.loc[idx, "manual_status"] = KEYS[ans]
                df.loc[idx, "label_source"] = a.labeller
                df.to_csv(path, index=False, encoding="utf-8-sig")
                break
            if ans.upper() in VALID:
                df.loc[idx, "manual_status"] = ans.upper()
                df.loc[idx, "label_source"] = a.labeller
                df.to_csv(path, index=False, encoding="utf-8-sig")
                break
            print("  ? expected 1-5, s, n or q")

    df.to_csv(path, index=False, encoding="utf-8-sig")
    done, total = progress(df)
    print(f"\nDone. {done}/{total} labelled.")
    if done == total:
        print("Set SCORE_MODE = True in notebooks/11_validation_metrics.ipynb and "
              "re-run it to produce precision, recall and kappa.")

if __name__ == "__main__":
    main()
