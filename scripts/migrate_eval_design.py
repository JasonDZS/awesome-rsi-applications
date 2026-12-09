#!/usr/bin/env python3
"""Add the evaluation-design columns to a data file written before they existed.

  python3 scripts/migrate_eval_design.py data/local/drafts.tsv              # rewrite in place
  python3 scripts/migrate_eval_design.py data/local/drafts.tsv --out new.tsv
  python3 scripts/migrate_eval_design.py data/papers.tsv --values values.tsv   # also fill them in

The eight columns are the loop evaluator (eval_tasks, eval_judge) and the final evaluation
(eval_split, baselines, repeats, ablation, improver_test, evaluator); see annotation-rules.md.
Without --values they are added empty and every other column is copied unchanged.
--values names a tab-separated file with the header id, the eight columns, loop_evidence and
eval_evidence (one row per paper). The values are written to the eight columns, and the evidence is
appended to notes as "Loop evaluator: ..." and "Evaluation design: ...". A row already holding a
value in any of the eight columns is left as it is. A file that also lacks the
design-pattern or the reset and human-role columns gets those added empty; fill them in with
scripts/migrate_patterns.py and scripts/migrate_reset_role.py. The acceptance-rule column is added
empty if the file has none; see scripts/migrate_gate_rule.py.
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402

EVIDENCE = (("loop_evidence", "Loop evaluator"), ("eval_evidence", "Evaluation design"))
OLDER = (("reversible_failure", "gate_heldout"), ("reset_mode", "human_role"))   # see the scripts named above


def read_values(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        header = ["id", *pl.EVAL_DESIGN, *(k for k, _ in EVIDENCE)]
        if reader.fieldnames != header:
            sys.exit(f"{path}: the header must be: {', '.join(header)}")
        return {r["id"]: r for r in reader}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="write here instead of rewriting the file in place")
    ap.add_argument("--values", help="tab-separated file with id, the eight columns, loop_evidence, eval_evidence")
    a = ap.parse_args()

    cols, rows = pl.load_tsv(a.file)
    drops = [(), tuple(pl.EVAL_DESIGN), (*OLDER[1], *pl.EVAL_DESIGN), (*OLDER[0], *OLDER[1], *pl.EVAL_DESIGN)]
    rule = ("gate_rule",)   # added after these; see migrate_gate_rule.py
    if cols not in [[c for c in pl.COLUMNS if c not in drop + g] for drop in drops for g in ((), rule)]:
        sys.exit(f"{a.file}: the header does not match the columns in scripts/paperlib.py, with or without "
                 "the evaluation-design columns")
    values = read_values(a.values) if a.values else {}
    by_id = {r.get("id"): r for r in rows}
    problems = [f"--values {pid}: no row has this id" for pid in values if pid not in by_id]
    stub = {"title": "-", "url": "https://x", "date": "2000", "tags": "0", "primary": "0", "reading": "full text"}
    for pid, v in values.items():
        v.update(pl.normalise({k: v[k] for k in pl.EVAL_DESIGN}))
        problems += [p.replace(f"{pid}:", f"--values {pid}:", 1)
                     for p in pl.validate({**stub, **{k: v[k] for k in pl.EVAL_DESIGN}}, pid)]
        problems += [f"--values {pid}: {k} needs a value" for k in pl.EVAL_DESIGN if not v[k]]
        problems += [f"--values {pid}: {k} must not contain '|' or a line break"
                     for k, _ in EVIDENCE if "|" in v[k] or "\n" in v[k]]
    if problems:
        sys.exit("\n".join(problems))

    for r in rows:
        if None in r or None in r.values():
            sys.exit(f"{a.file}: row {r.get('id')} has the wrong number of columns")
        v = values.get(r["id"])
        if not v or any(r.get(k) for k in pl.EVAL_DESIGN):
            continue
        for k in pl.EVAL_DESIGN:
            r[k] = v[k]
        extra = [f"{label}: {v[k].strip()}" for k, label in EVIDENCE if v[k].strip()]
        r["notes"] = " ".join(x for x in (r["notes"], *extra) if x)
    dst = a.out or a.file
    pl.save_tsv(rows, dst)
    if values:
        for k in pl.EVAL_DESIGN:
            items = Counter(x for r in rows for x in (pl.split_multi(r.get(k, "")) or ["(empty)"]))
            print(f"{k}: " + ", ".join(f"{name} {n}" for name, n in sorted(items.items())))
    added = [c for c in pl.EVAL_DESIGN if c not in cols]
    print(f"wrote {dst} ({len(rows)} rows)" + (f"; added columns: {', '.join(added)}" if added else ""))


if __name__ == "__main__":
    main()
