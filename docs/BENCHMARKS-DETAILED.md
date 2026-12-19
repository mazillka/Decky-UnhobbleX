# Detailed benchmarks

Every number here is computed from the raw per-frame files in [docs/bench](bench) by `scripts/bench_report.py`. Steam Deck, frame limit off (see notes per game), game's own benchmark where it has one. Summary and conclusions are in [BENCHMARKS.md](BENCHMARKS.md).

**How to read it.** *1% low* and *0.1% low* are the FPS of the slowest 1% and 0.1% of frames: they describe stutter, which is what Advanced PhysX scenes hurt most. *p95* and *p99* are frame times (ms) that 95% and 99% of frames beat. *>33 ms* and *>50 ms* are the share of frames slower than 30 and 20 FPS. The chart pools all runs of a config; a line that is lower on the right is smoother.

## Metro: Last Light, benchmark scene

Advanced PhysX on, game's own benchmark. The PhysX-off row is capped at 30 FPS (a frame limit was on), so it is shown for context only.

![Metro: Last Light, benchmark scene](img/frametimes-metro-ll.svg)

| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UnhobbleX off | 3 | 19.0 | 3.2 | 2.9 | 33.4 | 247.8 | 288.1 | 349 | 52.0% | 9.3% |
| UnhobbleX on, 8 threads | 3 | 21.9 | 6.6 | 5.6 | 33.5 | 113.7 | 136.6 | 185 | 55.5% | 18.9% |
| UnhobbleX on, 12 threads | 3 | 22.0 | 6.7 | 5.3 | 33.5 | 108.2 | 133.1 | 192 | 55.4% | 19.3% |
| PhysX off (capped at 30) | 3 | 30.0 | 27.6 | 25.2 | 33.3 | 34.6 | 35.3 | 49 | 46.9% | 0.0% |

- **UnhobbleX on, 8 threads** vs UnhobbleX off: average FPS +15%, 1% low +109%
- **UnhobbleX on, 12 threads** vs UnhobbleX off: average FPS +16%, 1% low +111%

Median of the runs of each config. Per run:

| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |
| --- | --- | --- | --- | --- | --- |
| UnhobbleX off, run1 | 19.0 | 3.1 | 2.9 | 286.6 | 3249 |
| UnhobbleX off, run2 | 18.9 | 3.2 | 2.9 | 288.1 | 3232 |
| UnhobbleX off, run3 | 19.0 | 3.3 | 3.1 | 288.3 | 3254 |
| UnhobbleX on, 8 threads, run1 | 22.1 | 6.8 | 5.6 | 133.1 | 3786 |
| UnhobbleX on, 8 threads, run2 | 21.9 | 6.5 | 5.4 | 136.6 | 3739 |
| UnhobbleX on, 8 threads, run3 | 21.8 | 6.6 | 5.7 | 138.7 | 3735 |
| UnhobbleX on, 12 threads, run1 | 21.9 | 6.7 | 5.6 | 137.4 | 3744 |
| UnhobbleX on, 12 threads, run2 | 22.0 | 6.7 | 5.3 | 133.1 | 3772 |
| UnhobbleX on, 12 threads, run3 | 22.0 | 6.4 | 5.2 | 132.9 | 3764 |
| PhysX off (capped at 30), run1 | 30.0 | 27.8 | 25.3 | 35.1 | 5134 |
| PhysX off (capped at 30), run2 | 30.0 | 27.6 | 25.2 | 35.4 | 5134 |
| PhysX off (capped at 30), run3 | 30.0 | 27.5 | 23.7 | 35.3 | 5134 |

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

