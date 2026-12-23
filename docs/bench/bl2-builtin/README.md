Borderlands 2 built-in benchmark, Steam Deck LCD, PhysX Effects High, frame limit off. Frame times recorded with MangoHud (columns trimmed to fps, frametime in ms, elapsed ns).

Prefix: `bm_` = in-game Framerate "Smoothed 22-62", `c120_` = "Capped 120", `ul_` = "Unlimited". `orig` = original PhysX, `ux` = UnhobbleX (loader from villevu/UnhobbleX PR #3, 8 threads).
Each run: skip the loading stalls (the last frame over 1 s within the first 50 s), then average = frames / seconds, 1% low = mean of the slowest 1% of frames.
Not included: failed recordings (empty files) and the first Capped 120 Original run.

`d1222_*` (22 December 2026): "Unlimited" runs of `orig` (original PhysX), `rel` (release 0.0.1) and `pr` (PR #3 build `7b83da0`). Raw MangoHud files, columns not trimmed. Each run is compared over the same 53 s window after the last loading stall.
