# Memory

## What goes where

| File | Holds | Test for adding a line |
|---|---|---|
| `AGENTS.md` | Rules for agents, and what needs approval | Would breaking this annoy the user on most tasks? |
| `me.md` | Who they are, how they decide | Would it change how you approach a task? |
| `voice.md` | How they write, with real samples | Could you spot their writing from this? |
| `facts.md` | True statements, split into public and internal | Might an agent need to state this correctly? |
| `decisions.md` | What was decided, when, why | Might someone reopen this without knowing the reason? |
| `taste.md` | What they love and reject | See `taste.md` in this folder |
| `people/<name>.md` | One page per person | Will they come up again? |
| `projects/<name>.md` | Goal, status, what was tried | Is it still active? |
| `inbox.md` | Unsorted thoughts | Anything. Sort it later |
| `archive.md` | Facts that stopped being true | Moved here, not deleted |

Some tools also keep automatic memory. Leave that alone. It is the tool's own notebook; the brain is the copy the user has checked and can take elsewhere.

## Writing a good line

```markdown
- 2026-03-04: Signed contracts count as closed deals; verbal yeses don't (source: user). Why: the board reads this number.
- 2026-03-04: Support hours are 9 to 17 CET (source: website). review: 2026-09-01
```

One fact per line, with a date, a source, and a reason if it isn't obvious. This applies to `facts.md` and `decisions.md`; `me.md` and `voice.md` can be prose with one date at the top. The date is when the line was written down. If the source is undated, say so, and turn "next week" into a question, not a fact. Add `review: YYYY-MM-DD` to anything with a shelf life, such as prices, headcount or roadmaps. The checker flags it once the date passes.

**Public or internal?** Put a fact under public only if it has been published or told to customers. If unsure, it is internal.

**Don't save**: what the code or git history already shows, one-off details, guesses about mood or motive, health or other sensitive details about third parties, or secrets.

## Update the brain

After a task, or when asked:

1. List the corrections, decisions and new durable facts from this session.
2. Check each against what is already there. Edit the existing line rather than adding a near-copy.
3. Write it to one file only. If it contradicts something, ask.
4. Reply with one line per change: `facts.md: support hours are now 9 to 17`.

Changes to `AGENTS.md` or a skill alter how every later session behaves, so show the exact wording first and wait for a yes.

## Fill it from existing material

With permission, writing samples are the quickest way to a good `voice.md`. Read 20 to 30 real messages the user wrote, note patterns (sentence length, greetings, what they never say), and quote a few short lines as examples. Remove other people's names and details from the quotes. With fewer than about ten samples, call the result a draft, and don't turn something that merely didn't appear ("never uses emoji") into a rule. Ask.

## Sort the inbox

Move each new line of `inbox.md` to the right file with its date, or to a project as a to-do. Ask about the unclear ones in one batch. Clear only lines you have moved.

## Weekly clean-up

1. Run `python3 <skill>/scripts/brain.py check brain`.
2. Read for what it can't see: files that contradict each other, rules that overlap, projects that have ended.
3. Present each issue with a proposed fix, and apply only the approved ones.

## Handoff

Long sessions fill up with dead ends and old tool output, and quality drops. Suggest a fresh session when a task is finished, the topic changes, or you notice yourself repeating or forgetting. Write `handoff.md` next to the work, under a page:

```markdown
# Handoff: <task> (<date>)
**Goal**: one sentence
**Next action**: the very first thing the new session should do
**State**: done / in progress / not started. Say what was verified, and how
**Decisions**: what, and why
**Files that matter**: path, and one line on why
**Tried and failed**: what, and why it didn't work
**Open questions for the user**
```

"Tried and failed" saves the most time, because otherwise the next session will try it again. Never write "tests pass" unless you ran them. Test the page with this: could a fresh agent start work without asking "what were we doing?"

Then give the user a line to paste: `Read handoff.md, then continue with the next action.` Delete the file when the work is finished, after moving anything lasting into the brain.

For heavy reading in the middle of a task, send a subagent if the tool has them and keep only its short report.
