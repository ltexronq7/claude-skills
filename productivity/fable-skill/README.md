# Fable Skill — The Fable 5 Playbook

**Capture a frontier model's best habits into a portable playbook any model can reference.**

> Most people use a powerful model. Very few build a system that makes every model powerful.
> The model is rented. The playbook is yours.

Concept from Raj ([@askrajgpt](https://www.tiktok.com/@askrajgpt)) on TikTok
([source video, 2026-07-04](https://www.tiktok.com/t/ZTS9nnXwE/)), independently implemented
in this repo's skill conventions. Not affiliated with or endorsed by the creator.

## The Four Pillars

| Pillar | Captures |
|---|---|
| **Reasoning** | How the model thinks: verification before assertion, lookup-vs-memory, confidence scoring (high/moderate/low/unknown) |
| **Workflows** | Repeatable multi-step procedures with stop conditions |
| **Prompts** | The exact prompts that produced the best outputs, and why |
| **Deliverables** | Output shapes worth keeping (report skeletons, tables, review layouts) |

## What Ships

- **`skills/fable-skill/`** — SKILL.md + 3 stdlib Python tools (no LLM calls):
  - `playbook_scaffold.py` — writes the four pillar docs + manifest + consumption README;
    refuses to overwrite without `--force`
  - `session_miner.py` — deterministic regex miner that classifies transcript excerpts into
    pillar candidates (line numbers + trigger signals); it nominates, you curate
  - `playbook_linter.py` — portability gate: structure, model-agnostic wording, the
    When/Pattern/Example entry contract, confidence rubric, secret scan (exit 2), staleness
- **3 references** — the playbook canon, reasoning-capture research anchors, and
  rented-model economics (6–7 sources each)
- **2 assets** — the full playbook template + worked example entries per pillar
- **`cs-fable` agent** + **`/cs:fable`** and **`/cs:fable-extract`** commands

## Quick Start

```bash
cd productivity/fable-skill/skills/fable-skill

python scripts/playbook_scaffold.py --dir ~/fable-playbook   # 1. scaffold once
python scripts/session_miner.py --input transcript.md        # 2. mine a good session
#    …curate keepers into When/Pattern/Example entries…      # 3. curate
python scripts/playbook_linter.py --playbook ~/fable-playbook # 4. lint before it travels
```

Then add one pointer line to `CLAUDE.md` / `AGENTS.md` / your chat model's custom
instructions: *"Before substantive work, read `fable-playbook/01_reasoning.md` and apply its
verification habit + confidence rubric."*

## Distinct From

- **handoff** (engineering/, productivity/) — session continuity: moves *state* forward in time
- **llm-wiki** (engineering/) — knowledge vault: accumulates *facts*
- **fable-skill** — moves *operating habits* across models

---

**License:** MIT · **Version:** 1.0.0
