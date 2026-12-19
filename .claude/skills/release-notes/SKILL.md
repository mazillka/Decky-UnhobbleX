---
name: release-notes
description: Write the notes for a Decky-UnhobbleX release in plain words. Use when cutting, rewriting or checking a release's notes (adapted from the DeckyHub release-notes skill).
---
The release workflow publishes the matching `CHANGELOG.md` section as the release body, so write the section as the notes.
- Write for the person deciding whether to update: what they see or can do now. No file or function names, commit hashes or "What's Changed" lists.
- Start with a `>` quote of one or two sentences: what this release is about.
- Groups with emoji headings, empty ones left out: `## 🆕 New`, `## ✨ Changed`, `## 🛠 Fixed`, `## 🧑‍🔧 Try it on your device`.
- Fixed items say *Before:* and *Now:*; lead each item with a short bold phrase.
- Say exactly what was tested: "checked on a Steam Deck", "only in automated tests", "not tried on a device". Never promise future testing.
- Say what it depends on (for example: needs `7z`, which SteamOS has).
- Plain Markdown only: no tables or task checkboxes.
