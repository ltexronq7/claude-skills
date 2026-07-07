#!/usr/bin/env python3
"""session_miner.py — mine a session transcript for Fable Playbook candidates.

Deterministic, regex-based classification of a transcript/markdown export into the four
playbook pillars (Raj @askrajgpt's framework: Reasoning / Workflows / Prompts / Deliverables):

  reasoning     verification language ("verified against", "double-check", "cross-reference")
                and explicit confidence statements ("confidence: high", "low confidence")
  workflows     runs of 3+ consecutive numbered steps
  prompts       "You are …" openers, fenced blocks tagged prompt/system, prompt-titled headings
  deliverables  long fenced code blocks (>= 8 lines), markdown tables, placeholder templates

The miner NOMINATES candidates with line numbers and trigger signals; a human curates which
become playbook entries (When / Pattern / Example). Never bulk-append miner output.

NO LLM CALLS. Stdlib only.

Usage:
    python session_miner.py --input transcript.md
    python session_miner.py --sample
    python session_miner.py --input transcript.md --pillar reasoning --output-format json
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

PILLAR_FILES = {
    "reasoning": "01_reasoning.md",
    "workflows": "02_workflows.md",
    "prompts": "03_prompts.md",
    "deliverables": "04_deliverables.md",
}

RE_VERIFY = re.compile(
    r"\b(verif(?:y|ied|ying)|double-?check(?:ed)?|cross-?(?:check|referenc)\w*|"
    r"confirm(?:ed)? (?:against|by|via|in)|let me check|reproduc(?:e|ed) locally)\b",
    re.IGNORECASE,
)
RE_CONFIDENCE = re.compile(
    r"\bconfidence\s*[:=]?\s*(high|moderate|medium|low|unknown)\b|"
    r"\b(high|moderate|medium|low)\s+confidence\b",
    re.IGNORECASE,
)
RE_NUMBERED = re.compile(r"^\s*\d+[.)]\s+\S")
RE_PROMPT_OPENER = re.compile(r"^\s*(?:>\s*)?[\"']?You are\b")
RE_PROMPT_HEADING = re.compile(r"^#{1,6}\s.*\bprompt\b", re.IGNORECASE)
RE_FENCE = re.compile(r"^\s*```(\S*)\s*$")
RE_TABLE_ROW = re.compile(r"^\s*\|.+\|\s*$")
RE_PLACEHOLDER = re.compile(r"\{\{[^}]+\}\}|\[[A-Z][A-Z0-9_ -]{2,}\]")

MIN_FENCE_LINES = 8
MIN_WORKFLOW_STEPS = 3


def _excerpt(line: str, width: int = 96) -> str:
    line = line.strip()
    return line if len(line) <= width else line[: width - 1] + "…"


def _candidate(pillar: str, line_no: int, signal: str, excerpt: str) -> Dict[str, Any]:
    return {
        "pillar": pillar,
        "line": line_no,
        "signal": signal,
        "excerpt": _excerpt(excerpt),
        "suggested_file": PILLAR_FILES[pillar],
    }


def mine(text: str) -> List[Dict[str, Any]]:
    lines = text.splitlines()
    candidates: List[Dict[str, Any]] = []

    # --- fenced blocks first, so their interiors are excluded from line-level scans ---
    in_fence = False
    fence_lang = ""
    fence_start = 0
    fenced_lines: set = set()
    for i, line in enumerate(lines, 1):
        m = RE_FENCE.match(line)
        if m and not in_fence:
            in_fence, fence_lang, fence_start = True, m.group(1).lower(), i
        elif m and in_fence:
            in_fence = False
            body_len = i - fence_start - 1
            fenced_lines.update(range(fence_start, i + 1))
            first_body = lines[fence_start] if fence_start < len(lines) else ""
            if fence_lang in ("prompt", "system"):
                candidates.append(_candidate(
                    "prompts", fence_start, f"fenced block tagged '{fence_lang}'", first_body))
            elif body_len >= MIN_FENCE_LINES:
                lang = fence_lang or "untagged"
                candidates.append(_candidate(
                    "deliverables", fence_start,
                    f"code fence ({lang}, {body_len} lines)", first_body))

    # --- line-level scans outside fences ---
    step_run_start = 0
    step_count = 0
    table_run_start = 0
    table_count = 0

    def flush_steps() -> None:
        nonlocal step_run_start, step_count
        if step_count >= MIN_WORKFLOW_STEPS:
            candidates.append(_candidate(
                "workflows", step_run_start,
                f"{step_count} consecutive numbered steps", lines[step_run_start - 1]))
        step_run_start, step_count = 0, 0

    def flush_table() -> None:
        nonlocal table_run_start, table_count
        if table_count >= 3:  # header + separator + >=1 data row
            candidates.append(_candidate(
                "deliverables", table_run_start,
                f"markdown table ({table_count} rows)", lines[table_run_start - 1]))
        table_run_start, table_count = 0, 0

    for i, line in enumerate(lines, 1):
        if i in fenced_lines:
            flush_steps()
            flush_table()
            continue

        if RE_NUMBERED.match(line):
            if step_count == 0:
                step_run_start = i
            step_count += 1
        elif line.strip():
            flush_steps()

        if RE_TABLE_ROW.match(line):
            if table_count == 0:
                table_run_start = i
            table_count += 1
        else:
            flush_table()

        if RE_VERIFY.search(line):
            candidates.append(_candidate("reasoning", i, "verification language", line))
        if RE_CONFIDENCE.search(line):
            candidates.append(_candidate("reasoning", i, "explicit confidence statement", line))
        if RE_PROMPT_OPENER.match(line):
            candidates.append(_candidate("prompts", i, "'You are …' opener", line))
        if RE_PROMPT_HEADING.match(line):
            candidates.append(_candidate("prompts", i, "prompt-titled heading", line))
        if RE_PLACEHOLDER.search(line):
            candidates.append(_candidate("deliverables", i, "placeholder template tokens", line))

    flush_steps()
    flush_table()
    candidates.sort(key=lambda c: (c["line"], c["pillar"]))
    return candidates


def render_human(candidates: List[Dict[str, Any]], source: str) -> str:
    out: List[str] = []
    out.append(f"Fable Playbook — session miner ({source})")
    out.append("=" * 68)
    if not candidates:
        out.append("  No candidates found. Either the session was thin, or it's prose "
                    "without verification/steps/prompts/templates worth capturing.")
        return "\n".join(out)
    by_pillar: Dict[str, List[Dict[str, Any]]] = {}
    for c in candidates:
        by_pillar.setdefault(c["pillar"], []).append(c)
    for pillar in ("reasoning", "workflows", "prompts", "deliverables"):
        items = by_pillar.get(pillar, [])
        if not items:
            continue
        out.append("")
        out.append(f"  {pillar.upper()} — {len(items)} candidate(s) → {PILLAR_FILES[pillar]}")
        for c in items:
            out.append(f"    L{c['line']:>4}  [{c['signal']}]")
            out.append(f"           {c['excerpt']}")
    out.append("")
    out.append(f"  Total: {len(candidates)} candidates across "
               f"{len(by_pillar)} pillar(s).")
    out.append("  Next: curate the keepers into When/Pattern/Example entries in the files "
               "above, then run playbook_linter.py. The miner nominates; you curate.")
    return "\n".join(out)


SAMPLE_TRANSCRIPT = """# Session: add retry logic to the ingest job

Let me check the current failure mode before proposing anything — I verified against the
production log that the 500s cluster at the top of the hour.

Plan:
1. Reproduce the failure locally with a forced 500.
2. Add exponential backoff (3 attempts) around fetch_data().
3. Run the test suite and confirm the retry shows in the log.
4. Summarize the change with a decision record.

Prompt used for the sub-task:

```prompt
You are a careful backend engineer. Goal: add retry with backoff to fetch_data().
Constraints: no new dependencies; public signature unchanged.
Done when: tests pass and a forced 500 retries 3 times in the log.
```

Result was cross-checked by re-running the suite twice. Confidence: high.

| Attempt | Delay | Outcome |
|---|---|---|
| 1 | 0s | 500 |
| 2 | 2s | 500 |
| 3 | 4s | 200 |

```python
def fetch_with_retry(url, attempts=3, base_delay=2):
    for n in range(attempts):
        response = fetch(url)
        if response.ok:
            return response
        if n < attempts - 1:
            sleep(base_delay * (2 ** n))
    raise IngestError(url)
    # deliberate: surface the final failure, never swallow it
```

Report template: [SERVICE NAME] retry rollout — owner {{owner}}, revisit-if {{condition}}.
"""


def main(argv: List[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", help="Transcript / markdown export to mine")
    p.add_argument("--pillar", choices=sorted(PILLAR_FILES),
                   help="Only report candidates for one pillar")
    p.add_argument("--sample", action="store_true", help="Mine the embedded sample transcript")
    p.add_argument("--output-format", choices=["human", "json"], default="human")
    args = p.parse_args(argv)

    if args.sample:
        text, source = SAMPLE_TRANSCRIPT, "embedded sample"
    elif args.input:
        path = Path(args.input)
        if not path.is_file():
            print(f"error: no such file: {path}", file=sys.stderr)
            return 2
        text, source = path.read_text(encoding="utf-8", errors="replace"), str(path)
    else:
        p.print_help()
        print("\nerror: provide --input FILE or --sample", file=sys.stderr)
        return 2

    candidates = mine(text)
    if args.pillar:
        candidates = [c for c in candidates if c["pillar"] == args.pillar]

    if args.output_format == "json":
        print(json.dumps({"source": source, "count": len(candidates),
                          "candidates": candidates}, indent=2))
    else:
        print(render_human(candidates, source))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
