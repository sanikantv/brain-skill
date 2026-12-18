# Changelog

## 0.1.0 (unreleased)

- First version: the `agent-brain` skill, covering setup, briefs, memory, skills, evals, taste, parallel agents, routines, connecting tools, and an audit.
- `brain.py`: create a brain from templates, connect it to Claude Code, Codex and other tools, and check it for secrets, risky rules, stale facts and duplicates.
- `evals.py`: score runs, compare versions against run-to-run noise, measure how far a judge agrees with you, and detect an edited test.
- Three behaviour cases in `evals/`, and tests for both scripts.
