# Detailed benchmarks

![Metro: Last Light](img/promo-metro-ll.png)

![Metro 2033](img/promo-metro-2033.png)

Every number here is computed from the raw per-frame files in [docs/bench](bench) by `scripts/bench_report.py`. Steam Deck, frame limit off (see notes per game), game's own benchmark where it has one. Summary and conclusions are in [BENCHMARKS.md](BENCHMARKS.md).

**How to read it.** *1% low* and *0.1% low* are the FPS of the slowest 1% and 0.1% of frames: they describe stutter, which is what Advanced PhysX scenes hurt most. *p95* and *p99* are frame times (ms) that 95% and 99% of frames beat. *>33 ms* and *>50 ms* are the share of frames slower than 30 and 20 FPS. The chart pools all runs of a config; a line that is lower on the right is smoother.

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

## Metro 2033, frontline benchmark

Advanced PhysX on, 1024x768, Medium, MSAA 4x.

![Metro 2033, frontline benchmark](img/frametimes-metro-2033.svg)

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

## Mafia II, Town Hall shootout

APEX PhysX High, frame limit off. Not CPU-bound: both sit at the 60 FPS screen cap.

![Mafia II, Town Hall shootout](img/frametimes-mafia-2.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 2 | 60.0 | 50.6 | 41.3 | 16.7 | 17.5 | 18.8 | 29 | 0.0% | 0.0% |
| UnhobbleX on, 8 threads | 2 | 60.0 | 44.3 | 34.9 | 16.7 | 19.7 | 21.2 | 35 | 0.0% | 0.0% |

- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS -0%, 1% low -12%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, nl_off1 | 60.0 | 50.2 | 40.3 | 18.9 | 3335 |
| UnhobbleX off, nl_off2 | 60.0 | 50.9 | 42.4 | 18.8 | 3327 |
| UnhobbleX on, 8 threads, nl_on1 | 60.0 | 44.5 | 34.1 | 20.9 | 3363 |
| UnhobbleX on, 8 threads, nl_on2 | 60.0 | 44.1 | 35.8 | 21.5 | 3344 |

