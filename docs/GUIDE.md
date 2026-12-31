# 📖 User guide

[← README](../README.md) · [Install](#1-install-the-plugin) · [Prepare](#2-prepare-the-game) · [Use](#3-use-it) · [Undo](#4-undo) · [Troubleshooting](#troubleshooting)

> [!WARNING]
> Experimental: back up your saves before trying a game. Turning its toggle off restores the original file.

## 1. Install the plugin
Needs [Decky Loader](https://decky.xyz). Pick one:

| Way | How |
| --- | --- |
| **DeckyHub** | In Gaming Mode open [DeckyHub](https://deckyhub.com), find **UnhobbleX** and press install. |
| **By URL** | In Decky open **Developer**, then **Install plugin from URL**, and paste the address below. |
| **ZIP file** | Download [the zip](https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download/decky-UnhobbleX.zip) without unpacking it. In Decky settings switch on **General → Developer mode**, then open **Developer → Install Plugin from ZIP File** and press **Browse**. |
| **Terminal** | In Desktop Mode run the script below. It checks the SHA-256 and asks for your sudo password. |

Address for **By URL**:
```
https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download/decky-UnhobbleX.zip
```

Script for **Terminal**:
```sh
curl -sL https://raw.githubusercontent.com/mazillka/Decky-UnhobbleX/main/scripts/install.sh | sh
```

## 2. Prepare the game
Install a supported game and **launch it once**, so it writes its settings.

Supported: Borderlands 2, Metro 2033, Metro: Last Light, Mafia II (and its demo), Batman: Arkham Asylum GOTY, Batman: Arkham City GOTY, Alice: Madness Returns (untested), Mirror's Edge (experimental).

## 3. Use it
1. Press `...` (Quick Access), open Decky, then **UnhobbleX**.
2. Press **Install UnhobbleX** (official release, checksum verified). If a newer release exists later, the button becomes **Update UnhobbleX**.
3. Flip the toggle next to your game. Some games first unpack the PhysX that came with them (a second or two).
4. Start the game from Steam as usual and turn PhysX effects on in its video options; the line under the toggle says where.

<img src="img/menu.png" width="320" alt="The plugin's menu">

### Extra options
A game that is on shows a green **On**. The cog button under it opens:

| Option | Games | What it does |
| --- | --- | --- |
| **Physics threads** | All | Automatic (8 on the Deck). Applies at the next game start; with a newer UnhobbleX loader that has live control, it applies while you play. Your number is kept when you switch the game off and on. |
| **UnhobbleX+** | Metro: Last Light, Alice | UnhobbleX's experimental mode. In Last Light it lets settled debris sleep; in Alice it lifts the 30 FPS limit (up to 144), and hair and dress may shake. |
| **PhysX effects** | Borderlands 2 | The game's PhysX level. |

The toggle changes files in the game's folder. In Borderlands 2 it also raises PhysX effects from Off to Medium in the game's settings, and turning it off does not lower them again (the first settings file is kept as `WillowEngine.ini.unhobblex.bak`). It uses no launch options and no wrapper, so it does not interfere with other plugins (frame generation, FPS caps and so on).

### Bottom of the panel
- **Include pre-releases** (off by default): also offer test builds of this plugin. UnhobbleX itself always stays on its stable release.
- **Copy diagnostics**: text to paste into a bug report.

## 4. Undo
Flip the toggle off: the original loader is restored and UnhobbleX's files are removed. Do this before you uninstall the plugin: Steam's **Verify integrity of game files** can bring back changed files, but don't count on it to remove added ones, and some games (such as Metro 2033) have no loader of their own to bring back.

## Troubleshooting
| Problem | Fix |
| --- | --- |
| A game is not listed | Only the supported games installed through Steam are shown. |
| It is under **Unavailable (n)** | Open that row for the reason, for example an unrecognised PhysX build. |
| **On** with a warning | The game's PhysX file changed after you switched it on. Switch the game off to undo; the warning says what is wrong. |
| "A game update, file check or reinstall switched it off" | Steam put the original file back. Switch the game on again. |
| "Verify the game files" | A file is missing: use Steam's *Verify integrity of game files*. |
| The toggle is greyed out | Close the game first, and press **Install UnhobbleX** if you have not. |
| **Retry** appears | The plugin backend did not answer; press it, or restart Decky. |
| "Can't reach GitHub" | Updates and downloads need a connection; games already set up keep working. |

Still stuck? Press **Copy diagnostics** and [open an issue](https://github.com/mazillka/Decky-UnhobbleX/issues).
