"""Shared definitions for the paper list: columns, allowed values, parsing and validation."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "papers.tsv"
PENDING_DIR = ROOT / "data" / "pending"
PENDING_RE = re.compile(r"^data/pending/issue-(\d+)\.yml$")

COLUMNS = ["id", "title", "url", "date", "venue", "tags", "primary", "subclass", "task", "criteria",
           "object", "R", "r_evidence", "feedback", "loop", "accumulation", "rounds", "cost", "reversibility",
           "reversible_failure", "gate_heldout", "gate_rule", "reset_mode", "human_role", "eval_tasks", "eval_judge",
           "claim", "evidence", "eval_split", "baselines", "repeats", "ablation", "improver_test", "evaluator", "result",
           "limits", "reading", "confidence", "notes",
           "status", "confirmed_by", "confirmed_at"]
CONFIRM_COLS = ["status", "confirmed_by", "confirmed_at"]
# keys a contributor fills in data/pending/issue-N.yml (review_points is shown to the confirmer, not stored)
PENDING_KEYS = [c for c in COLUMNS if c != "id" and c not in CONFIRM_COLS] + ["review_points"]
REQUIRED = ["title", "url", "date", "tags", "primary", "reading"]

LABELS = {
    "title": "Title", "url": "Link", "date": "First released", "venue": "Publication status",
    "tags": "Domain tags", "primary": "Primary domain", "subclass": "Subfield", "task": "Task",
    "criteria": "Inclusion criteria",
    "object": "What is improved", "R": "Self-reference depth", "r_evidence": "Evidence for the depth",
    "feedback": "Feedback source", "loop": "Loop automation", "accumulation": "Accumulation",
    "rounds": "Improvement rounds", "cost": "Verification cost", "reversibility": "Failure reversibility",
    "reversible_failure": "Failure made reversible", "gate_heldout": "Held-out acceptance gate",
    "gate_rule": "Acceptance rule",
    "reset_mode": "Reset after a failure", "human_role": "Human role in the loop",
    "eval_tasks": "Loop evaluator: tasks", "eval_judge": "Loop evaluator: judge",
    "eval_split": "Final evaluation set", "baselines": "Baselines", "repeats": "Repeats",
    "ablation": "Ablation of the loop", "improver_test": "Improver tested", "evaluator": "Final evaluator",
    "claim": "Authors' claim", "evidence": "Evidence strength", "result": "Main result",
    "limits": "Failures and limitations", "reading": "Reading depth", "confidence": "Confidence",
    "notes": "Notes",
}
UNCLEAR = "unclear"          # not enough information to decide; the confirmer has to check
NOT_REPORTED = "not reported"
STATUS_PENDING, STATUS_CONFIRMED = "pending", "confirmed"

DOMAINS = {"0": "AI R&D itself", "1": "Engineering", "2": "Natural sciences",
           "3": "Physical and embodied systems", "4": "Social sciences"}
SUBFIELDS = {
    "0": ["Agent self-improvement", "Data and weight self-adaptation", "Automated ML research"],
    "1": ["Software engineering", "Algorithm discovery", "Chip design and systems optimization"],
    "2": ["Mathematics", "Chemistry and materials", "Biology and medicine", "Physics and earth sciences"],
    "3": ["Robot skill acquisition", "Automated reward and curriculum design", "Open-ended embodied learning"],
    "4": ["Economics and finance", "Social simulation", "Forecasting", "Deployed service agents",
          "Policy and education", "Law"],
}
LEVELS = {"R0": "External artifacts only", "R1": "Prompts, memory, skill and tool libraries",
          "R2": "Scaffold and own code", "R3": "Weights and training pipeline",
          "R4": "The improvement process itself"}
FEEDBACK = ["formal verification", "automated evaluation", "simulation", "real-world experiment",
            "human review", "learned judge", "self-evaluation", UNCLEAR]
CRITERIA = ["closed loop", "self-reference", "accumulation"]
# what people do while the loop runs (multi-valued; "none" and "unclear" stand alone); see annotation-rules.md
HUMAN_ROLES = ["none", "reset", "correction", "training signal", "approval", "output selection", "other", UNCLEAR]
HUMAN_ROLES_ALONE = ("none", UNCLEAR)
# evaluation design (multi-valued; "none" and "unclear" stand alone); see annotation-rules.md
BASELINES = ["none", "initial system", "external methods", "equal-budget baseline", UNCLEAR]
EVALUATORS = ["automated metric", "real-world measurement", "human", "learned judge", "self or same-family model",
              UNCLEAR]
# the rule that decides whether a candidate is kept (multi-valued, written in this order; "unclear" stands alone)
GATE_RULES = ["keep all", "keep the better", "pass a threshold", "human approval", UNCLEAR]
ALONE = {"human_role": HUMAN_ROLES_ALONE, "baselines": ("none", UNCLEAR), "evaluator": (UNCLEAR,),
         "gate_rule": (UNCLEAR,)}
# columns added together; a data file written before them gets them with scripts/migrate_eval_design.py
EVAL_DESIGN = ["eval_tasks", "eval_judge", "eval_split", "baselines", "repeats", "ablation", "improver_test",
               "evaluator"]
ENUMS = {
    "loop": ["human-in-the-loop", "semi-automatic", "fully automatic", UNCLEAR],
    "accumulation": ["single round", "multi-generation single lineage", "open-ended population or archive",
                     UNCLEAR],
    "cost": ["seconds to minutes", "hours", "days to weeks", "months or longer, or requires humans",
             NOT_REPORTED],
    "reversibility": ["fully reversible", "retryable at a cost", "irreversible", UNCLEAR],
    # design patterns for building feedback; see annotation-rules.md
    "reversible_failure": ["yes", "no", UNCLEAR],
    "gate_heldout": ["yes", "no", UNCLEAR],
    # how the loop gets back to a state where it can try again; see annotation-rules.md
    "reset_mode": ["no reset needed", "automatic", "human", "irreversible", NOT_REPORTED, UNCLEAR],
    # where the loop's evaluation tasks come from, and who scores them; see annotation-rules.md
    "eval_tasks": ["fixed", "harder by a fixed rule", "generated by the system", "external drift", UNCLEAR],
    "eval_judge": ["fixed", "updated by people", "updated by an independent process", "co-evolved by the loop",
                   "shares weights with the improved model", UNCLEAR],
    "evidence": ["in-task", "cross-task", "cross-task, independently verified", UNCLEAR],
    # how the headline result is evaluated after the loop; see annotation-rules.md
    "eval_split": ["same set", "held-out split", "external benchmark", NOT_REPORTED, UNCLEAR],
    "repeats": ["single run", "multiple runs with spread", "multiple runs, no spread", NOT_REPORTED, UNCLEAR],
    "ablation": ["yes", "no", UNCLEAR],
    "improver_test": ["yes", "no", UNCLEAR],
    "confidence": ["high", "medium", "low"],
}
CLAIMS = ["RSI", "self-improvement", "not claimed"]       # may be followed by a note in parentheses
READING_NEW = ["full text", "partial text", "abstract only"]
READING_LEGACY = ["abstract", "excerpt", "unread"]      # only in rows drafted before the review workflow
READ_IN_FULL = {"full text", "partial text"}
# accounts that must never be recorded as the confirmer: confirmation has to come from a person
NOT_HUMAN = re.compile(r"(\[bot\]$|^claude$|^copilot$|^codex$|^github-actions$|bot$)", re.I)
# separators accepted in multi-valued fields; "; " is canonical
SPLIT = re.compile(r"\s*[;；、]\s*")
MULTI = ("subclass", "criteria", "feedback", "human_role", "baselines", "evaluator", "gate_rule")


def load_tsv(path=DATA):
    with Path(path).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="|")
        cols = reader.fieldnames
        rows = list(reader)
    return cols, rows


def save_tsv(rows, path=DATA):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        f.write("|".join(COLUMNS) + "\n")
        for r in rows:
            f.write("|".join(r.get(c, "") for c in COLUMNS) + "\n")


def next_id(rows):
    return f"P{max((int(r['id'][1:]) for r in rows), default=0) + 1:03d}"


def parse_pending(text):
    """Parse the flat `key: value` format of data/pending/issue-N.yml.

    Lines starting with # are comments. `key: |` starts a block that runs over the
    following indented lines. No other YAML features are supported, on purpose.
    """
    out, lines, i = {}, text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_]+):[ \t]*(.*)$", line)
        if not m:
            raise ValueError(f"line {i} cannot be parsed: {line.strip()[:40]}")
        key, value = m.group(1), m.group(2).strip()
        if key in out:
            raise ValueError(f"field {key} appears twice")
        if value == "|":
            block = []
            while i < len(lines) and (not lines[i].strip() or lines[i][:1] in " \t"):
                block.append(lines[i])
                i += 1
            indent = min((len(b) - len(b.lstrip()) for b in block if b.strip()), default=0)
            value = "\n".join(b[indent:] for b in block).strip()
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        out[key] = value
    return out


def dump_pending(row):
    """Write a row in the format parse_pending reads. Only known keys are written."""
    lines = []
    for key in PENDING_KEYS[:-1]:
        lines.append(f"{key}: {' '.join((row.get(key) or '').split())}")
    points = (row.get("review_points") or "").strip()
    if points:
        lines += ["review_points: |"] + [f"  {ln}".rstrip() for ln in points.splitlines()]
    else:
        lines.append("review_points:")
    return "\n".join(lines) + "\n"


def arxiv_id(url):
    """The arXiv identifier in a link (without version), or '' if it is not an arXiv link."""
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url or "")
    return m.group(1) if m else ""


def canonical_url(url):
    """arXiv links are stored as the abstract page without a version; other links are kept as given."""
    url = (url or "").strip()
    return f"https://arxiv.org/abs/{arxiv_id(url)}" if arxiv_id(url) else url


def split_multi(value):
    return [x for x in SPLIT.split(value or "") if x]


def default_primary(tags):
    """The primary domain the domain tags settle, or '' when the annotator has to choose one.

    A paper tagged 0 has primary 0; a paper with a single tag has that tag. Several tags without 0
    need a decision: the domain the experiments mainly serve.
    """
    t = [x for x in (tags or "").split(";") if x]
    if "0" in t:
        return "0"
    return t[0] if len(t) == 1 else ""


def normalise(row):
    """Canonical separators for multi-valued fields; trims everything else.

    An empty primary domain is filled in when the domain tags settle it (see default_primary).
    """
    r = {k: (v or "").strip() for k, v in row.items()}
    if r.get("tags"):
        r["tags"] = ";".join(sorted(set(re.findall(r"[0-4]", r["tags"]))))
    if not r.get("primary"):
        r["primary"] = default_primary(r.get("tags", ""))
    for key in MULTI:
        if r.get(key):
            r[key] = "; ".join(split_multi(r[key]))
    if r.get("gate_rule"):
        order = {v: i for i, v in enumerate(GATE_RULES)}
        r["gate_rule"] = "; ".join(sorted(split_multi(r["gate_rule"]), key=lambda x: order.get(x, len(order))))
    return r


def validate(r, where, legacy_ok=False):
    """Return a list of problems with one row (already normalised)."""
    e = []
    for key in REQUIRED:
        if not r.get(key):
            hint = ""
            if key == "primary" and r.get("tags"):
                settled = default_primary(r["tags"])
                hint = (f"; with the tags {r['tags']} it must be {settled}" if settled else
                        f"; the tags {r['tags']} do not settle it, so give the domain the experiments mainly "
                        "serve (one of the tags)")
            e.append(f"{where}: required field {LABELS[key]} ({key}) is empty{hint}")
    for key, v in r.items():
        if key != "review_points" and v and ("|" in v or "\n" in v):
            e.append(f"{where}: {key} must not contain '|' or a line break")
    if r.get("url") and not re.match(r"https?://\S+$", r["url"]):
        e.append(f"{where}: url is not a valid link")
    if r.get("date") and not re.fullmatch(r"\d{4}(-\d{2})?", r["date"]):
        e.append(f"{where}: date must be YYYY-MM")
    if r.get("tags") and not re.fullmatch(r"[0-4](;[0-4])*", r["tags"]):
        e.append(f"{where}: tags must be digits 0-4 separated by ;")
    e.extend(validate_primary(r, where))
    if r.get("R") and not re.match(rf"(R[0-4]|{UNCLEAR})", r["R"]):
        e.append(f"{where}: R must start with R0-R4, or be '{UNCLEAR}'")
    for key, allowed in (("feedback", FEEDBACK), ("criteria", CRITERIA), ("human_role", HUMAN_ROLES),
                         ("baselines", BASELINES), ("evaluator", EVALUATORS), ("gate_rule", GATE_RULES)):
        for item in split_multi(r.get(key, "")):
            if item not in allowed:
                e.append(f"{where}: unknown {LABELS[key].lower()} '{item}'; allowed: {', '.join(allowed)}")
    for key, alone in ALONE.items():
        items = split_multi(r.get(key, ""))
        for item in alone:
            if item in items and len(items) > 1:
                e.append(f"{where}: {key} '{item}' cannot be combined with other values")
    rules = [x for x in split_multi(r.get("gate_rule", "")) if x in GATE_RULES]
    if rules != sorted(rules, key=GATE_RULES.index) or len(set(rules)) < len(rules):
        e.append(f"{where}: gate_rule values must appear once each, in the order {'; '.join(GATE_RULES[:-1])}")
    e.extend(validate_reset_role(r, where))
    for key, allowed in ENUMS.items():
        if r.get(key) and r[key] not in allowed:
            e.append(f"{where}: {LABELS[key]} ({key}) = '{r[key]}' is not one of: {' / '.join(allowed)}")
    if r.get("claim") and not any(r["claim"] == c or r["claim"].startswith(c + " (") for c in CLAIMS):
        e.append(f"{where}: claim must be one of {', '.join(CLAIMS)}, optionally followed by a note in parentheses")
    readings = READING_NEW + (READING_LEGACY if legacy_ok else [])
    if r.get("reading") and r["reading"] not in readings:
        e.append(f"{where}: reading must be one of: {', '.join(READING_NEW)}")
    return e


def validate_reset_role(r, where):
    """'reset' is a role exactly when reset_mode is 'human'."""
    roles = split_multi(r.get("human_role", ""))
    e = []
    if r.get("reset_mode") == "human" and roles and "reset" not in roles and UNCLEAR not in roles:
        e.append(f"{where}: reset_mode is 'human', so human_role must include 'reset'")
    if "reset" in roles and r.get("reset_mode") and r["reset_mode"] not in ("human", UNCLEAR):
        e.append(f"{where}: human_role includes 'reset' only when reset_mode is 'human' (occasional human resets "
                 f"of a self-resetting system go in notes); reset_mode is '{r['reset_mode']}'")
    return e


def validate_primary(r, where):
    """The primary domain is one of the domain tags, and 0 whenever the paper is tagged 0."""
    p, tags = r.get("primary", ""), [t for t in r.get("tags", "").split(";") if t]
    if not p:
        return []
    if not re.fullmatch(r"[0-4]", p):
        return [f"{where}: primary must be a single domain digit 0-4"]
    if tags and p not in tags:
        return [f"{where}: primary {p} is not one of the domain tags ({r['tags']})"]
    if "0" in tags and p != "0":
        return [f"{where}: the paper is tagged 0, so primary must be 0 (the other tags only record "
                "where it was evaluated)"]
    return []


def validate_confirmation(r, where):
    e = []
    by, at = r.get("confirmed_by", ""), r.get("confirmed_at", "")
    if r.get("status") == STATUS_CONFIRMED:
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", by) or NOT_HUMAN.search(by):
            e.append(f"{where}: a confirmed row needs confirmed_by to be a human GitHub login")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", at):
            e.append(f"{where}: a confirmed row needs confirmed_at as YYYY-MM-DD")
        if r.get("reading") not in READ_IN_FULL:
            e.append(f"{where}: a confirmed paper must have been read in full or in part (reading)")
    elif r.get("status") == STATUS_PENDING:
        if by or at:
            e.append(f"{where}: a pending row must not have confirmed_by or confirmed_at")
    else:
        e.append(f"{where}: status must be '{STATUS_PENDING}' or '{STATUS_CONFIRMED}'")
    return e


def render_review(r, errors=(), source=""):
    """Markdown shown to the confirmer on the issue page."""
    def v(key):
        return r.get(key) or "—"
    tags = "; ".join(f"{t} {DOMAINS[t]}" for t in r.get("tags", "").split(";") if t in DOMAINS) or "—"
    primary = f"{r['primary']} {DOMAINS[r['primary']]}" if r.get("primary") in DOMAINS else v("primary")
    link = f"[{r.get('title', '')}]({r['url']})" if r.get("url") else r.get("title", "")
    lines = [f"### Annotation awaiting confirmation: {link}", ""]
    if source:
        lines += [source, ""]
    lines += ["| Field | Value |", "| --- | --- |",
              f"| First released / publication status | {v('date')} / {v('venue')} |",
              f"| Domain tags | {tags} |", f"| Primary domain | {primary} |"]
    for key in ["subclass", "task", "criteria", "object", "R", "r_evidence", "feedback", "loop",
                "accumulation", "rounds", "cost", "reversibility", "reversible_failure", "gate_heldout", "gate_rule",
                "reset_mode", "human_role", "eval_tasks", "eval_judge", "claim", "evidence", "eval_split", "baselines",
                "repeats", "ablation", "improver_test", "evaluator", "result", "limits", "reading", "confidence", "notes"]:
        lines.append(f"| {LABELS[key]} | {v(key)} |")
    lines += ["", "#### Points for you to check", "",
              r.get("review_points") or "The annotator listed no points to check."]
    if errors:
        lines += ["", "#### ⚠️ Format problems (fix before confirming)", ""] + [f"- {x}" for x in errors]
    return "\n".join(lines)
