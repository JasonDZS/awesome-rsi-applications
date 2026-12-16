#!/usr/bin/env python3
"""Build the corpus statistics page (one self-contained HTML page) from template.html and data/papers.tsv.

  python3 tools/stats/build.py > stats.html
  python3 tools/stats/build.py --json papers.json      # also write the embedded paper array
  python3 tools/stats/build.py --check                 # print the regime counts and exit

The page lets a reader check the corpus statements of the RSI survey (which no longer prints counts):
cross-tabulations by verification regime, self-reference depth, loop automation, reset and human role,
evidence strength and design patterns, each count expandable to the papers it counts, on two bases
(primary domain or domain tag). All counting happens in the page from the embedded paper array; this
script only projects the TSV, derives each paper's regime, and records which data version was used.

Statistics for an older data version (the survey uses commit 2bc7a22):

  git show 2bc7a22:data/papers.tsv > /tmp/papers-2bc7a22.tsv
  python3 tools/stats/build.py --data /tmp/papers-2bc7a22.tsv --commit 2bc7a22 --root ../../ > stats-2bc7a22.html

The `pages` workflow publishes the current data at /stats/ and that snapshot at /stats/2bc7a22/. It also keeps
/stats/b9bf191/, the version an earlier draft of the survey used, so that old links still work.
"""
import argparse
import csv
import datetime
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import paperlib as pl  # noqa: E402

HERE = Path(__file__).parent
SHORT_NAMES = ROOT / "tools" / "loop-map" / "short_names.tsv"   # shared with the loop map

PAPER_REF = "2bc7a22"          # the corpus version the survey reports on
PAPER_CUTOFF = "2026-11-30"    # its data cut-off, as the survey states it

# The survey's verification regime (figures/scripts/build_regimes.py in the survey, reimplemented here):
# failure reversibility and the weakest feedback source decide it. Sources from strongest to weakest;
# human review and learned judge share a tier.
TIERS = [("formal verification",), ("automated evaluation",), ("real-world experiment",), ("simulation",),
         ("human review", "learned judge"), ("self-evaluation",)]
EXACT_TIERS = 2   # the first two tiers count as exact checks


def weakest_source(feedback):
    """Index into TIERS of the weakest source the paper uses, or None if none is a known source."""
    found = [i for i, tier in enumerate(TIERS) if any(s in feedback for s in tier)]
    return max(found) if found else None


def reversibility(row):
    return row["reversibility"].split(" (")[0].split(";")[0].strip()


def regime(row):
    """I: fully reversible and the weakest source is formal verification or automated evaluation;
    II: fully reversible otherwise; III: retryable at a cost; IV: irreversible."""
    v = reversibility(row)
    if v == "fully reversible":
        w = weakest_source(pl.split_multi(row["feedback"]))
        if w is None:
            return "?"
        return "I" if w < EXACT_TIERS else "II"
    return {"retryable at a cost": "III", "irreversible": "IV"}.get(v, "?")


def depth(row):
    """'R4 (limited to ...)' -> 'R4'; 'R0 or R1 (unclear)' -> 'R0', as the survey reads it."""
    return row["R"].strip()[:2]


def load_short_names(path=SHORT_NAMES):
    names = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            pid, name = line.split("\t", 1)
            names[pid.strip()] = name.strip()
    return names


def head(value):
    """A field value without its note in parentheses: 'RSI (states ...)' -> 'RSI'."""
    return value.split(" (")[0].strip()


def compact(row, names):
    g = lambda c: (row.get(c) or "").strip()  # noqa: E731
    m = lambda c: pl.split_multi(g(c)) if c in row else None  # noqa: E731  (None: column not in this version)
    w = weakest_source(pl.split_multi(g("feedback")))
    return {
        "id": g("id"), "n": names.get(g("id")) or g("title").split(":")[0], "t": g("title"), "u": g("url"),
        "d": g("date"), "T": pl.split_multi(g("tags")), "P": g("primary"), "S": pl.split_multi(g("subclass")),
        "R": depth(row), "Rr": g("R"), "F": pl.split_multi(g("feedback")), "W": w, "G": regime(row),
        "l": g("loop"), "a": g("accumulation"), "v": reversibility(row), "co": g("cost"),
        "rf": g("reversible_failure"), "gh": g("gate_heldout"), "gr": m("gate_rule"),
        "rm": g("reset_mode"), "hr": m("human_role"), "et": g("eval_tasks"), "ej": g("eval_judge"),
        "c": head(g("claim")), "e": g("evidence"), "sp": g("eval_split"), "bl": m("baselines"),
        "rp": g("repeats"), "ab": g("ablation"), "it": g("improver_test"), "ev": m("evaluator"),
        "rd": g("reading"), "cf": g("confidence"), "st": g("status"),
    }


def read_rows(text):
    return list(csv.DictReader(io.StringIO(text), delimiter="|", quoting=csv.QUOTE_NONE))


def git(*args):
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                              check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


# fields the page counts by; a difference elsewhere (notes, result text) does not change any number
USED = ["date", "tags", "primary", "subclass", "R", "feedback", "loop", "accumulation", "cost", "reversibility",
        "reversible_failure", "gate_heldout", "gate_rule", "reset_mode", "human_role", "eval_tasks", "eval_judge",
        "claim", "evidence", "eval_split", "baselines", "repeats", "ablation", "improver_test", "evaluator",
        "reading", "confidence", "status"]


def compare(rows, ref):
    """How the data differs from the survey's version, as short English sentences (None if it cannot tell)."""
    old_text = git("show", f"{ref}:data/papers.tsv")
    if old_text is None:
        return None
    old = {r["id"]: r for r in read_rows(old_text)}
    new = {r["id"]: r for r in rows}
    out = []
    added, removed = sorted(set(new) - set(old)), sorted(set(old) - set(new))
    if added:
        out.append(f"{len(added)} paper(s) added: {', '.join(added)}.")
    if removed:
        out.append(f"{len(removed)} paper(s) removed: {', '.join(removed)}.")
    old_cols, new_cols = list(next(iter(old.values())).keys()), list(next(iter(new.values())).keys())
    cols_new = [c for c in new_cols if c not in old_cols]
    if cols_new:
        out.append(f"Column(s) added since then: {', '.join(cols_new)}.")
    used_changes, other = {}, set()
    for pid in sorted(set(new) & set(old)):
        for c in new_cols:
            if c in cols_new or (old[pid].get(c) or "") == (new[pid].get(c) or ""):
                continue
            if c in USED:
                used_changes.setdefault(c, []).append(pid)
            else:
                other.add(c)
    for c, pids in used_changes.items():
        out.append(f"{c} changed in {len(pids)} paper(s): {', '.join(pids)}.")
    if other:
        out.append(f"Text-only columns changed, not counted on this page: {', '.join(sorted(other))}.")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=str(pl.DATA), help="TSV file to read (default: data/papers.tsv)")
    ap.add_argument("--json", help="also write the embedded paper array to this file")
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help="build date shown on the page")
    ap.add_argument("--commit", help="data commit shown on the page (default: the checked-out commit)")
    ap.add_argument("--root", default="../", help="relative path from the page to the site root (default: ../)")
    ap.add_argument("--check", action="store_true", help="print the counts per regime and exit")
    args = ap.parse_args()

    with open(args.data, encoding="utf-8", newline="") as f:
        rows = read_rows(f.read())
    names = load_short_names()
    papers = [compact(r, names) for r in rows]
    unknown = [p["id"] for p in papers if p["G"] == "?"]
    if unknown:
        raise SystemExit(f"no regime for {', '.join(unknown)}: check reversibility and feedback")

    if args.check:
        for g in ("I", "II", "III", "IV"):
            rs = [p for p in papers if p["G"] == g]
            print(f"regime {g:>3}: {len(rs):3} papers, {sum(p['l'] == 'fully automatic' for p in rs):3} fully "
                  f"automatic, R2 {sum(p['R'] == 'R2' for p in rs)}, R4 {sum(p['R'] == 'R4' for p in rs)}")
        return
    if args.json:
        Path(args.json).write_text(json.dumps(papers, ensure_ascii=False), encoding="utf-8")

    commit = args.commit or (git("rev-parse", "--short", "HEAD") or "").strip() or "unknown"
    is_paper = commit.startswith(PAPER_REF) or PAPER_REF.startswith(commit)
    diff = [] if is_paper else compare(rows, PAPER_REF)
    meta = {
        "commit": commit, "built": args.date, "n": len(papers),
        "latest": max((p["d"] for p in papers), default=""),
        "confirmed": sum(p["st"] == "confirmed" for p in papers),
        "paperRef": PAPER_REF, "paperCutoff": PAPER_CUTOFF, "isPaper": is_paper, "diff": diff,
        "domains": pl.DOMAINS, "subfields": pl.SUBFIELDS, "levels": pl.LEVELS, "labels": pl.LABELS,
        # value orders for the rows and columns, from the repository's own vocabulary
        "enums": {**pl.ENUMS, "human_role": pl.HUMAN_ROLES, "baselines": pl.BASELINES, "evaluator": pl.EVALUATORS,
                  "gate_rule": pl.GATE_RULES, "feedback": pl.FEEDBACK, "claim": pl.CLAIMS,
                  "reading": pl.READING_NEW + pl.READING_LEGACY},
    }
    template = (HERE / "template.html").read_text(encoding="utf-8")
    fills = {"/*DATA*/": json.dumps(papers, ensure_ascii=False).replace("<", "\\u003c"),
             "/*META*/": json.dumps(meta, ensure_ascii=False).replace("<", "\\u003c")}
    template = template.replace("{{ROOT}}", args.root)
    for key, value in fills.items():
        assert template.count(key) == 1, f"template.html must contain {key} exactly once"
        template = template.replace(key, value)
    left = re.findall(r"\{\{[A-Z_]+\}\}", template)
    assert not left, f"unfilled placeholders: {left}"
    sys.stdout.write(template)


if __name__ == "__main__":
    main()
