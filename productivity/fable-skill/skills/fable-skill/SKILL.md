---
name: fable-skill
description: "The Fable 5 Playbook — capture a frontier model's best habits into a portable document set that any model can reference. Four pillars: Reasoning (how it verifies, looks things up, scores confidence), Workflows (the repeatable multi-step procedures it runs), Prompts (the exact prompts that produced the best outputs), Deliverables (the output shapes worth keeping). Use when the user says 'fable', 'fable skill', 'fable playbook', 'capture how this model thinks', 'save the model's reasoning', 'make my prompts portable', 'build a playbook from this session', 'copy the workflows/prompts/deliverables', or worries that top-tier model access will change or get expensive per-turn. The thesis: the model is rented, the playbook is yours — encode the habits now so Opus, Sonnet, Haiku, GPT, or Codex can reference them later. Ships a playbook scaffolder, a deterministic session miner, and a portability linter. Not for session-to-session continuity (use handoff) or a knowledge vault (use llm-wiki) — this captures MODEL BEHAVIOR, not project state."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Inspired-by skill — methodology reconstructed from a public TikTok video"
  inspired_by: "Raj (@askrajgpt), TikTok, 2026-07-04 — https://www.tiktok.com/t/ZTS9nnXwE/"
  distinct_from: "engineering/handoff + productivity/handoff (session continuity), engineering/llm-wiki (knowledge vault), engineering/tc-tracker (task state)"
---

# Fable Skill — The Fable 5 Playbook

> **Portability:** 3 stdlib Python tools, no external APIs, no LLM calls in scripts. The playbook
> the skill produces is plain markdown + one JSON manifest — readable by any model on any platform.

Most people use a powerful model. Very few build a system that makes **every** model powerful.

This skill operationalizes the "Fable 5 Playbook" idea from Raj (@askrajgpt): while you have access
to a top-tier model, capture *how it works* — not just what it produced — into a small, portable
document set. Then point every other model you use (Opus, Sonnet, Haiku, GPT, Codex, Gemini CLI) at
those documents. They won't reproduce the top-tier results exactly, but they inherit the habits:
how to verify before asserting, when to look things up, how to state confidence, which workflow
shapes and deliverable formats consistently worked.

**The thesis, verbatim from the source video:** *"Capture the model's best habits now, so your
system keeps them long after access changes. The model is rented. The playbook is yours."*

## The Four Pillars

The playbook is exactly four documents plus a manifest. Each entry in each document follows a fixed
contract (**When / Pattern / Example**) so a model can apply it without interpretation.

| Pillar | File | What it captures |
|---|---|---|
| **Reasoning** | `01_reasoning.md` | How the model thinks: verification-before-assertion habits, when it looks things up vs. answers from memory, and its confidence-scoring rubric (high / moderate / low / unknown on every substantive claim) |
| **Workflows** | `02_workflows.md` | Repeatable multi-step procedures that produced good outcomes — plan → execute → verify loops, review sequences, debugging orders |
| **Prompts** | `03_prompts.md` | The exact prompts (and prompt shapes) that got the best outputs, with what they were for and why they worked |
| **Deliverables** | `04_deliverables.md` | Output formats worth keeping: report skeletons, table shapes, code-review layouts, summary structures |

Reasoning is the pillar the source video adds on top of the community suggestion ("copy the
workflows, the prompts, the deliverables") — and it is the load-bearing one. A cheaper model with a
borrowed verification-and-confidence discipline beats a cheaper model with borrowed templates.

## Workflow

### 1. Scaffold the playbook (once)

```bash
python scripts/playbook_scaffold.py --dir ./fable-playbook
python scripts/playbook_scaffold.py --sample          # preview without writing
```

Creates the four pillar documents (each with the entry contract and one starter entry), a
`manifest.json` (provenance, `last_verified` date, source-model note), and a README that tells any
model how to consume the playbook. Refuses to overwrite an existing playbook without `--force`.

### 2. Mine sessions for candidates (after any strong session)

```bash
python scripts/session_miner.py --input transcript.md
python scripts/session_miner.py --sample --output-format json
```

Deterministic, regex-based classification of a transcript/markdown export into pillar candidates:
verification and confidence language → Reasoning; runs of 3+ numbered steps → Workflows;
"You are…" blocks and prompt-tagged fences → Prompts; long code fences, tables, and
placeholder templates → Deliverables. Every candidate carries the line number, the trigger signal,
and the suggested pillar file. **The miner nominates; you (or the agent) curate.** Copy the keepers
into the pillar docs in When/Pattern/Example form.

### 3. Lint for portability (before relying on it)

```bash
python scripts/playbook_linter.py --playbook ./fable-playbook
python scripts/playbook_linter.py --sample
```

Checks the properties that make the playbook survive a model switch:

- **F1 structure** — all four pillar files + manifest present.
- **F2 model-agnostic wording** — flags first-person model identity and hardcoded model/version
  names inside entries. Entries must instruct *any* model; model names belong in the manifest's
  provenance block only.
- **F3 entry contract** — every `###` entry has **When**, **Pattern** (or **Steps**), **Example**.
- **F4 confidence rubric** — `01_reasoning.md` must contain the four-level rubric
  (high / moderate / low / unknown). Without it the Reasoning pillar is decoration.
- **F5 secret scan** — API keys, tokens, private keys, credential assignments → **exit 2**.
  A playbook is meant to be pasted into other tools; it must be clean.
- **F6 staleness** — `last_verified` older than 90 days → warn. Habits drift; re-verify.

### 4. Point every model at it

- **Claude Code:** reference the playbook directory from `CLAUDE.md` ("Before substantive work,
  read `fable-playbook/01_reasoning.md` and apply its verification + confidence rubric").
- **Codex / other agents:** same pointer from `AGENTS.md`.
- **Chat models (GPT, Gemini):** paste `01_reasoning.md` into custom instructions / a project
  system prompt; attach the other pillars as project files.

The linter's model-agnostic gate (F2) exists precisely so this step works everywhere.

## Forcing Questions (walk one at a time before capturing)

1. **What did the model do this session that a cheaper model would NOT have done?** *(Recommended:
   name one concrete behavior — a verification it ran unprompted, a lookup it insisted on. That is a
   Reasoning entry. If you can't name one, there is nothing to capture.)*
2. **Would this entry still make sense with the model's name deleted?** *(Recommended: yes. If the
   entry only works as "what Model X does," it's trivia, not a habit — rewrite as an instruction.)*
3. **Is this a habit or a one-off?** *(Recommended: only capture behavior you've seen twice, or
   would want on every future session. Playbooks die of bloat before they die of staleness.)*
4. **Can a model apply the entry without asking you anything?** *(Recommended: yes — that is what
   the When/Pattern/Example contract enforces. If Example is missing, it will be misapplied.)*
5. **What in this playbook would embarrass you pasted into another vendor's tool?** *(Recommended:
   nothing — run the linter's secret scan and read the Prompts pillar as an outsider before export.)*

## Hard Rules

1. **Capture behavior, not output.** The playbook stores *how* — the deliverable templates in
   pillar 4 are shapes, not finished artifacts.
2. **Model-agnostic entries, provenance in the manifest.** Any entry that needs a model name to
   make sense gets rewritten or cut.
3. **The confidence rubric is mandatory.** Every reasoning entry inherits it; the linter fails a
   playbook without it.
4. **The miner nominates; a human curates.** Never bulk-append miner output to the pillar docs.
5. **Secrets are a hard stop** (linter exit 2). The playbook is designed to travel; it must be
   clean before it does.
6. **Re-verify quarterly.** Habits captured from one model generation drift; `last_verified` is in
   the manifest so the linter can nag.

## What this skill is NOT

- **Not handoff** (`engineering/handoff`, `productivity/handoff`): handoff moves *session state* to
  the next session. Fable-skill moves *model behavior* to other models.
- **Not llm-wiki** (`engineering/llm-wiki`): the wiki accumulates *domain knowledge*. Fable-skill
  accumulates *operating habits*.
- **Not tc-tracker** (`engineering/tc-tracker`): that tracks task context. This is model-portable
  methodology.
- **Not a jailbreak or system-prompt extraction.** The playbook captures observable working habits
  from your own sessions — verification patterns, workflow shapes, prompt phrasings, output
  formats — not proprietary internals.

## References

- [`references/fable_playbook_canon.md`](references/fable_playbook_canon.md) — the four pillars,
  the source video, and the capture methodology (6 sources)
- [`references/reasoning_capture.md`](references/reasoning_capture.md) — verification,
  lookup-vs-memory, and confidence calibration patterns worth encoding (7 sources)
- [`references/model_portability_economics.md`](references/model_portability_economics.md) — the
  rented-model problem: pricing, deprecation, and cross-tool portability conventions (6 sources)

## Assets

- [`assets/fable_playbook_template.md`](assets/fable_playbook_template.md) — the full four-pillar
  template in one file (what the scaffolder writes, for reading before running it)
- [`assets/example_playbook_entries.md`](assets/example_playbook_entries.md) — one worked
  When/Pattern/Example entry per pillar

---

**Attribution:** Concept from Raj (@askrajgpt), TikTok, 2026-07-04
(https://www.tiktok.com/t/ZTS9nnXwE/). The creator distributes his own playbook via DM; this skill
independently implements the methodology described in the video. Not affiliated or endorsed.
