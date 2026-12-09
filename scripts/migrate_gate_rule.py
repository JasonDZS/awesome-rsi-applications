#!/usr/bin/env python3
"""Add the acceptance-rule column (gate_rule) to a data file written before it existed.

  python3 scripts/migrate_gate_rule.py data/local/drafts.tsv                 # rewrite in place, column left empty
  python3 scripts/migrate_gate_rule.py data/local/drafts.tsv --out new.tsv
  python3 scripts/migrate_gate_rule.py data/papers.tsv --values values.tsv   # also fill it in

gate_rule records the rule that decides whether a candidate change is kept inside the loop; see
annotation-rules.md. Without --values the column is added empty and every other column is copied
unchanged. --values names a tab-separated file with the header id, gate_rule, evidence (one row per
paper). The value is written to the column, and the evidence is appended to notes as
"Gate rule: ...". A row already holding a value in gate_rule is left as it is. A file that also lacks
older columns must first be brought up to date with the migration that adds them (see
figure/build_figures.py for the order).
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402

NEW = "gate_rule"


def read_values(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != ["id", NEW, "evidence"]:
            sys.exit(f"{path}: the header must be: id, {NEW}, evidence")
        return {r["id"]: r for r in reader}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="write here instead of rewriting the file in place")
    ap.add_argument("--values", help="tab-separated file with id, gate_rule, evidence")
    a = ap.parse_args()

    cols, rows = pl.load_tsv(a.file)
    if cols not in (pl.COLUMNS, [c for c in pl.COLUMNS if c != NEW]):
        sys.exit(f"{a.file}: the header does not match the columns in scripts/paperlib.py, with or without {NEW}")
    values = read_values(a.values) if a.values else {}
    by_id = {r.get("id"): r for r in rows}
    problems = [f"--values {pid}: no row has this id" for pid in values if pid not in by_id]
    stub = {"title": "-", "url": "https://x", "date": "2000", "tags": "0", "primary": "0", "reading": "full text"}
    for pid, v in values.items():
        v[NEW] = pl.normalise({NEW: v[NEW]})[NEW]
        problems += [p.replace(f"{pid}:", f"--values {pid}:", 1) for p in pl.validate({**stub, NEW: v[NEW]}, pid)]
        if not v[NEW]:
            problems.append(f"--values {pid}: {NEW} needs a value")
        if "|" in v["evidence"] or "\n" in v["evidence"]:
            problems.append(f"--values {pid}: evidence must not contain '|' or a line break")
    if problems:
        sys.exit("\n".join(problems))

    for r in rows:
        if None in r or None in r.values():
            sys.exit(f"{a.file}: row {r.get('id')} has the wrong number of columns")
        v = values.get(r["id"])
        if not v or r.get(NEW):
            continue
        r[NEW] = v[NEW]
        if v["evidence"].strip():
            r["notes"] = " ".join(x for x in (r["notes"], f"Gate rule: {v['evidence'].strip()}") if x)
    dst = a.out or a.file
    pl.save_tsv(rows, dst)
    if values:
        items = Counter(x for r in rows for x in (pl.split_multi(r.get(NEW, "")) or ["(empty)"]))
        print(f"{NEW}: " + ", ".join(f"{name} {n}" for name, n in sorted(items.items())))
    print(f"wrote {dst} ({len(rows)} rows)" + ("" if NEW in cols else f"; added column: {NEW}"))


if __name__ == "__main__":
    main()
