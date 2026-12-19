---
name: release
description: Cut a new decky-UnhobbleX release (bump version, changelog, tag, CI publishes the zip). Use when asked to release or publish a version.
---
1. `pnpm build && python -m pytest -q tests` must pass (CI runs the same on every push).
2. Bump `version` in `package.json`; add a `CHANGELOG.md` entry.
3. Commit, `git tag vX.Y.Z`, `git push && git push --tags`.
4. The `release` workflow attaches `decky-UnhobbleX.zip` and `SHA256SUMS.txt`. Check the release page, then confirm `scripts/install.sh` picks it up.
