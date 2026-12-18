import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path

import decky

RELEASES_API = "https://api.github.com/repos/villevu/UnhobbleX/releases/latest"
HOME = Path(decky.DECKY_USER_HOME)
STEAM = HOME / ".local/share/Steam"
# Outside the plugin dir so Decky updates don't wipe the download.
TOOL_DIR = HOME / ".local/share/decky-unhobblex"
EXE = "UnhobbleX.exe"

# appid -> (name, loader folder relative to the install dir). From UnhobbleX tools/UnhobbleX/Games.cs.
GAMES = {
    49520: ("Borderlands 2", "Binaries/Win32"),
    43110: ("Metro 2033", ""),
    43160: ("Metro: Last Light", ""),
    50130: ("Mafia II", "pc"),
    50280: ("Mafia II Public Demo", "pc"),
    35140: ("Batman: Arkham Asylum GOTY", "Binaries"),
    200260: ("Batman: Arkham City GOTY", "Binaries/Win32"),
    17410: ("Mirror's Edge (experimental)", "Binaries"),
}
ORIG = "PhysXLoader.dll.orig"
ADDED = "PhysXLoader.dll.fixphysx-added"  # UnhobbleX marker: the game had no local loader


def _libraries():
    libs = [STEAM]
    vdf = STEAM / "steamapps/libraryfolders.vdf"
    if vdf.exists():
        libs += [Path(p) for p in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore"))]
    return list(dict.fromkeys(libs))


def _find(appid):
    """-> (loader_dir, library) or None."""
    for lib in _libraries():
        acf = lib / f"steamapps/appmanifest_{appid}.acf"
        if acf.exists():
            m = re.search(r'"installdir"\s+"([^"]+)"', acf.read_text(errors="ignore"))
            if m:
                return lib / "steamapps/common" / m.group(1) / GAMES[appid][1], lib
    return None


def _proton(appid):
    cfg = STEAM / "config/config.vdf"
    name = None
    if cfg.exists():
        m = re.search(r'"%d"\s*\{\s*"name"\s+"([^"]+)"' % appid, cfg.read_text(errors="ignore"))
        name = m.group(1) if m else None
    if name:
        p = STEAM / "compatibilitytools.d" / name / "proton"
        if p.exists():
            return p
    found = []
    for lib in _libraries():
        found += sorted((lib / "steamapps/common").glob("Proton*/proton"))
    # shortcut: ignores the user's Steam-bundled Proton mapping (e.g. "proton_9"); picks the last by name.
    return found[-1] if found else None


def _tool_exe():
    hits = list(TOOL_DIR.rglob(EXE))
    return hits[0] if hits else None


class Plugin:
    async def scan(self):
        games = []
        for appid, (name, _) in GAMES.items():
            f = _find(appid)
            if not f:
                continue
            d = f[0]
            games.append({
                "appid": appid,
                "name": name,
                "setup": (d / ORIG).exists() or (d / ADDED).exists(),
                "prefix": (f[1] / f"steamapps/compatdata/{appid}").exists(),
            })
        return {"games": games, "tool": _tool_exe() is not None}

    async def install_tool(self):
        return await asyncio.to_thread(self._install_tool)

    def _install_tool(self):
        try:
            with urllib.request.urlopen(RELEASES_API, timeout=30) as r:
                rel = json.load(r)
            asset = next(a for a in rel["assets"] if a["name"].lower().endswith(".zip"))
            url = asset["browser_download_url"]
            if not url.startswith("https://github.com/villevu/UnhobbleX/"):
                return {"ok": False, "msg": "Unexpected download URL"}
            shutil.rmtree(TOOL_DIR, ignore_errors=True)
            TOOL_DIR.mkdir(parents=True)
            zp = TOOL_DIR / "release.zip"
            urllib.request.urlretrieve(url, zp)
            with zipfile.ZipFile(zp) as z:
                z.extractall(TOOL_DIR)  # zipfile strips absolute/.. members
            zp.unlink()
            exe = _tool_exe()
            if not exe:
                return {"ok": False, "msg": f"{EXE} not found in the release"}
            sums = next(TOOL_DIR.rglob("SHA256SUMS.txt"), None)
            checked = 0
            if sums:
                for line in sums.read_text().splitlines():
                    parts = line.split(None, 1)
                    if len(parts) == 2:
                        f = sums.parent / parts[1].strip().lstrip("*")
                        if f.is_file():
                            if hashlib.sha256(f.read_bytes()).hexdigest() != parts[0].lower():
                                shutil.rmtree(TOOL_DIR, ignore_errors=True)
                                return {"ok": False, "msg": f"Checksum mismatch: {f.name}"}
                            checked += 1
            return {"ok": True, "msg": f"Installed {rel.get('tag_name', '')} ({checked} files verified)"}
        except Exception as e:
            decky.logger.exception("install_tool")
            return {"ok": False, "msg": str(e)}

    async def open_panel(self, appid: int):
        exe, proton, f = _tool_exe(), _proton(appid), _find(appid)
        if not exe:
            return {"ok": False, "msg": "Install UnhobbleX first"}
        if not proton or not f:
            return {"ok": False, "msg": "Proton or game not found"}
        prefix = f[1] / f"steamapps/compatdata/{appid}"
        if not prefix.exists():
            return {"ok": False, "msg": "Run the game once with Proton first (no prefix yet)"}
        env = dict(os.environ,
                   STEAM_COMPAT_DATA_PATH=str(prefix),
                   STEAM_COMPAT_CLIENT_INSTALL_PATH=str(STEAM),
                   STEAM_COMPAT_APP_ID=str(appid),
                   SteamAppId=str(appid))
        subprocess.Popen([str(proton), "run", str(exe)], cwd=exe.parent, env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return {"ok": True, "msg": "Panel started. In Game Mode it may be hidden: use Desktop Mode."}

    async def restore(self, appid: int):
        """Undo the loader swap natively (no Wine). Same logic as UnhobbleX's Remove for the loader file."""
        f = _find(appid)
        if not f:
            return {"ok": False, "msg": "Game not found"}
        d = f[0]
        loader, orig, added = d / "PhysXLoader.dll", d / ORIG, d / ADDED
        if orig.exists():
            shutil.copyfile(orig, loader)
        elif added.exists():
            loader.unlink(missing_ok=True)
            added.unlink()
        else:
            return {"ok": False, "msg": "Nothing to restore"}
        return {"ok": True, "msg": "Original loader restored. Use the panel's Remove to clean up the rest."}
