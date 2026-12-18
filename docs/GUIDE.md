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
2. Press **Download UnhobbleX**. The ZIP is checked against the author's published checksum.
3. Press **open setup panel** under your game. Switch to **Desktop Mode** if the window is hidden in Game Mode.
4. In the panel, pick the game, choose a mode and confirm. Then enable PhysX effects in the game.

## 4. Undo
Press **Restore original loader** under the game (works without Wine), or use *Remove UnhobbleX* in the panel for a full clean-up.

## Troubleshooting
| Problem | Fix |
| --- | --- |
| "Run the game once first" | Start the game with Proton once. |
| Panel doesn't appear | Use Desktop Mode. |
| Panel won't start | The prefix may lack .NET Framework 4.x; try `protontricks <appid> dotnet48`. |
| Game not listed | Only Steam installs are detected. |
