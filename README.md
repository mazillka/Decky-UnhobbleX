# decky-UnhobbleX

> Unofficial wrapper. **All thanks to [villevu](https://github.com/villevu), author of [UnhobbleX](https://github.com/villevu/UnhobbleX)**, which does the actual work. See [CREDITS.md](CREDITS.md).

[Decky Loader](https://decky.xyz) plugin for [UnhobbleX](https://github.com/villevu/UnhobbleX) (multithreaded CPU PhysX for Borderlands 2, Metro, Mafia II, Batman: Arkham, Mirror's Edge).

UnhobbleX is a Windows tool, so this plugin does not reimplement it. It:

1. downloads the official release ZIP from villevu/UnhobbleX and checks it against the bundled `SHA256SUMS.txt`
2. finds the supported Steam games on the Deck (all libraries)
3. runs `UnhobbleX.exe` inside that game's Proton prefix, so the official panel does the setup
4. restores the game's original `PhysXLoader.dll` natively (no Wine) if setup was done

**Multithreaded CPU PhysX for classic games, one tap away on your Steam Deck.** ([promo kit](docs/PROMO.md))

## Screenshots
![Quick Access menu](docs/img/menu.png)

## How it works
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (diagram) and the [user guide](docs/GUIDE.md).

## Use
Run each game once with Proton, then open the plugin, press **Download UnhobbleX**, then **open setup panel** for a game. The panel is a normal window: use **Desktop Mode** (Game Mode may hide it).

## Untested / limits
- Not yet run on a real Steam Deck. The WinForms panel needs .NET Framework 4.x and PowerShell inside the prefix, which may need `protontricks`.
- Proton choice: uses a custom tool from `compatibilitytools.d` if mapped, else the last `Proton*` folder by name.
- Only Steam installs. Does not check whether the game is running before restoring.

## Build
`pnpm install && pnpm build`, then zip `dist/`, `main.py`, `plugin.json`, `package.json`, `LICENSE`, `README.md` as `decky-UnhobbleX/`.

MIT, same as UnhobbleX.
