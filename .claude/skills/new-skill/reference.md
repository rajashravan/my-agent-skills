# Skill authoring reference

Loaded on demand. Consult when a skill needs more than `name` + `description`.

## Where the skill goes

| Location | Path | Scope |
| --- | --- | --- |
| Personal | `~/.claude/skills/<name>/SKILL.md` | every project |
| Project | `.claude/skills/<name>/SKILL.md` | this repo, committed to git |
| Plugin | `<plugin>/skills/<name>/SKILL.md` | wherever the plugin is enabled |

Personal overrides project on a name clash. Plugin skills are namespaced
`/plugin-name:skill-name` and never clash. Project skills also load from
`.claude/skills/` in every parent directory up to the repo root, and from nested
`.claude/skills/` below the working directory once a file there is touched.

## Frontmatter

All fields optional; `description` is effectively required.

| Field | Use |
| --- | --- |
| `name` | display label in listings. Does **not** set the command for personal or project skills — the directory name does. |
| `description` | what it does + when to use it. The trigger. |
| `when_to_use` | extra trigger phrases, appended to `description`. |
| `argument-hint` | autocomplete hint, e.g. `[issue-number]`. |
| `arguments` | names positional args so `$name` works instead of `$0`. |
| `allowed-tools` | pre-approve tools for the invoking turn; clears on the next user message. |
| `disallowed-tools` | remove tools from the pool while active. |
| `disable-model-invocation` | `true` = manual `/name` only, never auto-fired. |
| `user-invocable` | `false` = hidden from the `/` menu; model-only background knowledge. |
| `paths` | globs that gate automatic loading, e.g. `["**/*.tsx"]`. |
| `context` | `fork` runs the skill in a subagent context. |
| `agent` | which subagent type to use with `context: fork`. |
| `background` | with `context: fork`, `false` waits for the result in-turn. |
| `model` / `effort` | override either while the skill is active. |
| `hooks` | hooks registered on invocation, kept for the session. |
| `metadata` | free-form map for your own tooling; Claude Code ignores it. |
| `license` / `compatibility` | Agent Skills spec fields; accepted, not acted on. |

`description` + `when_to_use` are truncated at 1,536 characters in the listing,
so put the primary use case first.

Booleans accept `true`/`false`, `yes`/`no`, `on`/`off`, `1`/`0`.

Outside Claude Code — claude.ai uploads, the Skills API, `package_skill.py` —
only six fields validate: `name`, `description`, `license`, `compatibility`,
`metadata`, `allowed-tools`. Any other field is a hard error, not a warning.

## Substitutions in the body

| Variable | Expands to |
| --- | --- |
| `$ARGUMENTS` | everything after the command name |
| `$0`, `$1` | positional args (shell-style quoting; quote multi-word values) |
| `$name` | a named arg declared in `arguments` |
| `${CLAUDE_SKILL_DIR}` | the folder holding this `SKILL.md` |
| `${CLAUDE_PROJECT_DIR}` | the project root |
| `${CLAUDE_SESSION_ID}` | current session id |
| `${CLAUDE_EFFORT}` | `low` … `max` |
| `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` | plugin skills only |

Omitting `$ARGUMENTS` entirely is fine — arguments are then appended as
`ARGUMENTS: <value>`. Escape a literal with a backslash: `\$1.00`.

`${CLAUDE_SKILL_DIR}` and `${CLAUDE_PROJECT_DIR}` also expand inside Bash rules
in `allowed-tools`, so a bundled script can run without a permission prompt:

    ---
    allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/render.sh *)
    ---
    Run `${CLAUDE_SKILL_DIR}/scripts/render.sh <csv-file>`.

## Supporting files

    my-skill/
    ├── SKILL.md      required — overview and navigation
    ├── reference.md  loaded only when SKILL.md says to read it
    └── scripts/
        └── helper.py executed, never loaded into context

Name each file in `SKILL.md` with a sentence on what it holds and when to open
it. That sentence is the whole retrieval mechanism.

## Behavior notes

- Invoked content enters the conversation once and persists for the session.
  Re-invoking identical content adds a note, not a second copy.
- `allowed-tools` grants clear on the next user message even though the body
  persists.
- Edits to `SKILL.md` are picked up live, without a restart.
- A project skill's `allowed-tools` applies even in untrusted folders — review
  that field on any skill you pull in from elsewhere.

## When a skill isn't firing

Almost always the `description`. Add the literal phrases a user would type. If
it fires too often, narrow the description, add `paths`, or set
`disable-model-invocation: true` and invoke it by hand.
