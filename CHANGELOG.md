# Changelog

## 0.3.5
- Repository renamed to Decky-UnhobbleX; update links and the self-update URL check follow it. Plugin versions before 0.3.5 will not offer the Update plugin button any more (they reject the renamed download URL): install 0.3.5 once by hand.

## 0.3.4
- Borderlands 2: **PhysX effects** (Off/Low/Medium/High) under Advanced, the game's own video setting. Turning UnhobbleX on switches it from Off to Medium, like UnhobbleX itself does.

## 0.3.3
- **Advanced** section under each enabled game: physics threads slider (applies at the next game start). Hidden by default, so the main view stays one toggle per game.

## 0.3.2
- **Update plugin** button when a newer release of this plugin exists. It opens Decky's own install prompt (one confirm). Decky offers no silent updates for plugins outside its store.

## 0.3.1
- **Install UnhobbleX** button when the tool is missing, **Update UnhobbleX** button when GitHub has a newer release (checked when the plugin opens). Updating also refreshes the loader of games that already run UnhobbleX.
- Game toggles stay disabled until UnhobbleX is installed.

## 0.3.0
- One toggle per game, nothing else: the panel, the Download button and the thread slider are gone (threads are automatic). Mafia II and Arkham Asylum use the same toggle but are untested on a real Deck.
- Metro 2033 is now a native one-tap toggle. The plugin unpacks the PhysX that came with the game (`7z`, because UnhobbleX's `msiexec` step fails under Proton) and installs the loader, no panel needed.
- Verified on a real Deck: +23% average FPS and +75% 1% low in Metro 2033's Frontline benchmark (see docs/BENCHMARKS.md).

## 0.2.1
- Fix: find the Proton prefix in any Steam library (Steam keeps it on the main drive for SD-card games).

## 0.2.0
- Native one-tap enable/disable for Borderlands 2, Metro: Last Light and Batman: Arkham City (same steps and PhysX-build checks as UnhobbleX itself, no Wine).
- Physics-thread slider, auto-download on first enable, running-game lock, status polling, per-game cards.
- Other games keep the official panel.

## 0.1.0
- First release: download UnhobbleX (checksum verified), detect supported Steam games, open the official panel in the game's Proton prefix, restore the original loader natively.
