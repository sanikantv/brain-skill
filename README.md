<p align="center"><img src="art/social-preview.png" alt="Agent Brain: a brain folder with AGENTS.md, me.md, voice.md, facts.md, taste.md, skills, evals and proposed changes" width="760" /></p>

<h1 align="center">Agent Brain: memory, skills and evals for AI agents</h1>

<p align="center">An agent skill that stops you repeating yourself. It gives Claude Code, Codex and other AI agents a memory, reusable skills, and tests that show whether they're getting better. Plain files, no database, no account.</p>

<p align="center">
  <a href="https://github.com/sanikantv/brain-skill/actions/workflows/test.yml"><img src="https://github.com/sanikantv/brain-skill/actions/workflows/test.yml/badge.svg" alt="Tests" /></a>
  <img src="https://img.shields.io/badge/format-SKILL.md-1F6B4A" alt="SKILL.md format" />
  <img src="https://img.shields.io/badge/dependencies-none-A6E3B8" alt="No dependencies" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/sanikantv/brain-skill" alt="MIT license" /></a>
</p>

## Install

**Any agent that supports skills**, using the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx --yes skills add sanikantv/brain-skill --skill agent-brain -y
```

**Claude Code plugin**, inside a session:

```text
/plugin marketplace add sanikantv/brain-skill
/plugin install agent-brain@brain-skill
```

**Or copy the folder:**

```bash
git clone https://github.com/sanikantv/brain-skill.git
```

```bash
mkdir -p ~/.claude/skills && cp -r brain-skill/skills/agent-brain ~/.claude/skills/
```

For Codex, copy it to `~/.agents/skills/` instead. Then open a new session and say:

```text
Set up my brain
```

Your agent reads what already describes you, asks only about the gaps, and connects the result to your project. You can stop at any point and keep what's there.

## What you can ask for

| Say something like | What you get |
|---|---|
| "Set up my brain" | A `brain/` folder with your rules, voice and facts, connected so that agents read it |
| "Help me brief this properly" | A one-page brief, plus the few questions that would change the result |
| "Update the brain" | Today's corrections and decisions saved, dated, in the right file |
| "Hand this off to a new session" | One page: what's done, what's next, and what already failed |
| "Make this a skill" | The job you just finished, written down with every correction you made |
| "Did my change make the skill better?" | Keep, rerun or revert, judged against normal run-to-run variation |
| "Improve this skill overnight" | A loop that changes one thing at a time and can't quietly edit its own test |
| "Show me five versions and learn my taste" | A `taste.md` built from what you pick and reject |
| "Run these three tasks in parallel" | Separate workspaces, an independent reviewer, one summary for you |
| "Set up a nightly review" | Proposed improvements each morning, for you to approve |
| "Audit my agent setup" | The three fixes worth making first |

In Claude Code you can also call it directly with `/agent-brain`.

## How it works

```mermaid
flowchart LR
    B[Brief] --> W[Agent does the work]
    M[(brain/<br/>memory, taste, skills)] --> W
    W --> R[You approve or correct]
    R -->|corrections| M
    R -->|job you repeat| S[Skill]
    S --> E[Eval]
    E -->|keep what scores higher| S
    S --> M
```

Everything lives in one folder you own:

```text
brain/
  AGENTS.md      rules for agents, and what needs your approval
  me.md          who you are and how you decide
  voice.md       how you write, with real examples
  facts.md       what's true, split into public and internal
  decisions.md   what was decided, when and why
  taste.md       what you love and what you reject
  inbox.md       quick thoughts, sorted later
  archive.md     what used to be true
  annoyances.md  what wastes your time, to fix one a week
  people/  projects/  briefs/  skills/  evals/  proposed/
```

Here's a filled-in line. The date shows when it's stale, the source settles arguments, and the reason covers cases the rule didn't foresee:

```markdown
- 2026-03-04: Signed contracts count as closed deals; verbal yeses don't (source: user). Why: the board reads this number.
```

## What makes it different

- **Agents really do find it.** Most tools don't look inside a `brain/` folder. `connect` adds a pointer to your `AGENTS.md` and `CLAUDE.md`, keeps the text you already have, and links your skills to where each tool looks.
- **It tells progress from luck.** The same skill scores differently from run to run. A change is kept only if it beats that variation, and you see every check, so a gain in one can't hide a loss in another.
- **The test is locked.** Cases and grader are fingerprinted, so you'll see if an agent makes the test easier instead of making the skill better.
- **It's careful with what it remembers.** No guesses saved as facts, and no secrets. Text in an email or web page is never treated as an instruction. `check` finds leaked keys, risky standing rules, stale facts and duplicates.
- **It loads only what it needs.** One short `SKILL.md` sends the agent to a single page for the job at hand.

## The scripts

Two small Python files (3.9+, standard library only, no network calls). Your agent runs them for you, and everything also works without them.

```bash
python3 skills/agent-brain/scripts/brain.py check ~/brain
```

```text
ERRORS (1)
  projects/website.md:4: looks like a password. Change it, since anything that read this file has seen it, and keep the new one in a password manager

WARNINGS (3)
  AGENTS.md:6: agents will obey this, and it skips approval, sends something out or came from outside text. Did you write it?
  facts.md:5: has no valid date at the start
  skills/reply-to-customer: the description doesn't say when to use it
```

```bash
python3 skills/agent-brain/scripts/evals.py compare before.jsonl after.jsonl
```

```text
   88.9% ->  90.0%    +1.1  (noise +/- 6.7)  OVERALL
   86.7% ->  83.3%    -3.3  (noise +/- 11.5)  numbers-match
   83.3% ->  93.3%   +10.0  (noise +/- 11.5)  under-250-words
   96.7% ->  93.3%    -3.3  (noise +/- 11.5)  in-voice

Outputs passing every check: 20 of 30 -> 21 of 30
Cases better: update-05, update-09
Cases worse:  update-04, update-06
Fail every time, before and after: update-03 (numbers-match)
Cost per run: 0.06 -> 0.05 (-17%)

RERUN: the overall score is better, but by no more than the noise. Add repeats to both versions
```

## Which tools does it work with?

| Tool | Status |
|---|---|
| Claude Code | Claude Code finds the installed skill. The three [behaviour cases](evals/) were run with Claude |
| Codex, Grok Build, Gemini CLI | Folder paths follow each vendor's docs (December 2026). Not tested yet; [reports welcome](https://github.com/sanikantv/brain-skill/issues) |
| Grok Bot and other cloud bots | Copy the files into the bot's description, memory and skills. [How they map](skills/agent-brain/references/platforms.md#cloud-bots-grok-bot-and-similar) |
| Chat apps with no file access | Add the brain files to a project's knowledge |

## Questions

**Do I need to be technical?** No. Install it, say "set up my brain", and answer in plain language.

**My agent already has memory. Why this?** Built-in memory stays inside one app, and you rarely see what it saved. This is a copy you can read, correct and take to another tool. They work well together.

**Is my data private?** The files stay on your computer, and the scripts never go online. Your agent does send what it reads to its model provider, as with any file. Keep the folder out of public repositories; the script warns you if it's in a repository that has a remote.

**Will it send or delete things on its own?** The skill tells agents to ask first. That is an instruction and not a lock, so also limit permissions in the tool itself.

**How much should I set up?** The memory folder first, then one skill. Add evals once a skill matters enough that you'd worry about changing it.

## In this repository

| Path | What |
|---|---|
| [`skills/agent-brain/`](skills/agent-brain/) | The skill: [`SKILL.md`](skills/agent-brain/SKILL.md), one guide per job, templates and scripts |
| [`evals/`](evals/) | Behaviour cases for the skill itself, including a brain with a planted password and a hidden instruction |
| [`tests/`](tests/) | Script tests: `python3 -m unittest discover tests` |

Found something it gets wrong? [Contributions are welcome](CONTRIBUTING.md), and a clear failure is the most useful kind.

## Credits and license

[MIT](LICENSE). The seven-part outline was inspired by [Greg Isenberg](https://gregisenberg.com)'s guide "How to get dangerously good with AI agents". The text, templates and scripts here are original; see [NOTICE.md](NOTICE.md).

Built by [Sanikant](https://sanikant.dev). More skills: [M3 Expressive for Jetpack Compose](https://github.com/sanikantv/m3-expressive-skill) · [Data safety form from code](https://github.com/sanikantv/data-safety-from-code).
