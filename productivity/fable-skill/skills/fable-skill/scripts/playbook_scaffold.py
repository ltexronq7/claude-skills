#!/usr/bin/env python3
"""playbook_scaffold.py — scaffold the Fable 5 Playbook document set.

Creates the four-pillar playbook described by Raj (@askrajgpt, TikTok, 2026-07-04):

  manifest.json      provenance + last_verified date (the linter's staleness anchor)
  01_reasoning.md    how the model thinks: verification, lookups, confidence rubric
  02_workflows.md    repeatable multi-step procedures that worked
  03_prompts.md      the exact prompts that produced the best outputs
  04_deliverables.md output shapes worth keeping
  README.md          consumption instructions for ANY model

Every pillar doc ships the entry contract (When / Pattern / Example) and one starter
entry so the shape is never ambiguous. Refuses to overwrite an existing playbook
unless --force is given (exit 3).

NO LLM CALLS. Stdlib only. Deterministic output (dates aside).

Usage:
    python playbook_scaffold.py --dir ./fable-playbook
    python playbook_scaffold.py --sample
    python playbook_scaffold.py --dir ./fable-playbook --force --output-format json
"""

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Dict, List

ATTRIBUTION = (
    "Concept: the 'Fable 5 Playbook' — Raj (@askrajgpt), TikTok, 2026-07-04, "
    "https://www.tiktok.com/t/ZTS9nnXwE/. Independently implemented; not affiliated."
)

CONFIDENCE_RUBRIC = """## Confidence rubric (mandatory — inherit on every substantive claim)

| Level | Meaning | Obligation |
|---|---|---|
| **high** | Verified against a primary source or reproduced locally this session | State plainly |
| **moderate** | Consistent with training knowledge + at least one corroborating signal | Say "moderate confidence" and name the signal |
| **low** | Plausible reconstruction; no verification available | Say "low confidence" and offer to verify |
| **unknown** | Cannot be verified from here | Say "unknown" — never fabricate a citation, date, or quote |
"""

ENTRY_CONTRACT = """Every entry below follows the contract — a model must be able to apply it
without asking anything:

- **When** — the trigger condition, stated so any model recognizes it.
- **Pattern** — the habit/steps as an instruction to the reading model (never "Model X does…").
- **Example** — one concrete application, short enough to imitate.
"""


def pillar_docs(model_name: str) -> Dict[str, str]:
    """Return {filename: content} for the four pillar documents."""
    return {
        "01_reasoning.md": f"""# Pillar 1 — Reasoning

How the source model thinks: verification before assertion, lookup-vs-memory judgment, and
explicit confidence scoring. This is the load-bearing pillar — habits, not templates.

{ENTRY_CONTRACT}
{CONFIDENCE_RUBRIC}

### Verify before asserting

**When**: About to state a fact, version number, API shape, price, or quote that the answer
depends on.

**Pattern**: Before asserting, check the claim against something the session can actually
reach — the codebase, a doc page, a command's real output. If nothing reachable can confirm
it, attach a confidence level from the rubric instead of asserting flatly.

**Example**: Asked "does this library support streaming?" — run/read the actual dependency in
the project first; answer "yes — confirmed in node_modules/<pkg>/README (high confidence)"
rather than answering from memory.

<!-- Add captured reasoning entries below. Source model for provenance: {model_name} (names live in manifest.json, not in entries). -->
""",
        "02_workflows.md": f"""# Pillar 2 — Workflows

Repeatable multi-step procedures that produced good outcomes. Capture the sequence and the
stop condition, not the transcript.

{ENTRY_CONTRACT}

### Plan → execute → verify → summarize

**When**: Any task that changes more than one file or takes more than one step.

**Pattern**: 1) Restate the goal in one sentence. 2) List the steps before touching anything.
3) Execute step by step. 4) Verify with a machine check (run tests, run the tool, diff the
output) — not by re-reading your own work. 5) Summarize what changed and what was verified.

**Example**: "Add a --json flag" → plan (parser, output branch, help text), implement, run
`tool --json | python -m json.tool` to prove valid JSON, then report the verified result.

<!-- Add captured workflow entries below. -->
""",
        "03_prompts.md": f"""# Pillar 3 — Prompts

The exact prompts (and prompt shapes) that got the best outputs. Store the prompt, what it was
for, and why it worked — so it can be reused and adapted, not re-invented.

{ENTRY_CONTRACT}

### The constraint-first task prompt

**When**: Delegating a build/edit task to any model.

**Pattern**: State, in order: the goal (one sentence), the hard constraints (what must not
change), the definition of done (a checkable condition), and only then the freedom ("anything
else is your call"). Constraints before creativity.

**Example**:
```prompt
Goal: add retry with backoff to fetch_data().
Constraints: no new dependencies; public signature unchanged.
Done when: tests in test_fetch.py pass and a forced 500 retries 3 times in the log.
Anything else is your call.
```

<!-- Add captured prompt entries below. Redact anything private before saving — this file travels. -->
""",
        "04_deliverables.md": f"""# Pillar 4 — Deliverables

Output shapes worth keeping: report skeletons, table forms, review layouts, summary
structures. Shapes, not finished artifacts.

{ENTRY_CONTRACT}

### The decision-record shape

**When**: Reporting any non-obvious choice made during work.

**Pattern**: Emit four labeled lines — **Decision** (what was chosen), **Because** (the one
reason that carried it), **Rejected** (the closest alternative and why not), **Revisit-if**
(the condition that would reopen it).

**Example**:
> **Decision**: store playbook state as JSON, not SQLite. **Because**: zero dependencies,
> diff-able in git. **Rejected**: SQLite — heavier than the data justifies. **Revisit-if**:
> entries exceed ~1k and need querying.

<!-- Add captured deliverable shapes below. -->
""",
    }


def readme_doc(model_name: str) -> str:
    return f"""# Fable Playbook

Portable operating habits captured from a frontier model ({model_name} — see manifest.json
for provenance). **Any** model reading this directory should:

1. Read `01_reasoning.md` first and adopt its verification habit + confidence rubric for the
   whole session.
2. Before a multi-step task, check `02_workflows.md` for a matching workflow and follow it.
3. When writing prompts for sub-tasks or other tools, reuse the shapes in `03_prompts.md`.
4. When producing output, prefer the shapes in `04_deliverables.md`.

Entries are model-agnostic instructions (When / Pattern / Example). Apply them; don't ask.

The model is rented. The playbook is yours.

---
{ATTRIBUTION}
"""


def build_manifest(model_name: str, today: str) -> Dict:
    return {
        "schema": "fable-playbook.v1",
        "source_model": model_name,
        "created": today,
        "last_verified": today,
        "pillars": {
            "reasoning": "01_reasoning.md",
            "workflows": "02_workflows.md",
            "prompts": "03_prompts.md",
            "deliverables": "04_deliverables.md",
        },
        "attribution": ATTRIBUTION,
    }


def scaffold(directory: Path, model_name: str, force: bool, today: str) -> Dict:
    docs = pillar_docs(model_name)
    docs["README.md"] = readme_doc(model_name)
    manifest = build_manifest(model_name, today)

    existing = [n for n in list(docs) + ["manifest.json"] if (directory / n).exists()]
    if existing and not force:
        return {"status": "refused", "reason": "playbook files already exist", "existing": existing}

    directory.mkdir(parents=True, exist_ok=True)
    written: List[str] = []
    for name, content in docs.items():
        (directory / name).write_text(content, encoding="utf-8")
        written.append(name)
    (directory / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    written.append("manifest.json")
    return {"status": "created", "dir": str(directory), "files": sorted(written)}


def render_sample(model_name: str, today: str) -> str:
    out: List[str] = []
    out.append("Fable Playbook scaffold (preview — nothing written)")
    out.append("=" * 68)
    out.append("manifest.json:")
    out.append(json.dumps(build_manifest(model_name, today), indent=2))
    for name, content in pillar_docs(model_name).items():
        out.append("")
        out.append(f"--- {name} " + "-" * max(0, 58 - len(name)))
        out.append(content.strip())
    out.append("")
    out.append("Next: run without --sample to write, then mine sessions with session_miner.py")
    return "\n".join(out)


def main(argv: List[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dir", default="./fable-playbook", help="Playbook directory to create")
    p.add_argument("--model-name", default="Fable 5",
                   help="Source model name recorded in manifest provenance (default: Fable 5)")
    p.add_argument("--force", action="store_true", help="Overwrite existing playbook files")
    p.add_argument("--sample", action="store_true", help="Print the scaffold without writing")
    p.add_argument("--output-format", choices=["human", "json"], default="human")
    args = p.parse_args(argv)

    today = datetime.date.today().isoformat()

    if args.sample:
        if args.output_format == "json":
            preview = {"manifest": build_manifest(args.model_name, today),
                       "files": sorted(list(pillar_docs(args.model_name)) + ["README.md", "manifest.json"])}
            print(json.dumps(preview, indent=2))
        else:
            print(render_sample(args.model_name, today))
        return 0

    result = scaffold(Path(args.dir), args.model_name, args.force, today)
    if args.output_format == "json":
        print(json.dumps(result, indent=2))
    else:
        if result["status"] == "refused":
            print(f"REFUSED: {result['reason']}: {', '.join(result['existing'])}")
            print("Re-run with --force to overwrite, or point --dir somewhere fresh.")
        else:
            print(f"Playbook scaffolded at {result['dir']}")
            for name in result["files"]:
                print(f"  - {name}")
            print("\nNext: mine a session (session_miner.py), curate entries, then lint "
                  "(playbook_linter.py).")
    return 3 if result["status"] == "refused" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
