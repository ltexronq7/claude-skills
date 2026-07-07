# The Fable 5 Playbook Canon — Four Pillars and the Capture Method

The source framework, what each pillar means operationally, and the capture discipline this
skill enforces. Confidence levels are marked on every attribution.

## 1. The source

Raj (@askrajgpt) published the framework in a TikTok video on 2026-07-04
(https://www.tiktok.com/t/ZTS9nnXwE/). The on-screen text states it directly:

> "Most people use a powerful model. Very few build a system that makes every model powerful.
> The Fable 5 Playbook comes down to four things: Reasoning · Workflows · Prompts ·
> Deliverables. Capture the model's best habits now, so your system keeps them long after
> access changes. The model is rented. The playbook is yours."

In the voiceover, Raj credits a commenter for three of the pillars ("copy the workflows, the
prompts, the deliverables") and adds the fourth himself: **"I need to also copy the
reasoning. The way [the model] thinks is very important to me."** He names three reasoning
behaviors worth capturing: *how it verifies stuff*, *how it looks stuff up*, and *how it has
a confidence score*. Confidence: **high** (direct transcript).

He distributes his own playbook document via DM to commenters. This skill does **not**
reproduce that document — it independently implements the methodology the video describes.
Confidence on the methodology description: **high**; on the contents of his private
playbook: **unknown**.

## 2. The four pillars, operationalized

| Pillar | Captures | Failure mode it prevents |
|---|---|---|
| Reasoning | Verification-before-assertion, lookup-vs-memory judgment, confidence rubric | A cheaper model asserting confidently and wrongly |
| Workflows | Multi-step procedures with stop conditions | Re-deriving process from scratch every session |
| Prompts | Exact prompts + why they worked | Prompt archaeology through old chats |
| Deliverables | Output shapes (report skeletons, table forms, review layouts) | Format drift; outputs that need reformatting every time |

Reasoning is deliberately first: templates transfer trivially between models, but the
*discipline* — verify, cite, score confidence — is what distinguishes a frontier model's
session, and it transfers only if written as explicit instructions.

## 3. The capture discipline (this skill's contract)

1. **When / Pattern / Example on every entry.** An entry a model can't apply without asking
   is a note, not a playbook entry. This mirrors how effective system-prompt instructions
   are written — behavioral triggers plus concrete demonstrations (see Anthropic's prompt
   engineering guidance, §4 below).
2. **Model-agnostic wording.** Entries instruct *any* reader-model; the source model's name
   lives only in `manifest.json` provenance. This is what lets the same playbook feed
   Claude Code via CLAUDE.md, Codex via AGENTS.md, and chat models via custom instructions.
3. **Mine, then curate.** The session miner nominates candidates deterministically; a human
   decides what becomes an entry. Bulk-appending miner output produces bloat, and playbooks
   die of bloat before staleness.
4. **Lint before it travels.** Portability wording, entry contract, confidence rubric,
   secret scan, staleness — all machine-checked (`playbook_linter.py`).

## 4. Sources

1. **Raj (@askrajgpt), TikTok, 2026-07-04** — https://www.tiktok.com/t/ZTS9nnXwE/ — the
   Fable 5 Playbook framework: four pillars, "the model is rented, the playbook is yours."
   Confidence: high (primary source, transcript captured).
2. **Anthropic — Claude Code Best Practices / CLAUDE.md memory** (anthropic.com /
   code.claude.com docs) — the established mechanism for giving a coding agent persistent,
   repo-level operating instructions; the playbook plugs into it as a pointer target.
3. **Anthropic — Prompt Engineering documentation** (docs.anthropic.com) — instructions
   work best as behavioral triggers with examples; the When/Pattern/Example contract is
   that guidance applied to self-authored operating habits.
4. **OpenAI et al. — AGENTS.md convention** (agents.md) — cross-tool agent instruction
   files; the reason pillar entries must be model-agnostic (rule 2).
5. **Andrej Karpathy — the "LLM wiki / second brain" pattern** (public posts, 2025; see
   this repo's `engineering/llm-wiki`) — persistent markdown that an LLM incrementally
   curates. The playbook is the *behavioral* counterpart to that *knowledge* pattern.
6. **Matt Pocock — handoff discipline** (aihero.dev; see `engineering/handoff` in this
   repo) — the adjacent-but-distinct practice this skill must not duplicate: handoff moves
   session state forward in time; the playbook moves operating habits across models.
