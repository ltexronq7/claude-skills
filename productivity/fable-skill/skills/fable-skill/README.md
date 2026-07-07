# fable-skill

The Fable 5 Playbook skill — see [SKILL.md](SKILL.md) for the full documentation and the
plugin [README](../../README.md) for the overview.

```
fable-skill/
├── SKILL.md
├── scripts/
│   ├── playbook_scaffold.py   # four-pillar playbook + manifest (refuses overwrite, exit 3)
│   ├── session_miner.py       # deterministic pillar-candidate miner
│   └── playbook_linter.py     # portability gate (F1–F6; secrets = exit 2)
├── references/
│   ├── fable_playbook_canon.md
│   ├── reasoning_capture.md
│   └── model_portability_economics.md
└── assets/
    ├── fable_playbook_template.md
    └── example_playbook_entries.md
```

All scripts are stdlib-only, pass `--help` and `--sample`, and make no LLM calls.
