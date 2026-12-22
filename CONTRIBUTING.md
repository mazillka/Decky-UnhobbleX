# 🤝 Contributing

[← README](README.md) · [Architecture](docs/ARCHITECTURE.md)

## Build and test
```sh
pnpm install && pnpm build    # frontend
python -m pytest -q tests     # backend: stubs `decky`, temp HOME, no network
pnpm test:ui                  # panel
```

## Adding a game
The game list and loader folders come from UnhobbleX `tools/UnhobbleX/Games.cs`. Update `GAMES` in `main.py` when upstream adds a game, and never invent core sizes or CRCs.

## Release
1. Bump `version` in `package.json` and add a CHANGELOG entry.
2. `git tag vX.Y.Z && git push --tags`
3. The workflow builds and publishes `decky-UnhobbleX.zip` and `SHA256SUMS.txt`.

A tag with a dash (`v0.5.0-rc1`) is published as a pre-release.

## Windows and Linux
The plugin runs on the Steam Deck (Linux) and is developed on Windows. **Every change must work on both:**

- Build paths with `pathlib`; never hard-code `\` or `/` separators in logic.
- Keep files LF (`.gitattributes`).
- Write shell helpers in POSIX `sh`.
- Don't call tools that exist on only one side in code the tests run.

CI runs the tests on Ubuntu and Windows.
