#!/usr/bin/env python3
"""playbook_linter.py — lint a Fable Playbook for portability before it travels.

A playbook is meant to be pasted into other models and other vendors' tools. This linter
checks the properties that make that safe and effective:

  F1 structure        all four pillar files + manifest.json present
  F2 model-agnostic   entries must instruct ANY model — flags first-person model identity
                      ("I am <Model>", "as <Model>, I") and hardcoded model/version ids
                      inside pillar entries (model names belong in manifest provenance)
  F3 entry contract   every '### ' entry carries **When**, **Pattern** (or **Steps**),
                      and **Example**
  F4 confidence       01_reasoning.md must contain the 4-level rubric
                      (high / moderate / low / unknown)
  F5 secrets          API keys, tokens, private keys, credential assignments
  F6 staleness        manifest last_verified older than --max-age-days (default 90)

Exit codes: 0 = clean (warnings allowed unless --strict), 1 = hard findings
(F1/F4 failures, or any warning under --strict), 2 = secrets found (F5).

NO LLM CALLS. Stdlib only.

Usage:
    python playbook_linter.py --playbook ./fable-playbook
    python playbook_linter.py --sample
    python playbook_linter.py --playbook ./fable-playbook --strict --output-format json
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

PILLAR_FILES = ["01_reasoning.md", "02_workflows.md", "03_prompts.md", "04_deliverables.md"]
MANIFEST = "manifest.json"

RE_IDENTITY = re.compile(
    r"\bI am (?:Fable|Claude|GPT|Gemini|Codex)\b|\bas (?:Fable|Claude|GPT|Gemini),? I\b",
    re.IGNORECASE,
)
RE_MODEL_ID = re.compile(
    r"\bclaude-[a-z0-9][a-z0-9.\-]+\b|\bgpt-[45][a-z0-9.\-]*\b|\bgemini-[0-9][a-z0-9.\-]+\b",
    re.IGNORECASE,
)
RE_ENTRY = re.compile(r"^###\s+(.+)$", re.MULTILINE)
RE_CONF_LEVELS = ("high", "moderate", "low", "unknown")

SECRET_PATTERNS = [
    ("openai/anthropic-style key", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("credential assignment", re.compile(
        r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
    ("bearer header", re.compile(r"(?i)authorization:\s*bearer\s+[A-Za-z0-9._\-]{16,}")),
]


def _finding(rule: str, severity: str, location: str, message: str) -> Dict[str, str]:
    return {"rule": rule, "severity": severity, "location": location, "message": message}


def lint_docs(docs: Dict[str, str], manifest: Any, max_age_days: int,
              today: datetime.date) -> List[Dict[str, str]]:
    """Lint in-memory playbook docs {filename: text} + parsed manifest (or None)."""
    findings: List[Dict[str, str]] = []

    # F1 structure
    for name in PILLAR_FILES:
        if name not in docs:
            findings.append(_finding("F1-structure", "fail", name, "pillar file missing"))
    if manifest is None:
        findings.append(_finding("F1-structure", "fail", MANIFEST,
                                 "manifest missing or unparseable"))

    for name in PILLAR_FILES:
        text = docs.get(name)
        if text is None:
            continue

        # F2 model-agnostic wording
        for i, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("<!--"):
                continue  # provenance comments are allowed to name the source model
            if RE_IDENTITY.search(line):
                findings.append(_finding(
                    "F2-model-agnostic", "warn", f"{name}:{i}",
                    "first-person model identity — rewrite as an instruction to any model"))
            if RE_MODEL_ID.search(line):
                findings.append(_finding(
                    "F2-model-agnostic", "warn", f"{name}:{i}",
                    "hardcoded model/version id — provenance belongs in manifest.json"))

        # F3 entry contract
        entries = list(RE_ENTRY.finditer(text))
        for j, m in enumerate(entries):
            body = text[m.end(): entries[j + 1].start() if j + 1 < len(entries) else len(text)]
            missing = [f for f in ("**When**", "**Example**") if f not in body]
            if "**Pattern**" not in body and "**Steps**" not in body:
                missing.append("**Pattern**/**Steps**")
            if missing:
                findings.append(_finding(
                    "F3-entry-contract", "warn", f"{name} › {m.group(1).strip()}",
                    f"entry missing {', '.join(missing)}"))

    # F4 confidence rubric
    reasoning = docs.get("01_reasoning.md", "")
    lowered = reasoning.lower()
    if not ("confidence" in lowered and all(level in lowered for level in RE_CONF_LEVELS)):
        findings.append(_finding(
            "F4-confidence-rubric", "fail", "01_reasoning.md",
            "confidence rubric (high/moderate/low/unknown) missing — the Reasoning pillar "
            "is decoration without it"))

    # F5 secrets (all docs, including manifest text)
    scan_targets = dict(docs)
    if manifest is not None:
        scan_targets[MANIFEST] = json.dumps(manifest)
    for name, text in scan_targets.items():
        for label, pattern in SECRET_PATTERNS:
            for i, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    findings.append(_finding(
                        "F5-secrets", "block", f"{name}:{i}",
                        f"possible {label} — a playbook travels; it must be clean"))

    # F6 staleness
    if isinstance(manifest, dict):
        raw = manifest.get("last_verified")
        try:
            verified = datetime.date.fromisoformat(str(raw))
            age = (today - verified).days
            if age > max_age_days:
                findings.append(_finding(
                    "F6-staleness", "warn", MANIFEST,
                    f"last_verified {raw} is {age} days old (max {max_age_days}) — "
                    "habits drift; re-verify against a live session"))
        except (TypeError, ValueError):
            findings.append(_finding("F6-staleness", "warn", MANIFEST,
                                     "last_verified missing or not ISO YYYY-MM-DD"))

    return findings


def load_playbook(directory: Path) -> (Dict[str, str], Any):
    docs: Dict[str, str] = {}
    for name in PILLAR_FILES:
        path = directory / name
        if path.is_file():
            docs[name] = path.read_text(encoding="utf-8", errors="replace")
    manifest = None
    mpath = directory / MANIFEST
    if mpath.is_file():
        try:
            manifest = json.loads(mpath.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            manifest = None
    return docs, manifest


def verdict(findings: List[Dict[str, str]], strict: bool) -> (str, int):
    if any(f["severity"] == "block" for f in findings):
        return "BLOCKED-SECRETS", 2
    if any(f["severity"] == "fail" for f in findings):
        return "FAIL", 1
    if findings:
        return ("FAIL-STRICT", 1) if strict else ("PASS-WITH-WARNINGS", 0)
    return "PASS", 0


def render_human(findings: List[Dict[str, str]], label: str, code_verdict: str) -> str:
    out: List[str] = []
    out.append(f"Fable Playbook linter — {label}")
    out.append("=" * 68)
    if not findings:
        out.append("  No findings. Playbook is portable.")
    for f in findings:
        out.append(f"  [{f['severity'].upper():5}] {f['rule']:20} {f['location']}")
        out.append(f"          {f['message']}")
    out.append("")
    out.append(f"  VERDICT: {code_verdict}")
    return "\n".join(out)


def sample_playbook(today: datetime.date) -> (Dict[str, str], Dict):
    """A minimal compliant playbook used by --sample."""
    contract_entry = (
        "\n### Sample entry\n\n**When**: sample trigger.\n\n**Pattern**: sample instruction "
        "any model can follow.\n\n**Example**: sample application.\n"
    )
    rubric = ("\n## Confidence rubric\n\nhigh — verified. moderate — corroborated. "
              "low — plausible. unknown — say so, never fabricate.\n")
    docs = {
        "01_reasoning.md": "# Reasoning" + rubric + contract_entry,
        "02_workflows.md": "# Workflows\n" + contract_entry,
        "03_prompts.md": "# Prompts\n" + contract_entry,
        "04_deliverables.md": "# Deliverables\n" + contract_entry,
    }
    manifest = {"schema": "fable-playbook.v1", "last_verified": today.isoformat()}
    return docs, manifest


def main(argv: List[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--playbook", help="Playbook directory to lint")
    p.add_argument("--max-age-days", type=int, default=90,
                   help="F6: max days since last_verified (default 90)")
    p.add_argument("--strict", action="store_true", help="Warnings also exit 1")
    p.add_argument("--sample", action="store_true", help="Lint an embedded compliant sample")
    p.add_argument("--output-format", choices=["human", "json"], default="human")
    args = p.parse_args(argv)

    today = datetime.date.today()

    if args.sample:
        docs, manifest = sample_playbook(today)
        label = "embedded sample"
    elif args.playbook:
        directory = Path(args.playbook)
        if not directory.is_dir():
            print(f"error: no such directory: {directory}", file=sys.stderr)
            return 1
        docs, manifest = load_playbook(directory)
        label = str(directory)
    else:
        p.print_help()
        print("\nerror: provide --playbook DIR or --sample", file=sys.stderr)
        return 1

    findings = lint_docs(docs, manifest, args.max_age_days, today)
    code_verdict, exit_code = verdict(findings, args.strict)

    if args.output_format == "json":
        print(json.dumps({"target": label, "verdict": code_verdict,
                          "findings": findings}, indent=2))
    else:
        print(render_human(findings, label, code_verdict))
    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
