---
name: regression-guard
description: Check a change reaches every place it must and breaks nothing before calling it done (adapted from DeckyHub's regression-guard skill). Use before finishing a feature or bug fix.
---
1. **List the places** the change must reach, then tick each: `main.py`, `src/index.tsx`, `tests/test_backend.py`, README, `docs/GUIDE.md`, `docs/index.html`, `docs/BENCHMARKS.md` if numbers change, `CHANGELOG.md` (written as release notes, see `release-notes`).
2. **A test that fails without the fix.** Backend logic gets a pytest in `tests/`; a UI-only change says "only built, not seen on a Deck" in the notes.
3. **Every game path.** A change to enable/disable/status runs for own-core games (Borderlands 2) and bundled-installer games (Metro 2033, Mafia II). Games not installed on the Deck are labelled untested.
4. **Check on the Deck** what you can (`deck-test`), and say exactly what you could not.
5. **Run the gates:** `python -m pytest -q tests`, `pnpm build`, then CI after the push.
