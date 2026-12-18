# How it works

```mermaid
flowchart LR
    subgraph Deck["Steam Deck (SteamOS)"]
        UI["Decky UI<br/>src/index.tsx"] -- "callable()" --> BE["Plugin backend<br/>main.py"]
        BE -- "scan appmanifest_*.acf" --> Steam[("Steam libraries<br/>internal + SD card")]
        BE -- "other games: proton run UnhobbleX.exe" --> Proton["Proton prefix of the game"]
        Proton --> Panel["Official UnhobbleX panel"]
        Panel -- "swaps PhysXLoader.dll<br/>keeps PhysXLoader.dll.orig" --> Game["Game folder"]
        BE -- "Toggle (BL2, Metro LL, Arkham City):<br/>verify PhysXCore, backup .orig,<br/>write loader + physx_par.txt (no Wine)" --> Game
    end
    GH[("github.com/villevu/UnhobbleX<br/>release ZIP + SHA256SUMS.txt")] -- "download, verify hash" --> BE
```

| Piece | Job |
| --- | --- |
| `src/index.tsx` | Quick Access menu: download button, one row per detected game. |
| `main.py` `scan` | Finds supported games in every Steam library (IDs and loader folders mirror UnhobbleX `Games.cs`). |
| `main.py` `install_tool` | Downloads the `-windows.zip`, checks it against the release `SHA256SUMS.txt`, extracts to `~/.local/share/decky-unhobblex`. |
| `main.py` `open_panel` | Runs `UnhobbleX.exe` with the game's Proton and `STEAM_COMPAT_DATA_PATH`, so the panel patches the same game folder Proton uses. |
| `main.py` `restore` | Puts `PhysXLoader.dll.orig` back without needing Wine. |
