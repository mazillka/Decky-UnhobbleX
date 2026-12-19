# User guide

## 1. Install the plugin
In Desktop Mode, open a terminal on the Deck and run:
```sh
curl -sL https://raw.githubusercontent.com/mazillka/Decky-UnhobbleX/main/scripts/install.sh | sh
```
(or unzip `decky-UnhobbleX.zip` from the [Releases](https://github.com/mazillka/Decky-UnhobbleX/releases) page into `~/homebrew/plugins/` and restart Decky). Needs [Decky Loader](https://decky.xyz).

## 2. Prepare the game
Install a supported game and **launch it once** with Proton so the Proton prefix exists. Supported: Borderlands 2, Metro 2033, Metro: Last Light, Mafia II (and demo), Batman: Arkham Asylum GOTY, Arkham City GOTY, Mirror's Edge (experimental).

## 3. Use it
1. Press `...` (Quick Access) and open **UnhobbleX**.
2. Press **Install UnhobbleX** (official release, checksum verified). Later, if a newer release exists, the button turns into **Update UnhobbleX**.
3. Flip the toggle next to your game; some games first unpack the PhysX that came with them (a second).
4. Start the game from Steam as usual and enable PhysX effects in its video options.

The toggle only changes files in the game's folder: no launch options, no wrapper, so it does not interfere with other plugins (frame generation, FPS caps, and so on). Thread count is automatic (8 on the Deck); change it under **Advanced** if you want.
Mafia II and Arkham Asylum use the same toggle but are not tested on a real Deck yet. Mirror's Edge (experimental) is not supported by the plugin.

## 4. Undo
Flip the toggle off: the original loader is restored and UnhobbleX's files are removed. 

## Troubleshooting
| Problem | Fix |
| --- | --- |
| "Run the game once first" | Start the game with Proton once. |
| Panel doesn't appear | Use Desktop Mode. |
| Panel won't start | The prefix may lack .NET Framework 4.x; try `protontricks <appid> dotnet48`. |
| Game not listed | Only Steam installs are detected. |
