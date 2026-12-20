# decky-UnhobbleX
Decky Loader plugin wrapping UnhobbleX (Windows-only PhysX tool) for Steam Deck. `main.py` = backend (Python, no deps), `src/index.tsx` = UI, `tests/test_backend.py` = backend tests, `scripts/package.py` = install zip.
- Mirror UnhobbleX's own Install/Remove steps natively (no Wine); never invent core sizes or CRCs, copy them from `Games.cs`.
- Skills: `release` (cut a version), `deck-test` (test on the real Deck over SSH).
- Never `rm` with broad globs on the Deck; tests clean up their own temp dir.
