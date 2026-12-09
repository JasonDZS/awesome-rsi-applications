#!/usr/bin/env python3
"""Create data/pending/issue-<N>.yml, the annotation file for the paper recommended in issue N.

  python3 scripts/new_paper.py 12                      # reads the issue with the gh CLI
  python3 scripts/new_paper.py 12 --title "..." --url https://arxiv.org/abs/....   # without gh

Run it on a branch named paper/issue-<N>. Fill the file in while reading the paper, then open a
pull request. The confirmer reviews it on the issue page and comments /confirm there.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperlib as pl  # noqa: E402

LEVELS = " / ".join(f"{k} {v}" for k, v in pl.LEVELS.items())
HELP = {
    "title": "Title, as printed on the paper",
    "url": "Link; prefer the arXiv abstract page",
    "date": "First released, YYYY-MM",
    "venue": "Publication status: arXiv preprint, or venue and year",
    "tags": "Domain tags, one or more, separated by ; : " + ", ".join(f"{k} {v}" for k, v in pl.DOMAINS.items()),
    "primary": "Primary domain, one digit: 0 if the tags include 0; the tag itself if there is only one; "
               "otherwise the domain the experiments mainly serve. Left empty, it is filled in from the tags "
               "where they settle it",
    "subclass": "Subfield(s), separated by ; . Use a subfield already in the README; "
                "if none fits, raise it in review_points",
    "task": "Task: what the system does in the experiments",
    "criteria": "Inclusion criteria met, separated by ; : " + ", ".join(pl.CRITERIA)
                + " (a paper meeting only the closed loop is an R0 borderline case)",
    "object": "What is improved: prompts, skill library, scaffold code, weights, ...",
    "R": "Self-reference depth: " + LEVELS,
    "r_evidence": "Evidence for the depth: section and quotation from the paper",
    "feedback": "Feedback source(s), separated by ; : " + ", ".join(pl.FEEDBACK[:-1]),
    "loop": "Loop automation: " + " / ".join(pl.ENUMS["loop"][:-1]),
    "accumulation": "Accumulation: " + " / ".join(pl.ENUMS["accumulation"][:-1]),
    "rounds": f"Improvement rounds: rounds or generations reported in the paper, or '{pl.NOT_REPORTED}'",
    "cost": "Verification cost (only as reported, never inferred): " + " / ".join(pl.ENUMS["cost"]),
    "reversibility": "Failure reversibility: " + " / ".join(pl.ENUMS["reversibility"][:-1]),
    "reversible_failure": "Failure made reversible: does the paper build a sandbox, rollback, temporary copy, automatic "
                          "reset or staged deployment that keeps a failed change from acting on the system or the world? "
                          + " / ".join(pl.ENUMS["reversible_failure"]) + "; cite the section in notes",
    "gate_heldout": "Held-out acceptance gate: is a change accepted only after a check the proposer cannot tune against "
                    "(a held-out score it never sees, an independent verifier or reviewer)? "
                    + " / ".join(pl.ENUMS["gate_heldout"]) + "; cite the section in notes",
    "gate_rule": "Acceptance rule: what decides whether a candidate change is kept, joined by '; ' in this order: "
                 + " / ".join(pl.GATE_RULES) + "; quote the paper in notes under 'Gate rule:'",
    "reset_mode": "Reset after a failure: how the loop gets back to a state where it can try again? "
                  + " / ".join(pl.ENUMS["reset_mode"]) + "; cite the section in notes",
    "human_role": "Human role in the loop: what people do while the loop runs (not one-time setup, not the authors' "
                  "evaluation), joined by '; ': " + " / ".join(pl.HUMAN_ROLES) + "; cite the section in notes",
    "eval_tasks": "Loop evaluator, tasks: where the tasks that decide whether a change is kept come from during the run? "
                  + " / ".join(pl.ENUMS["eval_tasks"]) + "; quote the paper in notes under 'Loop evaluator:'",
    "eval_judge": "Loop evaluator, judge: who scores those tasks, and does it change during the run? "
                  + " / ".join(pl.ENUMS["eval_judge"]) + "; quote the paper in notes under 'Loop evaluator:'",
    "claim": "Authors' claim, from the title and abstract: " + " / ".join(pl.CLAIMS)
             + "; add an explicit disclaimer in parentheses, e.g. self-improvement (states it is not recursive)",
    "evidence": "Evidence strength: " + " / ".join(pl.ENUMS["evidence"][:-1]),
    "eval_split": "Final evaluation set, for the result below: how its tasks relate to those that drove selection? "
                  + " / ".join(pl.ENUMS["eval_split"]) + "; cite the sections in notes under 'Evaluation design:'",
    "baselines": "Baselines the result is compared with, joined by '; ': " + " / ".join(pl.BASELINES)
                 + " (ablations of the loop go under ablation)",
    "repeats": "Independent runs of the loop behind the result: " + " / ".join(pl.ENUMS["repeats"])
               + "; give the number in notes",
    "ablation": "Does the paper remove or replace a component of the improvement loop and report the effect? "
                + " / ".join(pl.ENUMS["ablation"]),
    "improver_test": "Does the paper compare the improver before and after it was improved, on the same improvement "
                     "task? " + " / ".join(pl.ENUMS["improver_test"]),
    "evaluator": "Who scores the result, joined by '; ': " + " / ".join(pl.EVALUATORS),
    "result": "Main result: one sentence with numbers",
    "limits": "Failures and limitations: as reported in the paper",
    "reading": "Reading depth: " + " / ".join(pl.READING_NEW) + " (abstract-only annotations cannot be confirmed)",
    "confidence": "Your confidence in this annotation: " + " / ".join(pl.ENUMS["confidence"]),
    "notes": "Notes: sources for the other fields, feedback details, open questions",
}

# issue-form headings; the Chinese ones are kept so issues opened with the old form still work
HEADINGS = {"title": ("Paper title", "论文标题"), "url": ("Link", "链接"), "tags": ("Domain tags", "领域标签")}


def issue_fields(number):
    out = subprocess.run(["gh", "issue", "view", str(number), "--json", "title,body"],
                         capture_output=True, text=True, check=True).stdout
    body = json.loads(out)["body"] or ""
    sections = {}
    for m in re.finditer(r"^### (.+?)\n+(.*?)(?=^### |\Z)", body, re.S | re.M):
        value = m.group(2).strip()
        sections[m.group(1).strip()] = "" if value == "_No response_" else value
    def get(key):
        return next((sections[h] for h in HEADINGS[key] if sections.get(h)), "")
    tags = ";".join(re.findall(r"- \[[xX]\] ([0-4])", get("tags")))
    return {"title": get("title"), "url": get("url"), "tags": tags}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("issue", type=int)
    ap.add_argument("--title", default="")
    ap.add_argument("--url", default="")
    args = ap.parse_args()

    known = {"title": args.title, "url": args.url, "tags": ""}
    if not (args.title and args.url):
        try:
            known.update({k: v for k, v in issue_fields(args.issue).items() if v})
        except (OSError, subprocess.CalledProcessError, ValueError):
            print("Could not read the issue (needs the gh CLI). Writing an empty template; "
                  "fill in the title and link by hand.", file=sys.stderr)
    known["primary"] = pl.default_primary(known["tags"])

    path = pl.PENDING_DIR / f"issue-{args.issue}.yml"
    if path.exists():
        sys.exit(f"{path.relative_to(pl.ROOT)} already exists")
    _, rows = pl.load_tsv()
    dup = next((r["id"] for r in rows if known["url"] and r["url"] == known["url"]), None)
    if dup:
        sys.exit(f"This paper is already listed as {dup}")

    lines = [f"# Annotation for the paper recommended in issue #{args.issue}. One field per line, "
             "written as `field: value`; values must not contain '|'.",
             f"# If you cannot decide, write {pl.UNCLEAR} (for cost: {pl.NOT_REPORTED}) and give the options "
             "and your recommendation in review_points.",
             "# Do not add an id or confirmation fields: the workflow writes them after a confirmer comments "
             "/confirm on the issue.", ""]
    for key in pl.PENDING_KEYS[:-1]:
        value = known.get(key, "").replace("\n", " ").replace("|", "/")
        lines += [f"# {HELP[key]}", f"{key}: {value}", ""]
    lines += ["# Points for the confirmer to check. For each: the specific question, the options (with the "
              "evidence for each), your recommendation and why, and where in the paper to look.",
              "# Shown as-is on the issue page. Multi-line Markdown is fine; indent every line by two spaces.",
              "review_points: |",
              "  1. ", ""]
    pl.PENDING_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created {path.relative_to(pl.ROOT)}")


if __name__ == "__main__":
    main()
