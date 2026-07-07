---
name: "cs-fable-extract"
description: "/cs:fable-extract — mine the current session (or a transcript file) for Fable Playbook candidates: verification/confidence language → Reasoning, numbered step runs → Workflows, 'You are…'/prompt fences → Prompts, long fences/tables/templates → Deliverables. Nominates with line numbers and signals; you curate."
---

# /cs:fable-extract — Mine a Session for Playbook Candidates

**Command:** `/cs:fable-extract [transcript.md]`

The extraction half of `/cs:fable`, for the moment right after a strong session: "that went
well — what here is worth keeping?"

## What It Does

1. If given a file, runs the deterministic miner on it. If not, the agent first writes the
   current session's notable moments to a scratch transcript, then mines that.

```bash
python skills/fable-skill/scripts/session_miner.py --input transcript.md
python skills/fable-skill/scripts/session_miner.py --input transcript.md --pillar reasoning
python skills/fable-skill/scripts/session_miner.py --sample   # see the detectors in action
```

2. Presents candidates grouped by pillar — each with line number, trigger signal, excerpt,
   and suggested pillar file (`01_reasoning.md` … `04_deliverables.md`).

3. Walks the curation forcing questions (see `/cs:fable`) **one candidate at a time**, and
   drafts a **When / Pattern / Example** entry for each keeper.

4. Appends accepted entries to the pillar docs, then runs the linter:

```bash
python skills/fable-skill/scripts/playbook_linter.py --playbook ./fable-playbook
```

## Detectors (deterministic, stdlib)

| Signal | Pillar |
|---|---|
| Verification language ("verified against", "double-check", "cross-referenced") | Reasoning |
| Explicit confidence statements ("confidence: high", "low confidence") | Reasoning |
| Runs of 3+ consecutive numbered steps | Workflows |
| "You are …" openers, fenced blocks tagged `prompt`/`system`, prompt-titled headings | Prompts |
| Code fences ≥ 8 lines, markdown tables, `{{placeholder}}`/`[PLACEHOLDER]` templates | Deliverables |

## Discipline

- **The miner nominates; you curate.** Never bulk-append miner output to the playbook.
- **One candidate at a time** through the forcing questions.
- **Lint after filing** — an unlinted playbook doesn't count as updated.

## Stop Conditions

- All candidates dispositioned (kept as entries or explicitly dropped) + linter PASS → done.
- No candidates found → report that honestly; a thin session yields no playbook entries.

## Related

- Main command: [`/cs:fable`](./cs-fable.md)
- Agent: [`cs-fable`](../agents/cs-fable.md)
- Skill: [`fable-skill`](../skills/fable-skill/SKILL.md)

---

**Version:** 1.0.0
