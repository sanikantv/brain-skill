# Briefs

Most disappointing output comes from a thin request, not a weak model. A brief gives the agent what a capable new colleague would need on day one.

## The template

```text
Goal:            the outcome, and why it matters now
Context:         who it is for, what exists already, which files to read first
Done looks like: format, length, where it goes
Avoid:           known mistakes, and ideas already tried and rejected
You may:         what can be decided without asking
Check:           how to test the result before showing it
```

`You may` is what stops an agent either asking about everything or assuming too much.

## Turning a rough request into a brief

1. Take the request as given, typed or dictated. Rambling is fine, since it usually carries the context a tidy one-liner drops.
2. Fill in what you can from the brain and the project. Don't ask for what a file can tell you.
3. Ask up to five questions, in one batch, and only those whose answers would change the result. Give your best guess with each, so the user can reply "yes to all but 3".
4. Show the finished brief. For anything that takes more than a few minutes, show a short plan too, and wait for a yes.
5. Save briefs likely to come back as `brain/briefs/<name>.md`. A brief used three times should become a skill.

For a small, clear task, skip all this and do it. A brief is for work where a wrong first attempt is expensive.

### Example

Request: "write something for the customers about the outage"

```text
Goal:            Keep trust after Tuesday's outage. Support is getting 40 tickets a day about it.
Context:         Business customers, not engineers. Timeline in docs/incidents/tuesday.md.
Done looks like: One email under 200 words: what happened, who was affected, what changed, who to contact.
Avoid:           "We apologise for any inconvenience". Blaming the hosting provider. Promising it can't recur.
You may:         Choose the subject line. Do not send it.
Check:           Every time and number matches the incident file. Read it once as an angry customer.
```

## Habits that pay off

- **Show, don't describe.** One example they love and one they can't stand say more about style than a list of adjectives.
- **Ask for disagreement.** Agents lean towards agreeing. After a plan, answer this without being asked: *what would I do differently, and what is the user not seeing?* If the plan is good, say so. Don't make up an objection.
- **Fix the brief, not only the output.** When a result misses, find the line that was missing, add it, and run again. A hand-fix helps once. A better brief helps every time.
- **The stranger test.** Could someone with no other context do the job from this page? If not, it isn't ready.
