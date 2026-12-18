# Running several agents

Only worth doing when briefs are clear and results can be checked. Three agents with vague briefs make three things to redo.

## Is this parallel work?

Run tasks side by side when **all** of these hold:

- none needs another's result
- they don't edit the same files
- each has a finish line that can be checked, ideally an eval or tests
- the user has time to review them all

Keep judgment-heavy or fuzzy work in the main session. Start with two or three agents and add one at a time. The limit is nearly always the user's review time, not the number of agents.

## Set up

1. Write one brief per task in `brain/briefs/<date>/` (`briefs.md`). Name the files each may touch, and where to write progress.
2. Give each its own space. For code, that is a git worktree per task:
   ```bash
   git worktree add ../myapp-pricing -b pricing-page
   ```
   Worktrees don't include ignored files such as `.env` or installed packages, so each needs its own setup. Agents still share ports, databases and accounts; give each its own or run those steps one at a time. For non-code work, use a folder each.
3. Pick models by job: the strongest for planning and review, a faster one for well-specified work in between.

## Manager brief

```text
Read brain/AGENTS.md and every brief in brain/briefs/[date]/.
Start one agent per brief, each in its own worktree or folder. Give it the brief and the brain's
location, since it can't see this conversation.
When one finishes, check it: run the tests or the matching eval yourself, then have a reviewer
on a different model compare it with the brief and brain/taste.md.
If it misses, send it back once with specifics. If it misses again, mark it stuck.
Don't merge, publish, send or delete. If one agent needs a decision, park it and let the others go on.
When all are finished or stuck, send me one summary.
```

The manager runs the checks itself because "all tests pass" from a worker is a claim, not a result.

## Summary format

```markdown
**Needs your decision**: the question, the options, a recommendation
**Ready to approve**: what it is, how it was checked, where it is
**Stuck**: what was tried, what would unblock it
**Cost**: time and spend, if known
```

Decisions come first, because they are what is waiting on the user.

## Keeping it manageable

- **Review in batches**, once or twice a day. Agents write progress to a log, so nobody has to watch.
- **Keep a backlog.** Briefs that are ready to go in `brain/briefs/backlog/` mean a free agent always has a next task.
- **Merge one at a time** and rerun the tests after each, since changes that work alone can break together.
- **Clean up**: `git worktree remove <path>` after merging. Check for uncommitted work first.

**Pay for more capacity?** Only if agents wait on usage limits more often than they wait on the user. If they are waiting on the user, better briefs help and another plan doesn't. A plan from a second provider is often the better buy, as it also gives you a reviewer on a different model.
