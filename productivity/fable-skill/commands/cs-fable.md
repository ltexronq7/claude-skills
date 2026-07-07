---
name: "cs-fable"
description: "/cs:fable — build and maintain your Fable Playbook: capture a frontier model's Reasoning / Workflows / Prompts / Deliverables into portable, model-agnostic documents any model can reference. Scaffold → mine → curate → lint → wire into CLAUDE.md/AGENTS.md."
---

# /cs:fable — The Fable 5 Playbook

**Command:** `/cs:fable [playbook-dir]`

Capture the current model's best habits into a playbook that survives model switches,
pricing changes, and tier gating. The model is rented. The playbook is yours.

## When to Run

- "fable" / "fable skill" / "fable playbook"
- "Capture how this model thinks" / "save the model's reasoning"
- "Make my prompts portable" / "copy the workflows, prompts, deliverables"
- You're worried top-tier access will change or get per-turn expensive
- You mix models (strong for design, cheap for bulk) and want consistent habits across them

## When NOT to Run

- You want to carry *session state* to the next session → `/cs:handoff`.
- You want a *knowledge* vault → llm-wiki (`/wiki-init`).
- You want task-context tracking → tc-tracker (`/tc`).

## Workflow

```bash
# 1. Scaffold (once; refuses to overwrite without --force)
python skills/fable-skill/scripts/playbook_scaffold.py --dir ./fable-playbook

# 2. Mine a session for candidates (deterministic; nominates, never decides)
python skills/fable-skill/scripts/session_miner.py --input transcript.md

# 3. Curate — convert keepers into When/Pattern/Example entries (forcing questions below)

# 4. Lint before it travels (exit 2 = secrets, hard stop)
python skills/fable-skill/scripts/playbook_linter.py --playbook ./fable-playbook
```

Then wire the pointer: one line in `CLAUDE.md` (Claude Code), `AGENTS.md` (Codex et al.),
or custom instructions (chat models): *"Before substantive work, read
`fable-playbook/01_reasoning.md` and apply its verification habit + confidence rubric."*

## Curation Forcing Questions (one at a time)

1. What did the model do this session that a cheaper model would NOT have done?
2. Would this entry still make sense with the model's name deleted?
3. Is this a habit or a one-off? (Seen twice, or wanted on every future session?)
4. Can a model apply the entry without asking you anything?
5. What here would embarrass you pasted into another vendor's tool?

## Discipline

- **Behavior, not output** — entries are habits; templates are shapes.
- **Model-agnostic entries** — provenance lives in `manifest.json` only.
- **When / Pattern / Example** on every entry, no exceptions.
- **Confidence rubric mandatory** — high / moderate / low / unknown, each with an obligation.
- **Secrets are a hard stop** — the playbook is designed to be pasted elsewhere.
- **Re-verify quarterly** — the linter nags past 90 days.

## Stop Conditions

- Linter returns PASS (or PASS-WITH-WARNINGS the user explicitly accepts) → done.
- Linter exit 2 (secrets) → fix and re-lint before anything else.
- User says "stop" → leave the playbook in its last linted state.

## Related

- Agent: [`cs-fable`](../agents/cs-fable.md)
- Skill: [`fable-skill`](../skills/fable-skill/SKILL.md)
- Companion command: [`/cs:fable-extract`](./cs-fable-extract.md)
- Siblings: `/cs:handoff` (session continuity), `/wiki-init` (knowledge vault)

---

**Version:** 1.0.0
