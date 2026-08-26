# my-agent-skills

Claude Code skills, kept in `.claude/skills/`. The `git-archaeologist` skill is
the most interesting one.

## git-archaeologist

Point it at a file and it reads that file's whole git history, then writes up
how the code got to its current state — who changed it, what was rewritten or
reverted, and whether a burst of commits looks like an incident.

```
/git-archaeologist src/auth/session.ts
```

Useful because `git log` tells you what changed, not what mattered. Before
touching unfamiliar code you want to know which parts are fragile and which
odd-looking decisions were deliberate — this reports only that, with a short SHA
behind every claim.

Also here: `new-skill` (scaffolds a skill), `coin-flip`, `roll-dice`.
