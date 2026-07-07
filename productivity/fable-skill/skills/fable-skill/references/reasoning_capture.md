# Reasoning Capture — Encoding Verification, Lookup, and Confidence Habits

The Reasoning pillar is the one the source video adds to the community's three
(workflows / prompts / deliverables), and the hardest to capture well. This reference maps
the three behaviors Raj names — *how it verifies, how it looks things up, how it scores
confidence* — to research-documented patterns, so playbook entries encode real mechanisms
rather than vibes.

## 1. Verification before assertion

The habit: never let a load-bearing claim ship on memory alone; check it against something
the session can reach (the codebase, real command output, a doc page), and say what was
checked.

Playbook-entry shape:

```markdown
### Verify before asserting
**When**: about to state a fact/version/API/price the answer depends on.
**Pattern**: check against a reachable source first; name the source in the answer;
if nothing reachable can confirm it, attach a confidence level instead of asserting.
**Example**: "yes — confirmed in node_modules/<pkg>/README (high confidence)".
```

Research anchor: *Chain-of-Verification* (Dhuliawala et al., 2023, arXiv:2309.11495) shows
that generating verification questions and answering them independently before finalizing
reduces hallucination — the playbook entry is the manual, portable version of that loop.
Sampling-based consistency checks (*Self-Consistency*, Wang et al., 2022, arXiv:2203.11171)
justify the "re-run the check twice" variant for high-stakes claims.

## 2. Lookup vs. memory

The habit: an explicit routing rule for when to search/read versus answer from training
knowledge. Frontier-model sessions look things up for anything versioned, priced, dated, or
project-specific; cheaper-model sessions imitate this only if the rule is written down.

Playbook-entry shape: a two-column routing table — "answer from memory" (stable concepts,
algorithms, standard library semantics) vs. "must look up" (versions, prices, APIs, dates
after the training cutoff, anything in the user's repo). Research anchor: *ReAct* (Yao et
al., 2022, arXiv:2210.03629) — interleaving reasoning with tool-use actions outperforms
either alone; the routing table is the trigger half of that pattern.

## 3. Confidence scoring

The habit: an explicit level on every substantive claim — **high / moderate / low /
unknown** — with "unknown" as an allowed, honorable answer that beats a fabricated citation.

Why four levels and not a percentage: Kadavath et al., 2022 (*"Language Models (Mostly) Know
What They Know"*, arXiv:2207.05221) show models carry usable self-knowledge about answer
validity, but verbalized fine-grained percentages are less reliable than coarse calibrated
buckets (see also Lin et al., 2022, *"Teaching Models to Express Their Uncertainty in
Words"*, arXiv:2205.14334). Coarse levels + an obligation attached to each level (state /
name the signal / offer to verify / refuse to fabricate) is the enforceable version.

The rubric shipped by `playbook_scaffold.py` binds each level to an obligation — that is
what `playbook_linter.py` F4 checks for, and why a playbook without the rubric fails the
lint: unanchored confidence adjectives regress to politeness noise.

## 4. What does NOT transfer (scope honesty)

Written habits transfer the *policy*, not the *capability*. A smaller model following the
playbook will verify more, cite more, and hedge more honestly — it will not gain the larger
model's raw reasoning depth. The source video says this too: "It won't create the same
result, but it'll get me a little bit further down the goal post." Confidence: high (direct
transcript). Set expectations accordingly in the playbook README.

## 5. Sources

1. Dhuliawala et al., 2023 — *Chain-of-Verification Reduces Hallucination in LLMs* —
   arXiv:2309.11495.
2. Wang et al., 2022 — *Self-Consistency Improves Chain of Thought Reasoning* —
   arXiv:2203.11171.
3. Yao et al., 2022 — *ReAct: Synergizing Reasoning and Acting in Language Models* —
   arXiv:2210.03629.
4. Kadavath et al., 2022 — *Language Models (Mostly) Know What They Know* —
   arXiv:2207.05221 (Anthropic).
5. Lin, Hilton, Evans, 2022 — *Teaching Models to Express Their Uncertainty in Words* —
   arXiv:2205.14334.
6. Anthropic — extended thinking / "think" tool guidance (docs.anthropic.com,
   anthropic.com/engineering) — structured deliberation before action as an explicit,
   promptable behavior.
7. Raj (@askrajgpt), TikTok, 2026-07-04 — the three named reasoning behaviors to capture:
   verification, lookup, confidence scoring. Confidence: high (primary source).
