---
name: split-commit
description: Commit pending changes as several small commits, one concern each. Use when the working tree holds more than one kind of change, before any commit or push.
---
One commit = one reason to revert. Never `git add -A` on a mixed tree.
1. `git status --short` and `git diff --stat`: list the concerns (fix, feature, tests, docs, CI, data such as `docs/bench`).
2. Group by concern. A change and its test go together; docs and generated files (`docs/img`, `BENCHMARKS-DETAILED.md`) follow the change that caused them. Release bump (`package.json`, `CHANGELOG.md`) is its own last commit.
3. Per group: `git add <exact paths>` (use `git add -p` when one file holds two concerns), check `git diff --cached --stat`, then commit. Subject in imperative mood, under 70 chars, body says why.
4. Run `python -m pytest -q tests` and `pnpm build && pnpm test:ui` before the first commit; each commit should leave the tree green (code and its tests never split apart).
5. Never stage `docs/REDDIT.md` (git-excluded, never commit) or secrets. Push only when asked.
