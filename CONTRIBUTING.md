# Contributing

The most useful contribution is a failure: something you asked for, what the agent did, and what it should have done. [Open an issue](https://github.com/sanikantv/brain-skill/issues) with the tool and model you used, and remove anything private.

For a pull request:

1. Keep `SKILL.md` and each reference short. If you add a rule, say why it is there, and look for one to remove.
2. Scripts use the Python 3.9+ standard library only and make no network calls.
3. If behaviour changes, add or update a case in [`evals/`](evals/) or a test in [`tests/`](tests/).
4. Run `python3 -m unittest discover tests`.

Corrections to the paths in [`platforms.md`](skills/agent-brain/references/platforms.md) are very welcome. Please link the vendor's docs.
