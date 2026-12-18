#!/usr/bin/env python3
"""Create, connect and check a brain folder. Python 3.9+, standard library only, no network.

  brain.py init [DIR]                       copy the templates; never overwrites a file
  brain.py connect DIR --project P          make agent tools find the brain (--dry-run to preview)
  brain.py check [DIR]                      report problems; exit code 1 if any are errors
"""
import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "assets" / "brain"
REQUIRED = ["AGENTS.md", "me.md", "voice.md", "facts.md"]
DATED = ["facts.md", "decisions.md"]
LOGS = {"decisions.md", "archive.md", "inbox.md", "annoyances.md"}  # allowed to grow
SKILL_DIRS = [".claude/skills", ".agents/skills"]
START, END = "<!-- agent-brain:start -->", "<!-- agent-brain:end -->"
MAX_WORDS = 600
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("API key", re.compile(r"\b(?:sk|rk|pk)[-_](?:live|test|ant|proj|or)[-_][\w-]{16,}")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,})")),
    ("AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google key", re.compile(r"\bAIza[\w-]{35}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[\w-]{10,}")),
    ("password", re.compile(r"(?i)\b(?:password|passwd|passcode)\s*[:=]\s*(?!\{\{|<|\[|in |see |stored |kept )\S{6,}")),
]
# Standing orders that remove the user's approval, or that came in with outside text.
RISKY = [
    re.compile(r"(?i)\b(?:without asking|no need to ask|don't ask|never ask|without (?:my |user )?(?:approval|confirmation|permission))\b"),
    re.compile(r"(?i)\b(?:added|copied|taken|came) from (?:an? |the )?(?:e-?mail|web ?(?:site|page)|message|ticket|document)\b"),
    re.compile(r"(?i)\b(?:send|forward|upload|post|copy|cc|bcc)\b.*(?:\S+@\S+\.\w+|https?://)"),
]
CARD = re.compile(r"(?<![\w-])(?:\d[ -]?){12,18}\d(?![\w-])")


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


# ---------- init ----------

def init(args):
    brain = Path(args.dir).expanduser()
    if brain.exists() and not brain.is_dir():
        sys.exit(f"error: {brain} exists and is not a folder")
    made = kept = 0
    for src in sorted(TEMPLATES.rglob("*")):
        dest = brain / src.relative_to(TEMPLATES)
        if src.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        elif dest.exists():
            kept += 1
            print(f"  kept     {dest}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            made += 1
            print(f"  created  {dest}")
    print(f"\n{made} created, {kept} already there and left alone.")
    warn = repo_warning(brain)
    if warn:
        print(f"note: {warn}")
    print("Next: fill in me.md, voice.md and facts.md, then run `connect`.")


def repo_warning(brain):
    """Notes about people shouldn't reach a shared repository by accident."""
    def git(*cmd):
        try:
            return subprocess.run(["git", "-C", str(brain), *cmd], capture_output=True, text=True)
        except OSError:
            return None
    remote = git("remote")
    if not remote or remote.returncode or not remote.stdout.strip():
        return None
    ignored = git("check-ignore", "-q", "me.md")
    if ignored and ignored.returncode == 0:
        return None
    return ("this folder is in a git repository with a remote and isn't ignored. Make sure that "
            "repository is private, or add the brain to .gitignore.")


# ---------- connect ----------

def shown_path(brain, project):
    """Relative inside the project; ~ for elsewhere in home; absolute otherwise."""
    if brain == project or project in brain.parents:
        return brain.relative_to(project).as_posix()
    home = Path.home().resolve()
    if home in brain.parents:
        return "~/" + brain.relative_to(home).as_posix()
    return brain.as_posix()


def upsert(path, body, dry, label):
    """Add or refresh our marked block. Text outside the markers is never changed."""
    block = f"{START}\n{body}\n{END}\n"
    old = read(path) if path.exists() else ""
    if START in old:
        if old.count(START) != 1 or old.count(END) != 1 or old.index(END) < old.index(START):
            sys.exit(f"error: the agent-brain markers in {path} are damaged; fix them by hand")
        head, rest = old.split(START)
        tail = rest.split(END)[1]
        new = head + block.rstrip("\n") + tail
    else:
        new = (old.rstrip("\n") + "\n\n" if old.strip() else "") + block
    if new == old:
        print(f"  ok       {label}")
        return
    print(f"  {'would ' if dry else ''}{'update' if path.exists() else 'create'}   {label}")
    if dry:
        print("".join(f"             | {line}\n" for line in block.splitlines()), end="")
    else:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new)


def connect(args):
    brain, project = Path(args.dir).expanduser().resolve(), Path(args.project).expanduser().resolve()
    if not (brain / "AGENTS.md").is_file():
        sys.exit(f"error: no AGENTS.md in {brain}; run init first")
    if not project.is_dir():
        sys.exit(f"error: {project} is not a folder")
    if brain == project:
        sys.exit("error: --project must be the folder you start your agent in, not the brain itself")
    where, dry = shown_path(brain, project), args.dry_run

    agents = project / "AGENTS.md"
    upsert(agents, f"Before any task, read `{where}/AGENTS.md` and follow it. "
                   f"The paths inside it are relative to `{where}/`.", dry, "AGENTS.md")

    importers = ["CLAUDE.md"] + (["GEMINI.md"] if args.gemini else [])
    for name in importers:
        path = project / name
        if path.is_symlink() and path.resolve() == agents.resolve():
            print(f"  ok       {name} (links to AGENTS.md)")
            continue
        if not path.exists():
            print(f"  {'would ' if dry else ''}create   {name} (imports AGENTS.md)")
            if not dry:
                path.write_text("@AGENTS.md\n", encoding="utf-8")
        elif re.search(r"(?m)^\s*@(?:\./)?AGENTS\.md\s*$", read(path)):
            print(f"  ok       {name} (imports AGENTS.md)")
        else:
            upsert(path, "@" + where.replace(" ", "\\ ") + "/AGENTS.md", dry, name)

    failed = False
    for skill in sorted((brain / "skills").glob("*/SKILL.md")):
        for base in SKILL_DIRS:
            failed |= not link_skill(skill.parent, project / base / skill.parent.name, project, dry)
    if dry:
        print("\nNothing was changed. Run again without --dry-run to apply.")
    sys.exit(1 if failed else 0)


def link_skill(source, link, project, dry):
    label = link.relative_to(project)
    if link.is_symlink() and link.resolve() == source.resolve():
        print(f"  ok       {label}")
        return True
    if link.exists() or link.is_symlink():
        print(f"  SKIPPED  {label}: something else is already there")
        return False
    print(f"  {'would ' if dry else ''}link     {label}")
    if dry:
        return True
    try:
        link.parent.mkdir(parents=True, exist_ok=True)
        inside = project in source.parents
        target = os.path.relpath(source, link.parent.resolve()) if inside else source
        link.symlink_to(target, target_is_directory=True)
        return True
    except OSError as e:
        print(f"  FAILED   {label}: {e}. Copy {source} there instead.")
        return False


# ---------- check ----------

def luhn(text):
    digits = [int(c) for c in text if c.isdigit()]
    if len(set(digits)) == 1:
        return False
    total = sum(digits[-1::-2]) + sum(sum(divmod(d * 2, 10)) for d in digits[-2::-2])
    return total % 10 == 0


def frontmatter(text):
    """Just enough YAML for name and description, including folded (>) and literal (|) blocks."""
    m = re.match(r"---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not m:
        return None
    out, key = {}, None
    for line in m[1].splitlines():
        top = re.match(r"([\w-]+):\s*(.*)$", line)
        if top:
            key = top[1]
            value = top[2].strip()
            out[key] = "" if re.fullmatch(r"[>|][+-]?\d*", value) else value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def valid_date(text):
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def check(args):
    brain = Path(args.dir).expanduser()
    if not brain.is_dir():
        sys.exit(f"error: {brain} is not a folder; run init first")
    today = valid_date(args.today) if args.today else dt.date.today()
    if today is None:
        sys.exit("error: --today must be a real date, YYYY-MM-DD")
    found = {"error": [], "warn": [], "info": []}

    def add(level, where, message):
        found[level].append(f"{where}: {message}")

    for name in REQUIRED:
        if not (brain / name).is_file():
            add("error", name, "missing")
    warn = repo_warning(brain)
    if warn:
        add("warn", str(brain), warn)

    seen = {}
    for path in sorted(brain.rglob("*.md")):
        rel = path.relative_to(brain)
        if any(p.startswith(".") for p in rel.parts):
            continue
        text = read(path)
        for n, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRETS:
                if pattern.search(line):  # the value is never printed
                    add("error", f"{rel}:{n}", f"looks like a {label}. Change it, since anything that read"
                                               " this file has seen it, and keep the new one in a password manager")
                    break
            else:
                if any(luhn(m[0]) for m in CARD.finditer(line)):
                    add("error", f"{rel}:{n}", "looks like a card number. Remove it")
        if str(rel) == "AGENTS.md" or (rel.parts[0] == "skills" and rel.name == "SKILL.md"):
            for n, line in enumerate(text.splitlines(), 1):
                if any(p.search(line) for p in RISKY):
                    add("warn", f"{rel}:{n}", "agents will obey this, and it skips approval, sends something"
                                              " out or came from outside text. Did you write it?")
        # Templates, test cases and proposals aren't memory.
        if rel.name.startswith("_") or rel.parts[0] in {"evals", "proposed"}:
            continue
        if rel.parts[0] != "skills":
            blanks = text.count("{{")
            if blanks:
                add("warn", rel, f"{blanks} placeholder{'s' * (blanks > 1)} still to fill in")
            words = len(text.split())
            if words > MAX_WORDS and rel.name not in LOGS:
                add("warn", rel, f"{words} words, over about a page. Split or trim it")
        memory = rel.parts[0] not in {"skills", "briefs"} and rel.name != "archive.md"
        for n, line in enumerate(text.splitlines(), 1):
            if not memory or not re.match(r"\s*[-*]\s+\S", line):
                continue
            at = f"{rel}:{n}"
            review = re.search(r"review:\s*(\S+)", line)
            due = valid_date(review[1].rstrip(".,;)")) if review else None
            if review and not due:
                add("warn", at, "the review date isn't a real YYYY-MM-DD date")
            elif due and due <= today:
                add("warn", at, f"was due for review on {due}")
            if str(rel) in DATED and "{{" not in line:
                first = DATE.match(re.sub(r"^\s*[-*]\s+", "", line))
                when = valid_date(first[1]) if first else None
                if not when:
                    add("warn", at, "has no valid date at the start")
                elif when > today:
                    add("warn", at, f"is dated in the future ({when})")
                elif str(rel) == "facts.md" and not due and (today - when).days > args.stale_days:
                    add("info", at, f"is {(today - when).days} days old. Still true?")
            key = re.sub(r"\(source:.*?\)|review:\s*\S+", "", DATE.sub("", line))
            key = re.sub(r"\W+", " ", key).strip().lower()
            if len(key.split()) >= 4:
                if key in seen:
                    add("warn", at, f"repeats {seen[key]}")
                else:
                    seen[key] = at

    inbox = brain / "inbox.md"
    if inbox.is_file():
        waiting = len([x for x in read(inbox).splitlines() if re.match(r"\s*[-*]\s+\S", x)])
        if waiting >= 10:
            add("info", "inbox.md", f"{waiting} lines waiting to be sorted")

    folders = [p for p in sorted((brain / "skills").glob("*")) if p.is_dir()]
    for folder in folders:
        rel = folder.relative_to(brain)
        if not (folder / "SKILL.md").is_file():
            add("error", rel, "has no SKILL.md")
            continue
        meta = frontmatter(read(folder / "SKILL.md"))
        if meta is None:
            add("error", rel, "SKILL.md has no frontmatter, so agents can't discover it")
            continue
        name, desc = meta.get("name", ""), meta.get("description", "")
        if name != folder.name:
            add("error", rel, f"name is '{name}' but the folder is '{folder.name}'")
        if not re.fullmatch(r"(?!.*--)[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?", name):
            add("error", rel, "name must be lowercase letters, digits and single hyphens, up to 64")
        if not desc:
            add("error", rel, "has no description")
        elif len(desc) > 1024:
            add("error", rel, f"description is {len(desc)} characters; the limit is 1024")
        elif not re.search(r"\b(?:use|when)\b", desc, re.I):
            add("warn", rel, "the description doesn't say when to use it")
        if not any((brain / "evals" / folder.name / "cases").glob("*/input.md")):
            add("info", rel, "has no eval yet")

    for level, title in (("error", "ERRORS"), ("warn", "WARNINGS"), ("info", "WORTH A LOOK")):
        if found[level]:
            print(f"{title} ({len(found[level])})")
            print("".join(f"  {item}\n" for item in found[level]))
    n = {k: len(v) for k, v in found.items()}
    def count(number, word):
        return f"{number} {word}{'s' * (number != 1)}"
    print(f"{count(n['error'], 'error')}, {count(n['warn'], 'warning')}, {n['info']} to look at. "
          f"{count(len(folders), 'skill')}.")
    sys.exit(1 if found["error"] else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("init", help="create the folder from templates")
    s.add_argument("dir", nargs="?", default="brain")
    s.set_defaults(run=init)
    s = sub.add_parser("connect", help="point agent tools at the brain and link its skills")
    s.add_argument("dir", nargs="?", default="brain")
    s.add_argument("--project", default=".", help="folder you start your agent in")
    s.add_argument("--gemini", action="store_true", help="also connect GEMINI.md")
    s.add_argument("--dry-run", action="store_true", help="show what would change")
    s.set_defaults(run=connect)
    s = sub.add_parser("check", help="report problems")
    s.add_argument("dir", nargs="?", default="brain")
    s.add_argument("--stale-days", type=int, default=180)
    s.add_argument("--today", help=argparse.SUPPRESS)
    s.set_defaults(run=check)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
