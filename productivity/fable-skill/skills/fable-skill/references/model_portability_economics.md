# Model Portability Economics — Why "The Model Is Rented" Is a Planning Assumption

The playbook exists because access to any specific frontier model is temporary, metered, and
priced by someone else. This reference grounds that thesis and the portability conventions
that hedge it.

## 1. The rented-model problem

Three independent forces make model access unstable:

1. **Pricing changes and metering.** Frontier access moves between subscription bundles,
   usage caps, and per-token API pricing; a workflow that is free-feeling today can become
   per-turn expensive tomorrow. The source video's explicit trigger: capture the playbook
   "before they switch it over to API usage and they start charging you per turn."
   Confidence on the quote: high (transcript); on any specific vendor's future pricing:
   unknown — that is the point.
2. **Deprecation and retirement.** Every major provider retires model versions on published
   schedules (Anthropic and OpenAI both maintain deprecation policy pages). Anything built
   as "prompts tuned for model X" has a use-by date.
3. **Tier gating.** Capability tiers (and safety-gated tiers) mean the model you evaluated
   with may not be the model your account keeps. Team members on different plans already
   run different models against the same repo today.

The hedge is asymmetric and cheap: a few markdown files. If access never changes, the
playbook still standardizes quality across the models you already mix (a strong model for
design, cheap models for bulk work — the standard cost-tiering pattern).

## 2. What portability requires (and this skill enforces)

| Requirement | Mechanism | Linter rule |
|---|---|---|
| Any model can read it | Plain markdown + one JSON manifest, no tool-specific syntax | F1 |
| Any model is addressed | No model names / first-person identity inside entries | F2 |
| Any model can apply it | When / Pattern / Example contract | F3 |
| Claims stay honest downstream | Confidence rubric present | F4 |
| Safe to paste into other vendors' tools | Secret scan | F5 |
| Habits don't fossilize | `last_verified` freshness window | F6 |

## 3. The consumption surfaces

- **CLAUDE.md** (Claude Code) — project memory read at session start; one pointer line
  ("read `fable-playbook/01_reasoning.md` and adopt its rubric") activates the playbook.
- **AGENTS.md** (agents.md convention; Codex and a growing set of agents) — same pointer,
  different filename. The convention's whole purpose is cross-agent instruction portability.
- **Custom instructions / project files** (ChatGPT, Gemini, Claude.ai projects) — paste
  `01_reasoning.md` into instructions; attach the other pillars as files.
- **This repo's cross-tool syncs** (`scripts/sync-*.py`) demonstrate the same principle at
  library scale: markdown-first skills ported to 13 coding agents because nothing in them
  is runtime-specific.

## 4. Prior art for the pattern

Capturing an expensive resource's methods into cheap, durable documents is not new:
runbooks capture senior operators (Google SRE Book, ch. "Being On-Call" and the playbook
appendix — the term "playbook" is theirs), architecture decision records capture departed
architects (Nygard's ADRs, 2011), and post-mortem templates capture incident reasoning. The
Fable playbook applies the same move to a model's working habits. Distillation research
(Hinton et al., 2015, arXiv:1503.02531) is the weight-space analogue: transferring a large
model's behavior into a smaller one — here done in prompt-space, at zero training cost,
with proportionally smaller (but nonzero) transfer.

## 5. Sources

1. Raj (@askrajgpt), TikTok, 2026-07-04 — https://www.tiktok.com/t/ZTS9nnXwE/ — "the model
   is rented, the playbook is yours"; the per-turn-pricing trigger. Confidence: high.
2. Anthropic — model deprecations page (docs.anthropic.com/en/docs/about-claude/model-deprecations)
   — published retirement schedules; the structural case for not welding workflows to one
   model id.
3. OpenAI — deprecations documentation (platform.openai.com/docs/deprecations) — same
   policy class, second vendor; the pattern is industry-wide, not vendor gossip.
4. AGENTS.md convention (agents.md) — the cross-agent instruction-file standard the
   playbook targets as a consumption surface.
5. Beyer, Jones, Petoff, Murphy (eds.), 2016 — *Site Reliability Engineering* (Google) —
   playbooks/runbooks as the canonical "capture the expert's method in a document" practice.
6. Hinton, Vinyals, Dean, 2015 — *Distilling the Knowledge in a Neural Network* —
   arXiv:1503.02531 — behavior transfer from large to small models; the conceptual ancestor,
   with the honest caveat that prompt-space transfer is weaker than weight-space transfer.
