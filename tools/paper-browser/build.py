#!/usr/bin/env python3
"""Build the paper browser (one self-contained HTML page) from template.html and data/papers.tsv.

  python3 tools/paper-browser/build.py > papers.html

The page shows the papers already in the list as a taxonomy tree (domain, subfield, paper) and a
timeline with one lane per domain, both shaded by self-reference depth, followed by a searchable
table with every annotated field. The data is embedded, so the page opens straight from disk and
can be published as a claude.ai artifact. Rebuild it whenever data/papers.tsv changes.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import paperlib as pl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=str(pl.DATA), help="TSV file to read (default: data/papers.tsv)")
    args = ap.parse_args()

    _, rows = pl.load_tsv(args.data)
    cfg = {
        "built": datetime.date.today().isoformat(),
        "source": Path(args.data).resolve().relative_to(ROOT).as_posix()
        if Path(args.data).resolve().is_relative_to(ROOT) else Path(args.data).name,
        "labels": pl.LABELS, "domains": pl.DOMAINS, "subfields": pl.SUBFIELDS, "levels": pl.LEVELS,
        "papers": [{c: (r.get(c) or "").strip() for c in pl.COLUMNS} for r in rows],
    }
    data = json.dumps(cfg, ensure_ascii=False).replace("<", "\\u003c")
    template = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    assert "/*__DATA__*/" in template
    sys.stdout.write(template.replace("/*__DATA__*/", data))


if __name__ == "__main__":
    main()
