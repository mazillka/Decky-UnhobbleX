# Promo kit

## Tagline
**Multithreaded CPU PhysX for classic games, one tap away on your Steam Deck.**

## Store listing (Decky plugin store / plugin.json)
UnhobbleX spreads the heavy CPU physics of 2010-era PhysX games (debris, fluids, cloth) across multiple cores. This plugin brings it to SteamOS: it downloads the official release (checksum verified), finds your supported Steam games, gives Borderlands 2, Metro: Last Light and Arkham City a one-tap toggle with a thread slider (no Wine), and opens the official panel for the other games. Turning it off restores the original files.

Supported: Borderlands 2, Metro 2033, Metro: Last Light, Mafia II, Batman: Arkham Asylum and City GOTY, Mirror's Edge (experimental).

## Highlights
- One-tap download of the latest UnhobbleX, verified against the author's `SHA256SUMS.txt`
- Detects supported games on the internal drive and SD card
- One-tap native toggle + thread slider for Borderlands 2, Metro 2033, Metro: Last Light, Arkham City
- Official panel in the right Proton prefix for the rest
- Turning it off restores the original files byte for byte
- Open source, MIT

## Short post (Reddit / Discord / X)
> Unofficial Decky plugin for UnhobbleX by villevu: multithreaded CPU PhysX for Borderlands 2, Metro, Mafia II, Batman: Arkham and Mirror's Edge. Download, set up and undo from the Quick Access menu. Early release, feedback welcome: https://github.com/mazillka/Decky-UnhobbleX
> All credit for the tech goes to villevu: https://github.com/villevu/UnhobbleX

## Release blurb
v0.1.0, first release. Install: see the [guide](GUIDE.md). Early and tested only through panel launch on a Deck, so please report what works and what doesn't.

## Honest notes (keep in any promo)
- Unofficial; not affiliated with the UnhobbleX author. Credit them first.
- Measured numbers exist for two Metro games only (Last Light: +23% avg, 2.1x 1% low; 2033: +23% avg at Medium + MSAA 4x, +96% avg at Quality Low, Advanced PhysX on, one Deck). Quote them with that context, see docs/BENCHMARKS.md, and do not generalise to other games (Borderlands 2 showed no difference in the scene I could script).
- The Deck's 4-core CPU may gain little compared with the 8+ core CPUs UnhobbleX targets.
