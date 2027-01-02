---
name: compatibility
description: Keep existing users working across plugin updates (adapted from DeckyHub's compatibility skill). Use when changing settings files, the self-update path, GAMES data or file layout.
---
- **Settings survive.** `physx_par.txt`, `par_enhanced.txt`, `.fixphysx-added`, `version.txt`, `decky-unhobblex-settings.json` and the game's own ini keep their format; a new version must read what an old one wrote.
- **Self-update path.** Old versions fetch `releases/latest` of `mazillka/Decky-UnhobbleX`. Never rename the repo, the ZIP (`decky-UnhobbleX.zip`) or `SHA256SUMS.txt` without a bridge release that old versions can still install (0.3.5 broke 0.3.4 and older this way).
- **Tag = version.** Tag `vX.Y.Z` must equal `package.json`; DeckyHub then offers one update, not a loop. The release workflow checks this with `scripts/check_release.py` from `mazillka/deckyhub-registry`.
- **Undo works.** `disable()` must restore a game installed by any older version (loader files, `.fixphysx-added`).
- **Say what you broke** in CHANGELOG under "Changed".
