# Contributing
- `pnpm install && pnpm build` builds the frontend. `python3 tests/test_backend.py [--net]` tests the backend (stubs `decky`, temp HOME; `--net` downloads the real UnhobbleX release).
- Game list and loader folders come from UnhobbleX `tools/UnhobbleX/Games.cs`. Update `GAMES` in `main.py` when upstream adds a game.
- Release: bump `version` in `package.json`, add a CHANGELOG entry, `git tag vX.Y.Z && git push --tags`; the workflow builds and publishes `decky-UnhobbleX.zip` + `SHA256SUMS.txt`.
