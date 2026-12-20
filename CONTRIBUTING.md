# Contributing
- `pnpm install && pnpm build` builds the frontend. `python3 tests/test_backend.py [--net]` tests the backend (stubs `decky`, temp HOME; `--net` downloads the real UnhobbleX release).
- Game list and loader folders come from UnhobbleX `tools/UnhobbleX/Games.cs`. Update `GAMES` in `main.py` when upstream adds a game.
- Release: bump `version` in `package.json`, add a CHANGELOG entry, `git tag vX.Y.Z && git push --tags`; the workflow builds and publishes `decky-UnhobbleX.zip` + `SHA256SUMS.txt`.

## Windows and Linux
The plugin runs on the Steam Deck (Linux) and is developed on Windows. Every change must work on both: build paths with `pathlib`, never hard-code `\` or `/` separators in logic, keep files LF (`.gitattributes`), write shell helpers in POSIX `sh`, and don't call tools that exist on only one side in code the tests run. CI runs the tests on Ubuntu and Windows.
