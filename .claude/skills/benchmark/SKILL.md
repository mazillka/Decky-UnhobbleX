---
name: benchmark
description: Benchmark a game with and without UnhobbleX on the Deck and publish the numbers. Use when asked to measure or add benchmark results.
---
**First: follow the `frame-limit` skill (frame limit must be off).**

Rules that kept the numbers honest (see docs/BENCHMARKS.md):
1. Prefer the game's own benchmark (Metro games ship one); run 3x per config and report the median, plus 1% and 0.1% lows via `python scripts/bench.py a.csv b.csv`.
2. Same scene, same settings, AC power; only toggle UnhobbleX between configs. Confirm the loader attached (`physx_loader.log`: `ENABLED, N threads`).
3. Include a PhysX-off reference when the game allows it, and say when a scene is not CPU-bound (a quiet Borderlands 2 fight showed no gain).
4. After adding CSVs run `python scripts/bench_report.py` (rebuilds docs/BENCHMARKS-DETAILED.md and its charts) and `python scripts/bench_promo.py` (promo cards, PNG + SVG; keep their look: dark card, gray baseline vs blue UnhobbleX, direct labels, honest axes from zero). Raw CSVs go to `docs/bench/<game>/<config>/runN.csv`; update BENCHMARKS.md and the README table.
5. Restore the Deck afterwards: launch options cleared, loaders restored, saves/ini backed up before and put back.
