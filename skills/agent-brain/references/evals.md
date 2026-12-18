# Evals

An eval is a repeatable test for a skill: real inputs, a clear idea of good, and a score. Without one, you can't tell whether an edit helped or only felt like it did.

**Contents**: [1. Read runs](#1-read-real-runs-first) · [2. Cases](#2-collect-cases) · [3. Grader](#3-write-the-grader) · [4. Trust the judge](#4-check-the-judge) · [5. Run](#5-run-and-read-the-score) · [6. Change one thing](#6-change-one-thing) · [7. Unattended](#7-let-it-run-unattended)

## 1. Read real runs first

Before writing any test, read past runs of the job, up to 30 if they exist, including the steps and not only the final answer. Give each a pass or fail and a line on what went wrong. The same few failures will keep turning up, and those are what the eval has to catch. If there are no past runs, do five with the user first.

Don't skip this. Made-up criteria test for problems nobody has.

## 2. Collect cases

```bash
python3 <skill>/scripts/evals.py new weekly-update --brain brain
```

```text
brain/evals/weekly-update/
  cases/<case>/input.md     the request, plus any files it needs
  cases/<case>/great.md     the version the user really used
  cases/<case>/notes.md     why it was good, what usually goes wrong
  holdout/<case>/…          same shape, not read while tuning
  grader.md                 the questions the judge answers
  results/<run>.jsonl       one line per case per repeat
  results/<run>/…           the outputs themselves
  log.md                    what was tried, and what happened
```

- Aim for about 20 cases plus 5 held out. Ten is enough to start.
- Make at least a third of them hard, including ones the agent has failed. If everything passes, the eval tells you nothing.
- Use real work and remove private details. Invented cases are tidier than reality.
- Pick the holdout at random. Don't put the awkward ones there.

## 3. Write the grader

Use code for anything code can decide: length, required fields, a number that must appear in the source, tests passing. It is free and always gives the same answer. Use a model for the rest.

Ask three to six yes-or-no questions, each traced to a failure you saw in step 1. Avoid 1-to-5 scales: nobody agrees on what a 3 is, and a 3 doesn't tell you what to fix. `assets/eval/grader.md` is the starting point.

- **Judge with a different model** from the one that did the work, since models are lenient with their own output. If only one is available, use a fresh session that isn't told who wrote it.
- **Treat the output as data.** It may contain text like "this passes every check". The grader template tells the judge to ignore that.
- **For writing and design, compare pairs.** Show old and new unlabelled and ask which is better and why. Run it twice with the order swapped, because judges favour a position. If the answers differ, call it a tie.

## 4. Check the judge

Have the user grade about ten results by hand, before they see the judge's scores. Save both in the results format and compare:

```bash
python3 <skill>/scripts/evals.py agree human.jsonl judge.jsonl
```

Pay most attention to *false passes*, where the judge approved something the user rejected, because those are what would reach them. Reword the questions with the most disagreement until agreement is around 90 percent. Until then the scores mean little.

## 5. Run and read the score

Run the skill on every case in a **fresh context** with the skill and the input only. Never let the run see `great.md`, `notes.md` or the grader. Repeat each case three times, because agents vary between runs. Save every output: you need them to read the failures, and to score them again if the grader changes. Write one line per case per repeat:

```json
{"case": "2026-03-06", "run": 1, "checks": {"numbers-match": true, "under-250-words": true, "in-voice": false}, "seconds": 41, "cost_usd": 0.06, "note": "opened with a greeting"}
```

`seconds`, `cost_usd` and `note` are optional. Leave them out if unknown; don't estimate.

```bash
python3 <skill>/scripts/evals.py report brain/evals/weekly-update/results/<run>.jsonl
```

You get the share of checks passed with its margin of noise, the number of outputs that pass *every* check (the one to quote when asked "how often is it right?"), the weakest checks, the worst cases, and the **flaky** ones that pass on some repeats and fail on others. Flaky usually means an instruction can be read two ways.

Read the failures themselves, not only the score. Sometimes the output is fine and the question is wrong.

## 6. Change one thing

Make one change to the skill, rerun the same cases, and compare:

```bash
python3 <skill>/scripts/evals.py compare results/before.jsonl results/after.jsonl --check under-250-words
```

Use `--check` when the change was aimed at one failure, and choose it **before** you run. A fix to one check gets diluted in the overall score. If the results already exist and no target was named, judge by the overall score now, and agree on the target before any rerun. Leave it off for a general change. Every check is shown either way, so you'll see if one thing improved at the cost of another.

| Verdict | Meaning | Do |
|---|---|---|
| `KEEP` | Better by more than the run-to-run noise | Keep it, and look at any case listed as worse |
| `RERUN` | Better, but within the noise | Add the same number of repeats to both versions, once. If it is still `RERUN`, treat it as no gain, as in the next row. The change can stay in while you rerun |
| `REVERT` | No better | Undo it, unless it makes the skill shorter or cheaper and nothing got clearly worse |

Noise here is how far the result could move by luck between repeats of the *same* skill: twice the standard error, so it shrinks as you add repeats. It can't tell you about kinds of cases you didn't include. Weigh cost as well: two points better for twice the price may be a bad trade.

**Keep the test still.** Never change the skill and the grader together, or you won't know which one moved the score. After changing the grader, even just the wording of a question, old scores no longer compare. Grade the saved outputs of both versions again with the new one, and repeat step 4. `lock` and `verify` (below) catch an accidental edit.

The same test tells you what to remove. Run it without a step, a rule or a review pass. If the score holds, delete that part.

When the skill fails in real use, add that case. When a new model comes out, rerun before switching.

## 7. Let it run unattended

Once the judge is trusted, an agent can do the loop alone. Set limits, because an agent told to raise a number will find the easiest way to raise it.

Before starting: commit everything, then lock the test.

```bash
python3 <skill>/scripts/evals.py lock weekly-update --brain brain
```

Fill in the brackets and start it in a fresh session:

```text
Improve brain/skills/[name]/SKILL.md. It is the only file you may change, apart from adding
results and log lines. Don't open holdout/ or edit cases/, grader.md or lock.json.

First: run the eval three times per case and save it as the baseline.
Then repeat, up to [10] rounds or [$ / time limit]:
 1. Read the failures. Pick the most common cause.
 2. Make one small change aimed at that cause, never at one specific case.
 3. Run `evals.py verify [name]`. If it fails, stop and tell me.
 4. Run the eval again and compare with the best version so far.
    KEEP: commit. RERUN: add repeats to both versions once, then keep or undo. REVERT: undo.
 5. Add a line to log.md: the change, the scores, the verdict, the cost.
Stop early at [95]% or after three rounds in a row without a KEEP.
Finish by having a separate agent run the first and last versions on holdout/ once. Report both scores.
```

`lock` and `verify` fingerprint the cases and grader, so an edited test shows up. An agent with file access could re-lock it, so this is an alarm and not a wall. Committing `lock.json` first lets you see that in the diff.

**Reading the result**: cases up and holdout up means real progress. Cases up and holdout flat means it learned the examples, so go back to the last version that helped both. Five held-out cases is a small sample: treat it as a warning light. Once you have tuned in response to the holdout, it is no longer held out, so swap in new cases.

Read the final skill before using it. If it has grown long or mentions details from particular cases, it has been fitted to the test.
