---
name: readable-code
description: Code a reviewer understands in one read (adapted from DeckyHub's readable-code skill). Use when writing or changing `main.py` or `src/index.tsx`.
---
- Short functions with one job; the name says it (`_pin`, `_status`, `_level`).
- Early returns over nesting; return `{ok, error}` dicts the UI already handles.
- Comment only the why (Proton, Decky quirks), in one line.
- Match surrounding style; no new abstraction for one caller.
- Keep error handling and validation when moving code; never swallow an error silently.
