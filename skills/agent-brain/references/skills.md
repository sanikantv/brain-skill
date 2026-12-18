# Writing skills

A skill is one job, written down well enough that an agent with no other context does it the user's way.

## Is it worth one?

Yes if it recurs, has a recognisable "right", and the user has had to correct it. No if it happens once, or if any agent already does it fine without help. Good first choices: the weekly task they like least, then the daily one, then the one only they know how to do.

## Do the job first, then write it down

Don't draft a skill from imagination. Do the real task with the user, take corrections until they accept the result, then extract:

- the words they used to ask for it
- the steps that were needed, in order, without the detours
- every correction, with the reason behind it
- how you both knew it was finished

If the work has just been done in this session, all of this is already in the conversation. Use it, and ask only about gaps.

## Shape

```markdown
---
name: weekly-update
description: Write the Friday team update from project notes and metrics. Use when the user asks for "the weekly update", "Friday's update" or a summary of the week for the team.
---

# Weekly update

1. Check the date in metrics/this-week.csv. Stop and say so if it isn't this week's, because last week's file is easy to pick up by mistake.
2. Read projects/ for what changed in the last seven days.
3. Write: numbers, wins, problems, what is needed. Under 250 words, in the style of voice.md.

## Done when
- Every number appears in the CSV. People forward this, so a guessed number spreads.
- Each problem has an owner.

## Learned the hard way
- 2026-03-06: Reported a verbal yes as a closed deal. Count signed contracts only.
```

Save it as `brain/skills/<name>/SKILL.md`, then run `brain.py connect` again so that the user's tools can find it. Each tool looks in its own folder (see `platforms.md`).

**Name**: lowercase letters, digits and single hyphens, up to 64 characters, same as the folder.

**Description**: up to 1,024 characters, and the part to spend the most time on. It is all an agent sees when deciding whether to load the skill. State what it does, then when to use it, in phrases the user really says. If another skill is close, say what this one isn't for.

**Body**: aim for a page. Give the reason for any rule that isn't obvious, so that the agent can handle cases the rule didn't foresee. Strings of capitalised MUST and NEVER usually mean a reason is missing.

**Extra files**: two or three outputs the user loved in `examples/`, a template in `assets/`, longer background in `references/` with a note on when to read it, and a script in `scripts/` for anything that has to come out the same every time.

## One job each

Split a skill that has "and also" in its description. Writing a report and sending it are two jobs, and the second needs approval that the first doesn't.

## Test before calling it done

1. Open a fresh session, or a subagent that hasn't seen this conversation.
2. Ask the way the user would, without naming the skill. Did it load? If not, fix the description.
3. Check the result. Anything you had to add in chat belongs in the file.
4. Ask for something nearby that it should *not* handle. If it loads anyway, narrow the description.

## Keep it healthy

Each correction in real use becomes a line under "Learned the hard way", and a case in the eval. When that list reaches about ten, fold the lessons into the steps. When the skill matters enough that you would worry about changing it, build an eval (`evals.md`).

Read other people's skills for how they are built. Before installing one, read all of it, scripts included: a skill is instructions your agent will follow with your access.
