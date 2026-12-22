---
name: deck-test
description: Test the plugin on the real Steam Deck over SSH (backend tests, install). Use before releasing or after backend changes.
---
**For any FPS measurement, follow the `frame-limit` skill first (limit off).**

Deck: `ssh deck@steamdeck` (192.168.1.217 at last check; key auth works).
1. `scp main.py` to `/tmp/uxt/real/` and run a small script that stubs `decky` and calls `enable`/`disable` on a real game (see git history of this skill); `pytest tests` covers the logic on a fake library.
2. Full install without the sudo password (`~/homebrew/plugins` is root-owned): `scripts/package.py`, serve the zip on the Deck's 127.0.0.1, call `DeckyBackend.call('utilities/install_plugin', url, 'UnhobbleX', tag, sha256, 0)` through Steam's CEF and confirm the dialog. For a release, use its GitHub URL and the hash from `SHA256SUMS.txt`.
Delete only your own `/tmp/uxt` paths; never glob-delete.
