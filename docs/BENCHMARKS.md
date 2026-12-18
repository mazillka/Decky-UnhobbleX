# Benchmarks

**Status: no performance numbers yet.** The only thing measured on a real Steam Deck so far is that the loader attaches in Borderlands 2 and runs 8 PhysX threads. A fair FPS comparison needs a repeatable in-game scene, and that needs someone at the controls. Remote testing could not do it. The table below stays empty until real runs exist. Nothing here is estimated.

## Results

| Game | Scene | Device | Threads | Off avg / 1% low | On avg / 1% low | Change |
| --- | --- | --- | --- | --- | --- | --- |
| _none yet_ | | | | | | |

## Run your own (about 5 minutes per game)

1. Pick a heavy physics scene you can repeat (Borderlands 2: a firefight with lots of debris, from the same save).
2. In Steam, set the game's launch options:
   `MANGOHUD=1 MANGOHUD_CONFIG=output_folder=/home/deck/bench,autostart_log=10,log_duration=60 %command%`
3. Run 1, toggle **off**: play the scene for 60 s. Move `~/bench/*.csv` to `off.csv`.
4. Run 2, toggle **on** (same scene, same settings, same battery or charger state): move the new CSV to `on.csv`.
5. Summarise:
   ```
   python3 scripts/bench.py off.csv on.csv
   ```
   It prints average FPS, 1% low and 0.1% low per run and the change between them.

Change one thing at a time, repeat each run at least 3 times and use the median. Then [open an issue](https://github.com/mazillka/decky-UnhobbleX/issues) with the table and your device (LCD or OLED, SteamOS version, Proton version) and it goes in the Results table with your name.

## What to expect

UnhobbleX moves PhysX work from one CPU thread to several, so it can help most where the CPU is the limit (many particles, debris, cloth). It will not help when the GPU is the limit, and the Deck has only 4 cores, so the gain has a ceiling. See the [upstream project](https://github.com/villevu/UnhobbleX) for its own numbers.
