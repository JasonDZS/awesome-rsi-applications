#!/usr/bin/env python3
"""Build the RSI loop map (one self-contained HTML page) from template.html and data/papers.tsv.

  python3 tools/loop-map/build.py > loop-map.html
  python3 tools/loop-map/build.py --json papers.json   # also write the embedded paper array

The page draws the RSI loop as one schematic (improver, executor, environment, evaluator, gate,
retention) and lets the reader click a part to see which papers use it, or a paper to see which
parts it touches. The paper array is a compact projection of the TSV (one-letter keys, see
`compact`); the footer's paper count, build date and data commit are filled in at build time.
The `pages` workflow rebuilds it and publishes it at /loop-map/ whenever the data on `main` changes.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import paperlib as pl  # noqa: E402

HERE = Path(__file__).parent

# Short labels for the subfields, as shown in the paper list. A subfield missing here stops the build.
SUBFIELD_SHORT = {
    "Agent self-improvement": "Agents",
    "Data and weight self-adaptation": "Data/weights",
    "Automated ML research": "ML research",
    "Software engineering": "Software",
    "Algorithm discovery": "Algorithms",
    "Chip design and systems optimization": "Chips/systems",
    "Mathematics": "Math",
    "Chemistry and materials": "Chem/materials",
    "Biology and medicine": "Bio/medicine",
    "Physics and earth sciences": "Physics/earth",
    "Robot skill acquisition": "Robot skills",
    "Automated reward and curriculum design": "Reward/curriculum",
    "Open-ended embodied learning": "Open-ended",
    "Economics and finance": "Econ/finance",
    "Social simulation": "Social sim.",
    "Forecasting": "Forecasting",
    "Deployed service agents": "Deployed agents",
    "Policy and education": "Policy/education",
    "Law": "Law",
    "Cross-subfield": "Cross-subfield",
}
OBJECT_MAX = 260  # the object field is cut to this many characters


def load_short_names(path=HERE / "short_names.tsv"):
    names = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            pid, name = line.split("\t", 1)
            names[pid.strip()] = name.strip()
    return names


def short_name(row, overrides):
    """The curated short name if there is one, else the title up to its first colon."""
    if row["id"] in overrides:
        return overrides[row["id"]]
    return row["title"].split(":")[0]


def split_level(value):
    """'R4 (limited to the prompt level)' -> ('R4', 'limited to the prompt level');
    'R0 or R1 (unclear)' -> ('R0?', '')."""
    value = value.strip()
    level, note = value[:2], value[2:].strip()
    if note.startswith("("):
        note = note[1:]
    if note.endswith(")"):
        note = note[:-1]
    if note.startswith("or "):
        # "R0 or R1 (unclear)": the page already reads "R0 或 R1" for this level, so no note
        return level + "?", ""
    return level, note


def compact(row, overrides):
    g = lambda c: (row.get(c) or "").strip()  # noqa: E731
    level, note = split_level(g("R"))
    subclasses = []
    for s in pl.split_multi(g("subclass")):
        if s not in SUBFIELD_SHORT:
            raise SystemExit(f"{row['id']}: subfield {s!r} has no short label in SUBFIELD_SHORT ({__file__})")
        subclasses.append(SUBFIELD_SHORT[s])
    return {
        "id": g("id"), "n": short_name(row, overrides), "t": g("title"), "u": g("url"), "y": g("date")[:4],
        "p": g("primary"), "s": subclasses, "R": level, "Rn": note, "f": pl.split_multi(g("feedback")),
        "l": g("loop"), "a": g("accumulation"), "v": g("reversibility"),
        "rf": g("reversible_failure") == "yes", "g": g("gate_heldout") == "yes",
        "e": g("evidence"), "et": g("eval_tasks"), "ej": g("eval_judge"), "c": g("criteria"),
        "o": g("object")[:OBJECT_MAX], "sp": g("eval_split"), "hr": pl.split_multi(g("human_role")),
        "co": g("cost"), "bl": pl.split_multi(g("baselines")), "rp": g("repeats"), "ab": g("ablation"),
        "it": g("improver_test"), "gr": pl.split_multi(g("gate_rule")),
    }


def git_commit():
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        return out or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=str(pl.DATA), help="TSV file to read (default: data/papers.tsv)")
    ap.add_argument("--json", help="also write the embedded paper array to this file")
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help="build date shown in the footer")
    ap.add_argument("--commit", help="data commit shown in the footer (default: the checked-out commit)")
    args = ap.parse_args()

    _, rows = pl.load_tsv(args.data)
    overrides = load_short_names()
    papers = [compact(r, overrides) for r in rows]
    confirmed = sum((r.get("status") or "").strip() == "confirmed" for r in rows)
    if args.json:
        Path(args.json).write_text(json.dumps(papers, ensure_ascii=False), encoding="utf-8")

    template = (HERE / "template.html").read_text(encoding="utf-8")
    fills = {"/*DATA*/": json.dumps(papers, ensure_ascii=False).replace("<", "\\u003c"),
             "{{N_PAPERS}}": str(len(papers)), "{{N_CONFIRMED}}": str(confirmed),
             "{{BUILT}}": args.date, "{{COMMIT}}": args.commit or git_commit()}
    for key, value in fills.items():
        assert template.count(key) == 1, f"template.html must contain {key} exactly once"
        template = template.replace(key, value)
    left = re.findall(r"\{\{[A-Z_]+\}\}", template)
    assert not left, f"unfilled placeholders: {left}"
    sys.stdout.write(template)


if __name__ == "__main__":
    main()
