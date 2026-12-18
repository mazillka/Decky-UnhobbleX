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
        found += [p for p in (lib / "steamapps/common").glob("Proton*/proton")]
    # The prefix remembers the Proton that made it ("11.0-100"); an older Proton must not touch it.
    f = _find(appid)
    ver = f[1] / f"steamapps/compatdata/{appid}/version" if f else None
    if ver and ver.exists():
        want = ver.read_text().strip().split("-")[0]
        for p in found:
            if re.search(r"Proton (Hotfix|%s)\b" % re.escape(want), p.parent.name) and "Experimental" not in p.parent.name:
                return p
    # shortcut: no mapping and no prefix version: newest numbered Proton.
    def key(p):
        m = re.search(r"Proton (\d+)\.(\d+)", p.parent.name)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    return max(found, key=key) if found else None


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
            assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
            win = next(n for n in assets if n.lower().endswith("-windows.zip"))
            for n in (win, "SHA256SUMS.txt"):
                if not assets[n].startswith("https://github.com/villevu/UnhobbleX/"):
                    return {"ok": False, "msg": "Unexpected download URL"}
            shutil.rmtree(TOOL_DIR, ignore_errors=True)
            TOOL_DIR.mkdir(parents=True)
            zp = TOOL_DIR / "release.zip"
            urllib.request.urlretrieve(assets[win], zp)
            with urllib.request.urlopen(assets["SHA256SUMS.txt"], timeout=30) as r:
                sums = r.read().decode()
            want = next((l.split()[0].lower() for l in sums.splitlines() if l.strip().endswith(win)), None)
            if want != hashlib.sha256(zp.read_bytes()).hexdigest():
                shutil.rmtree(TOOL_DIR, ignore_errors=True)
                return {"ok": False, "msg": "Checksum mismatch, download discarded"}
            with zipfile.ZipFile(zp) as z:
                z.extractall(TOOL_DIR)  # zipfile strips absolute/.. members
            zp.unlink()
            if not _tool_exe():
                return {"ok": False, "msg": f"{EXE} not found in the release"}
            return {"ok": True, "msg": f"Installed {rel.get('tag_name', '')} (checksum verified)"}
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
                   DISPLAY=os.environ.get("DISPLAY") or ":0",  # Decky's backend has none; :0 is Steam's / the desktop X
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
