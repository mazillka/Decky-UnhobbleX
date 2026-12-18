# User guide

## 1. Install the plugin
In Desktop Mode, open a terminal on the Deck and run:
```sh
curl -sL https://raw.githubusercontent.com/mazillka/decky-UnhobbleX/main/scripts/install.sh | sh
```
(or unzip `decky-UnhobbleX.zip` from the [Releases](https://github.com/mazillka/decky-UnhobbleX/releases) page into `~/homebrew/plugins/` and restart Decky). Needs [Decky Loader](https://decky.xyz).

## 2. Prepare the game
Install a supported game and **launch it once** with Proton so the Proton prefix exists. Supported: Borderlands 2, Metro 2033, Metro: Last Light, Mafia II (and demo), Batman: Arkham Asylum GOTY, Arkham City GOTY, Mirror's Edge (experimental).

## 3. Use it
1. Press `...` (Quick Access) and open **UnhobbleX**.
2. Under your game, flip the **UnhobbleX** toggle. The first time, it downloads the official release (checksum verified).
3. Optional: set **Physics threads** (default 8 on the Deck).
4. Start the game and enable PhysX effects in its video options. In game: F5/F6 switch modes, F8 shows the overlay.

Borderlands 2, Metro: Last Light and Arkham City use the toggle. Metro 2033, Mafia II, Arkham Asylum and Mirror's Edge show **Open UnhobbleX panel** instead (Desktop Mode).

## 4. Undo
Flip the toggle off: the original loader is restored and UnhobbleX's files are removed. (Panel games: use *Remove UnhobbleX* in the panel.)

## Troubleshooting
| Problem | Fix |
| --- | --- |
| "Run the game once first" | Start the game with Proton once. |
| Panel doesn't appear | Use Desktop Mode. |
| Panel won't start | The prefix may lack .NET Framework 4.x; try `protontricks <appid> dotnet48`. |
| Game not listed | Only Steam installs are detected. |
