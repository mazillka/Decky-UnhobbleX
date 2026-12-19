---
name: no-duplication
description: One home for every fact; no magic values (adapted from DeckyHub's no-duplication skill). Use when adding a game, URL, size/CRC or version.
---
- Game facts (appid, core size/CRC, installer path, ini path) live only in the `GAMES` dict in `main.py`; add the game there first (see `add-game`), then the README table.
- Repo URLs live in constants (`PLUGIN_API`, `RELEASES_API`); the version lives in `package.json` only.
- Benchmark numbers live in `docs/BENCHMARKS.md` with raw files in `docs/bench/`; README and the site quote them, never re-measure by hand.
- Name any non-obvious constant (sizes, offsets) with a one-line why.
