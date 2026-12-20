# How it works

```mermaid
flowchart LR
    subgraph Deck["Steam Deck (SteamOS)"]
        UI["Decky UI<br/>src/index.tsx"] -- "callable()" --> BE["Plugin backend<br/>main.py"]
        BE -- "scan appmanifest_*.acf" --> Steam[("Steam libraries<br/>internal + SD card")]
        BE -- "Toggle: verify PhysXCore, backup .orig,<br/>write loader + physx_par.txt (no Wine)" --> Game["Game folder"]
    end
    GH[("github.com/villevu/UnhobbleX<br/>release ZIP + SHA256SUMS.txt")] -- "download, verify hash" --> BE
```

| Piece | Job |
| --- | --- |
| `src/index.tsx` | Quick Access menu: download button, one row per detected game. |
| `main.py` `scan` | Finds supported games in every Steam library (IDs and loader folders mirror UnhobbleX `Games.cs`). |
| `main.py` `install_tool` | Downloads the `-windows.zip`, checks it against the release `SHA256SUMS.txt`, extracts to `~/.local/share/decky-unhobblex`. |
| `main.py` `enable` / `disable` | Swap in UnhobbleX's loader and put `PhysXLoader.dll.orig` back, without Wine. |
| `main.py` `diagnostics` | Plain text for bug reports (versions, game states, log tail). |
