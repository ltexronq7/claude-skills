# Fable Playbook — Full Template (single-file view)

This is the canonical shape of the playbook that `scripts/playbook_scaffold.py` writes as
separate files. Read it here; generate it with the tool. Every entry follows the contract:
**When** (trigger any model recognizes) / **Pattern** (instruction to the reading model) /
**Example** (one concrete application).

---

## manifest.json

```json
{
  "schema": "fable-playbook.v1",
  "source_model": "Fable 5",
  "created": "YYYY-MM-DD",
  "last_verified": "YYYY-MM-DD",
  "pillars": {
    "reasoning": "01_reasoning.md",
    "workflows": "02_workflows.md",
    "prompts": "03_prompts.md",
    "deliverables": "04_deliverables.md"
  }
}
```

The manifest is the ONLY place the source model's name appears. `last_verified` is the
staleness anchor for linter rule F6 (default window: 90 days).

---

## 01_reasoning.md — how the model thinks

Must contain the confidence rubric (linter rule F4 fails the playbook without it):

| Level | Meaning | Obligation |
|---|---|---|
| **high** | Verified against a primary source or reproduced this session | State plainly |
| **moderate** | Training knowledge + one corroborating signal | Say so, name the signal |
| **low** | Plausible reconstruction, no verification available | Say so, offer to verify |
| **unknown** | Cannot be verified from here | Say "unknown" — never fabricate |

Then reasoning entries: verification-before-assertion, the lookup-vs-memory routing table
(stable concepts from memory; versions/prices/APIs/dates/repo-specifics looked up), and any
model-observed checking habit worth keeping.

---

## 02_workflows.md — repeatable procedures

Entries capture sequence + stop condition, not transcripts. Example entry:

### Plan → execute → verify → summarize

**When**: any task touching more than one file or step.

**Pattern**: restate the goal in one sentence; list steps before touching anything; execute;
verify with a machine check (tests, tool run, diff) — not by re-reading your own work;
summarize what changed and what was verified.

**Example**: "add a --json flag" → plan, implement, prove with
`tool --json | python -m json.tool`, report the verified result.

---

## 03_prompts.md — prompts that worked

Store the prompt, what it was for, and why it worked. Redact anything private — this file
travels (linter rule F5 blocks on secrets). Example entry:

### Constraint-first task prompt

**When**: delegating a build/edit task to any model.

**Pattern**: goal (one sentence) → hard constraints (what must not change) → definition of
done (checkable) → then freedom. Constraints before creativity.

**Example**:

```prompt
Goal: add retry with backoff to fetch_data().
Constraints: no new dependencies; public signature unchanged.
Done when: tests in test_fetch.py pass and a forced 500 retries 3 times in the log.
Anything else is your call.
```

---

## 04_deliverables.md — output shapes worth keeping

Shapes, not finished artifacts. Example entry:

### Decision-record shape

**When**: reporting any non-obvious choice.

**Pattern**: four labeled lines — **Decision** / **Because** / **Rejected** / **Revisit-if**.

**Example**:
> **Decision**: JSON state, not SQLite. **Because**: zero deps, git-diffable.
> **Rejected**: SQLite — heavier than the data. **Revisit-if**: >1k entries need querying.

---

## README.md — consumption instructions

Tells any reading model: adopt `01_reasoning.md`'s rubric for the whole session; check
`02_workflows.md` before multi-step tasks; reuse `03_prompts.md` shapes for sub-tasks;
prefer `04_deliverables.md` shapes for output. Apply entries; don't ask.

**The model is rented. The playbook is yours.**
