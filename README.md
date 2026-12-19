# Decky-UnhobbleX

> Unofficial wrapper. **All thanks to [villevu](https://github.com/villevu), author of [UnhobbleX](https://github.com/villevu/UnhobbleX)**, which does the actual work. See [CREDITS.md](CREDITS.md).

[Decky Loader](https://decky.xyz) plugin for [UnhobbleX](https://github.com/villevu/UnhobbleX) (multithreaded CPU PhysX for Borderlands 2, Metro, Mafia II, Batman: Arkham, Mirror's Edge).

UnhobbleX is a Windows tool, so the plugin does not reimplement its engine. For **Borderlands 2, Metro 2033, Metro: Last Light and Batman: Arkham City** it applies UnhobbleX's own install steps natively, with the same PhysX-build checks, so you get **one toggle per game**, with no Wine and no extra window. It only changes files in the game folder (no launch options), so it does not clash with other plugins such as frame generation. Mafia II and Arkham Asylum use the same toggle but are untested on a real Deck.

## Screenshots
| Off | On |
| --- | --- |
| ![Off](docs/img/menu-off.png) | ![On](docs/img/menu.png) |

## How it works
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (diagram) and the [user guide](docs/GUIDE.md).

## Use
Open the plugin and flip the toggle next to your game, then start the game from Steam. Nothing else.

## Tested on a real Steam Deck
- Release download and checksum, game detection (SD card), Decky install, UI.
- Borderlands 2: toggle on swaps the loader and backs up the original; the loader attaches in game under Proton 11 (`par/bl2: hook installed in core 2.8.4.6 ... ENABLED, 8 threads total`, PhysX processor: CPU); toggle off restores the original byte for byte.
- Metro: Last Light: native toggle on and off, loader active in the game, benchmark numbers above. Toggle off restores the original loader.
- Not measured: other games' performance; a full play session. Panel-based games and Arkham City were not run.

## Benchmarks
Real Steam Deck, each game's own benchmark, Advanced PhysX on, median of 3 runs:

| Game / scene | UnhobbleX off | UnhobbleX **on** |
| --- | --- | --- |
| Metro: Last Light, D6 (1280x800 Low) | 19.0 avg / 3.2 1% low | **22.0** (+16%) / **6.7** (2.1x) |
| Metro 2033, Frontline (1024x768 Medium) | 21.7 avg / 6.5 1% low | **26.7** (+23%) / **11.4** (+75%) |
| Metro: Last Light with Advanced PhysX off (reference) | 30.0 (capped) / 27.6 | |

Borderlands 2 was also tested, but the scene I could script is not CPU-bound (flat 30 FPS with and without UnhobbleX), so it shows no difference there. It helps in physics-heavy scenes, it does not make Advanced PhysX free on 4 cores. One game, one scene, one Deck. Full method, raw data and limits: [docs/BENCHMARKS.md](docs/BENCHMARKS.md).

## Limits
- Only Steam installs. Mirror's Edge (experimental) is not supported by the plugin.
- Metro 2033 unpacks the PhysX that came with the game using `7z` (SteamOS has it), because UnhobbleX's own `msiexec` step fails under Proton (error 1627). The other panel games would hit that error; they are not automated yet.
- Unrecognized PhysX builds are left untouched, same as UnhobbleX.

## A note on how this is made
This plugin was written with AI assistance (Claude Code, by Anthropic), directed and reviewed by the maintainer. What that means in practice:
- The code, tests, docs and website were drafted by the AI; the maintainer decides what goes in and runs the releases.
- It is checked on a real Steam Deck, not only in tests. The numbers in [docs/BENCHMARKS.md](docs/BENCHMARKS.md) come from real runs, and the same file says which games were not measured.
- Games and PhysX builds are copied from UnhobbleX's own tables, never guessed. Anything untested is labelled as such (Mafia II and Arkham Asylum have the toggle but are less tested).
- It downloads the official UnhobbleX release and checks its SHA-256. It does not contain UnhobbleX's code.
- UnhobbleX is the work of [villevu](https://github.com/villevu/UnhobbleX), not of this plugin. How UnhobbleX itself was made is the author's to say: [question open here](https://github.com/villevu/UnhobbleX/issues/17).

Found something wrong? Please open an issue.

## Build
`pnpm install && pnpm build`, then zip `dist/`, `main.py`, `plugin.json`, `package.json`, `LICENSE`, `README.md` as `decky-UnhobbleX/`.

MIT, same as UnhobbleX.
