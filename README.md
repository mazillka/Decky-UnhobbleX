<div align="center">

# Decky-UnhobbleX

**Faster PhysX on Steam Deck, one toggle per game.**

[![release](https://img.shields.io/github/v/release/mazillka/Decky-UnhobbleX?color=1d75cc)](https://github.com/mazillka/Decky-UnhobbleX/releases/latest)
[![downloads](https://img.shields.io/github/downloads/mazillka/Decky-UnhobbleX/total?color=1d75cc)](https://github.com/mazillka/Decky-UnhobbleX/releases)
[![ci](https://github.com/mazillka/Decky-UnhobbleX/actions/workflows/ci.yml/badge.svg)](https://github.com/mazillka/Decky-UnhobbleX/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-MIT-1d75cc)](LICENSE)

[Install](#-install) · [Use](#-use) · [Games](#-games) · [Results](#-does-it-help) · [Guide](docs/GUIDE.md) · [Changelog](CHANGELOG.md)

<img src="docs/img/menu.png" width="320" alt="The plugin's menu"> <img src="docs/img/menu-off.png" width="320" alt="The menu before UnhobbleX is installed">

</div>

> [!IMPORTANT]
> **Unofficial.** Not made by, endorsed by or affiliated with villevu or UnhobbleX. It only downloads their official release.

> [!WARNING]
> **Experimental.** UnhobbleX and this plugin are young and lightly tested. The plugin replaces a game's PhysX DLL, so back up your saves; turning the toggle off restores the original file.

## 💡 Why

Many 2010-era games (Borderlands 2, Metro, Mafia II) run PhysX on the CPU, and only on one thread. On a four-core Deck that is the bottleneck in fights and explosions. [UnhobbleX](https://github.com/villevu/UnhobbleX) spreads that work over every core. This [Decky Loader](https://decky.xyz) plugin puts it behind a switch.

## 📦 Install

Needs Decky Loader on SteamOS.

**With DeckyHub (easiest):** open [DeckyHub](https://deckyhub.com) in Gaming Mode, find **UnhobbleX** (category Performance) and press install. Updates come from there too.

**Or by URL:**

1. In Decky open **Developer**, then **Install plugin from URL**.
2. Paste:
   ```
   https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download/decky-UnhobbleX.zip
   ```
3. Open the plugin and press **Install UnhobbleX**.

**Or from a zip file:**

1. Download [decky-UnhobbleX.zip](https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download/decky-UnhobbleX.zip) to the Deck (do not unpack it).
2. In Decky settings, open **General** and switch on **Developer mode**.
3. Open **Developer**, find **Install Plugin from ZIP File**, press **Browse** and pick the file.
4. Open the plugin and press **Install UnhobbleX**.

Later updates (for the plugin and for UnhobbleX) appear as buttons in the same menu. To try test builds of the plugin, switch on **Include pre-releases** at the bottom of the panel.

## 🎮 Use

1. **Flip the toggle** next to a game.
2. **Start the game** as usual and turn its PhysX effects on.
3. **Turn the toggle off** to put the original loader back and remove UnhobbleX's files. (Borderlands 2 keeps its PhysX effects level, see the [guide](docs/GUIDE.md#extra-options).)

The cog button under an enabled game opens:

| Option | Games |
| --- | --- |
| Physics threads | All |
| UnhobbleX+ | Metro: Last Light, Alice |
| PhysX effects level | Borderlands 2 |

The plugin never touches launch options, so it does not clash with frame-generation or other plugins.

## 🎲 Games

| Game | Status |
| --- | --- |
| Metro 2033 | ✅ Tested on a Deck (plugin unpacks the game's own PhysX) |
| Metro: Last Light | ✅ Tested on a Deck |
| Borderlands 2 | ✅ Tested on a Deck; **+52% to +71% average FPS** in its built-in benchmark (loader from PR #3) |
| Mafia II (and demo) | ✅ About +75% average FPS in the built-in benchmark of the full game |
| Batman: Arkham Asylum, Arkham City | ❔ Supported by UnhobbleX; not tried here |
| Alice: Madness Returns | ❔ Supported by UnhobbleX; not tried here |
| Mirror's Edge | ❔ Experimental: starts with UnhobbleX on a Deck; no measured gain |

**Not supported:** games using newer PhysX (Redux editions, Metro Exodus, Borderlands 3) and BioShock (it uses Havok). Back up your saves before trying a new game.

## 📊 Does it help?

Real Steam Deck, each game's own benchmark, Advanced PhysX on, frame limit off, median of 3-6 runs (Borderlands 2: mean of 2).

| Game / scene | UnhobbleX off | UnhobbleX **on** |
| --- | --- | --- |
| Metro: Last Light | 31.7 avg / 3.4 1% low | **39.2** (+23%) / **7.0** (2.1x) |
| Metro 2033, Quality Low | 36.7 avg / 6.9 1% low | **72.0** (+96%) / **14.8** (2.1x) |
| Metro 2033, Medium + MSAA 4x | 21.7 avg / 6.5 1% low | **26.6** (+23%) / **11.4** (1.8x) |
| Mafia II, built-in benchmark | 13.2 avg / 7.4 1% low | **23.1** (+75%) / **13.1** (1.8x) |
| Borderlands 2, built-in benchmark, Unlimited (loader from PR #3) | 48.3 avg / 15.3 1% low | **82.1** (+70%) / **29.9** (2.0x) |

<div align="center">
<img src="docs/img/promo-metro-ll.png" width="720" alt="Metro: Last Light on Steam Deck: +23% average FPS, 2.1x the 1% low">
</div>

Mafia II: the average is the game's own result for the whole benchmark; the 1% low comes from MangoHud over its first ~100 s. The [detailed page](docs/BENCHMARKS-DETAILED.md) uses only those ~100 s, so its averages differ (17.4 to 27.5, +58%).

It helps in physics-heavy scenes and does not make Advanced PhysX free on four cores. One scene per game, one Deck.

📄 [Method and raw data](docs/BENCHMARKS.md) · 📈 [Per-run tables and charts](docs/BENCHMARKS-DETAILED.md)

## 🔎 Good to know

- Steam installs only.
- Metro 2033, Mafia II and Arkham Asylum ship their own PhysX installer; the plugin unpacks it with `7z` (SteamOS has it) because UnhobbleX's own step fails under Proton.
- Unrecognised PhysX builds are left untouched.
- UnhobbleX's in-game overlay and hotkeys do not work under Proton, so the plugin sets things up before the game starts.

## 🤖 How this is made

This plugin was written with AI assistance (Claude Code, by Anthropic), directed and reviewed by the maintainer.

- Code, tests, docs and site were drafted by the AI; the maintainer decides what goes in and runs releases.
- It is checked on a real Steam Deck, not only in tests. The numbers come from real runs, and [docs/BENCHMARKS.md](docs/BENCHMARKS.md) says what was not measured.
- Games and PhysX builds are copied from UnhobbleX's own tables, never guessed. Anything untested is labelled.
- It downloads the official UnhobbleX release and checks its SHA-256. It contains none of UnhobbleX's code.
- UnhobbleX is the work of [villevu](https://github.com/villevu/UnhobbleX). villevu says it was built with coding agents (Claude, Codex, Gemini) plus their own testing, and that it has not had enough testing yet to promise it never breaks a game ([the answer](https://github.com/villevu/UnhobbleX/issues/17)). Switch your games off before you uninstall the plugin: that restores the original files. Steam's *Verify integrity of game files* can bring back changed files, but don't count on it to remove added ones.

Found something wrong? [Open an issue](https://github.com/mazillka/Decky-UnhobbleX/issues).

## 🛠️ Build

```sh
pnpm install && pnpm build
python -m pytest -q tests
pnpm test:ui
python scripts/package.py   # install zip in out/
```

## 📚 Docs

[User guide](docs/GUIDE.md) · [Architecture](docs/ARCHITECTURE.md) · [Benchmarks](docs/BENCHMARKS.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Credits](CREDITS.md)

MIT licensed. Thanks to villevu for UnhobbleX.
