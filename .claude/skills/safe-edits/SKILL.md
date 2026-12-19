---
name: safe-edits
description: Avoid editing mistakes before bulk-editing files with a script, committing or pushing (adapted from DeckyHub's safe-edits skill).
---
- **Line endings.** On Windows files may be CRLF while a script's search text is LF, so `str.replace` silently does nothing. Read with `newline=''`, assert the old text is found, write back with `newline=''`. Edit scripts here always `assert a in s`.
- **Check before you commit.** `git branch --show-current`, `git status --short`, `git diff --stat`: only the lines you meant.
- **Pushes.** Only to this repo (`mazillka/Decky-UnhobbleX`). Tags `v*` publish a release, so tag only after `python -m pytest -q tests` and `pnpm build` pass.
- **Deck files.** Delete only exact paths you created (`/tmp/uxt/...`); never glob-delete in game folders. Back up a game's ini or saves before a test and put them back.
- **Data files.** After editing JSON, check it parses and has no duplicated keys (`json.loads` keeps the last one silently).
