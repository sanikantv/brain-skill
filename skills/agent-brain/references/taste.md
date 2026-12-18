# Taste and agency

## Build taste.md from choices

Few people can describe their taste, but nearly everyone can pick between two things. So don't ask "what is your style?":

1. Produce three to five versions of something real that differ in kind: structure, tone, density. Five shades of the same idea teach nothing.
2. Ask which one they would send, and what is wrong with the others.
3. Write the reasons down as rules, in their words, with a date.

```markdown
## Never
- 2026-03-04: No opening question. "Sounds like an ad." (rejected: landing page v2)
```

The quote and the thing it was about keep the rule honest. "Make it punchy" can't be checked; "first sentence under 12 words" can.

**Every rejection is worth a line.** When the user turns something down, ask why if it isn't clear, and offer the line for `taste.md`.

**Keep references.** A `taste/` folder of things the user wishes they had made, each with one line on what is good about it. Take the principle from them, don't copy the work.

## Find the unwritten rules

Read `taste.md` and the last 20 or so things the user approved or rejected. Report the patterns that aren't written down yet, with at least two pieces of evidence for each, and mark the ones you are unsure of. Add only those the user confirms. People's stated taste and their actual choices often differ. When they do, ask.

## Review against it

Use a fresh agent for this, ideally on a different model, because an agent that has just made something tends to defend it.

```text
You are the editor. Read brain/taste.md and brain/voice.md, then the work.
Verdict on the first line: SHIP, FIX or START OVER.
Then list each miss: quote the line, name the rule it breaks, say why it matters.
If something is wrong but no rule covers it, list it under "Not covered by a rule".
Do not rewrite anything. If it meets the bar, say SHIP and stop.
```

"Not covered by a rule" is where new rules come from. Allowing a plain SHIP matters too, since a reviewer told to find problems always will.

## Agency

**Annoyance list.** Keep `brain/annoyances.md`: one dated line for whatever was slow, manual or broken. Once a week, pick the one that cost the most time and build the smallest fix. Offer to add a line when the user grumbles about something.

**Don't accept the first no.** Before reporting that something can't be done, look for three other routes and say what each costs. A permission or safety limit is different: report it, and don't route around it.

**Write down what can be decided alone.** The approval lists in `AGENTS.md` should sort by how easily a thing can be undone:

| Just do it | Do it, then tell me | Ask first |
|---|---|---|
| Read, draft, run tests, edit on a branch | Rename files, add a dev dependency | Send, publish, pay, delete, merge, change access |

Move an item to the left only after a run of good results, and only when the user says so.
