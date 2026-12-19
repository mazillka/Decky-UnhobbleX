---
name: add-game
description: Add a game to the plugin's GAMES table (native toggle). Use when UnhobbleX supports a new game or when promoting a panel game to the toggle.
---
Source of truth is villevu/UnhobbleX `tools/UnhobbleX/Games.cs` (`Defs`, `Bundles`, `Core*` constants). Mirror it, never invent values.
1. Own core (`LocalCore = true`): add `core=(size, crc32)` from the `Core...`/`Core...Crc` constants, plus `needs=[...]` for extra DLLs.
2. No own core but a bundled PhysX installer (`Bundled`, `Bundles`): add `bundled=dict(path, size, msi=(offset, length) or omit for a plain .msi, ver, core=(size, crc))`. `_pin` unpacks it with 7z, so check the real installer with `7z x` first.
3. `sub` = folder with PhysXLoader.dll (`Tail`), `exe` = `Exe`, plus a `hint` (where PhysX is switched on in game).
4. Add a test in `tests/test_backend.py` (copy the `metro` fixture for bundled games) and run `python -m pytest -q tests`.
5. Verify on the Deck with the game installed (see `deck-test`) before saying it works; otherwise say "untested" in README/GUIDE like Mafia II.
