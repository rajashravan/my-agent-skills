# What counts as notable

Criteria for separating the commits worth reporting from routine churn. Applied
by `git-archaeologist`. Thresholds are starting points, not rules — scale them
to the file's own baseline, since a 4,000-line module and a 40-line config have
very different normal.

## Rewrites vs. incremental edits

Establish the file's typical commit size first (median lines changed), then
classify against it.

- **Full rewrite** — a single commit replacing roughly half the file or more.
  Often shows near-equal insertions and deletions in `--stat`. Report the reason
  given, and whether the rewrite stuck or was itself later replaced.
- **Major refactor** — large diff, but behavior-preserving on inspection:
  renames, extraction into helpers, reordering, type changes. Distinguishable
  from a rewrite by whether the logic survives in recognizable form.
- **Incremental edit** — at or below the file's median churn. Routine. Report
  only if it belongs to a pattern below.

A file created whole in one commit and barely touched since is a *stable*
file. Say so; it is useful information.

## Reverts and reversals

- **Explicit revert** — subject begins `Revert "…"`, or the diff is the exact
  inverse of an earlier commit. Always notable. Report what was reverted, how
  long it survived, and whether it was later reapplied.
- **Silent revert** — code returns to a prior form without the word "revert"
  anywhere. Detectable by identical or near-identical restored hunks. Notable,
  and more interesting than the explicit kind: nobody labeled it.
- **Short-lived change** — added and removed within about 72 hours, or within
  two or three commits. Suggests the change did not survive contact with
  reality. Worth reporting even when small.
- **Revert of a revert** — the change went in, came out, and went back in.
  Report the full sequence with dates; it usually marks a genuine disagreement
  or an unresolved constraint.

## Incident signatures

The strongest signal is a change in *tempo*, not any single commit.

- **Burst after dormancy** — a file untouched for months, then three or more
  commits within a day or two. Check whether they land outside normal hours or
  on a weekend.
- **Urgency vocabulary** in subjects: `hotfix`, `urgent`, `emergency`, `p0`,
  `p1`, `sev`, `rollback`, `revert`, `broken`, `down`, `asap`, `quick fix`,
  `band-aid`, `temporary`, `stopgap`, `TODO: proper fix`.
- **Escalating repair sequence** — successive commits to the same lines whose
  subjects show the fix not working the first time: `fix X`, then `actually fix
  X`, then `really fix X this time`, `fix the fix`, `revert revert`.
- **Follow-up cleanup** — a burst followed days later by a larger, calmer commit
  with a subject like "proper fix for …" or "clean up hotfix". Confirms the
  burst was reactive.

Report a suspected incident as a suspected incident. The log shows tempo and
wording; it does not show whether production was down. State the evidence and
let the reader conclude.

## Repeated struggle

- **Same lines, many times** — one region drawing repeated fixes across months
  and authors, especially with different approaches each time. Marks a
  genuinely hard problem or a bad abstraction. High value for the "before you
  modify" section.
- **Contradictory changes** — a constant, threshold, or condition flipped back
  and forth by different authors. Report every value and its commit; someone is
  usually tuning against a constraint nobody wrote down.
- **Commented-out code that persists** across several commits — someone was
  unsure and nobody has since been confident enough to delete it.

## Ownership

- **Single owner** — one author on nearly all commits. Note the bus-factor risk
  and whether their commits have stopped, which may mean the file is orphaned.
- **High churn** — many authors, few commits each, no continuity. Often a file
  everyone must touch and nobody maintains; expect inconsistent style and
  layered conventions.
- **Ownership handoff** — a sustained author disappears and another takes over.
  Worth noting; conventions frequently shift at that boundary.
- **Drive-by edits** — an author with exactly one commit, usually mechanical
  (formatting, a dependency bump, a global rename). Exclude from author counts
  when characterizing ownership, and say that you did.

## What to leave out

Merge commits with no conflict resolution. Pure formatting or lint passes.
Automated dependency bumps. Global renames that swept the whole repo. License
header updates. Mention these only as an aside if they dominate the log and
would otherwise distort the commit count.
