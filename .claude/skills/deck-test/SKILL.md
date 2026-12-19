---
name: deck-test
description: Test the plugin on the real Steam Deck over SSH (backend tests, panel launch, install). Use before releasing or after backend changes.
---
**For any FPS measurement, follow the `frame-limit` skill first (limit off).**

Deck: `ssh deck@steamdeck` (192.168.1.217 at last check; key auth works).
1. `scp main.py` to `/tmp/uxt/real/` and run a small script that stubs `decky` and calls `enable`/`disable` on a real game (see git history of this skill); `pytest tests` covers the logic on a fake library.
2. Panel launch: unzip the Windows release into `/tmp/uxt/tool`, run it with `Proton 11.0/proton run` using a throwaway `STEAM_COMPAT_DATA_PATH=/tmp/uxt/prefix`.
3. Full install: `scripts/package.py`, unzip into `~/homebrew/plugins/`, `sudo systemctl restart plugin_loader`.
Delete only your own `/tmp/uxt` paths; never glob-delete.
