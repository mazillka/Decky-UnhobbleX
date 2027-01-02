---
name: update-dependencies
description: Update dependencies and pinned GitHub Actions in one change (adapted from DeckyHub's update-dependencies skill). Use when asked to update packages or actions.
---
1. `pnpm up --latest`, read the changelog of every major bump (Decky `@decky/*` first).
2. Update action versions in `.github/workflows/*.yml` (`checkout`, `setup-*`, `pnpm/action-setup`, `attest`, `action-gh-release`).
3. Gates: `python -m pytest -q tests`, `pnpm build`, `pnpm test:ui`, push, CI green.
4. A dependency bump alone does not need a release; tag only if users get something.
