import asyncio
import hashlib
import json
import os
import re
import shutil
import ssl
import struct
import subprocess
import tempfile
import time
import urllib.request
import zipfile
import zlib
from pathlib import Path

import decky

PLUGIN_API = "https://api.github.com/repos/mazillka/Decky-UnhobbleX/releases/latest"
RELEASES_API = "https://api.github.com/repos/villevu/UnhobbleX/releases/latest"
HOME = Path(decky.DECKY_USER_HOME)
STEAM = HOME / ".local/share/Steam"
# Outside the plugin dir so Decky updates don't wipe the download.
TOOL_DIR = HOME / ".local/share/decky-unhobblex"
EXE = "UnhobbleX.exe"
ORIG = "PhysXLoader.dll.orig"
ADDED = "PhysXLoader.dll.fixphysx-added"  # UnhobbleX marker: the game had no local loader
MARKER = b"physx_loader attach"  # text every build of UnhobbleX's loader contains
EXTRA_FILES = ["physx_par.txt", "par_enhanced.txt", "physx_processor.txt", "physx_loader.log", "unhobblex_working.txt"]

# Mirrors UnhobbleX tools/UnhobbleX/Games.cs. `sub`: folder holding PhysXLoader.dll.
# `core`: (size, crc32) of the game's own PhysXCore.dll that UnhobbleX verifies. `bundled`: the game has no core of its
# own, so UnhobbleX unpacks the one from the PhysX installer that came with the game (path, exe size, where the MSI sits
# in the exe, runtime version, core identity) into UnhobbleX_PhysX/v<ver>. Both kinds are handled natively here (same
# steps as UnhobbleX's Install/Remove). The rest need the official panel.
GAMES = {
    49520: dict(name="Borderlands 2", sub="Binaries/Win32", exe="Borderlands2.exe", core=(4318208, 0x986310DD),
                ini="Documents/My Games/Borderlands 2/WillowGame/Config/WillowEngine.ini",  # PhysXLevel 0 off .. 3 high
                hint="In game: Video > PhysX Effects: Medium or High"),
    43160: dict(name="Metro: Last Light", sub="", exe="MetroLL.exe", core=(3421504, 0x31808860), threads=12,
                needs=["cudart32_41_22.dll"], hint="Original game only (not Redux)", plus=True),
    200260: dict(name="Batman: Arkham City GOTY", sub="Binaries/Win32", exe="BatmanAC.exe", core=(3569000, 0x0048B81F),
                 hint="In game: PhysX set to Normal or High"),
    43110: dict(name="Metro 2033", sub="", exe="metro2033.exe", hint="In game: Options > Advanced PhysX: on",
                bundled=dict(path="install/PhysX_10.02.22_9.10.0222_SystemSoftware.exe", size=34304352,
                             msi=(6152915, 27258376), ver="2.8.3", core=(3650912, 0x2A41ECCE))),
    50130: dict(name="Mafia II", sub="pc", exe="mafia2.exe", hint="In game: Options > Display > APEX PhysX: Medium or High",
                bundled=dict(path="../3rd/PhysX_9.10.0513_SystemSoftware.msi", size=26978304, ver="2.8.3",
                             core=(3032416, 0xB25965F1))),
    50280: dict(name="Mafia II Public Demo", sub="pc", exe="mafia2.exe", hint="In game: Options > Display > APEX PhysX: Medium or High",
                bundled=dict(path="../3rd/PhysX_9.10.0513_SystemSoftware.msi", size=26978304, ver="2.8.3",
                             core=(3032416, 0xB25965F1))),
    35140: dict(name="Batman: Arkham Asylum GOTY", sub="Binaries", exe="ShippingPC-BmGame.exe",
                hint="In game: Options > Graphics > PhysX: Normal or High",
                bundled=dict(path="../redist/PhysX_9.08.14_9.09.0814_SystemSoftware.exe", size=41212184,
                             msi=(6153046, 34131976), ver="2.8.1", core=(4543768, 0xAB09441A))),
}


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
                return lib / "steamapps/common" / m.group(1) / GAMES[appid]["sub"], lib
    return None


def _prefix(appid):
    """Steam keeps the prefix in its main library even for games installed on an SD card, so look everywhere."""
    for lib in _libraries():
        p = lib / f"steamapps/compatdata/{appid}"
        if p.exists():
            return p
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
        found += list((lib / "steamapps/common").glob("Proton*/proton"))
    # The prefix remembers the Proton that made it ("11.0-100"); an older Proton must not touch it.
    pre = _prefix(appid)
    ver = pre / "version" if pre else None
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


_LATEST = {}  # newest UnhobbleX tag seen on GitHub, filled by check_update


def _tool_version():
    try:
        return (TOOL_DIR / "version.txt").read_text().strip()
    except OSError:
        return _tool_exe().parent.name.replace("UnhobbleX-", "")


def _our_loader():
    hits = list(TOOL_DIR.rglob("loader/PhysXLoader.dll"))
    return hits[0] if hits else None


def _crc(path):
    return zlib.crc32(path.read_bytes()) & 0xFFFFFFFF


_CRC = {}


def _crc_cached(path):
    """_crc for the game's own core: scan runs every few seconds and the file is several MB on an SD card."""
    st = path.stat()
    k = (str(path), st.st_size, st.st_mtime_ns)
    if k not in _CRC:
        _CRC[k] = _crc(path)
    return _CRC[k]


def _ssl_context():
    """Decky's bundled Python looks for CA certificates in a Debian path SteamOS lacks, so every fetch fails with
    CERTIFICATE_VERIFY_FAILED. If the default context trusts nobody, load SteamOS's bundle; verification stays on."""
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for p in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
            try:
                ctx.load_verify_locations(cafile=p)
                break
            except (OSError, ssl.SSLError):
                pass
    return ctx


def _open(url, timeout=30):
    return urllib.request.urlopen(url, timeout=timeout, context=_ssl_context())


def _fetch(url, dest, timeout=60):
    """Download with a timeout (urlretrieve has none and can hang the backend thread)."""
    with _open(url, timeout=timeout) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)


def _is_ours(path):
    try:
        return MARKER in path.read_bytes()
    except OSError:
        return False


# Loader control block (UnhobbleX PR #3 loader only; older loaders never create it). Layout: loader/par_ctl.h v4.
CTL_DIR, CTL_MAGIC, CTL_VERSION, CTL_HEARTBEAT, CTL_THREADS = Path("/dev/shm/UnhobbleX"), 0x43505850, 4, 0x14, 0x1C


def _live_block():
    """Path of a running game's control block (magic/version match, heartbeat moving), else None."""
    def beat(p):
        with open(p, "rb") as f:
            return struct.unpack_from("<I", f.read(0x18), CTL_HEARTBEAT)[0]
    for p in CTL_DIR.glob("PhysXParCtl_*"):
        try:
            with open(p, "rb") as f:
                if struct.unpack("<II", f.read(8)) != (CTL_MAGIC, CTL_VERSION):
                    continue
            b = beat(p)
            time.sleep(0.3)  # shortcut: a killed game leaves a stale file, so wait to see the heartbeat move; fine for one game at a time
            if beat(p) != b:
                return p
        except (OSError, struct.error):
            pass
    return None


def _running(exe):
    for p in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            if exe.lower().encode() in p.read_bytes().lower():
                return True
        except OSError:
            pass
    return False


def _default_threads(g):
    if g.get("threads"):
        return max(2, min(g["threads"], os.cpu_count() or g["threads"]))  # UnhobbleX: min(12, cores)
    return 12 if (os.cpu_count() or 0) >= 16 else 8


def _native(g):
    return bool(g.get("core") or g.get("bundled"))


def _pin(d, b):
    """Unpack the game's own PhysX core from its bundled installer into UnhobbleX_PhysX/v<ver>.
    Same as UnhobbleX's `msiexec /a`, which fails under Proton (error 1627), done with 7z (ships with SteamOS)."""
    if (d / "PhysXCore.dll").exists():  # the game carries its own core: that one wins, nothing to pin
        return
    dest = d / "UnhobbleX_PhysX" / ("v" + b["ver"])
    cur = dest / "PhysXCore.dll"
    if cur.exists() and (cur.stat().st_size, _crc(cur)) == tuple(b["core"]) and (dest / "PhysXCooking.dll").exists():
        return
    sz = shutil.which("7z") or shutil.which("7za")
    if not sz:
        raise RuntimeError("7z not found: needed to unpack the game's PhysX")
    src = d / b["path"]
    if not src.exists() or src.stat().st_size != b["size"]:
        raise RuntimeError("The game's PhysX installer is missing or not the expected one")
    with tempfile.TemporaryDirectory() as t:
        msi, x = Path(t) / "physx.msi", Path(t) / "x"
        with open(src, "rb") as i:
            if b.get("msi"):
                i.seek(b["msi"][0])
            msi.write_bytes(i.read(b["msi"][1]) if b.get("msi") else i.read())
        subprocess.run([sz, "x", "-y", f"-o{x}", str(msi)], check=True, timeout=180,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # 7z names files "<name>.<component guid>"; a core's cooking library shares its guid
        core = next((c for c in x.glob("PhysXCore.dll.*")
                     if (c.stat().st_size, _crc(c)) == tuple(b["core"])), None)
        if not core:
            raise RuntimeError("The installer does not hold the expected PhysX core")
        guid = core.name.split(".dll.", 1)[1]
        cook = next((x / f"{n}.dll.{guid}" for n in ("PhysXCooking", "NxCooking") if (x / f"{n}.dll.{guid}").exists()), None)
        if not cook:
            raise RuntimeError("The PhysX cooking library is missing from the installer")
        fresh = dest.with_name(dest.name + ".new")
        shutil.rmtree(fresh, ignore_errors=True)
        fresh.mkdir(parents=True)
        shutil.copyfile(core, fresh / "PhysXCore.dll")
        shutil.copyfile(cook, fresh / "PhysXCooking.dll")
        for c in x.iterdir():  # the CUDA runtime the core imports
            m = re.match(r"((?:physx)?cudart[^.]*\.dll)\.", c.name, re.I)
            if m and "64" not in m.group(1):
                shutil.copyfile(c, fresh / m.group(1))
        shutil.rmtree(dest, ignore_errors=True)
        os.replace(fresh, dest)


def _status(appid, d):
    """-> (state, detail). state: enabled | off | unsupported | broken | panel"""
    g = GAMES[appid]
    loader = d / "PhysXLoader.dll"
    b = g.get("bundled")
    if b:
        if loader.exists() and _is_ours(loader):
            return "enabled", "UnhobbleX is active"
        src = d / b["path"]
        if not src.exists() or src.stat().st_size != b["size"]:
            return "unsupported", "The game's PhysX installer is missing or changed: verify the game files in Steam"
        return "off", "Original PhysX"
    if not g.get("core"):
        active = (d / ORIG).exists() or (d / ADDED).exists()
        return "panel", "UnhobbleX set up" if active else "Not supported yet"
    core = d / "PhysXCore.dll"
    if not core.exists():
        return "broken", "PhysXCore.dll is missing: verify the game files in Steam"
    if core.stat().st_size != g["core"][0] or _crc_cached(core) != g["core"][1]:
        return "unsupported", "This game version has a PhysX build UnhobbleX doesn't know"
    for n in g.get("needs", []):
        if not (d / n).exists():
            return "broken", f"{n} is missing: verify the game files in Steam"
    if loader.exists() and _is_ours(loader):
        return "enabled", "UnhobbleX is active"
    return "off", "Original PhysX"


def _ini(appid):
    """The game's UE3 ini inside its Proton prefix, or None (no such setting / no prefix / not written yet)."""
    g, pre = GAMES[appid], _prefix(appid)
    if not g.get("ini") or not pre:
        return None
    p = pre / "pfx/drive_c/users/steamuser" / g["ini"]
    return p if p.exists() else None


_LEVEL = re.compile(r"^(PhysXLevel\s*=\s*)(\d+)", re.M)


def _level(appid):
    ini = _ini(appid)
    m = _LEVEL.search(ini.read_text(errors="ignore")) if ini else None
    return int(m.group(2)) if m else None


def _threads_of(d):
    try:
        return int((d / "physx_par.txt").read_text().strip())
    except (OSError, ValueError):
        return None


class Plugin:
    async def scan(self):
        return await asyncio.to_thread(self._scan)  # blocking file and /proc reads: keep them off Decky's event loop

    def _scan(self):
        games = []
        for appid, g in GAMES.items():
            f = _find(appid)
            if not f:
                continue
            d = f[0]
            state, detail = _status(appid, d)
            running = _running(g["exe"])
            games.append({
                "appid": appid, "name": g["name"], "state": state, "detail": detail,
                "native": _native(g), "hint": g.get("hint", ""),
                "threads": _threads_of(d) or _default_threads(g), "level": _level(appid),
                "prefix": _prefix(appid) is not None,
                "running": running,
                "live": bool(running and _live_block()),
                "plus": bool(g.get("plus")), "plus_on": (d / "par_enhanced.txt").exists(),
            })
        exe = _tool_exe()
        ver = _tool_version() if exe else ""
        update = bool(exe and _LATEST.get("tag") and _LATEST["tag"] != ver)
        return {"games": games, "tool": exe is not None, "version": ver, "update": update,
                "latest": _LATEST.get("tag", ""), "cpus": os.cpu_count() or 8}

    async def check_update(self):
        """Ask GitHub for the newest UnhobbleX release (the UI calls this once when it opens)."""
        try:
            def get():
                with _open(RELEASES_API, timeout=15) as r:
                    return json.load(r)["tag_name"].lstrip("v")
            _LATEST["tag"] = await asyncio.to_thread(get)
        except Exception:
            decky.logger.exception("check_update")
        return {"ok": True}

    async def plugin_update(self):
        """Newest release of this plugin: {version, latest, url, hash} (Decky installs it after the user confirms)."""
        def get():
            mine = json.loads((Path(decky.DECKY_PLUGIN_DIR) / "package.json").read_text())["version"]
            with _open(PLUGIN_API, timeout=15) as r:
                rel = json.load(r)
            assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
            url = assets["decky-UnhobbleX.zip"]
            if not url.lower().startswith("https://github.com/mazillka/decky-unhobblex/"):
                raise ValueError("unexpected URL")
            with _open(assets["SHA256SUMS.txt"], timeout=15) as r:
                sums = r.read().decode()
            h = next(l.split()[0] for l in sums.splitlines() if l.strip().endswith("decky-UnhobbleX.zip"))
            latest = rel["tag_name"].lstrip("v")
            out = {"version": mine, "latest": latest, "url": url, "hash": h}
            if latest != mine:
                # Decky's own download of a GitHub URL was seen to hang; it reads a local file:// ZIP fine and still checks the hash.
                zp = HOME / ".local/share/decky-unhobblex-plugin-update.zip"
                _fetch(url, zp)
                if hashlib.sha256(zp.read_bytes()).hexdigest() != h:
                    zp.unlink()
                    raise ValueError("checksum mismatch")
                out["url"] = zp.as_uri()
            return out
        try:
            return await asyncio.to_thread(get)
        except Exception:
            decky.logger.exception("plugin_update")
            return None

    # ---- download -------------------------------------------------------------------------
    async def install_tool(self):
        return await asyncio.to_thread(self._install_tool)

    def _install_tool(self):
        try:
            with _open(RELEASES_API, timeout=30) as r:
                rel = json.load(r)
            assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
            win = next(n for n in assets if n.lower().endswith("-windows.zip"))
            for n in (win, "SHA256SUMS.txt"):
                if not assets[n].startswith("https://github.com/villevu/UnhobbleX/"):
                    return {"ok": False, "msg": "Unexpected download URL"}
            new = TOOL_DIR.with_name(TOOL_DIR.name + ".new")  # build beside the old copy: a failed download must not delete it
            shutil.rmtree(new, ignore_errors=True)
            new.mkdir(parents=True)
            zp = new / "release.zip"
            _fetch(assets[win], zp)
            with _open(assets["SHA256SUMS.txt"], timeout=30) as r:
                sums = r.read().decode()
            want = next((l.split()[0].lower() for l in sums.splitlines() if l.strip().endswith(win)), None)
            if want != hashlib.sha256(zp.read_bytes()).hexdigest():
                shutil.rmtree(new, ignore_errors=True)
                return {"ok": False, "msg": "Checksum mismatch, download discarded"}
            with zipfile.ZipFile(zp) as z:
                z.extractall(new)  # zipfile strips absolute/.. members
            zp.unlink()
            if not any(new.rglob(EXE)) or not any(new.rglob("loader/PhysXLoader.dll")):
                shutil.rmtree(new, ignore_errors=True)
                return {"ok": False, "msg": "Unexpected release layout"}
            tag = rel.get("tag_name", "").lstrip("v")
            (new / "version.txt").write_text(tag)
            shutil.rmtree(TOOL_DIR, ignore_errors=True)
            os.replace(new, TOOL_DIR)
            _LATEST["tag"] = tag
            # games that already run UnhobbleX get the new loader too (threads stay as set)
            for appid in GAMES:
                f = _find(appid)
                if f and (f[0] / "PhysXLoader.dll").exists() and _is_ours(f[0] / "PhysXLoader.dll") and not _running(GAMES[appid]["exe"]):
                    shutil.copyfile(_our_loader(), f[0] / "PhysXLoader.dll")
            return {"ok": True, "msg": f"UnhobbleX {tag} installed (checksum verified)"}
        except Exception as e:
            decky.logger.exception("install_tool")
            return {"ok": False, "msg": str(e)}

    # ---- native enable / disable (same steps as UnhobbleX Install / Remove) -----------------
    async def enable(self, appid: int, threads: int = 0):
        g, f = GAMES.get(appid), _find(appid)
        if not g or not f or not _native(g):
            return {"ok": False, "msg": "Not supported natively"}
        d = f[0]
        state, detail = _status(appid, d)
        if state not in ("off", "enabled"):
            return {"ok": False, "msg": detail}
        if _running(g["exe"]):
            return {"ok": False, "msg": "Close the game first"}
        if not _our_loader():
            r = await self.install_tool()
            if not r["ok"]:
                return r
        try:
            if g.get("bundled"):  # first: nothing is touched if the unpack fails
                await asyncio.to_thread(_pin, d, g["bundled"])
            ours, loader, orig = _our_loader(), d / "PhysXLoader.dll", d / ORIG
            if state == "off" and not loader.exists():  # the game used the system loader: remember to delete ours on disable
                (d / ADDED).write_text("Original installation used the system loader; Remove deletes only UnhobbleX's local loader.")
            elif state == "off":
                if not orig.exists():
                    shutil.copyfile(loader, orig)
                elif orig.read_bytes() != loader.read_bytes():  # game was updated: keep what must come back
                    prev = d / (ORIG + ".previous")
                    if not prev.exists():
                        shutil.copyfile(orig, prev)
                    shutil.copyfile(loader, orig)
            tmp = d / "PhysXLoader.dll.new"
            shutil.copyfile(ours, tmp)
            os.replace(tmp, loader)
            n = max(1, min(32, int(threads or _threads_of(d) or _default_threads(g))))
            (d / "physx_par.txt").write_text(str(n))
            if _level(appid) == 0:  # PhysX effects off in game: UnhobbleX itself switches them to Medium here
                await self.set_level(appid, 2)
            return {"ok": True, "msg": f"UnhobbleX enabled ({n} threads)"}
        except (OSError, RuntimeError, subprocess.SubprocessError) as e:
            decky.logger.exception("enable")
            return {"ok": False, "msg": str(e)}

    async def disable(self, appid: int):
        g, f = GAMES.get(appid), _find(appid)
        if not g or not f:
            return {"ok": False, "msg": "Game not found"}
        d = f[0]
        if _running(g["exe"]):
            return {"ok": False, "msg": "Close the game first"}
        loader, orig, added = d / "PhysXLoader.dll", d / ORIG, d / ADDED
        try:
            if loader.exists() and _is_ours(loader):
                if orig.exists():
                    shutil.copyfile(orig, loader)
                elif added.exists():
                    loader.unlink()
                else:
                    return {"ok": False, "msg": "The saved original loader is gone: verify game files in Steam (that restores it), then switch this off again"}
            added.unlink(missing_ok=True)
            for n in EXTRA_FILES:
                (d / n).unlink(missing_ok=True)
            shutil.rmtree(d / "UnhobbleX_PhysX", ignore_errors=True)
            return {"ok": True, "msg": "Original PhysX restored"}
        except OSError as e:
            decky.logger.exception("disable")
            return {"ok": False, "msg": str(e)}

    async def set_threads(self, appid: int, threads: int):
        f = _find(appid)
        if not f:
            return {"ok": False, "msg": "Game not found"}
        d = f[0]
        if not _is_ours(d / "PhysXLoader.dll"):
            return {"ok": False, "msg": "Enable UnhobbleX first"}
        n = max(1, min(32, int(threads)))
        (d / "physx_par.txt").write_text(str(n))
        blk = _live_block() if _running(GAMES[appid]["exe"]) else None
        if blk:
            with open(blk, "r+b") as f:
                f.seek(CTL_THREADS)
                f.write(struct.pack("<I", n))
            return {"ok": True, "msg": f"{n} physics threads (applied now)"}
        return {"ok": True, "msg": f"{n} physics threads (applies at next game start)"}

    async def set_plus(self, appid: int, on: bool):
        """UnhobbleX+ (extra savings, e.g. settled-particle sleep in Last Light): the loader starts in it when par_enhanced.txt exists."""
        f = _find(appid)
        if not f or not GAMES[appid].get("plus"):
            return {"ok": False, "msg": "Not available for this game"}
        d = f[0]
        if not _is_ours(d / "PhysXLoader.dll"):
            return {"ok": False, "msg": "Enable UnhobbleX first"}
        if on:
            (d / "par_enhanced.txt").write_text("")
        else:
            (d / "par_enhanced.txt").unlink(missing_ok=True)
        return {"ok": True, "msg": "UnhobbleX+ " + ("on" if on else "off") + " (applies at next game start)"}

    async def set_level(self, appid: int, level: int):
        g, ini = GAMES.get(appid), _ini(appid) if appid in GAMES else None
        if not ini:
            return {"ok": False, "msg": "Start the game once so it writes its settings"}
        if _running(g["exe"]):
            return {"ok": False, "msg": "Close the game first"}
        try:
            text = ini.read_bytes().decode("utf-8", "surrogateescape")
            new = _LEVEL.sub(lambda m: m.group(1) + str(max(0, min(3, int(level)))), text, count=1)
            if new != text:
                ini.write_bytes(new.encode("utf-8", "surrogateescape"))
            return {"ok": True, "msg": "PhysX effects set"}
        except OSError as e:
            return {"ok": False, "msg": str(e)}

    # ---- official panel (for games that need runtime pinning) ----------------------------------
    async def open_panel(self, appid: int):
        exe, proton, f = _tool_exe(), _proton(appid), _find(appid)
        if not exe:
            return {"ok": False, "msg": "Download UnhobbleX first"}
        if not proton or not f:
            return {"ok": False, "msg": "Proton or game not found"}
        prefix = _prefix(appid)
        if not prefix:
            return {"ok": False, "msg": "Run the game once with Proton first (no prefix yet)"}
        env = dict(os.environ,
                   DISPLAY=os.environ.get("DISPLAY") or ":0",  # Decky's backend has none; :0 is Steam's / the desktop X
                   STEAM_COMPAT_DATA_PATH=str(prefix),
                   STEAM_COMPAT_CLIENT_INSTALL_PATH=str(STEAM),
                   STEAM_COMPAT_APP_ID=str(appid),
                   SteamAppId=str(appid))
        subprocess.Popen([str(proton), "run", str(exe)], cwd=exe.parent, env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return {"ok": True, "msg": "Panel started. Switch to Desktop Mode to see it."}
