---
name: game-test
description: How to run a game on the Deck for a test or benchmark without a person at it (launch, get past launchers and menus, record frame times, restore everything). Use before testing a new game, a loader build or a PR, and before any benchmark run.
---
Order: `frame-limit` first, then this, then `benchmark` for the numbers. Never guess passwords; delete only files you created.

**Set up (note every change so you can undo it)**
1. Check the game's own limits, not only the Deck's: open **Options, Video** in the game (Borderlands 2: Framerate "Smoothed 22-62" is the default and caps near 62; "Unlimited" is the last choice; the choice is saved as `FramerateLocking` in `WillowEngine.ini`). Switch VSync off. Edit the game's ini only after copying it; set the setting through the game menu when you can.
2. Prefer the game's built-in benchmark or a command line that runs a fixed scene (Borderlands 2: `%command% Benchmark -benchmark -seconds=85 -NoLauncher -nostartupmovies -novsync`). Launch options set through Steam's CEF (`SteamClient.Apps.SetAppLaunchOptions(<appid>, "...")`; use the number, not a string). Read them back, they do not always stick.
3. A launcher that hides the real exe (Borderlands 2 `Launcher.exe`): back up the launcher, copy the game exe over it, restore after. The plugin then sees the game under another name, so its "running" check is false.
4. Install the loader you want to test (plugin `enable`, or copy a built `PhysXLoader.dll` over it); the original is `PhysXLoader.dll.orig`. Confirm it attached in `physx_loader.log`.

**Run**
- Start the game through Steam (`SteamClient.Apps.RunGame`), never by hand, so Proton and overlays are the same each time. After a crash, reset `BadQuit` in the prefix `user.reg` or Wine shows "previous launch was unsuccessful".
- No one at the Deck: take screenshots (`xprop` request on gamescope) to see where you are, send keys with `xdotool` on DISPLAY :1 (hold each key ~0.25 s). Wait for a known log line (the benchmark map name) before recording instead of sleeping a fixed time.
- Record frame times with MangoHud (`mangohudctl set log_session 1`, then 0). Check the CSV is big (a few hundred KB for ~80 s): an empty file means the recording did not start, discard it and redo; the first run right after switching loaders failed this way more than once.
- Run the same config at least twice, alternate configs when you can, same scene, AC power. One run per cell is a note in the table, not a result.

**Read the result**
- Cut the loading stalls (frames over 1 s early in the run) the same way for every run, then average = frames / seconds and 1% low = mean of the slowest 1% frames. A single-frame minimum is noise.
- If every config lands on one number (30, 40, 45, 60, 62), a limit is still on; stop and find it.
- Two runs that disagree by more than a few percent: say so, run again.

**Restore** (check each with `cmp` or a read-back): launcher, loader (`cmp` with `.orig`), ini, launch options, the plugin setting you changed (PhysX level), `/dev/shm/UnhobbleX/PhysXParCtl_*` leftovers, temp files you made. Stop only processes you started.
