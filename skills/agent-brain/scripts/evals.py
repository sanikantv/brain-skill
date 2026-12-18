#!/usr/bin/env python3
"""Scaffold, score and compare skill evals. Python 3.9+, standard library only, no network.

  evals.py new NAME [--brain brain]         create the eval folder
  evals.py report RUN.jsonl                 share of checks passed, weakest checks, worst and flaky cases
  evals.py compare BEFORE.jsonl AFTER.jsonl KEEP, RERUN or REVERT (--check NAME to target one)
  evals.py agree HUMAN.jsonl JUDGE.jsonl    how far the judge can be trusted
  evals.py lock NAME / verify NAME          detect edits to the cases or grader

Each line of a results file is one case on one repeat:
  {"case": "a", "run": 1, "checks": {"numbers-match": true}, "seconds": 41, "cost_usd": 0.06}
This script only counts. Your agent runs the skill and the judge.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import variance

TEMPLATES = Path(__file__).resolve().parent.parent / "assets" / "eval"
EPS = 1e-9


def load(path):
    rows, seen, names = [], set(), None
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError as e:
        sys.exit(f"error: {e}")
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue

        def bad(why):
            sys.exit(f"error: {path}:{n}: {why}")
        try:
            row = json.loads(line)
        except ValueError as e:
            bad(f"not valid JSON ({e})")
        if not isinstance(row, dict) or not isinstance(row.get("case"), str):
            bad('needs a "case" name')
        row.setdefault("run", 1)
        checks = row.get("checks")
        if not isinstance(checks, dict) or not checks:
            bad('needs "checks" with at least one result')
        if not all(isinstance(v, bool) for v in checks.values()):
            bad("every check must be true or false")
        for field in ("seconds", "cost_usd"):
            value = row.get(field)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
                bad(f'"{field}" must be a number')
        if names is not None and set(checks) != names:
            bad("has different checks from the lines above, so the scores can't be added up")
        names = set(checks)
        key = (row["case"], str(row["run"]))
        if key in seen:
            bad(f"repeats case '{key[0]}', run {key[1]}")
        seen.add(key)
        rows.append(row)
    if not rows:
        sys.exit(f"error: {path} has no results")
    return rows


def passed(row, checks):
    return sum(row["checks"][c] for c in checks) / len(checks)


def score(rows, checks=None):
    """Average of the case scores, so a case with extra repeats doesn't count for more."""
    checks = checks or list(rows[0]["checks"])
    cases = group(rows, "case").values()
    return sum(sum(passed(r, checks) for r in rs) / len(rs) for rs in cases) / len(cases)


def clean(rows):
    return f"{sum(all(r['checks'].values()) for r in rows)} of {len(rows)}"


def margin(*sets, checks=None):
    """How far the score (or the difference between two) can move by luck alone.

    Twice the standard error from repeats of the same case, so it shrinks as repeats are added.
    None if any case has a single repeat. It says nothing about cases that aren't in the eval.
    """
    total = 0.0
    for rows in sets:
        picked = checks or list(rows[0]["checks"])
        cases = group(rows, "case").values()
        for rs in cases:
            if len(rs) < 2:
                return None
            total += variance([passed(r, picked) for r in rs]) / len(rs) / len(cases) ** 2
    return 2 * total ** 0.5


def group(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[str(r[key])].append(r)
    return dict(out)


def average(rows, field):
    values = [r[field] for r in rows if r.get(field) is not None]
    return sum(values) / len(values) if len(values) == len(rows) else None


def pct(x):
    return f"{100 * x:.1f}%"


def report(args):
    rows = load(args.run_file)
    cases = group(rows, "case")
    noise = margin(rows)
    print(f"Checks passed: {pct(score(rows))}" + (f" +/- {100 * noise:.1f}" if noise is not None else "")
          + f"  ({len(cases)} cases, {len(rows)} runs)")
    print(f"Outputs passing every check: {clean(rows)}")
    if noise is None:
        print("Some cases ran only once, so the run-to-run noise is unknown. Use 3 repeats.")
    for field, label, unit in (("seconds", "Average time", "s"), ("cost_usd", "Average cost", " USD")):
        value = average(rows, field)
        if value is not None:
            print(f"{label}: {value:.3g}{unit} per run")

    print("\nBy check, weakest first")
    by_check = {c: sum(r["checks"][c] for r in rows) / len(rows) for c in rows[0]["checks"]}
    for c, value in sorted(by_check.items(), key=lambda x: x[1]):
        print(f"  {pct(value):>6}  {c}")

    failing = sorted((score(rs), name) for name, rs in cases.items() if score(rs) < 1)[:3]
    if failing:
        print("\nWorst cases")
        for value, name in failing:
            missed = sorted({c for r in cases[name] for c, ok in r["checks"].items() if not ok})
            notes = [r["note"] for r in cases[name] if r.get("note")]
            print(f"  {pct(value):>6}  {name}: {', '.join(missed)}" + (f" ({notes[0]})" if notes else ""))
    flaky = [(name, c) for name, rs in sorted(cases.items()) for c in rs[0]["checks"]
             if len({r["checks"][c] for r in rs}) > 1]
    if flaky:
        print("\nFlaky: passes on some repeats and fails on others")
        for name, c in flaky:
            print(f"  {name}: {c}")


def compare(args):
    before, after = load(args.before), load(args.after)
    a, b = group(before, "case"), group(after, "case")
    if set(a) != set(b):
        sys.exit("error: the two runs cover different cases: " + ", ".join(sorted(set(a) ^ set(b))))
    if set(before[0]["checks"]) != set(after[0]["checks"]):
        sys.exit("error: the two runs use different checks, so the scores can't be compared")
    checks = list(before[0]["checks"])
    if args.check and args.check not in checks:
        sys.exit(f"error: no check called '{args.check}'; there are: {', '.join(checks)}")

    def change(picked):
        return (score(before, picked), score(after, picked), margin(before, after, checks=picked))

    def show(label, result):
        x, y, noise = result
        luck = "noise unknown" if noise is None else f"noise +/- {100 * noise:.1f}"
        print(f"  {pct(x):>6} -> {pct(y):>6}  {100 * (y - x):+6.1f}  ({luck})  {label}")

    results = {c: change([c]) for c in checks}
    overall = change(checks)
    show("OVERALL", overall)
    for c in checks:
        show(c, results[c])
    print(f"\nOutputs passing every check: {clean(before)} -> {clean(after)}")
    better = [c for c in sorted(a) if score(b[c]) > score(a[c]) + EPS]
    worse = [c for c in sorted(a) if score(b[c]) < score(a[c]) - EPS]
    print(f"Cases better: {', '.join(better) or 'none'}")
    print(f"Cases worse:  {', '.join(worse) or 'none'}")
    stuck = [f"{name} ({c})" for name in sorted(a) for c in checks
             if not any(r["checks"][c] for r in a[name] + b[name])]
    if stuck:
        print(f"Fail every time, before and after: {', '.join(stuck)}")
    for field, label in (("seconds", "Time"), ("cost_usd", "Cost")):
        x, y = average(before, field), average(after, field)
        if x and y is not None:
            print(f"{label} per run: {x:.3g} -> {y:.3g} ({100 * (y / x - 1):+.0f}%)")

    x, y, noise = results[args.check] if args.check else overall
    what = args.check or "the overall score"
    dropped = [c for c, (p, q, n) in results.items()
               if c != args.check and n is not None and p - q > n + EPS]
    if y - x <= EPS:
        verdict = f"REVERT: {what} is no better. Keep the change only if it makes the skill simpler or cheaper"
    elif noise is None:
        verdict = f"RERUN: {what} is better, but with one repeat per case the noise is unknown"
    elif y - x <= noise + EPS:
        verdict = f"RERUN: {what} is better, but by no more than the noise. Add repeats to both versions"
    else:
        verdict = f"KEEP: {what} is better by more than the noise"
    if dropped:
        verdict += f". Look first at what clearly got worse: {', '.join(dropped)}"
    print(f"\n{verdict}")


def agree(args):
    human = {(r["case"], str(r["run"])): r for r in load(args.human)}
    judge = {(r["case"], str(r["run"])): r for r in load(args.judge)}
    both = sorted(set(human) & set(judge))
    if not both:
        sys.exit("error: the files have no case and run in common")
    missed = len(set(human) ^ set(judge))
    if missed:
        print(f"note: {missed} results appear in only one file and were ignored")
    checks = [c for c in human[both[0]]["checks"] if c in judge[both[0]]["checks"]]
    if not checks:
        sys.exit("error: the files have no checks in common")
    total = same = false_pass = 0
    print("Agreement by check")
    for c in checks:
        pairs = [(human[k]["checks"][c], judge[k]["checks"][c]) for k in both]
        ok = sum(h == j for h, j in pairs)
        lenient = [k[0] for k in both if judge[k]["checks"][c] and not human[k]["checks"][c]]
        total, same, false_pass = total + len(pairs), same + ok, false_pass + len(lenient)
        print(f"  {pct(ok / len(pairs)):>6}  {c}" + (f"  false pass: {', '.join(lenient)}" if lenient else ""))
    print(f"\nOverall {pct(same / total)} over {len(both)} results. "
          f"False passes: {false_pass}. Too strict: {total - same - false_pass}.")
    print("Good enough to use." if same / total >= 0.9 else
          "Below 90%: reword the checks that disagree most, then try again.")


def folder(args):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.name):
        sys.exit("error: use the skill's name: lowercase letters, digits and single hyphens")
    return Path(args.brain).expanduser() / "evals" / args.name


def new(args):
    root = folder(args)
    if not Path(args.brain).expanduser().is_dir():
        sys.exit(f"error: no folder {args.brain}; run `brain.py init` first or pass --brain")
    for name in ("cases", "holdout", "results"):
        (root / name).mkdir(parents=True, exist_ok=True)
    for src in sorted(TEMPLATES.glob("*.md")):
        dest = root / src.name
        if dest.exists():
            print(f"  kept     {dest}")
        else:
            dest.write_text(src.read_text(encoding="utf-8").replace("{{skill name}}", args.name), encoding="utf-8")
            print(f"  created  {dest}")
    print("Next: add cases/<case>/input.md, great.md and notes.md, then edit grader.md.")


def fingerprint(root):
    if not (root / "grader.md").is_file():
        sys.exit(f"error: no grader.md in {root}")
    files = [root / "grader.md"]
    for name in ("cases", "holdout"):
        files += [p for p in (root / name).rglob("*") if p.is_file() and p.name != ".DS_Store"]
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}


def lock(args):
    root = folder(args)
    prints = fingerprint(root)
    if len(prints) < 2:
        sys.exit("error: there are no cases to lock yet")
    (root / "lock.json").write_text(json.dumps(prints, indent=2) + "\n", encoding="utf-8")
    print(f"Locked {len(prints)} files. Commit lock.json so that a re-lock shows up in the diff.")


def verify(args):
    root = folder(args)
    try:
        saved = json.loads((root / "lock.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"error: can't read the lock, run `lock` first ({e})")
    now = fingerprint(root)
    changes = [f"  {'added' if f not in saved else 'removed' if f not in now else 'changed'}  {f}"
               for f in sorted(set(saved) | set(now)) if saved.get(f) != now.get(f)]
    if changes:
        print("The test has changed since it was locked, so scores can't be compared:")
        print("\n".join(changes))
        sys.exit(1)
    print(f"Unchanged: {len(now)} files match the lock.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    for name, run in (("new", new), ("lock", lock), ("verify", verify)):
        s = sub.add_parser(name)
        s.add_argument("name", help="name of the skill being tested")
        s.add_argument("--brain", default="brain")
        s.set_defaults(run=run)
    for name, run, files in (("report", report, ["run_file"]), ("compare", compare, ["before", "after"]),
                             ("agree", agree, ["human", "judge"])):
        s = sub.add_parser(name)
        for f in files:
            s.add_argument(f)
        if name == "compare":
            s.add_argument("--check", help="decide on this one check: the one the change was meant to fix")
        s.set_defaults(run=run)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
