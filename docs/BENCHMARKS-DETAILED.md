# 📈 Detailed benchmarks

[← README](../README.md) · [Summary](BENCHMARKS.md)

Every number here is computed from the raw per-frame files in [docs/bench](bench) by `scripts/bench_report.py`. Steam Deck, frame limit off (see notes per game), game's own benchmark where it has one. Summary and conclusions are in [BENCHMARKS.md](BENCHMARKS.md).

**How to read it.** *1% low* and *0.1% low* are the FPS of the slowest 1% and 0.1% of frames: they describe stutter, which is what Advanced PhysX scenes hurt most. *p95* and *p99* are frame times (ms) that 95% and 99% of frames beat. *>33 ms* and *>50 ms* are the share of frames slower than 30 and 20 FPS. The chart pools all runs of a config; a line that is lower on the right is smoother.

## Contents

- [Metro: Last Light, benchmark scene D6](#metro-last-light-benchmark-scene-d6)
- [Metro 2033, frontline benchmark, lighter graphics](#metro-2033-frontline-benchmark-lighter-graphics)
- [Metro 2033, frontline benchmark, Medium and MSAA 4x](#metro-2033-frontline-benchmark-medium-and-msaa-4x)
- [Borderlands 2, built-in benchmark](#borderlands-2-built-in-benchmark)
- [Borderlands 2, scripted fight near Sanctuary](#borderlands-2-scripted-fight-near-sanctuary)
- [Mafia II, built-in benchmark](#mafia-ii-built-in-benchmark)

## Metro: Last Light, benchmark scene D6

Advanced PhysX on, DirectX 10, 1024x768, Quality Low, AF 4x, 3 runs per launch, frame limit off. The last row is the same scene with Advanced PhysX switched off in the game, for reference.

![Metro: Last Light, benchmark scene D6](img/frametimes-metro-ll.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 6 | 31.7 | 3.4 | 3.0 | 18.0 | 153.1 | 260.5 | 340 | 8.8% | 6.1% |
| UnhobbleX on, 2 threads | 3 | 37.7 | 5.6 | 4.4 | 16.8 | 126.1 | 156.4 | 241 | 8.4% | 8.0% |
| UnhobbleX on, 4 threads | 3 | 38.8 | 6.5 | 5.1 | 16.9 | 99.3 | 135.3 | 204 | 10.2% | 10.0% |
| UnhobbleX on, 6 threads | 3 | 39.3 | 6.8 | 5.3 | 16.8 | 98.4 | 131.1 | 191 | 10.4% | 10.3% |
| UnhobbleX on, 8 threads | 6 | 39.2 | 7.0 | 5.6 | 16.8 | 90.3 | 123.6 | 188 | 11.0% | 10.9% |
| Advanced PhysX off (reference) | 3 | 77.8 | 47.7 | 37.7 | 12.4 | 17.1 | 19.2 | 31 | 0.0% | 0.0% |

- **UnhobbleX on, 2 threads** vs UnhobbleX off: average FPS +19%, 1% low +65%
- **UnhobbleX on, 4 threads** vs UnhobbleX off: average FPS +22%, 1% low +90%
- **UnhobbleX on, 6 threads** vs UnhobbleX off: average FPS +24%, 1% low +100%
- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS +23%, 1% low +106%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, run1 | 33.2 | 3.3 | 2.9 | 267.7 | 5666 |
| UnhobbleX off, run2 | 30.6 | 3.5 | 3.2 | 256.8 | 5226 |
| UnhobbleX off, run3 | 32.5 | 3.5 | 3.1 | 259.3 | 5555 |
| UnhobbleX off, run4 | 31.0 | 3.3 | 2.8 | 267.0 | 5303 |
| UnhobbleX off, run5 | 33.7 | 3.5 | 3.1 | 254.2 | 5773 |
| UnhobbleX off, run6 | 30.9 | 3.3 | 2.9 | 261.6 | 5278 |
| UnhobbleX on, 2 threads, run1 | 37.3 | 5.4 | 4.3 | 159.9 | 6385 |
| UnhobbleX on, 2 threads, run2 | 37.7 | 5.6 | 4.5 | 156.4 | 6452 |
| UnhobbleX on, 2 threads, run3 | 38.3 | 5.6 | 4.4 | 152.8 | 6563 |
| UnhobbleX on, 4 threads, run1 | 40.1 | 6.4 | 5.1 | 139.9 | 6863 |
| UnhobbleX on, 4 threads, run2 | 38.8 | 6.7 | 5.3 | 129.9 | 6640 |
| UnhobbleX on, 4 threads, run3 | 38.6 | 6.5 | 5.1 | 135.3 | 6604 |
| UnhobbleX on, 6 threads, run1 | 39.3 | 6.8 | 5.6 | 131.1 | 6729 |
| UnhobbleX on, 6 threads, run2 | 37.8 | 6.7 | 5.3 | 132.6 | 6474 |
| UnhobbleX on, 6 threads, run3 | 39.4 | 6.9 | 5.3 | 126.9 | 6742 |
| UnhobbleX on, 8 threads, run1 | 39.2 | 6.8 | 5.8 | 133.6 | 6713 |
| UnhobbleX on, 8 threads, run2 | 40.9 | 7.1 | 5.6 | 121.7 | 7008 |
| UnhobbleX on, 8 threads, run3 | 38.5 | 6.7 | 5.6 | 135.4 | 6595 |
| UnhobbleX on, 8 threads, run4 | 40.7 | 7.2 | 5.6 | 121.3 | 6971 |
| UnhobbleX on, 8 threads, run5 | 38.8 | 7.1 | 5.5 | 122.5 | 6645 |
| UnhobbleX on, 8 threads, run6 | 39.2 | 7.0 | 5.6 | 124.7 | 6705 |
| Advanced PhysX off (reference), run1 | 78.9 | 48.5 | 41.8 | 19.1 | 13500 |
| Advanced PhysX off (reference), run2 | 77.6 | 46.8 | 37.3 | 19.5 | 13285 |
| Advanced PhysX off (reference), run3 | 77.8 | 47.7 | 37.7 | 19.2 | 13323 |

## Metro 2033, frontline benchmark, lighter graphics

Advanced PhysX on, 1024x768, Quality Low, AAA, AF 4x, 3 runs per launch, frame limit off. With less GPU work the scene is CPU-bound, so the physics speed-up shows fully. The runs without UnhobbleX vary a lot (31 to 46 FPS), which is why they are listed one by one.

![Metro 2033, frontline benchmark, lighter graphics](img/frametimes-metro-2033-light.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 6 | 36.7 | 6.9 | 4.1 | 18.9 | 92.6 | 128.0 | 250 | 25.5% | 12.4% |
| UnhobbleX on, 4 threads | 3 | 71.6 | 13.2 | 7.7 | 9.6 | 39.0 | 64.7 | 175 | 6.8% | 3.2% |
| UnhobbleX on, 8 threads | 6 | 72.0 | 14.8 | 9.1 | 10.3 | 37.0 | 58.6 | 158 | 6.4% | 2.4% |

- **UnhobbleX on, 4 threads** vs UnhobbleX off: average FPS +95%, 1% low +91%
- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS +96%, 1% low +114%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, run1 | 45.6 | 7.0 | 4.1 | 127.8 | 2728 |
| UnhobbleX off, run2 | 35.8 | 7.2 | 4.1 | 122.3 | 2141 |
| UnhobbleX off, run3 | 42.5 | 7.1 | 4.1 | 123.8 | 2543 |
| UnhobbleX off, run4 | 31.0 | 6.8 | 4.1 | 128.2 | 1855 |
| UnhobbleX off, run5 | 35.1 | 6.7 | 4.1 | 130.7 | 2100 |
| UnhobbleX off, run6 | 37.6 | 6.6 | 4.0 | 134.6 | 2254 |
| UnhobbleX on, 4 threads, run1 | 74.6 | 13.5 | 7.8 | 64.4 | 4466 |
| UnhobbleX on, 4 threads, run2 | 71.6 | 13.2 | 7.2 | 64.7 | 4291 |
| UnhobbleX on, 4 threads, run3 | 71.1 | 12.9 | 7.7 | 68.5 | 4259 |
| UnhobbleX on, 8 threads, run1 | 72.6 | 15.0 | 9.0 | 57.5 | 4343 |
| UnhobbleX on, 8 threads, run2 | 73.3 | 15.0 | 8.8 | 58.2 | 4388 |
| UnhobbleX on, 8 threads, run3 | 71.4 | 14.6 | 9.1 | 61.1 | 4274 |
| UnhobbleX on, 8 threads, run4 | 74.0 | 15.0 | 9.4 | 57.1 | 4427 |
| UnhobbleX on, 8 threads, run5 | 68.6 | 14.2 | 9.2 | 61.1 | 4108 |
| UnhobbleX on, 8 threads, run6 | 70.7 | 14.6 | 8.6 | 59.0 | 4236 |

## Metro 2033, frontline benchmark, Medium and MSAA 4x

Advanced PhysX on, 1024x768, Medium, MSAA 4x. Partly GPU-bound, so the gain is smaller.

![Metro 2033, frontline benchmark, Medium and MSAA 4x](img/frametimes-metro-2033.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 3 | 21.7 | 6.5 | 4.0 | 33.4 | 118.5 | 132.4 | 249 | 46.4% | 20.3% |
| UnhobbleX on, 8 threads | 3 | 26.6 | 11.4 | 6.4 | 33.4 | 62.8 | 74.2 | 156 | 37.0% | 11.4% |

- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS +23%, 1% low +76%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, run1 | 21.7 | 6.5 | 3.8 | 125.9 | 1294 |
| UnhobbleX off, run2 | 21.9 | 6.3 | 4.0 | 132.9 | 1311 |
| UnhobbleX off, run3 | 21.6 | 6.5 | 4.3 | 132.4 | 1290 |
| UnhobbleX on, 8 threads, run1 | 27.3 | 11.6 | 7.1 | 73.5 | 1630 |
| UnhobbleX on, 8 threads, run2 | 26.6 | 10.7 | 6.3 | 75.0 | 1593 |
| UnhobbleX on, 8 threads, run3 | 26.4 | 11.4 | 6.4 | 74.2 | 1577 |

## Borderlands 2, built-in benchmark

PhysX Effects High, frame limit off, `Benchmark -benchmark -seconds=85`, frame times from MangoHud. Raw files and the method: [bench/bl2-builtin](bench/bl2-builtin). Loader from villevu/UnhobbleX PR #3, 8 threads. Computed straight from the CSVs, so a cell can differ by about 0.2 FPS from the rounded summary in [BENCHMARKS.md](BENCHMARKS.md).

| In-game Framerate | Config | Run | Avg FPS | 1% low |
| --- | --- | --- | --- | --- |
| Smoothed 22-62 | original PhysX | 1 | 39.8 | 13.3 |
| Smoothed 22-62 | original PhysX | 2 | 40.4 | 16.0 |
| Smoothed 22-62 | UnhobbleX | 1 | 61.3 | 22.9 |
| Smoothed 22-62 | UnhobbleX | 2 | 61.3 | 24.3 |
| Capped 120 | original PhysX | 2 (run 1 dropped) | 48.8 | 16.1 |
| Capped 120 | UnhobbleX | 1 | 80.6 | 31.7 |
| Capped 120 | UnhobbleX | 2 | 81.2 | 32.0 |
| Unlimited | original PhysX | 1 | 48.9 | 14.8 |
| Unlimited | original PhysX | 2 | 47.6 | 15.7 |
| Unlimited | UnhobbleX | 1 | 81.5 | 30.2 |
| Unlimited | UnhobbleX | 2 | 82.8 | 29.6 |

## Borderlands 2, scripted fight near Sanctuary

PhysX High, frame limit off. Not CPU-bound: the CPU is mostly idle and FPS sits at the screen's 60.

![Borderlands 2, scripted fight near Sanctuary](img/frametimes-borderlands2.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 3 | 62.0 | 48.7 | 30.2 | 16.1 | 17.0 | 17.7 | 46 | 0.0% | 0.0% |
| UnhobbleX on, 8 threads | 3 | 62.0 | 51.7 | 29.3 | 16.1 | 17.1 | 17.8 | 49 | 0.0% | 0.0% |

- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS -0%, 1% low +6%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, b_off1 | 62.0 | 48.7 | 30.2 | 19.3 | 2614 |
| UnhobbleX off, b_off2 | 61.9 | 47.0 | 17.1 | 17.7 | 2636 |
| UnhobbleX off, b_off3 | 62.0 | 51.9 | 30.5 | 17.7 | 2641 |
| UnhobbleX on, 8 threads, b_on1 | 61.9 | 44.5 | 17.4 | 19.3 | 2620 |
| UnhobbleX on, 8 threads, b_on2 | 62.0 | 51.7 | 29.3 | 17.7 | 2612 |
| UnhobbleX on, 8 threads, b_on3 | 62.0 | 51.8 | 29.8 | 17.8 | 2619 |

## Mafia II, built-in benchmark

APEX PhysX High, VSync off, frame limit off. Release = UnhobbleX 0.0.1 loader; PR = villevu/UnhobbleX PR #3 at 7b83da0.

![Mafia II, built-in benchmark](img/frametimes-mafia-2.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 2 | 17.4 | 7.4 | 6.9 | 53.8 | 119.1 | 132.3 | 144 | 75.8% | 57.7% |
| UnhobbleX on, 8 threads | 2 | 27.5 | 13.0 | 10.7 | 37.4 | 62.0 | 71.1 | 96 | 63.7% | 17.6% |
| PR loader, 8 threads | 2 | 30.0 | 13.7 | 11.3 | 35.0 | 56.7 | 66.5 | 94 | 55.5% | 11.9% |

- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS +58%, 1% low +76%
- **PR loader, 8 threads** vs UnhobbleX off: average FPS +73%, 1% low +85%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, bm_off1 | 16.7 | 7.5 | 7.0 | 130.9 | 1710 |
| UnhobbleX off, bm_off2 | 18.0 | 7.3 | 6.9 | 133.7 | 1811 |
| UnhobbleX on, 8 threads, bm_release1 | 27.6 | 12.9 | 10.3 | 72.3 | 2803 |
| UnhobbleX on, 8 threads, bm_release2 | 27.3 | 13.2 | 11.1 | 69.9 | 2769 |
| PR loader, 8 threads, bm_pr1 | 29.9 | 13.9 | 12.0 | 66.8 | 3035 |
| PR loader, 8 threads, bm_pr2 | 30.1 | 13.5 | 10.5 | 66.3 | 3050 |

