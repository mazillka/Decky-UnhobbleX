# ⚙️ How it works

[← README](../README.md)

The plugin is two parts: a React panel in the Quick Access menu and a Python backend that changes game files. It copies UnhobbleX's loader into a game and keeps the original as `PhysXLoader.dll.orig`. Nothing runs through Wine.

```mermaid
flowchart LR
    subgraph Deck["Steam Deck (SteamOS)"]
        UI["Decky UI<br/>src/index.tsx"] -- "callable()" --> BE["Plugin backend<br/>main.py"]
        BE -- "scan appmanifest_*.acf" --> Steam[("Steam libraries<br/>internal + SD card")]
        BE -- "toggle: verify PhysXCore, back up .orig,<br/>write loader + physx_par.txt (no Wine)" --> Game["Game folder"]
    end
    GH[("villevu/UnhobbleX<br/>release ZIP + SHA256SUMS.txt")] -- "download, verify hash" --> BE
    PL[("mazillka/Decky-UnhobbleX<br/>releases")] -- "plugin update" --> BE
```

## Parts

| Piece | Job |
| --- | --- |
| `src/index.tsx` | Quick Access panel: download/update button, one row per detected game, extra options, plugin update. |
| `main.py` `scan` | Finds supported games in every Steam library (IDs and loader folders mirror UnhobbleX `Games.cs`) and says whether each is running. |
| `main.py` `install_tool` | Downloads the `-windows.zip` of the stable release, checks it against `SHA256SUMS.txt`, extracts to `~/.local/share/decky-unhobblex`, and refreshes the loader in enabled games. |
| `main.py` `enable` / `disable` | Swap in UnhobbleX's loader and put `PhysXLoader.dll.orig` back. Games that ship only a PhysX installer get their core unpacked with `7z` first. |
| `main.py` `set_threads` / `set_plus` / `set_level` | `physx_par.txt` (and the live control block in `/dev/shm/UnhobbleX` when the loader has one), `par_enhanced.txt`, `PhysXLevel` in the game's ini. |
| `main.py` `check_update` / `plugin_update` / `plugin_download` / `set_prerelease` | Look for newer releases; the plugin's ZIP is fetched only when its button is pressed. Pre-releases apply to the plugin only; the choice is kept in `~/.local/share/decky-unhobblex-settings.json`. |
| `main.py` `diagnostics` | Plain text for bug reports (versions, game states, log tail). |

## Safety rules
- Downloads are checked against the release's `SHA256SUMS.txt` before use.
- A game is changed only when its PhysX core has the expected size and CRC.
- The loader is never swapped while the game is running. A game missed by an UnhobbleX update for that reason gets the new loader the next time the panel is open with the game closed.
- One change at a time: downloads and switches share a lock.
- Turning a game off restores the original loader.
