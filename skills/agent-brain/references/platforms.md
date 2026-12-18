# Connecting the brain to each tool

Checked against each vendor's documentation in December 2026. These paths change, so if something doesn't load, trust the current docs over this page.

## How each tool finds things

| Tool | Instructions file | Project skills | Personal skills |
|---|---|---|---|
| Claude Code | `CLAUDE.md`; from v2.1.277 also `AGENTS.md`, by default only if there is no `CLAUDE.md` | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `AGENTS.md`, from the repo root down to the current folder; `~/.codex/AGENTS.md` for all projects | `.agents/skills/` | `~/.agents/skills/` |
| Grok Build (cursor.com's docs now redirect here) | `AGENTS.md` in the root and subfolders | `.agents/skills/`, `.cursor/skills/`; also reads `.claude/skills/` | `~/.agents/skills/`, `~/.cursor/skills/` |
| Gemini CLI (replaced by Antigravity CLI in June 2026) | `GEMINI.md`, or other names through `context.fileName` in settings | `.gemini/skills/`, `.agents/skills/` | `~/.gemini/skills/`, `~/.agents/skills/` |

None of them looks in `brain/skills/`, and a `brain/AGENTS.md` isn't loaded when a session starts in the folder above it. That is what `connect` is for:

```bash
python3 <skill>/scripts/brain.py connect brain --project . --dry-run
python3 <skill>/scripts/brain.py connect brain --project .
```

It does three things, and running it again is safe:

1. Adds a short marked block to the project's `AGENTS.md` that points to the brain.
2. Makes sure `CLAUDE.md` leads there too. A new `CLAUDE.md` only contains `@AGENTS.md`. An existing one gets an import of the brain's rules and is otherwise left alone. Add `--gemini` to do the same for `GEMINI.md`.
3. Links each `brain/skills/<name>` into `.claude/skills/` and `.agents/skills/`. Run it again after adding a skill.

If `CLAUDE.md` already holds rules that suit every tool, such as "use pnpm", offer to move them to `AGENTS.md`. Other tools never read `CLAUDE.md`.

To undo it, delete the marked block and the links. The brain itself isn't touched.

**For every project**: keep the brain at `~/brain`, add `@~/brain/AGENTS.md` to `~/.claude/CLAUDE.md`, and add "Read ~/brain/AGENTS.md before any task" to `~/.codex/AGENTS.md`.

## Cloud bots (Grok Bot and similar)

| Brain | In the bot |
|---|---|
| `AGENTS.md` | The bot's description |
| `me.md`, `voice.md`, `facts.md` | The bot's memory. Each bot has its own, so give every bot what it needs or keep one shared file they all read |
| `skills/` | Skills saved in the app |
| Routines | Routines, set up by asking the bot |
| Parallel agents | A group chat: one bot routes, one only reviews |

Keep the files as the master copy and update the bot from them. Deleting a bot deletes its memory. Before sharing a bot by link, remove anything private from its description, skills and routines.

## Chat apps without file access

Put `AGENTS.md`, `me.md`, `voice.md` and `facts.md` in a project's knowledge files or custom instructions. The app can't write back, so end sessions with "list what should change in my brain files, as exact lines", and paste those in.

## When the brain isn't being read

1. Ask a fresh session: "Which instruction files did you load?" In Claude Code, `/memory` lists them.
2. Was it started in the folder that has the pointer?
3. In Claude Code, does a `CLAUDE.md` in this folder or above hide your `AGENTS.md`? Import it: `@AGENTS.md`.
4. Is the `@import` inside backticks or a code block? Those are skipped. Paths with spaces need a backslash before each space. Imports from outside the project need approval the first time.
5. Loaded but ignored? The file is probably too long or contradicts itself. Cut it down, and put the rule that matters near the top.

## When a skill doesn't trigger

Is it in a folder from the table? Does `name` match the folder? Does the description contain the words the user typed? Start a new session after adding it. Then try calling it by name: if that works, the description is the problem.
