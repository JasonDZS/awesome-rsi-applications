#!/usr/bin/env python3
"""Add the evaluation-design columns to a data file written before they existed.

  python3 scripts/migrate_eval_design.py data/local/drafts.tsv              # rewrite in place
  python3 scripts/migrate_eval_design.py data/local/drafts.tsv --out new.tsv

The eight columns are the loop evaluator (eval_tasks, eval_judge) and the final evaluation
(eval_split, baselines, repeats, ablation, improver_test, evaluator); see annotation-rules.md.
They are added empty and every other column is copied unchanged. A file that also lacks the
design-pattern or the reset and human-role columns gets those added empty; fill them in with
scripts/migrate_patterns.py and scripts/migrate_reset_role.py.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402

OLDER = (("reversible_failure", "gate_heldout"), ("reset_mode", "human_role"))   # see the scripts named above


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="write here instead of rewriting the file in place")
    a = ap.parse_args()

    cols, rows = pl.load_tsv(a.file)
    drops = [(), tuple(pl.EVAL_DESIGN), (*OLDER[1], *pl.EVAL_DESIGN), (*OLDER[0], *OLDER[1], *pl.EVAL_DESIGN)]
    if cols not in [[c for c in pl.COLUMNS if c not in drop] for drop in drops]:
        sys.exit(f"{a.file}: the header does not match the columns in scripts/paperlib.py, with or without "
                 "the evaluation-design columns")
    for r in rows:
        if None in r or None in r.values():
            sys.exit(f"{a.file}: row {r.get('id')} has the wrong number of columns")
    dst = a.out or a.file
    pl.save_tsv(rows, dst)
    print(f"wrote {dst} ({len(rows)} rows); empty columns: {', '.join(c for c in pl.EVAL_DESIGN if c not in cols)}")


if __name__ == "__main__":
    main()
