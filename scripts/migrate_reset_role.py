#!/usr/bin/env python3
"""Add the reset and human-role columns (reset_mode, human_role) to a data file written before they existed.

  python3 scripts/migrate_reset_role.py data/local/drafts.tsv                 # rewrite in place, columns left empty
  python3 scripts/migrate_reset_role.py data/local/drafts.tsv --out new.tsv
  python3 scripts/migrate_reset_role.py data/papers.tsv --values values.tsv   # also fill them in

Without --values the two columns are added empty; every other column is copied unchanged.
--values names a tab-separated file with the header id, reset_mode, human_role, evidence
(one row per paper). The values are written to the two columns, and the evidence, which cites
the sections and quotations that support both values, is appended to notes as
"Reset and human role: ...". A row already holding a value in either column is left as it is.
A file that also lacks the design-pattern columns gets those added empty; fill them in with
scripts/migrate_patterns.py.
The evaluation-design columns and the acceptance-rule column are added empty if the file has none; see
scripts/migrate_eval_design.py and scripts/migrate_gate_rule.py.
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402

NEW = ["reset_mode", "human_role"]
PATTERNS = ["reversible_failure", "gate_heldout"]   # added before these; see migrate_patterns.py


def read_values(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != ["id", *NEW, "evidence"]:
            sys.exit(f"{path}: the header must be: id, {', '.join(NEW)}, evidence")
        return {r["id"]: r for r in reader}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="write here instead of rewriting the file in place")
    ap.add_argument("--values", help="tab-separated file with id, reset_mode, human_role, evidence")
    a = ap.parse_args()

    cols, rows = pl.load_tsv(a.file)
    evals = tuple(pl.EVAL_DESIGN)   # added after these; see migrate_eval_design.py
    rule = ("gate_rule",)           # added last; see migrate_gate_rule.py
    accepted = [[c for c in pl.COLUMNS if c not in drop + ev + g]
                for drop in ((), tuple(NEW), (*PATTERNS, *NEW)) for ev in ((), evals) for g in ((), rule)]
    if cols not in accepted:
        sys.exit(f"{a.file}: the header does not match the columns in scripts/paperlib.py, with or without "
                 + " and ".join(NEW))
    values = read_values(a.values) if a.values else {}
    by_id = {r.get("id"): r for r in rows}
    problems = [f"--values {pid}: no row has this id" for pid in values if pid not in by_id]
    for pid, v in values.items():
        v["human_role"] = "; ".join(pl.split_multi(v["human_role"]))
        problems += [p.replace(f"{pid}:", f"--values {pid}:", 1)
                     for p in pl.validate({"title": "-", "url": "https://x", "date": "2000", "tags": "0",
                                           "primary": "0", "reading": "full text",
                                           "reset_mode": v["reset_mode"], "human_role": v["human_role"]}, pid)]
        if not v["reset_mode"] or not v["human_role"]:
            problems.append(f"--values {pid}: both reset_mode and human_role need a value")
        if "|" in v["evidence"] or "\n" in v["evidence"]:
            problems.append(f"--values {pid}: evidence must not contain '|' or a line break")
    if problems:
        sys.exit("\n".join(problems))

    for r in rows:
        if None in r or None in r.values():
            sys.exit(f"{a.file}: row {r.get('id')} has the wrong number of columns")
        for key in PATTERNS + NEW:
            r.setdefault(key, "")
        v = values.get(r["id"])
        if not v or any(r[key] for key in NEW):
            continue
        for key in NEW:
            r[key] = v[key]
        if v["evidence"]:
            r["notes"] = " ".join(x for x in (r["notes"], f"Reset and human role: {v['evidence']}") if x)

    dst = a.out or a.file
    pl.save_tsv(rows, dst)
    for key in NEW:
        items = Counter(x for r in rows for x in (pl.split_multi(r[key]) or ["(empty)"]))
        print(f"{key}: " + ", ".join(f"{k} {n}" for k, n in sorted(items.items())))
    print(f"wrote {dst} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
