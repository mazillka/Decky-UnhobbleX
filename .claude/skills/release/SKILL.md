---
name: release
description: Cut a new decky-UnhobbleX release (bump version, changelog, tag, CI publishes the zip). Use when asked to release or publish a version.
---
1. `pnpm exec tsc --noEmit && pnpm build && pnpm test:ui && python -m pytest -q tests` must pass (CI runs the same on every push).
2. Bump `version` in `package.json`; add a `CHANGELOG.md` entry.
3. Commit, `git tag vX.Y.Z`, `git push && git push --tags`.
4. The `release` workflow attaches `decky-UnhobbleX.zip` and `SHA256SUMS.txt`. Check the release page, then confirm `scripts/install.sh` picks it up.
5. A pre-release is a tag with a dash (`v0.5.0-rc1`, with the same string as `version` in `package.json`): the workflow marks it as a GitHub pre-release and skips the DeckyHub check. Users see it only with "Include pre-releases" switched on.
