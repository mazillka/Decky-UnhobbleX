# Promo kit

## Tagline
**Multithreaded CPU PhysX for classic games, one tap away on your Steam Deck.**

## Store listing
UnhobbleX spreads the heavy CPU physics of 2010-era PhysX games (debris, fluids, cloth) across multiple cores. This plugin brings it to SteamOS: it downloads the official release (checksum verified), finds your supported Steam games and gives each a one-tap toggle with a thread slider, without Wine. Turning it off restores the original files.

Supported: Borderlands 2, Metro 2033, Metro: Last Light, Mafia II (and demo), Batman: Arkham Asylum and City GOTY, Mirror's Edge (experimental). The Arkham games are untested.

## Highlights
- One-tap download of UnhobbleX, verified against the author's `SHA256SUMS.txt`
- Detects supported games on the internal drive and SD card
- One toggle and a thread slider per game, no Wine and no launch options
- Turning it off puts the original loader back and removes UnhobbleX's files
- Updates itself and UnhobbleX; optional pre-release builds of the plugin
- Open source, MIT

## Short post (Reddit / Discord / X)
> Unofficial Decky plugin for UnhobbleX by villevu: multithreaded CPU PhysX for Borderlands 2, Metro, Mafia II, Batman: Arkham and Mirror's Edge. Download, set up and undo from the Quick Access menu. Experimental, feedback welcome: https://github.com/mazillka/Decky-UnhobbleX
> All credit for the tech goes to villevu: https://github.com/villevu/UnhobbleX

## Honest notes (keep in any promo)
- Unofficial; not affiliated with the UnhobbleX author. Credit them first.
- Measured numbers exist for Metro and Borderlands 2 (Last Light: +23% avg, 2.1x 1% low; 2033: +23% avg at Medium + MSAA 4x, +96% avg at Quality Low, Advanced PhysX on; Borderlands 2 built-in benchmark with the loader from UnhobbleX PR #3: +52% avg at the default Framerate setting, +66% to +71% with it Capped 120 or Unlimited; one Deck). Quote them with that context, see docs/BENCHMARKS.md, and do not generalise to other games or scenes. Mafia II built-in benchmark: +75% avg with release 0.0.1, VSync off.
- The Deck's 4-core CPU may gain little compared with the 8+ core CPUs UnhobbleX targets.
