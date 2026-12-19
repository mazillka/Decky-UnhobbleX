# decky-UnhobbleX

> Unofficial wrapper. **All thanks to [villevu](https://github.com/villevu), author of [UnhobbleX](https://github.com/villevu/UnhobbleX)**, which does the actual work. See [CREDITS.md](CREDITS.md).

[Decky Loader](https://decky.xyz) plugin for [UnhobbleX](https://github.com/villevu/UnhobbleX) (multithreaded CPU PhysX for Borderlands 2, Metro, Mafia II, Batman: Arkham, Mirror's Edge).

UnhobbleX is a Windows tool, so the plugin does not reimplement its engine. For **Borderlands 2, Metro: Last Light and Batman: Arkham City** it applies UnhobbleX's own install steps natively, with the same PhysX-build checks, so you get a **one-tap toggle** and a thread slider, with no Wine and no extra window. The other games (Metro 2033, Mafia II, Arkham Asylum, Mirror's Edge) need runtime pinning, so the plugin opens the official panel in the game's Proton prefix.

## Screenshots
| Off | On |
| --- | --- |
| ![Off](docs/img/menu-off.png) | ![On](docs/img/menu.png) |

## How it works
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (diagram) and the [user guide](docs/GUIDE.md).

## Use
Run each game once with Proton, then open the plugin, press **Download UnhobbleX**, then **open setup panel** for a game. The panel is a normal window: use **Desktop Mode** (Game Mode may hide it).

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
- Only Steam installs. The panel (other games) is a Windows window: use Desktop Mode.
- Panel games: under Proton the panel can stop with a PhysX unpack error (Windows Installer 1627). It was fixed by hand on Metro 2033, see [docs/BENCHMARKS.md](docs/BENCHMARKS.md); the plugin does not automate that yet.
- Unrecognized PhysX builds are left untouched, same as UnhobbleX.

## Build
`pnpm install && pnpm build`, then zip `dist/`, `main.py`, `plugin.json`, `package.json`, `LICENSE`, `README.md` as `decky-UnhobbleX/`.

MIT, same as UnhobbleX.
