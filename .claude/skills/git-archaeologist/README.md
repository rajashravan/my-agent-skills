# git-archaeologist

Digs through a file's git history and writes up how it got to its current
state — who changed it, what was rewritten or reverted, and whether the commit
pattern suggests an incident or a stretch of instability. Output is plain prose,
meant to be pasted into a design doc, onboarding notes, or an incident writeup.

It is not a `git blame` wrapper or a changelog generator. Those want raw output;
this wants an interpretation, and the frontmatter description says so explicitly
so the skill stays out of the way of ordinary git commands.

## Use

```
/git-archaeologist src/auth/session.ts
/git-archaeologist src/auth/session.ts validateToken
```

Or just ask — "what's the history of this file?" — and it triggers on its own.

Needs a file with real history behind it. On a file with two or three commits
it will correctly report that there is not much to say.

## Layout

```
git-archaeologist/
├── SKILL.md                     the skill itself; loads on invocation
├── reference/
│   └── analysis-guide.md        criteria for what counts as notable
└── README.md                    this file — for humans, never loaded
```

`analysis-guide.md` is read only when the skill runs, so its length costs
nothing the rest of the time. `README.md` is not referenced by `SKILL.md` and is
never read by Claude at all.

`SKILL.md` pre-approves read-only git commands (`git log`, `git blame`,
`git show`, `git rev-list`, `git shortlog`) via `allowed-tools`, so a run does
not stop for permission prompts. Nothing it can run writes to the repo.

## Installing at user level

Project-level right now, so it only exists in this repo. To make it available
everywhere, copy the whole directory:

```sh
cp -r .claude/skills/git-archaeologist ~/.claude/skills/
```

Live change detection picks it up without a restart. Nothing in the skill refers
to this repo — paths inside it resolve through `${CLAUDE_SKILL_DIR}`, which
follows the skill wherever it lives.

If you keep both copies, note that the personal copy at `~/.claude/skills/`
takes precedence over the project one when the names collide. Delete the project
copy once you are satisfied with the user-level one, or expect to edit the
personal copy from then on.
