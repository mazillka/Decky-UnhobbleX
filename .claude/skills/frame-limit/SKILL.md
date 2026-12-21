---
name: frame-limit
description: Always turn the Steam Deck frame limit off before any FPS test or benchmark. Use before benchmark, deck-test, add-game or any run that records frametimes.
---
A frame limit (Quick Access, Performance, Framerate Limit, per game or global) caps FPS and makes on/off runs look identical: a Mafia II comparison at 30.0 vs 30.1 FPS was wasted this way.

1. Ask the user to set **Framerate Limit: Off** for the game (the per-game profile), and VSync off if the game has it. There is no reliable remote way to set it. The game can also have its own limit: check its video options (Borderlands 2 defaults to "Smoothed 22-62" and caps near 62 even with the Deck limit off); see the `game-test` skill.
2. Before the first run, check the CSV: an average within 0.5 of 30, 40, 45 or 60 with a flat minimum means a limit is still on. Stop and ask.
3. Record the limit state with the results (`docs/BENCHMARKS.md`: "frame limit: off").
4. Never compare runs taken with different limits; redo them all.
