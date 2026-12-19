# Benchmarks

Measured on a real Steam Deck with the game's own benchmark. Raw per-frame data for every run is in [docs/bench](bench/metro-ll).

![Metro: Last Light on Steam Deck](img/bench.svg)

## Result: Metro: Last Light, Advanced PhysX on

| Config | Avg FPS | 1% low | 0.1% low | Min |
| --- | --- | --- | --- | --- |
| Advanced PhysX **off** (reference) | 30.0 | 27.6 | 25.2 | 20.3 |
| Advanced PhysX on, UnhobbleX **off** | 19.0 | 3.2 | 2.9 | 2.9 |
| Advanced PhysX on, UnhobbleX **on** (plugin default, 12 threads) | **22.0** | **6.7** | **5.3** | 5.2 |
| Advanced PhysX on, UnhobbleX on, 8 threads | 21.9 | 6.6 | 5.6 | 5.4 |

Each row is the median of 3 consecutive runs of the benchmark; the runs of one config differ by 0.1 FPS or less.

- UnhobbleX gives **+16% average FPS** and **about 2.1x the 1% low** (3.2 to 6.7) in the physics-heavy scene.
- The worst stutters go from about 3 FPS to about 5 FPS. Still heavy: this scene has a lot of CPU PhysX debris and the Deck has only 4 cores.
- With Advanced PhysX **off** the scene runs at 30 FPS, so on this hardware turning that option off is still the smooth choice. UnhobbleX makes the option less painful, it does not make it free.
- 8 and 12 threads give the same result on the Deck's 4 cores / 8 threads.
- UnhobbleX was confirmed active during the runs: the loader log (`physx_loader.log`) shows its parallel collision caches working and the game used about 3 cores.

## Result: Metro 2033, Frontline scene

Metro 2033's own benchmark (`metro2033benchmark.exe`), the shipped "frontline" preset: DirectX 10, 1024x768, Medium, MSAA 4x, AF 4x, **Advanced PhysX on**, 60 s scene, 3 runs per config, same Deck and software as above.

| Config | Avg FPS | 1% low | 0.1% low |
| --- | --- | --- | --- |
| UnhobbleX **off** | 21.7 | 6.5 | 4.0 |
| UnhobbleX **on** (8 threads, panel default) | **26.7** (+23%) | **11.4** (+75%) | 6.4 |

Runs of one config differ by under 1 FPS. The loader log confirmed the hook (`ENABLED, 8 threads total`, PhysX processor: CPU). Raw data: [docs/bench/metro-2033](bench/metro-2033).

This config is partly GPU-bound (MSAA 4x at Medium), so a lighter graphics preset would likely show a larger gain. I did not run one.

**Setting up Metro 2033 on the Deck had a catch.** The official UnhobbleX panel (run in Proton) installed its loader but then stopped with "PhysX 2.8.3.31 ... could not be unpacked: Windows Installer ... error 1627", because `msiexec /a` does not work in this Wine setup. I did what the panel does by hand on the Deck: cut the MSI out of the game's `install/PhysX_10.02.22_9.10.0222_SystemSoftware.exe` (offset 6152915, length 27258376), unpacked it with `7z`, and copied `PhysXCore.dll` (3,650,912 bytes, crc `0x2a41ecce`, as UnhobbleX expects), the matching cooking library and `cudart32_30_9.dll` into `UnhobbleX_PhysX/v2.8.3/` in the game folder. The panel then showed the game as "Ready". Panel-based games (Metro 2033, Mafia II, Arkham Asylum, Mirror's Edge) will likely hit the same error; the plugin does not automate this workaround yet.

## Borderlands 2: no difference in the scene I could script

Borderlands 2 has no built-in benchmark, so I scripted one: level 33 character, same spot in the open snow area near Sanctuary, PhysX set to High, 640x480, a fixed pattern of 5 cycles of "fire a Maliwan SMG for 5 s, reload" (about 42 s), frame times logged with MangoHud, 3 runs per config.

| Config | Avg FPS | 1% low | CPU load |
| --- | --- | --- | --- |
| UnhobbleX off | 30.0 / 30.0 / 30.0 | 28.4 / 27.8 / 28.0 | 15% |
| UnhobbleX on (8 threads) | 30.0 / 30.0 / 30.0 | 27.3 / 28.0 / 28.1 | 15% |

Both configs sit at the 30 FPS cap the whole time and the CPU is nearly idle, so **this scene is not CPU-bound and shows no difference**. A rocket launcher volley gave the same flat 30 FPS. That is a statement about this scene, not a finding that UnhobbleX does nothing in Borderlands 2. The slowdowns people report need big fights with many enemies, which I could not reproduce repeatably.

What this run did confirm: in a normal Steam-launched session the loader attached (`bl2/live: map SouthernShelf_P`, particle fluid created), the game did not crash or slow down, and turning it off restored the original loader.

Raw data: [docs/bench/borderlands2](bench/borderlands2).

## How it was measured

| | |
| --- | --- |
| Device | Steam Deck LCD (Jupiter), AMD Custom APU 0405, on AC power |
| Software | SteamOS 3.10.3 (build 20261217.100), kernel 7.3.9-valve1, Proton 11.0, DXVK (DirectX 11 path), Game Mode |
| Game | Metro: Last Light Complete Edition (Steam 43160), run from the SD card |
| Tool | The game's `MetroLLbenchmark.exe`, scene D6, 3 runs, 1280x800, quality Low, tessellation off, AF 4x, motion blur Low |
| Variable | Only the "Advanced PhysX" box and the UnhobbleX toggle. Same preset, same boot, one config after another |
| Math | `scripts/bench.py` on the per-frame CSV: average FPS is frames divided by the scene length (171 s), 1% / 0.1% low are the mean of the slowest 1% / 0.1% frames |

Limits of this result, plainly:

- **Few games, one scene each, one device.** Metro: Last Light and Metro 2033 show a gain, Borderlands 2 shows none in the scene I could script. Mafia II, Mirror's Edge and Batman: Arkham were not measured.
- **The scene is capped at 30 FPS** in its light parts (the reference run sits at exactly 30.0), so the average gain is smaller than it would be uncapped. The 1% low is not affected by that cap.
- The scene is a scripted fight with lots of debris, so it is a best case for PhysX. A quiet level will not show this gain.
- Single session, no thermal or battery sweep.

## Reproduce it

1. Run the game's `MetroLLbenchmark.exe` once through Steam (set the launch option to `bash -c 'exec "${@/MetroLL.exe/MetroLLbenchmark.exe}"' -- %command%`), make a preset, tick **Advanced PhysX**, press **Run Selected**.
2. Run it once with the plugin toggle off and once with it on. Results are in `Documents/4a games/Metro LL/Benchmark/<date>/` inside the game's Proton prefix (`Preset 0 - Run N.csv`).
3. `python3 scripts/bench.py off.csv on.csv` prints average, 1% low and 0.1% low per run and the change.

For games without a built-in benchmark use MangoHud: launch options `MANGOHUD=1 MANGOHUD_CONFIG=output_folder=/home/deck/bench,autostart_log=10,log_duration=60 %command%`, repeat one scene in the same way, then run the same `scripts/bench.py` on the MangoHud CSVs.

Got numbers for another game? [Open an issue](https://github.com/mazillka/Decky-UnhobbleX/issues) with the table and your device and OS version.
