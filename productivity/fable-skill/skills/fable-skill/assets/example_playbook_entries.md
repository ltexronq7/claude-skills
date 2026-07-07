# Example Playbook Entries — one worked capture per pillar

Each example shows the raw session moment (what the miner flags) and the curated entry it
became (what a human writes into the pillar doc). This is the mine → curate step done right.

---

## Reasoning (from a miner hit: "verification language", "explicit confidence statement")

**Session moment** (miner excerpt):
> "Result was cross-checked by re-running the suite twice. Confidence: high."

**Curated entry** → `01_reasoning.md`:

### Re-run flaky-sensitive checks twice

**When**: a verification result gates a "done" claim and the check involves timing, network,
or test infrastructure that has ever flaked.

**Pattern**: run the check twice before reporting. If the runs disagree, report the
disagreement itself (confidence: low) instead of picking the friendlier result.

**Example**: test suite passes → re-run → passes again → "verified, two consecutive green
runs (high confidence)."

---

## Workflows (from a miner hit: "4 consecutive numbered steps")

**Session moment**: a numbered plan that actually got followed and worked.

**Curated entry** → `02_workflows.md`:

### Reproduce-first debugging

**When**: asked to fix a reported failure.

**Pattern**: 1) reproduce the failure locally before reading any fix candidates; 2) reduce
it to the smallest failing input; 3) fix; 4) prove the reproduction now passes; 5) state
what was NOT tested.

**Example**: "500s at the top of the hour" → force the 500 locally → fix backoff → forced
500 now retries and succeeds → "not tested: behavior under concurrent cron overlap."

---

## Prompts (from a miner hit: "fenced block tagged 'prompt'")

**Session moment**: the delegation prompt that produced a correct first-try patch.

**Curated entry** → `03_prompts.md`:

### Constraint-first delegation

**When**: handing a bounded coding task to any model or subagent.

**Pattern**: goal → hard constraints → checkable definition of done → explicit freedom
clause. Never lead with background; lead with the goal.

**Example**: see the fenced `prompt` block in `assets/fable_playbook_template.md` — goal,
two constraints, one checkable done-condition, one freedom line. Why it worked: the model
spent its effort inside the constraint box instead of guessing the box.

---

## Deliverables (from a miner hit: "markdown table (5 rows)")

**Session moment**: a retry-attempt table that made the outcome legible at a glance.

**Curated entry** → `04_deliverables.md`:

### Attempt-outcome table

**When**: reporting any retried/iterated operation.

**Pattern**: one row per attempt — columns: attempt #, the varied input (delay, parameter),
outcome. Totals or verdict line under the table, never inside it.

**Example**:

| Attempt | Delay | Outcome |
|---|---|---|
| 1 | 0s | 500 |
| 2 | 2s | 500 |
| 3 | 4s | 200 |

Verdict: succeeded on attempt 3; backoff behaving as designed.

---

**Curation rules applied above**: seen-twice-or-wanted-always (no one-offs), model name
deleted everywhere, every entry answerable without asking the user anything.
