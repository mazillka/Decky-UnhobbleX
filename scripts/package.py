"""Build the Decky install zip: python3 scripts/package.py  (run `pnpm build` first). -> out/decky-UnhobbleX.zip"""
import json, zipfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
if not (root / "dist/index.js").exists():
    raise SystemExit("dist/index.js missing: run `pnpm build` first")
name = json.loads((root / "plugin.json").read_text())["name"]
out = root / "out"
out.mkdir(exist_ok=True)
zp = out / "decky-UnhobbleX.zip"
files = ["main.py", "plugin.json", "package.json", "LICENSE", "README.md", "dist/index.js"]
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(root / f, f"{name}/{f}")
print(zp)
