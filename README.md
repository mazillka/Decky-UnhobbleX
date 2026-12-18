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
- Not measured: performance numbers; a full play session. Panel-based games and Metro: Last Light / Arkham City were not run.

## Benchmarks
No FPS numbers yet: they need a repeatable in-game scene and a person at the controls. [docs/BENCHMARKS.md](docs/BENCHMARKS.md) has a 5-minute MangoHud method and `scripts/bench.py` (avg FPS, 1% / 0.1% lows, off vs on). Send results and they go in the table.

## Limits
- Only Steam installs. The panel (other games) is a Windows window: use Desktop Mode.
- Unrecognized PhysX builds are left untouched, same as UnhobbleX.

## Build
`pnpm install && pnpm build`, then zip `dist/`, `main.py`, `plugin.json`, `package.json`, `LICENSE`, `README.md` as `decky-UnhobbleX/`.

MIT, same as UnhobbleX.
