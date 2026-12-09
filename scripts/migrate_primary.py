#!/usr/bin/env python3
"""Add the primary-domain column (primary) to a data file written before the column existed.

  python3 scripts/migrate_primary.py data/local/drafts.tsv                  # rewrite in place
  python3 scripts/migrate_primary.py data/local/drafts.tsv --out new.tsv
  python3 scripts/migrate_primary.py data/papers.tsv --set P111=1 --set P113=2

The column is filled in where the domain tags settle it: a paper tagged 0 gets 0, and a paper with a
single tag gets that tag. A paper with several tags and no 0 needs a decision, given with
--set ID=DOMAIN; without one its primary stays empty and is listed. Values already in a primary
column are kept. Every other column is copied unchanged; the design-pattern columns and the reset and
human-role columns are added empty if the file has none (fill them in with scripts/migrate_patterns.py
and scripts/migrate_reset_role.py), and so are the evaluation-design columns (see scripts/migrate_eval_design.py)
and the acceptance-rule column (see scripts/migrate_gate_rule.py).
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="write here instead of rewriting the file in place")
    ap.add_argument("--set", action="append", default=[], metavar="ID=DOMAIN",
                    help="primary domain for a paper whose tags do not settle it; may be repeated")
    a = ap.parse_args()

    cols, rows = pl.load_tsv(a.file)
    patterns = ("reversible_failure", "gate_heldout")   # added later; see migrate_patterns.py
    roles = ("reset_mode", "human_role")                # added later; see migrate_reset_role.py
    evals = tuple(pl.EVAL_DESIGN)                       # added later; see migrate_eval_design.py
    rule = ("gate_rule",)                               # added last; see migrate_gate_rule.py
    accepted = [[c for c in pl.COLUMNS if c not in drop + extra + ev + g]
                for drop in ((), ("primary",)) for extra in ((), roles, patterns + roles) for ev in ((), evals)
                for g in ((), rule)]
    if cols not in accepted:
        sys.exit(f"{a.file}: the header does not match the columns in scripts/paperlib.py, with or without "
                 "primary, the design-pattern columns, the reset and human-role columns, the evaluation-design "
                 "columns and gate_rule")
    chosen = {}
    for item in a.set:
        pid, _, domain = item.partition("=")
        chosen[pid.strip()] = domain.strip()
    by_id = {r.get("id"): r for r in rows}
    problems = [f"--set {pid}: no row has this id" for pid in chosen if pid not in by_id]

    left = []
    for r in rows:
        if None in r or None in r.values():
            sys.exit(f"{a.file}: row {r.get('id')} has the wrong number of columns")
        if r.get("primary"):
            continue
        settled = pl.default_primary(r["tags"])
        if r["id"] in chosen:
            r["primary"] = chosen[r["id"]]
            problems += pl.validate_primary(r, f"--set {r['id']}={r['primary']}")
        else:
            r["primary"] = settled
            if not settled:
                left.append(f"{r['id']} (tags {r['tags']})")
    if problems:
        sys.exit("\n".join(problems))

    dst = a.out or a.file
    pl.save_tsv(rows, dst)
    counts = Counter(r["primary"] for r in rows)
    print(f"wrote {dst}: primary " + ", ".join(f"{d}: {counts.get(d, 0)}" for d in pl.DOMAINS)
          + f" ({len(rows)} rows)")
    if left:
        sys.exit("Several tags without 0, so primary is left empty; decide it and fill it in "
                 "(or rerun with --set ID=DOMAIN):\n  " + "\n  ".join(left))


if __name__ == "__main__":
    main()
