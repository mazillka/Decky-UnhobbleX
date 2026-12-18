# decky-UnhobbleX
Decky Loader plugin wrapping UnhobbleX (Windows-only PhysX tool) for Steam Deck. `main.py` = backend (Python, no deps), `src/index.tsx` = UI, `tests/test_backend.py` = backend tests, `scripts/package.py` = install zip.
- Don't reimplement UnhobbleX setup; launch the official panel in the game's Proton prefix. Native code here only restores `PhysXLoader.dll.orig`.
- Skills: `release` (cut a version), `deck-test` (test on the real Deck over SSH).
- Never `rm` with broad globs on the Deck; tests clean up their own temp dir.
