---
name: test-hygiene
description: Keep tests real (adapted from DeckyHub's test-hygiene skill). Use when adding, trimming or reviewing tests in tests/.
---
- A test must be able to fail: break the code, see it go red, restore it.
- Do not assert on a mock's own return value or copy the code's text into the expectation.
- Test behaviour in `tests/test_backend.py` against a temp HOME; stub only `7z`, the network and running-game detection.
- One case per bug fix; delete a test that duplicates another instead of keeping both.
- A UI-only change has no test: say "built, not seen on a Deck" in the notes.
