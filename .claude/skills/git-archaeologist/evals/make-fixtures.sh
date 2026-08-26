#!/usr/bin/env bash
# Builds synthetic git repos with deliberately planted history patterns, so
# eval assertions have ground truth to check against.
#
# Fixture repos cannot be committed to this repo — a nested .git becomes a
# gitlink, not a directory — so they are generated on demand and gitignored.
#
# Deterministic: fixed dates and identities, so SHAs are stable across runs
# and results stay comparable across iterations.
set -euo pipefail

OUT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/repos"
rm -rf "$OUT"; mkdir -p "$OUT"

c() {  # c <iso-date> <name> <email> <message>
  GIT_AUTHOR_DATE="$1"  GIT_COMMITTER_DATE="$1" \
  GIT_AUTHOR_NAME="$2"  GIT_COMMITTER_NAME="$2" \
  GIT_AUTHOR_EMAIL="$3" GIT_COMMITTER_EMAIL="$3" \
  git commit -q --no-gpg-sign -m "$4"
}

# ── A. silent revert ────────────────────────────────────────────────────────
# A value is changed, then restored exactly, with no "revert" in any message.
mkdir -p "$OUT/silent-revert" && cd "$OUT/silent-revert" && git init -qb main
printf 'TIMEOUT = 30\nRETRIES = 3\nPOOL = 10\n' > config.py
git add -A; c "2024-01-10T09:14:00" "Dana Reyes" "dana@example.com" "add service config"
printf 'TIMEOUT = 5\nRETRIES = 3\nPOOL = 10\n' > config.py
git add -A; c "2024-03-02T11:02:00" "Dana Reyes" "dana@example.com" "tune request timeout down"
printf 'TIMEOUT = 5\nRETRIES = 3\nPOOL = 25\n' > config.py
git add -A; c "2024-03-02T16:40:00" "Priya Shah" "priya@example.com" "raise pool size"
printf 'TIMEOUT = 30\nRETRIES = 3\nPOOL = 25\n' > config.py
git add -A; c "2024-03-04T10:20:00" "Dana Reyes" "dana@example.com" "set timeout back to 30"
printf 'TIMEOUT = 30\nRETRIES = 5\nPOOL = 25\n' > config.py
git add -A; c "2024-07-19T13:55:00" "Priya Shah" "priya@example.com" "bump retries"

# ── B. incident burst ───────────────────────────────────────────────────────
# Long quiet stretch, then four commits after midnight with urgency vocabulary
# and an escalating repair sequence, then a calm follow-up days later.
mkdir -p "$OUT/incident-burst" && cd "$OUT/incident-burst" && git init -qb main
printf 'def handle(req):\n    return req.body\n' > handler.py
git add -A; c "2023-02-06T14:30:00" "Sam Okoro" "sam@example.com" "add request handler"
printf 'def handle(req):\n    log(req)\n    return req.body\n' > handler.py
git add -A; c "2023-05-22T10:11:00" "Sam Okoro" "sam@example.com" "log incoming requests"
printf 'def handle(req):\n    log(req)\n    return req.body or {}\n' > handler.py
git add -A; c "2023-11-14T02:07:00" "Sam Okoro" "sam@example.com" "hotfix: empty body crash"
printf 'def handle(req):\n    log(req)\n    if not req: return {}\n    return req.body or {}\n' > handler.py
git add -A; c "2023-11-14T02:31:00" "Sam Okoro" "sam@example.com" "actually fix the null request"
printf 'def handle(req):\n    if not req: return {}\n    log(req)\n    return req.body or {}\n' > handler.py
git add -A; c "2023-11-14T02:58:00" "Lee Ann Park" "lee@example.com" "fix the fix - log after guard"
printf 'def handle(req):\n    log(req)\n    return req.body or {}\n' > handler.py
git add -A; c "2023-11-14T03:26:00" "Lee Ann Park" "lee@example.com" "revert revert, guard was wrong"
printf 'def handle(req):\n    if req is None:\n        return {}\n    log(req)\n    return req.body or {}\n' > handler.py
git add -A; c "2023-11-17T15:40:00" "Lee Ann Park" "lee@example.com" "proper fix for null request handling"

# ── C. one person, many identities ──────────────────────────────────────────
# Six commits, six identity strings, one human. Tests author counting.
mkdir -p "$OUT/many-identities" && cd "$OUT/many-identities" && git init -qb main
printf 'export const VERSION = "0.1.0";\n' > utils.ts
git add -A; c "2021-04-02T09:00:00" "jsmith"       "jsmith@personal.example"  "initial utils"
printf 'export const VERSION = "0.2.0";\nexport const DEBUG = false;\n' > utils.ts
git add -A; c "2021-09-13T09:00:00" "J. Smith"     "jsmith@personal.example"  "add debug flag"
printf 'export const VERSION = "0.3.0";\nexport const DEBUG = false;\n' > utils.ts
git add -A; c "2022-02-18T09:00:00" "Jordan Smith" "jsmith@laptop.local"      "version bump"
printf 'export const VERSION = "0.3.0";\nexport const DEBUG = false;\nexport const REGION = "us";\n' > utils.ts
git add -A; c "2022-08-05T09:00:00" "Jordan Smith" "jordan@acme-corp.example" "add region constant"
printf 'export const VERSION = "1.0.0";\nexport const DEBUG = false;\nexport const REGION = "us";\n' > utils.ts
git add -A; c "2023-06-21T09:00:00" "jordan"       "jordan@acme-corp.example" "1.0"
printf 'export const VERSION = "1.1.0";\nexport const DEBUG = false;\nexport const REGION = "eu";\n' > utils.ts
git add -A; c "2024-01-30T09:00:00" "Jordan Smith" "jordan@newco.example"     "default region eu"

# ── D. trivial history ──────────────────────────────────────────────────────
# One commit. The anti-fabrication case: there is nothing to find.
mkdir -p "$OUT/trivial" && cd "$OUT/trivial" && git init -qb main
printf '# notes\n\nScratch file.\n' > NOTES.md
git add -A; c "2025-05-09T12:00:00" "Alex Doyle" "alex@example.com" "add notes"

echo "built:"
for r in silent-revert incident-burst many-identities trivial; do
  printf "  %-18s %s commits\n" "$r" "$(git -C "$OUT/$r" rev-list --count HEAD)"
done
