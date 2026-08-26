---
name: new-skill
description: Scaffold a new Claude Code skill folder with a well-formed SKILL.md. Use when asked to create a skill, make a new skill, scaffold a skill, or turn a repeated prompt or checklist into a reusable skill.
argument-hint: [skill-name] "[what it does]"
arguments: [slug, purpose]
disable-model-invocation: true
allowed-tools: Read Write
---

A skill for creating skills lol.

Scaffold a new skill at `.claude/skills/$slug/SKILL.md`.

If `$slug` or `$purpose` is empty, ask before writing. Convert the slug to
kebab-case: the directory name becomes the command, so `$slug` is what the user
will type as `/$slug`. The frontmatter `name` is only a display label.

## Shape of the file

    ---
    name: <slug>
    description: <what it does>. Use when <phrases a user would actually type>.
    ---

    <imperative instructions>

Rules for the content you generate:

- **The description carries the whole trigger.** It is the only part loaded
  before invocation. Say what the skill does, then list the phrases someone
  would say to want it. Never a bare label like "Dice utilities".
- **The body is a prompt, not a program.** State what to do. Skip narration,
  rationale, and error handling a capable reader would infer.
- **Keep it short.** Once invoked, the body stays in context for the rest of the
  session, so every line is a recurring cost.
- **Start with `name` and `description` alone.** Add other frontmatter only when
  the skill needs it — read `${CLAUDE_SKILL_DIR}/reference.md` for the full
  field list, substitutions, and file locations.
- Move anything long — specs, examples, style guides — into a sibling file, and
  say in the body when to read it.

## Then

Report the path and the command name. The skill is live immediately; no restart.
