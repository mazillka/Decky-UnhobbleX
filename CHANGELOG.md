# Changelog

## Unreleased
> Alice: Madness Returns joins the list, with its UnhobbleX+ mode. Neither has been tried on the real game.

### 🆕 New
- **Alice: Madness Returns (Steam).** You can switch UnhobbleX on for it. Set **PhysX: High** in the game's video options.
- **UnhobbleX+ for Alice.** Experimental: it lifts the game's limit of about 30 FPS, up to 144. Alice's hair and dress may shake at high frame rates.

### 🧑‍🔧 Try it on your device
- **Only in automated tests.** Alice was not tried on a device.

## 0.5.2
> Your settings stick, and the panel tells you more. No new games and no speed changes.

### 🛠 Fixed
- **Physics threads.** Before: switching a game off and on again reset your number. Now: it is kept.
- **Game updates.** Before: a Steam update, file check or reinstall switched UnhobbleX off without saying so. Now: the panel tells you to turn it on again.
- **PhysX effects.** Before: a full disk could leave the game's settings file cut short. Now: the old file stays until the new one is complete.
- **Problems on a game that is on.** Before: they looked like a normal hint. Now: they show as a warning.

### ✨ Changed
- **Threads and UnhobbleX+** can't be changed while a download or a switch is running; you get a message instead.
- **Read-only game settings** are refused with their own message.

### 🧑‍🔧 Try it on your device
- **Tested.** Automated tests passed on a Steam Deck, and the plugin installs and starts there. The panel and switching a real game were not tried on a device.

## 0.5.1
> Safer switching and updating, and clearer messages when something goes wrong. No new games and no speed changes.

### 🛠 Fixed
- **Full disk.** Before: switching a game off with no space left could leave a broken PhysX file behind. Now: the working file stays until the new one is complete.
- **One job at a time.** Before: reopening the panel during a download or a switch let you start a second one that could break the first. Now: the switches wait, and a second job is refused with a message.
- **Updating UnhobbleX while a game runs.** Before: that game could silently stay on the old version, and one game that couldn't be written stopped the others. Now: the message names it, and it gets the new version when you next open the panel with the game closed.
- **Games changed by an update or a mod.** Before: a game that was on moved to Unavailable and could not be switched off. Now: it keeps its switch and shows a warning.
- **Metro 2033, Mafia II and Batman: Arkham Asylum.** Before: a different PhysX version in the game folder was not noticed. Now: it is checked, and refused if UnhobbleX doesn't know it.
- **Unreadable game files.** Before: one such game broke the whole panel and **Copy diagnostics**. Now: only that game shows the problem.
- **Advanced settings.** Before: a threads, UnhobbleX+ or PhysX effects change that failed to save could look saved. Now: you see why, and the control goes back.
- **No supported game installed.** Before: the panel showed only a message. Now: it still offers **Copy diagnostics** and **Update plugin**.
- **Update plugin.** Before: nothing happened if Decky's installer couldn't be reached. Now: it says so.
- **Include pre-releases.** Before: flipping it could hide a waiting UnhobbleX update. Now: the update stays visible.
- **Threads on other PCs.** Before: the default could differ from UnhobbleX's own. Now: it matches. The Steam Deck keeps 8.

### ✨ Changed
- **Plugin updates download only when you ask.** The file is fetched after you press **Update plugin**, not when the panel opens.
- **Borderlands 2.** If switching on raises PhysX effects from Off to Medium, the message says so, and a copy of your first settings file is kept next to it.

### 🧑‍🔧 Try it on your device
- Checked on a Steam Deck: installing through Decky, the panel, and downloading, switching on, updating and switching off with stand-in game folders.
- Not tried in a real game with this version. For this version, unpacking PhysX from a game's own installer ran only in automated tests.

## 0.5.0
> Mirror's Edge joins the list, as an experimental game.

### 🆕 New
- **Mirror's Edge (experimental)** gets the one-tap toggle. Checked on a Steam Deck: UnhobbleX loads and the game reaches its title screen. Gameplay was not tried and no speed gain has been measured.
- **No in-game overlay** for this game: UnhobbleX's overlay does not appear under Proton here.

## 0.4.6
> The Mafia II hint now reflects the measured gain.

### 🛠 Fixed
- Mafia II no longer says "Little or no gain": its built-in benchmark runs about 75% faster with UnhobbleX (the earlier test was capped by VSync). The demo now says the gain depends on the scene.
- Docs: added the Mafia II and Borderlands 2 release vs PR #3 results, and removed a Borderlands 2 scene that was not CPU-bound.

## 0.4.5
> Mafia II and its demo are told apart, and the docs list every benchmark.

### 🛠 Fixed
- Mafia II and Mafia II Public Demo share `mafia2.exe`; running one no longer makes the plugin think the other is running.

## 0.4.4
> A pre-release channel for the plugin, a smaller Advanced button, and a round of robustness fixes.

### ✨ New
- The Advanced cog is a small button right under each game's switch instead of a full-width bar.
- **Pre-releases.** A new switch at the bottom of the panel, "Include pre-releases" (off by default), lets the plugin's own update pick the newest pre-release such as `0.5.0-rc1`. UnhobbleX itself always stays on its stable release. A pre-release never counts as newer than its final release, and leaving the channel never offers a downgrade.

### 🛠 Fixed
- If the plugin backend stops answering after the panel loaded, a **Retry** button says the list may be out of date (it used to stay silent).
- "Install UnhobbleX" now says "Unexpected release layout" when a release has no Windows archive, instead of an empty message.
- Changing physics threads right as the game closes no longer shows a raw error.
- Updating UnhobbleX keeps the old copy until the new one is in place.
- The plugin's own update download is atomic and is reused instead of fetched again each time the panel opens.
- The panel no longer scans every process when no game is running with the live-threads loader.
- A game with a missing file ("verify the game files") stays in the list with its reason instead of hiding under Unavailable.

## 0.4.3
> A tidier panel: clearer on/off, versions, a Retry button, and a cog icon for Advanced.

### ✨ New
- If the plugin backend does not answer, the panel shows a **Retry** button instead of "Loading..." forever.
- The panel footer shows the plugin and UnhobbleX versions.
- Games the plugin cannot enable (wrong game version, broken install) are tucked behind one "Unavailable (n)" row instead of cluttering the list.
- A game that is on shows a green "On" mark.
- The Advanced button under each game is now a cog icon.
- The Borderlands 2 note no longer points to a "Benchmarks" page the panel does not have.

## 0.4.2
> A running game is detected more reliably, and the Borderlands 2 note is now accurate.

### 🛠 Fixed
- Borderlands 2 no longer says "little or no gain": the gain depends on the scene (big in its built-in benchmark, none in a quiet fight).
- A running game's live thread block is recognised by its memory mapping, the same check UnhobbleX's own Linux panel uses, instead of a heartbeat.

### 📊 Benchmarks
- Borderlands 2's built-in benchmark on a Deck: +52% average FPS with the game's default Framerate setting, +66% to +71% with it Capped 120 or Unlimited (loader from UnhobbleX PR #3). See docs/BENCHMARKS.md.

## 0.4.1

### 🛠 Fixed
- **Updates and downloads work on the Deck again.** Decky's Python could not verify GitHub's certificate, so "Install UnhobbleX" and update checks failed. Verification is still on.
- A failed or interrupted UnhobbleX download no longer deletes the working copy.
- The panel no longer stalls Decky while it is open.

### ✨ New
- Shows "Can't reach GitHub" when updates can't be checked, and download progress on the install button.
- Games with no measured gain (Borderlands 2, Mafia II) say so next to the switch.
- **Copy diagnostics** button for bug reports.
- Removed Mirror's Edge from the supported list: the plugin never supported it.

## 0.4.0

- New **UnhobbleX+** switch in Advanced for Metro: Last Light (extra savings). Applies at the next game start. Benchmarked: about +4% average FPS in the Last Light benchmark.
- Benchmarks: Metro 2033 at Quality Low runs about twice as fast with UnhobbleX (36.7 to 72.0 FPS).

## 0.3.9

### ✨ New
- **Change physics threads while you play** (only with a UnhobbleX loader that has the live link, currently open PR villevu/UnhobbleX#3). The Advanced slider then applies right away instead of at the next game start. With the current loader nothing changes.

*Checked:* the live link itself on a Steam Deck (Metro 2033, a loader built from that PR: threads changed from 8 to 6 while the game ran). *Not checked:* this plugin code against a real game; only automated tests cover it.

## 0.3.8
> Fewer threads where there are fewer cores.

### 🛠 Fixed
- **Metro: Last Light thread count.** *Before:* the plugin started it with 12 physics threads, even on a Steam Deck with 8. *Now:* it uses 12 or the number of CPU threads, whichever is lower, like UnhobbleX itself. Games you already enabled keep their saved value; turn the game off and on to pick up the new one.
### 🧑‍🔧 Try it on your device
- Found and checked on a Steam Deck: enabling and disabling Metro: Last Light puts back the original files exactly. The new thread default was covered by an automated test, not re-run in the game. The Last Light benchmark was measured with both 12 and 8 threads and gave the same result, so the numbers did not change.

## 0.3.7
> Housekeeping so DeckyHub and Decky can recognise the plugin properly.

### ✨ Changed
- The plugin now names its GitHub repository, so DeckyHub can tell it apart from other plugins and offer its updates.
- Each release ZIP carries a signed build attestation (`gh attestation verify decky-UnhobbleX.zip --repo mazillka/Decky-UnhobbleX`), and the release workflow runs DeckyHub's own release check.
- The licence now names the right copyright holder.

## 0.3.6
> The Update plugin button now has a real chance of working, and release pages read like this one.

### 🛠 Fixed
- **Update plugin button.** *Before:* it asked Decky to download from GitHub, which Decky was seen to hang on. *Now:* the plugin downloads the ZIP itself, checks its checksum and hands Decky a local file.
### 🧑‍🔧 Try it on your device
- Not tried on a Steam Deck yet: install 0.3.6 by hand, then check the button the next time a release appears.

## 0.3.5
> The repository is now called Decky-UnhobbleX. Nothing changes in games or settings.

### ✨ Changed
- **New home:** https://github.com/mazillka/Decky-UnhobbleX. Old links redirect.
- Versions before 0.3.5 can no longer offer **Update plugin** (they reject the renamed download address). Install 0.3.5 once by hand.

## 0.3.4
> Borderlands 2 gets the game's own PhysX effects setting inside the plugin.

### 🆕 New
- **PhysX effects (Off, Low, Medium, High)** for Borderlands 2, under Advanced. Turning UnhobbleX on switches it from Off to Medium, as UnhobbleX itself does.
### 🧑‍🔧 Try it on your device
- Reading and writing the setting was checked on a Steam Deck. The slider itself was only built, not seen on the Deck.

## 0.3.3
> A small Advanced section for people who want to tune things.

### 🆕 New
- **Physics threads** slider under Advanced, shown for games where UnhobbleX is on. It takes effect at the next game start. The main view stays one toggle per game.

## 0.3.2
> The plugin can tell you when a newer version of itself exists.

### 🆕 New
- **Update plugin** button when a newer release is out. Decky asks you to confirm once.

## 0.3.1
> You now see what to do on first open.

### 🆕 New
- **Install UnhobbleX** button when the tool is missing, **Update UnhobbleX** when GitHub has a newer release. Updating also refreshes games that already run UnhobbleX and keeps your thread count.
### ✨ Changed
- Game toggles stay off until UnhobbleX is installed.

## 0.3.0
> One toggle per game, and Metro 2033 works without the panel.

### 🆕 New
- **Metro 2033 is a normal toggle.** The plugin unpacks the PhysX that came with the game by itself (needs `7z`, which SteamOS has), because UnhobbleX's own step fails under Proton.
- **Mafia II and Batman: Arkham Asylum** use the same toggle.
### ✨ Changed
- The panel, the Download button and the thread slider left the main view. It does not touch launch options, so it does not clash with other plugins such as frame generation.
### 🧑‍🔧 Try it on your device
- Checked on a Steam Deck: Metro 2033 on and off, game starts, loader active (+23% average FPS, +75% 1% low in its benchmark); Mafia II starts with the loader active, but its FPS gain was not measured.
- Not tried on a Deck: Arkham Asylum (game not installed).

## 0.2.1
- Fix: find the Proton prefix in any Steam library (Steam keeps it on the main drive for SD-card games).

## 0.2.0
- Native one-tap enable/disable for Borderlands 2, Metro: Last Light and Batman: Arkham City (same steps and PhysX-build checks as UnhobbleX itself, no Wine).
- Physics-thread slider, auto-download on first enable, running-game lock, status polling, per-game cards.
- Other games keep the official panel.

## 0.1.0
- First release: download UnhobbleX (checksum verified), detect supported Steam games, open the official panel in the game's Proton prefix, restore the original loader natively.
