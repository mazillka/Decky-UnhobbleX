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
import threading
import urllib.request
import zipfile
import zlib
from pathlib import Path

import decky

PLUGIN_API = "https://api.github.com/repos/mazillka/Decky-UnhobbleX/releases"  # + /latest unless pre-releases are on
RELEASES_API = "https://api.github.com/repos/villevu/UnhobbleX/releases"  # only ever asked for the stable /latest
HOME = Path(decky.DECKY_USER_HOME)
STEAM = HOME / ".local/share/Steam"
# Outside the plugin dir so Decky updates don't wipe the download.
TOOL_DIR = HOME / ".local/share/decky-unhobblex"
EXE = "UnhobbleX.exe"
ORIG = "PhysXLoader.dll.orig"
ADDED = "PhysXLoader.dll.fixphysx-added"  # UnhobbleX marker: the game had no local loader
MARKER = b"physx_loader attach"  # text every build of UnhobbleX's loader contains
EXTRA_FILES = ["physx_par.txt", "par_enhanced.txt", "physx_processor.txt", "physx_loader.log", "unhobblex_working.txt",
               "par_allow280.txt"]

# Mirrors UnhobbleX tools/UnhobbleX/Games.cs. `sub`: folder holding PhysXLoader.dll.
# `core`: (size, crc32) of the game's own PhysXCore.dll that UnhobbleX verifies. `bundled`: the game has no core of its
# own, so UnhobbleX unpacks the one from the PhysX installer that came with the game (path, exe size, where the MSI sits
# in the exe, runtime version, core identity) into UnhobbleX_PhysX/v<ver>. Both kinds are handled natively here (same
# steps as UnhobbleX's Install/Remove). `opt_in`: empty file the loader needs before it hooks an experimental game.
# `loader`: folder under `sub` that the game loads PhysXLoader.dll from, if not `sub` itself (Games.cs LoaderSub).
# `plus`: the panel's UnhobbleX+ description, only for games whose loader reads par_enhanced.txt at start.
GAMES = {
    49520: dict(name="Borderlands 2", sub="Binaries/Win32", exe="Borderlands2.exe", core=(4318208, 0x986310DD),
                ini="Documents/My Games/Borderlands 2/WillowGame/Config/WillowEngine.ini",  # PhysXLevel 0 off .. 3 high
                hint="In game: Video > PhysX Effects: Medium or High", note="Gain depends on the scene"),
    43160: dict(name="Metro: Last Light", sub="", exe="MetroLL.exe", core=(3421504, 0x31808860), threads=12,
                needs=["cudart32_41_22.dll"], hint="Original game only (not Redux)", plus="Extra savings: settled debris sleeps"),
    200260: dict(name="Batman: Arkham City GOTY", sub="Binaries/Win32", exe="BatmanAC.exe", core=(3569000, 0x0048B81F),
                 hint="In game: PhysX set to Normal or High"),
    19680: dict(name="Alice: Madness Returns", sub="Binaries/Win32", loader="PhysXLocal", exe="AliceMadnessReturns.exe",
                core=(3567104, 0xC5BC4653), hint="In game: Options > Video > PhysX: High",
                plus="Experimental: lifts the 30 FPS limit (up to 144). Hair and dress may shake"),
    43110: dict(name="Metro 2033", sub="", exe="metro2033.exe", threads=12, hint="In game: Options > Advanced PhysX: on",
                bundled=dict(path="install/PhysX_10.02.22_9.10.0222_SystemSoftware.exe", size=34304352,
                             msi=(6152915, 27258376), ver="2.8.3", core=(3650912, 0x2A41ECCE))),
    50130: dict(name="Mafia II", sub="pc", exe="mafia2.exe", hint="In game: Options > Display > APEX PhysX: Medium or High", note="About +75% avg FPS in its built-in benchmark",
                bundled=dict(path="../3rd/PhysX_9.10.0513_SystemSoftware.msi", size=26978304, ver="2.8.3",
                             core=(3032416, 0xB25965F1))),
    50280: dict(name="Mafia II Public Demo", sub="pc", exe="mafia2.exe", hint="In game: Options > Display > APEX PhysX: Medium or High", note="Gain depends on the scene",
                bundled=dict(path="../3rd/PhysX_9.10.0513_SystemSoftware.msi", size=26978304, ver="2.8.3",
                             core=(3032416, 0xB25965F1))),
    35140: dict(name="Batman: Arkham Asylum GOTY", sub="Binaries", exe="ShippingPC-BmGame.exe",
                hint="In game: Options > Graphics > PhysX: Normal or High",
                bundled=dict(path="../redist/PhysX_9.08.14_9.09.0814_SystemSoftware.exe", size=41212184,
                             msi=(6153046, 34131976), ver="2.8.1", core=(4543768, 0xAB09441A))),
    17410: dict(name="Mirror's Edge (experimental)", sub="Binaries", exe="MirrorsEdge.exe", core=(2976848, 0xBC1603A1),
                opt_in="par_allow280.txt", hint="In game: Options > PhysX: on", note="Experimental: no measured gain"),
}

# Cores UnhobbleX accepts when a `bundled` game's folder holds its own PhysXCore.dll, by runtime version (Games.cs CheckCore).
# crc None: UnhobbleX checks only the size of that build.
LOCAL_CORES = {
    "2.8.3": [(3032416, None), (4788776, None), (3650912, 0x2A41ECCE)],
    "2.8.1": [(4113760, 0xE7E0E2FA), (4543768, 0xAB09441A), (5827112, 0xC20196E2)],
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
        try:
            text = acf.read_text(errors="ignore")
        except OSError:  # not in this library, or its drive can't be read: the others still count
            continue
        m = re.search(r'"installdir"\s+"([^"]+)"', text)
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


SETTINGS = HOME / ".local/share/decky-unhobblex-settings.json"


_SETTINGS_LOCK = threading.Lock()  # scan and the switches run in different threads


def _settings():
    """{"prerelease": bool, "enabled": [appid], "threads": {"appid": n}}; any key may be missing."""
    try:
        s = json.loads(SETTINGS.read_text())
    except (OSError, ValueError):
        return {}
    return s if isinstance(s, dict) else {}


def _change_settings(change):
    """Apply change(dict) to the settings file, writing only if something differs."""
    with _SETTINGS_LOCK:
        s = _settings()
        before = json.dumps(s)
        change(s)
        if json.dumps(s) != before:
            SETTINGS.parent.mkdir(parents=True, exist_ok=True)
            _write(SETTINGS, json.dumps(s).encode())


def _remember(appid, on):
    """Which games the user switched on, so the panel can tell when a game update switched one off."""
    def change(s):
        ids = set(s.get("enabled", []))
        if on is None:  # seen running our loader (e.g. switched on before this was recorded)
            f = _find(appid)  # checked under the lock: a switch-off may have just finished
            if f and _is_ours(_loader_dir(appid, f[0]) / "PhysXLoader.dll"):
                ids.add(appid)
        elif on:
            ids.add(appid)
        else:
            ids.discard(appid)
        if ids or "enabled" in s:
            s["enabled"] = sorted(ids)
    try:
        _change_settings(change)
    except OSError:  # only a notice depends on it
        decky.logger.exception("remember")


def _keep_threads(appid, n, default):
    """Keep a non-default thread count across off and on: switching off deletes physx_par.txt."""
    def change(s):
        kept = dict(s.get("threads", {}))
        kept.pop(str(appid), None)
        if n != default:
            kept[str(appid)] = n
        if kept or "threads" in s:
            s["threads"] = kept
    try:
        _change_settings(change)
    except OSError:
        decky.logger.exception("keep threads")


def _prerelease():
    return bool(_settings().get("prerelease"))


def _release(api, pre=False):
    """Newest release of a repo: GitHub's latest stable, or with pre=True the newest of any kind."""
    with _open(api + ("?per_page=10" if pre else "/latest"), timeout=30) as r:
        rel = json.load(r)
    if isinstance(rel, list):
        rel = next((x for x in rel if not x.get("draft")), None)
        if rel is None:
            raise ValueError("no release found")
    return rel


def _newer(a, b):
    """Is version a newer than b? A pre-release (1.2.0-rc1) sorts below its release (1.2.0).
    shortcut: pre-release names compare as text (rc10 < rc2), fine until a series passes rc9."""
    def key(v):
        num, _, pre = v.partition("-")
        return tuple(int(x) for x in num.split(".")), (0, pre) if pre else (1, "")
    try:
        return key(a) > key(b)
    except ValueError:
        return a != b


_DL = {"pct": None}  # progress of the running download, for the panel
_BUSY = threading.Lock()  # one download or switch at a time: reopening the panel forgets that one is running


async def _exclusive(work, *args):
    """Run a job off Decky's event loop, unless another one is still running."""
    if not _BUSY.acquire(blocking=False):
        return {"ok": False, "msg": "Another change is still running, try again in a moment"}
    try:
        return await asyncio.to_thread(work, *args)
    finally:
        _BUSY.release()


def _fetch(url, dest, timeout=60):
    """Download with a timeout (urlretrieve has none and can hang the backend thread)."""
    with _open(url, timeout=timeout) as r, open(dest, "wb") as f:
        total = int(getattr(r, "headers", {}).get("Content-Length") or 0)
        done = 0
        try:
            while chunk := r.read(1 << 17):
                f.write(chunk)
                done += len(chunk)
                _DL["pct"] = done * 100 // total if total else None
        finally:
            _DL["pct"] = None


def _atomic(dst, fill):
    """Write through a temporary file: a full disk or a crash must not leave half a file at dst."""
    tmp = dst.with_name(dst.name + ".new")
    try:
        fill(tmp)
        os.replace(tmp, dst)
    except OSError:
        tmp.unlink(missing_ok=True)
        raise


def _put(src, dst):
    _atomic(dst, lambda tmp: shutil.copyfile(src, tmp))


def _write(dst, data):
    _atomic(dst, lambda tmp: tmp.write_bytes(data))


def _is_ours(path):
    try:
        return MARKER in path.read_bytes()
    except OSError:
        return False


# Loader control block (UnhobbleX PR #3 loader only; older loaders never create it). Layout: loader/par_ctl.h v4.
CTL_DIR, CTL_MAGIC, CTL_VERSION, CTL_THREADS = Path("/dev/shm/UnhobbleX"), 0x43505850, 4, 0x1C


def _mapped():
    """Control-block files some process still has mapped. A file left by a killed game (wineserver gone too) is not mapped,
    and unlike the heartbeat this also holds in menus. Same test as UnhobbleX's Linux panel (livemon.find_live)."""
    found = set()
    for m in Path("/proc").glob("[0-9]*/maps"):
        try:
            for line in m.read_text(errors="ignore").splitlines():
                i = line.find(str(CTL_DIR))
                if i >= 0:
                    found.add(line[i:].split(" (deleted)")[0].strip())
        except OSError:
            pass
    return found


def _live_block():
    """Path of a running game's control block (magic and version match, file still mapped), else None."""
    blocks = list(CTL_DIR.glob("PhysXParCtl_*"))
    if not blocks:  # the common case: skip the sweep of every process's maps
        return None
    mapped = _mapped()
    for p in blocks:
        try:
            with open(p, "rb") as f:
                if struct.unpack("<II", f.read(8)) == (CTL_MAGIC, CTL_VERSION) and str(p) in mapped:
                    return p
        except (OSError, struct.error):
            pass
    return None


def _cmdlines():
    found = []
    for p in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            found.append(p.read_bytes().lower().replace(b"\\", b"/"))
        except OSError:
            pass
    return found


def _running(appid, cmdlines=None):
    """Is this game's exe running? Mafia II and its demo share `mafia2.exe`, so match the last folders too."""
    f = _find(appid)
    exe = GAMES[appid]["exe"]
    tail = "/".join([*f[0].parts[-2:], exe]) if f else exe
    tail = tail.lower().replace("\\", "/").encode()
    return any(tail in c for c in (_cmdlines() if cmdlines is None else cmdlines))


def _physical_cores():
    return len({p.read_text() for p in Path("/sys/devices/system/cpu").glob("cpu[0-9]*/topology/thread_siblings_list")})


def _default_threads(g):
    """Same rule as UnhobbleX's Cores.cs DefaultThreadsFor."""
    logical = os.cpu_count() or 8
    preferred = g.get("threads") or (12 if logical == 16 and _physical_cores() == 8 else 8)
    return max(2, min(preferred, logical))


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


def _loader_dir(appid, d):
    """Where the game's PhysXLoader.dll, and every file UnhobbleX writes beside it, live."""
    return d / GAMES[appid].get("loader", "")


def _core_problem(g, d):
    """Why UnhobbleX can't speed this game up: (state, detail), or None."""
    core, b = d / "PhysXCore.dll", g.get("bundled")
    if b:
        if core.exists():  # wins over the bundled one
            size = core.stat().st_size
            if not any(size == s and crc in (None, _crc_cached(core)) for s, crc in LOCAL_CORES[b["ver"]]):
                return "unsupported", "The game folder has its own PhysXCore.dll, a build UnhobbleX doesn't know"
            return None
        if (d / "UnhobbleX_PhysX" / ("v" + b["ver"]) / "PhysXCore.dll").exists():  # already unpacked
            return None
        src = d / b["path"]
        if not src.exists() or src.stat().st_size != b["size"]:
            return "unsupported", "The game's PhysX installer is missing or changed: verify the game files in Steam"
        return None
    if not core.exists():
        return "broken", "PhysXCore.dll is missing: verify the game files in Steam"
    if core.stat().st_size != g["core"][0] or _crc_cached(core) != g["core"][1]:
        return "unsupported", "This game version has a PhysX build UnhobbleX doesn't know"
    if g.get("loader") and not (d / g["loader"] / "PhysXLoader.dll").exists():
        return "broken", "PhysXLoader.dll is missing: verify the game files in Steam"
    for n in g.get("needs", []):
        if not (d / n).exists():
            return "broken", f"{n} is missing: verify the game files in Steam"
    return None


def _status(appid, d):
    """-> (state, detail). state: enabled | off | unsupported | broken. While our loader is in place the state is always
    "enabled", so the game can be switched off; detail then holds what is wrong, or nothing."""
    problem = _core_problem(GAMES[appid], d)
    if _is_ours(_loader_dir(appid, d) / "PhysXLoader.dll"):
        return "enabled", problem[1] if problem else ""
    return problem or ("off", "Original PhysX")


PENDING = TOOL_DIR / "pending-games.json"  # games still on the loader from before the last UnhobbleX update


def _refresh_loaders(appids):
    """Copy the downloaded loader into the games that use UnhobbleX. -> those running or not writable now"""
    left = []
    for appid in appids:
        f = _find(appid)
        loader = _loader_dir(appid, f[0]) / "PhysXLoader.dll" if f else None
        if not loader or not _is_ours(loader):
            continue
        if _running(appid):
            left.append(appid)
            continue
        try:
            _put(_our_loader(), loader)
        except OSError as e:  # one unwritable game must not stop the others
            decky.logger.warning("loader of %s not updated: %s", GAMES[appid]["name"], e)
            left.append(appid)
    return left


def _finish_update():
    """Give games that were running during an UnhobbleX update the new loader once they are closed."""
    try:
        waiting = [a for a in json.loads(PENDING.read_text()) if a in GAMES]
    except (OSError, ValueError):
        return
    if not _BUSY.acquire(blocking=False):
        return
    try:
        left = _refresh_loaders(waiting)
        if left:
            PENDING.write_text(json.dumps(left))
        else:
            PENDING.unlink()
    except OSError:
        decky.logger.exception("finish update")
    finally:
        _BUSY.release()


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

    def _game(self, appid, d, cmdlines):
        g = GAMES[appid]
        state, detail = _status(appid, d)
        if state == "enabled":
            _remember(appid, None)
        reverted = state == "off" and appid in _settings().get("enabled", [])
        if reverted:
            detail = "A game update, file check or reinstall switched it off. Turn it on again"
        running = _running(appid, cmdlines)
        ld = _loader_dir(appid, d)
        return {
            "appid": appid, "name": g["name"], "state": state, "detail": detail, "reverted": reverted,
            "hint": g.get("hint", ""), "note": g.get("note", ""),
            "threads": _threads_of(ld) or _default_threads(g), "level": _level(appid),
            "running": running,
            "live": bool(running and _live_block()),
            "plus": g.get("plus", ""), "plus_on": (ld / "par_enhanced.txt").exists(),
        }

    def _scan(self):
        _finish_update()
        games = []
        cmdlines = _cmdlines()  # once for all games: this runs every few seconds
        for appid, g in GAMES.items():
            f = _find(appid)
            if not f:
                continue
            try:
                games.append(self._game(appid, f[0], cmdlines))
            except OSError as e:  # e.g. a failing SD card: the other games and the diagnostics must keep working
                games.append({"appid": appid, "name": g["name"], "state": "broken", "detail": f"Can't read the game's files: {e}",
                              "hint": "", "threads": _default_threads(g), "level": None, "running": False, "plus_on": False})
        exe = _tool_exe()
        ver = _tool_version() if exe else ""
        update = bool(exe and _LATEST.get("tag") and _newer(_LATEST["tag"], ver))
        return {"games": games, "tool": exe is not None, "version": ver, "update": update,
                "latest": _LATEST.get("tag", ""), "cpus": os.cpu_count() or 8, "download": _DL["pct"],
                "busy": _BUSY.locked(),
                "prerelease": _prerelease(), "supported": [g["name"] for g in GAMES.values()]}

    async def check_update(self):
        """Ask GitHub for the newest UnhobbleX release (the UI calls this once when it opens)."""
        try:
            def get():
                return _release(RELEASES_API)["tag_name"].lstrip("v")
            _LATEST["tag"] = await asyncio.to_thread(get)
        except Exception:
            decky.logger.exception("check_update")
            return {"ok": False, "msg": "Can't reach GitHub, so updates can't be checked"}
        return {"ok": True, "msg": ""}

    async def set_prerelease(self, on: bool):
        """Opt in or out of pre-release builds of this plugin (UnhobbleX itself always stays on villevu's stable release)."""
        _change_settings(lambda s: s.update(prerelease=bool(on)))
        return {"ok": True, "msg": "Pre-releases " + ("included" if on else "left out")}

    async def diagnostics(self):
        """Plain text for bug reports: versions, every detected game's state, the tail of the plugin log."""
        s = await self.scan()
        mine = json.loads((Path(decky.DECKY_PLUGIN_DIR) / "package.json").read_text())["version"]
        out = [f"plugin {mine}{' (pre-releases on)' if s['prerelease'] else ''}, UnhobbleX {s['version'] or 'not installed'}, latest {s['latest'] or '?'}, cpus {s['cpus']}"]
        out += [f"{g['name']} ({g['appid']}): {g['state']}, {g['threads']} threads, plus={g['plus_on']}, {g['detail']}" for g in s["games"]]
        log = getattr(decky, "DECKY_PLUGIN_LOG", None)
        try:
            out += ["--- log ---"] + Path(log).read_text(errors="ignore").splitlines()[-15:] if log else []
        except OSError:
            pass
        return {"ok": True, "msg": "\n".join(out)}

    def _plugin_release(self):
        """-> (installed version, newest version, {asset name: url})"""
        mine = json.loads((Path(decky.DECKY_PLUGIN_DIR) / "package.json").read_text())["version"]
        rel = _release(PLUGIN_API, _prerelease())
        assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
        for n in ("decky-UnhobbleX.zip", "SHA256SUMS.txt"):
            if not assets[n].lower().startswith("https://github.com/mazillka/decky-unhobblex/"):
                raise ValueError("unexpected URL")
        latest = rel["tag_name"].lstrip("v")
        if not _newer(latest, mine):  # never offer a downgrade, e.g. after leaving the pre-release channel
            latest = mine
        return mine, latest, assets

    async def plugin_update(self):
        """{version, latest} of this plugin. Only looks: the download starts from the panel's button."""
        try:
            mine, latest, _ = await asyncio.to_thread(self._plugin_release)
            return {"version": mine, "latest": latest}
        except Exception:
            decky.logger.exception("plugin_update")
            return None

    async def plugin_download(self):
        """Fetch the newest plugin ZIP: {ok, msg, latest, url, hash} (Decky installs it after the user confirms)."""
        return await _exclusive(self._plugin_download)

    def _plugin_download(self):
        try:
            mine, latest, assets = self._plugin_release()
            if latest == mine:
                return {"ok": False, "msg": "The plugin is already up to date"}
            with _open(assets["SHA256SUMS.txt"], timeout=15) as r:
                sums = r.read().decode()
            h = next(l.split()[0] for l in sums.splitlines() if l.strip().endswith("decky-UnhobbleX.zip"))
            # Decky's own download of a GitHub URL was seen to hang; it reads a local file:// ZIP fine and still checks the hash.
            zp = HOME / ".local/share/decky-unhobblex-plugin-update.zip"
            if not (zp.exists() and hashlib.sha256(zp.read_bytes()).hexdigest() == h):  # reuse an earlier good download
                part = zp.with_suffix(".part")
                _fetch(assets["decky-UnhobbleX.zip"], part)
                if hashlib.sha256(part.read_bytes()).hexdigest() != h:
                    part.unlink()
                    raise ValueError("Checksum mismatch, download discarded")
                os.replace(part, zp)
            return {"ok": True, "msg": "Confirm the update in Decky's prompt", "latest": latest, "url": zp.as_uri(), "hash": h}
        except Exception as e:
            decky.logger.exception("plugin_download")
            return {"ok": False, "msg": str(e)}

    # ---- download -------------------------------------------------------------------------
    async def install_tool(self):
        return await _exclusive(self._install_tool)

    def _install_tool(self):
        try:
            rel = _release(RELEASES_API)
            assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
            win = next((n for n in assets if n.lower().endswith("-windows.zip")), None)
            if not win or "SHA256SUMS.txt" not in assets:
                return {"ok": False, "msg": "Unexpected release layout"}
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
            old = TOOL_DIR.with_name(TOOL_DIR.name + ".old")
            shutil.rmtree(old, ignore_errors=True)
            if TOOL_DIR.exists():
                os.replace(TOOL_DIR, old)
            os.replace(new, TOOL_DIR)
            shutil.rmtree(old, ignore_errors=True)
            _LATEST["tag"] = tag
            # games that already run UnhobbleX get the new loader too (threads stay as set)
            left = _refresh_loaders(GAMES)
            msg = f"UnhobbleX {tag} installed (checksum verified)"
            if left:
                PENDING.write_text(json.dumps(left))
                msg += f". Still on the old version: {', '.join(GAMES[a]['name'] for a in left)}. Close the game, then open this panel to finish"
            return {"ok": True, "msg": msg}
        except Exception as e:
            decky.logger.exception("install_tool")
            return {"ok": False, "msg": str(e)}

    # ---- native enable / disable (same steps as UnhobbleX Install / Remove) -----------------
    async def enable(self, appid: int, threads: int = 0):
        return await _exclusive(self._enable, appid, threads)

    def _enable(self, appid, threads):
        g, f = GAMES.get(appid), _find(appid)
        if not g or not f:
            return {"ok": False, "msg": "Game not found"}
        d = f[0]
        ld = _loader_dir(appid, d)
        problem = _core_problem(g, d)
        if problem:
            return {"ok": False, "msg": problem[1]}
        state = _status(appid, d)[0]
        if _running(appid):
            return {"ok": False, "msg": "Close the game first"}
        if not _our_loader():
            r = self._install_tool()
            if not r["ok"]:
                return r
        try:
            if g.get("bundled"):  # first: nothing is touched if the unpack fails
                _pin(d, g["bundled"])
            ours, loader, orig = _our_loader(), ld / "PhysXLoader.dll", ld / ORIG
            if state == "off" and not loader.exists():  # the game used the system loader: remember to delete ours on disable
                (ld / ADDED).write_text("Original installation used the system loader; Remove deletes only UnhobbleX's local loader.")
            elif state == "off":
                if not orig.exists():
                    _put(loader, orig)
                elif orig.read_bytes() != loader.read_bytes():  # game was updated: keep what must come back
                    prev = ld / (ORIG + ".previous")
                    if not prev.exists():
                        _put(orig, prev)
                    _put(loader, orig)
            _put(ours, loader)
            kept = _settings().get("threads", {}).get(str(appid))
            n = max(1, min(32, int(threads or _threads_of(ld) or kept or _default_threads(g))))
            (ld / "physx_par.txt").write_text(str(n))
            if g.get("opt_in"):
                (ld / g["opt_in"]).write_text("")
            _remember(appid, True)
            if _level(appid) == 0:  # PhysX effects off in game: UnhobbleX itself switches them to Medium here
                r = self._set_level(appid, 2)
                return {"ok": True, "msg": f"UnhobbleX enabled ({n} threads). " + (
                    "PhysX effects were off, now set to Medium" if r["ok"] else f"PhysX effects are still off: {r['msg']}")}
            return {"ok": True, "msg": f"UnhobbleX enabled ({n} threads)"}
        except (OSError, RuntimeError, subprocess.SubprocessError) as e:
            decky.logger.exception("enable")
            return {"ok": False, "msg": str(e)}

    async def disable(self, appid: int):
        return await _exclusive(self._disable, appid)

    def _disable(self, appid):
        g, f = GAMES.get(appid), _find(appid)
        if not g or not f:
            return {"ok": False, "msg": "Game not found"}
        d = f[0]
        if _running(appid):
            return {"ok": False, "msg": "Close the game first"}
        ld = _loader_dir(appid, d)
        loader, orig, added = ld / "PhysXLoader.dll", ld / ORIG, ld / ADDED
        try:
            if loader.exists() and _is_ours(loader):
                if orig.exists():
                    _put(orig, loader)
                elif added.exists():
                    loader.unlink()
                else:
                    return {"ok": False, "msg": "The saved original loader is gone: verify game files in Steam (that restores it), then switch this off again"}
            added.unlink(missing_ok=True)
            n = _threads_of(ld)
            if n:
                _keep_threads(appid, n, _default_threads(g))
            for n in EXTRA_FILES:
                (ld / n).unlink(missing_ok=True)
            shutil.rmtree(ld / "UnhobbleX_PhysX", ignore_errors=True)
            _remember(appid, False)
            return {"ok": True, "msg": "Original PhysX restored"}
        except OSError as e:
            decky.logger.exception("disable")
            return {"ok": False, "msg": str(e)}

    async def set_threads(self, appid: int, threads: int):
        return await _exclusive(self._set_threads, appid, threads)

    def _set_threads(self, appid, threads):
        f = _find(appid)
        if not f:
            return {"ok": False, "msg": "Game not found"}
        d = _loader_dir(appid, f[0])
        if not _is_ours(d / "PhysXLoader.dll"):
            return {"ok": False, "msg": "Enable UnhobbleX first"}
        n = max(1, min(32, int(threads)))
        (d / "physx_par.txt").write_text(str(n))
        blk = _live_block() if _running(appid) else None
        if blk:
            try:
                with open(blk, "r+b") as f:
                    f.seek(CTL_THREADS)
                    f.write(struct.pack("<I", n))
                return {"ok": True, "msg": f"{n} physics threads (applied now)"}
            except OSError:  # the game closed between the check and the write
                pass
        return {"ok": True, "msg": f"{n} physics threads (applies at next game start)"}

    async def set_plus(self, appid: int, on: bool):
        """UnhobbleX+ (extra savings, e.g. settled-particle sleep in Last Light): the loader starts in it when par_enhanced.txt exists."""
        return await _exclusive(self._set_plus, appid, on)

    def _set_plus(self, appid, on):
        f = _find(appid)
        if not f or not GAMES[appid].get("plus"):
            return {"ok": False, "msg": "Not available for this game"}
        d = _loader_dir(appid, f[0])
        if not _is_ours(d / "PhysXLoader.dll"):
            return {"ok": False, "msg": "Enable UnhobbleX first"}
        if on:
            (d / "par_enhanced.txt").write_text("")
        else:
            (d / "par_enhanced.txt").unlink(missing_ok=True)
        return {"ok": True, "msg": "UnhobbleX+ " + ("on" if on else "off") + " (applies at next game start)"}

    async def set_level(self, appid: int, level: int):
        return await _exclusive(self._set_level, appid, level)

    def _set_level(self, appid, level):
        g, ini = GAMES.get(appid), _ini(appid) if appid in GAMES else None
        if not ini:
            return {"ok": False, "msg": "Start the game once so it writes its settings"}
        if _running(appid):
            return {"ok": False, "msg": "Close the game first"}
        if not os.access(ini, os.W_OK):  # replacing the file would quietly drop a read-only lock the user set
            return {"ok": False, "msg": "The game's settings file is read-only"}
        try:
            text = ini.read_bytes().decode("utf-8", "surrogateescape")
            new = _LEVEL.sub(lambda m: m.group(1) + str(max(0, min(3, int(level)))), text, count=1)
            if new != text:
                bak = ini.with_name(ini.name + ".unhobblex.bak")  # same one-time backup UnhobbleX makes
                if not bak.exists():
                    _put(ini, bak)
                _write(ini, new.encode("utf-8", "surrogateescape"))
            return {"ok": True, "msg": "PhysX effects set"}
        except OSError as e:
            return {"ok": False, "msg": str(e)}
