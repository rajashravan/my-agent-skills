---
name: git-archaeologist
description: Excavate a file's git history and summarize how it evolved — who changed it, what was rewritten or reverted, and whether the pattern suggests an incident or a period of instability. Use when asked to summarize the history of this file, what's the history here, who has worked on this and why, or why this code looks the way it does. Not for a plain `git blame` or `git log` lookup, and not for generating a changelog or release notes — those want raw output, not an interpretation.
argument-hint: [file-path] [optional-function-name]
allowed-tools: Bash(git log *) Bash(git blame *) Bash(git show *) Bash(git rev-list *) Bash(git shortlog *) Read
---

Reconstruct how a file came to look the way it does, and report it as prose
someone can paste into a design doc, onboarding notes, or an incident writeup.

## 1. Gather the history

    git log --follow --stat -- <file>     # shape: dates, authors, churn per commit
    git log --follow -p -- <file>         # full diffs
    git blame -w <file>                   # who owns each surviving line

To trace a single function instead of a whole file:

    git log -L :<function>:<file>

`-L` does not combine with `--follow`; run it on its own.

Useful for the overview line:

    git log --follow --format='%h %ad %an %s' --date=short -- <file>
    git shortlog -sn --follow -- <file>

If the file has fewer than about five commits, say so plainly and keep the
report proportionate. A short history is a finding, not a gap to fill.

If `git log` returns nothing at all, the file is untracked or the path is wrong.
Both cases exit 0 with empty output rather than erroring, so check for this
explicitly. Say which it is and stop — never characterize a file whose history
you could not read.

## 2. Decide what is notable

Read `${CLAUDE_SKILL_DIR}/reference/analysis-guide.md` and apply its criteria.
Most commits are routine; the report covers the ones that are not.

## 3. Write the report

Four sections, plain prose, no bullet-point dumps of the raw log:

**Overview** — when the file was created and by whom, its age, total commits,
distinct authors, and whether activity is ongoing or dormant.

**Key changes** — rewrites and significant refactors in chronological order.
For each: approximate date, author, short SHA, what changed, and what the commit
message says about why.

**Notable patterns** — reverts, bursts of urgent-looking commits, repeated
fixes to the same area, ownership concentration or churn. Name the pattern and
cite the commits that show it. Omit the section if nothing qualifies.

**Before you modify this file** — what a person should know first: fragile
areas, decisions that look arbitrary but were deliberate, past fixes worth not
undoing.

## Grounding

Every claim traces to a commit. Cite short SHAs and quote commit subjects
verbatim when characterizing intent.

Commit messages are evidence of what the author said, not proof of what
happened — distinguish the two when they matter.

Where the history is genuinely ambiguous, say what the log shows and what it
does not settle. Do not infer motives, incidents, or team dynamics that the
commits do not support. Absence of evidence gets reported as absence.
