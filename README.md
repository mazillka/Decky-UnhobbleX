<div align="center">

# Decky-UnhobbleX

**Faster PhysX on Steam Deck, one toggle per game.**

> **Unofficial.** Not made by, endorsed by or affiliated with villevu or UnhobbleX. It only downloads their official release.
>
> **Experimental.** UnhobbleX and this plugin are young and lightly tested. It replaces a game's PhysX DLL, so back up your saves; turning the toggle off restores the original file.

A [Decky Loader](https://decky.xyz) plugin for [UnhobbleX](https://github.com/villevu/UnhobbleX), which runs old CPU PhysX on all your cores instead of one.

[![release](https://img.shields.io/github/v/release/mazillka/Decky-UnhobbleX?color=1d75cc)](https://github.com/mazillka/Decky-UnhobbleX/releases/latest)
[![ci](https://github.com/mazillka/Decky-UnhobbleX/actions/workflows/ci.yml/badge.svg)](https://github.com/mazillka/Decky-UnhobbleX/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-MIT-1d75cc)](LICENSE)

<img src="docs/img/menu.png" width="320" alt="The plugin's menu"> <img src="docs/img/menu-off.png" width="320" alt="The menu before UnhobbleX is installed">

</div>

## Why

Many 2010-era games (Borderlands 2, Metro, Mafia II) run PhysX on the CPU, and only on one thread. On a four-core Deck that is the bottleneck in fights and explosions. UnhobbleX spreads that work over every core. This plugin puts it behind a switch.

## Install

**With DeckyHub (easiest):** open [DeckyHub](https://deckyhub.com) in Gaming Mode, find **UnhobbleX** (category Performance) and press install. Updates come from there too.

**Or by URL:**

1. In Decky open **Developer**, then **Install plugin from URL**.
2. Paste `https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download/decky-UnhobbleX.zip`.
3. Open the plugin and press **Install UnhobbleX**.

Needs Decky Loader on SteamOS. Later updates (for the plugin and for UnhobbleX) appear as buttons in the same menu.

## Use

Flip the toggle next to a game, then start it as usual. Turn it off to get the original files back exactly.

The plugin never touches launch options, so it does not clash with frame-generation or other plugins. Under **Advanced** you can set physics threads, and for Borderlands 2 the in-game PhysX level.

## Games

| Game | Status |
| --- | --- |
| Borderlands 2 | Tested on a Deck; **+52% to +71% average FPS** in its built-in benchmark (loader from PR #3), none in a quiet fight I scripted |
| Metro 2033 | Tested on a Deck (plugin unpacks the game's own PhysX) |
| Metro: Last Light | Tested on a Deck |
| Mafia II | Loader runs; no FPS gain in the scene I tested (it already ran at 60) |
| Batman: Arkham Asylum, Arkham City | Supported by UnhobbleX; not tried here |

Back up your saves before trying a new game: UnhobbleX is young and lightly tested.

Not supported: games using newer PhysX (Redux editions, Metro Exodus, Borderlands 3) and BioShock (it uses Havok).

## Does it help?

Real Steam Deck, each game's own benchmark, Advanced PhysX on, frame limit off, median of 3-6 runs.

| Game / scene | UnhobbleX off | UnhobbleX **on** |
| --- | --- | --- |
| Metro: Last Light | 31.7 avg / 3.4 1% low | **39.2** (+23%) / **7.0** (2.1x) |
| Metro 2033, Quality Low | 36.7 avg / 6.9 1% low | **72.0** (+96%) / **14.8** (2.1x) |
| Metro 2033, Medium + MSAA 4x | 21.7 avg / 6.5 1% low | **26.6** (+23%) / **11.4** (1.8x) |
| Borderlands 2, built-in benchmark, Unlimited (loader from PR #3) | 48.3 avg / 15.3 1% low | **82.1** (+70%) / **29.9** (2.0x) |
| Mafia II, Borderlands 2 (quiet scripted fight) | no gain | no gain (already at 60) |

<img src="docs/img/promo-metro-ll.png" width="720" alt="Metro: Last Light on Steam Deck: +23% average FPS, 2.1x the 1% low">

It helps in physics-heavy scenes and does not make Advanced PhysX free on four cores. One scene per game, one Deck. Method and raw data: [docs/BENCHMARKS.md](docs/BENCHMARKS.md). Per-run tables, frame-time percentiles and charts: [docs/BENCHMARKS-DETAILED.md](docs/BENCHMARKS-DETAILED.md).

## Good to know

- Steam installs only.
- Metro 2033, Mafia II and Arkham Asylum ship their own PhysX installer; the plugin unpacks it with `7z` (SteamOS has it) because UnhobbleX's own step fails under Proton.
- Unrecognised PhysX builds are left untouched.
- UnhobbleX's in-game overlay and hotkeys do not work under Proton, so the plugin sets things up before the game starts.

More: [user guide](docs/GUIDE.md), [architecture](docs/ARCHITECTURE.md), [changelog](CHANGELOG.md), [credits](CREDITS.md).

## A note on how this is made

This plugin was written with AI assistance (Claude Code, by Anthropic), directed and reviewed by the maintainer.
- Code, tests, docs and site were drafted by the AI; the maintainer decides what goes in and runs releases.
- It is checked on a real Steam Deck, not only in tests. The numbers come from real runs, and [docs/BENCHMARKS.md](docs/BENCHMARKS.md) says what was not measured.
- Games and PhysX builds are copied from UnhobbleX's own tables, never guessed. Anything untested is labelled.
- It downloads the official UnhobbleX release and checks its SHA-256. It contains none of UnhobbleX's code.
- UnhobbleX is the work of [villevu](https://github.com/villevu/UnhobbleX). He says it was built with coding agents (Claude, Codex, Gemini) plus his own testing, and that it has not had enough testing yet to promise it never breaks a game ([his answer](https://github.com/villevu/UnhobbleX/issues/17)). Steam's *Verify integrity of game files* restores any game this plugin touched.

Found something wrong? Please open an issue.

## Build

`pnpm install && pnpm build`, then `python -m pytest -q tests`. Zip `dist/`, `main.py`, `plugin.json`, `package.json`, `LICENSE`, `README.md` as `decky-UnhobbleX/`.

MIT licensed. Thanks to villevu for UnhobbleX.
