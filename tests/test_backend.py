"""pytest tests/ : backend logic on a fake Steam library (no Deck, no network)."""
import asyncio, importlib, io, json, logging, sys, types, zipfile, zlib, hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CORE = b"fake physx core"
CORE_ID = (len(CORE), zlib.crc32(CORE) & 0xFFFFFFFF)
run = asyncio.run


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Fresh `main` module bound to a temp HOME holding a fake Borderlands 2 and Metro 2033."""
    stub = types.ModuleType("decky")
    stub.DECKY_USER_HOME = str(tmp_path)
    stub.DECKY_PLUGIN_DIR = str(ROOT)
    stub.logger = logging.getLogger("t")
    monkeypatch.setitem(sys.modules, "decky", stub)
    monkeypatch.syspath_prepend(str(ROOT))
    sys.modules.pop("main", None)
    main = importlib.import_module("main")

    lib = tmp_path / ".local/share/Steam"
    (lib / "steamapps").mkdir(parents=True)

    def install(appid, folder, sub=""):
        (lib / f"steamapps/appmanifest_{appid}.acf").write_text(f'"AppState"\n{{\n\t"installdir"\t\t"{folder}"\n}}\n')
        d = lib / "steamapps/common" / folder / sub
        d.mkdir(parents=True)
        return d

    bl2 = install(49520, "Borderlands 2", "Binaries/Win32")
    (bl2 / "PhysXCore.dll").write_bytes(CORE)
    (bl2 / "PhysXLoader.dll").write_bytes(b"original loader")
    main.GAMES[49520]["core"] = CORE_ID  # pretend this build is the verified one

    tool = main.TOOL_DIR / "UnhobbleX-9.9.9"  # an already downloaded UnhobbleX
    (tool / "UnhobbleX-files/loader").mkdir(parents=True)
    (tool / "UnhobbleX.exe").write_bytes(b"MZ")
    (tool / "UnhobbleX-files/loader/PhysXLoader.dll").write_bytes(b"ours " + main.MARKER)
    main._LATEST.clear()
    return types.SimpleNamespace(main=main, p=main.Plugin(), bl2=bl2, install=install, tmp=tmp_path)


def game(e, appid):
    return next(g for g in run(e.p.scan())["games"] if g["appid"] == appid)


def test_scan_reports_game_off(env):
    g = game(env, 49520)
    assert g["state"] == "off" and not g["running"]
    assert run(env.p.scan())["tool"] is True


def test_unknown_core_is_refused(env):
    (env.bl2 / "PhysXCore.dll").write_bytes(b"other")
    assert game(env, 49520)["state"] == "unsupported"
    assert run(env.p.enable(49520, 0))["ok"] is False
    assert (env.bl2 / "PhysXLoader.dll").read_bytes() == b"original loader"


def test_enable_disable_roundtrip(env):
    m, d = env.main, env.bl2
    assert run(env.p.enable(49520, 6))["ok"]
    assert (d / "PhysXLoader.dll").read_bytes().endswith(m.MARKER)
    assert (d / m.ORIG).read_bytes() == b"original loader"
    assert (d / "physx_par.txt").read_text() == "6"
    assert game(env, 49520)["state"] == "enabled"
    assert run(env.p.enable(49520, 0))["ok"]  # idempotent: backup of the real original survives
    assert (d / m.ORIG).read_bytes() == b"original loader"
    assert run(env.p.disable(49520))["ok"]
    assert (d / "PhysXLoader.dll").read_bytes() == b"original loader"
    assert not (d / "physx_par.txt").exists()


def test_experimental_game_gets_its_opt_in_file_until_disabled(env):
    d = env.install(17410, "mirrors edge", "Binaries")
    (d / "PhysXCore.dll").write_bytes(CORE)
    (d / "PhysXLoader.dll").write_bytes(b"original loader")
    env.main.GAMES[17410]["core"] = CORE_ID
    assert run(env.p.enable(17410, 0))["ok"]
    assert (d / "par_allow280.txt").exists()
    assert run(env.p.disable(17410))["ok"]
    assert not (d / "par_allow280.txt").exists()


def test_set_threads_clamped_and_needs_enable(env):
    assert run(env.p.set_threads(49520, 4))["ok"] is False
    run(env.p.enable(49520, 0))
    assert run(env.p.set_threads(49520, 99))["ok"]
    assert (env.bl2 / "physx_par.txt").read_text() == "32"


def make_block(env, monkeypatch, version=4, mapped=True):
    """A loader control block as the PR #3 loader keeps it; `mapped` says whether a (fake) game process still maps the file."""
    import struct
    d = env.tmp / "shm"
    d.mkdir()
    p = d / "PhysXParCtl_308"
    p.write_bytes(struct.pack("<II", 0x43505850, version) + bytes(0x1000))
    monkeypatch.setattr(env.main, "CTL_DIR", d)
    monkeypatch.setattr(env.main, "_mapped", lambda: {str(p)} if mapped else set())
    return p


def test_threads_change_live_when_the_game_runs(env, monkeypatch):
    import struct
    run(env.p.enable(49520, 0))
    p = make_block(env, monkeypatch)
    monkeypatch.setattr(env.main, "_running", lambda *_: True)
    assert any(g["live"] for g in run(env.p.scan())["games"] if g["appid"] == 49520)
    assert "applied now" in run(env.p.set_threads(49520, 5))["msg"]
    assert struct.unpack_from("<I", p.read_bytes(), 0x1C)[0] == 5
    assert (env.bl2 / "physx_par.txt").read_text() == "5"


@pytest.mark.parametrize("kw", [dict(version=3), dict(mapped=False)])
def test_foreign_or_stale_block_is_ignored(env, monkeypatch, kw):
    run(env.p.enable(49520, 0))
    p = make_block(env, monkeypatch, **kw)
    before = p.read_bytes()
    monkeypatch.setattr(env.main, "_running", lambda *_: True)
    assert "next game start" in run(env.p.set_threads(49520, 5))["msg"]
    assert p.read_bytes() == before


def test_no_block_when_game_not_running(env, monkeypatch):
    run(env.p.enable(49520, 0))
    make_block(env, monkeypatch)
    assert "next game start" in run(env.p.set_threads(49520, 5))["msg"]


def test_plus_mode_file_follows_the_toggle(env, monkeypatch):
    monkeypatch.setitem(env.main.GAMES[49520], "plus", True)
    assert run(env.p.set_plus(49520, True))["ok"] is False          # needs UnhobbleX enabled first
    run(env.p.enable(49520, 0))
    assert run(env.p.set_plus(49520, True))["ok"]
    assert (env.bl2 / "par_enhanced.txt").exists()
    g = [g for g in run(env.p.scan())["games"] if g["appid"] == 49520][0]
    assert g["plus"] and g["plus_on"]
    assert run(env.p.set_plus(49520, False))["ok"] and not (env.bl2 / "par_enhanced.txt").exists()
    run(env.p.set_plus(49520, True))
    run(env.p.disable(49520))
    assert not (env.bl2 / "par_enhanced.txt").exists()               # disabling cleans it up


def test_plus_refused_for_games_without_it(env):
    run(env.p.enable(49520, 0))
    assert run(env.p.set_plus(49520, True))["ok"] is False


def test_running_game_is_not_touched(env, monkeypatch):
    monkeypatch.setattr(env.main, "_running", lambda *_: True)
    assert run(env.p.enable(49520, 0))["msg"] == "Close the game first"
    assert run(env.p.disable(49520))["ok"] is False


def test_unknown_game(env):
    assert run(env.p.disable(49999))["ok"] is False


# ---- games that unpack the PhysX shipped with them (7z stubbed) --------------------------------------
CORE2 = b"core 2.8.3"


@pytest.fixture
def metro(env, monkeypatch):
    m = env.install(43110, "Metro 2033")
    (m / "install").mkdir()
    (m / "install/x.exe").write_bytes(b"HEAD" + b"MSIBYTES")
    env.main.GAMES[43110]["bundled"] = dict(path="install/x.exe", size=12, msi=(4, 8), ver="2.8.3",
                                            core=(len(CORE2), zlib.crc32(CORE2) & 0xFFFFFFFF))

    def fake7z(cmd, **kw):
        out = Path(next(a for a in cmd if a.startswith("-o"))[2:])
        assert Path(cmd[-1]).read_bytes() == b"MSIBYTES"  # the MSI was cut out of the exe correctly
        out.mkdir()
        for n, b in {"PhysXCore.dll.G1": b"decoy", "PhysXCore.dll.G2": CORE2, "NxCooking.dll.G1": b"cook G1",
                     "NxCooking.dll.G2": b"cook G2", "cudart32_30_9.dll.H": b"c32",
                     "physxcudart64_20.dll.I": b"c64"}.items():
            (out / n).write_bytes(b)

    monkeypatch.setattr(env.main.subprocess, "run", fake7z)
    monkeypatch.setattr(env.main.shutil, "which", lambda n: "/usr/bin/7z")
    return m


def test_bundled_enable_unpacks_right_core_and_disable_cleans(env, metro):
    m = env.main
    assert game(env, 43110)["state"] == "off"
    assert run(env.p.enable(43110, 0))["ok"]
    pin = metro / "UnhobbleX_PhysX/v2.8.3"
    assert (pin / "PhysXCore.dll").read_bytes() == CORE2
    assert (pin / "PhysXCooking.dll").read_bytes() == b"cook G2"  # same component guid as the core
    assert sorted(x.name for x in pin.iterdir()) == ["PhysXCooking.dll", "PhysXCore.dll", "cudart32_30_9.dll"]
    assert (metro / "PhysXLoader.dll").read_bytes().endswith(m.MARKER) and (metro / m.ADDED).exists()
    assert run(env.p.enable(43110, 0))["ok"]
    assert run(env.p.disable(43110))["ok"]
    assert not (metro / "PhysXLoader.dll").exists() and not (metro / "UnhobbleX_PhysX").exists()


def test_bundled_wrong_installer_is_refused_before_touching_files(env, metro):
    (metro / "install/x.exe").write_bytes(b"other")
    assert game(env, 43110)["state"] == "unsupported"
    assert run(env.p.enable(43110, 0))["ok"] is False
    assert not (metro / "PhysXLoader.dll").exists()


def test_bundled_missing_7z_leaves_game_untouched(env, metro, monkeypatch):
    monkeypatch.setattr(env.main.shutil, "which", lambda n: None)
    r = run(env.p.enable(43110, 0))
    assert r["ok"] is False and "7z" in r["msg"]
    assert not (metro / "PhysXLoader.dll").exists() and not (metro / env.main.ADDED).exists()


# ---- UnhobbleX download and updates (network mocked) -------------------------------------------------
def fake_release(monkeypatch, main, zip_bytes, sums_hash, tag="v1.2.3"):
    rel = {"tag_name": tag, "assets": [
        {"name": f"UnhobbleX-{tag}-windows.zip", "browser_download_url": "https://github.com/villevu/UnhobbleX/a.zip"},
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/villevu/UnhobbleX/s.txt"}]}
    sums = f"{sums_hash}  UnhobbleX-{tag}-windows.zip\n".encode()

    def urlopen(url, timeout=0, context=None):
        if "api.github" in url:
            return io.BytesIO(json.dumps(rel).encode())
        return io.BytesIO(zip_bytes if url.endswith(".zip") else sums)

    monkeypatch.setattr(main.urllib.request, "urlopen", urlopen)


def make_zip():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("UnhobbleX-1.2.3/UnhobbleX.exe", b"MZ")
        z.writestr("UnhobbleX-1.2.3/UnhobbleX-files/loader/PhysXLoader.dll", b"new " + b"physx_loader attach")
    return b.getvalue()


def test_install_tool_rejects_bad_checksum(env, monkeypatch):
    fake_release(monkeypatch, env.main, make_zip(), "0" * 64)
    r = run(env.p.install_tool())
    assert r["ok"] is False and "Checksum" in r["msg"]


def test_install_and_update_refresh_loaders(env, monkeypatch):
    m, z = env.main, make_zip()
    run(env.p.enable(49520, 5))
    fake_release(monkeypatch, m, z, hashlib.sha256(z).hexdigest())
    assert run(env.p.install_tool())["ok"]
    assert (env.bl2 / "PhysXLoader.dll").read_bytes().startswith(b"new ")  # enabled game got the new loader
    assert (env.bl2 / "physx_par.txt").read_text() == "5"
    s = run(env.p.scan())
    assert s["version"] == "1.2.3" and s["update"] is False


def test_update_flag_follows_latest_tag(env, monkeypatch):
    env.main._LATEST["tag"] = "9.9.9"
    (env.main.TOOL_DIR / "version.txt").write_text("9.9.9")
    assert run(env.p.scan())["update"] is False
    env.main._LATEST["tag"] = "10.0.0"
    assert run(env.p.scan())["update"] is True


def test_plugin_update_refuses_foreign_url(env, monkeypatch):
    rel = {"tag_name": "v9.0.0", "assets": [
        {"name": "decky-UnhobbleX.zip", "browser_download_url": "https://evil.example/x.zip"},
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://evil.example/s"}]}
    monkeypatch.setattr(env.main.urllib.request, "urlopen", lambda url, timeout=0, context=None: io.BytesIO(json.dumps(rel).encode()))
    assert run(env.p.plugin_update()) is None


# ---- in-game PhysX effects level (Borderlands 2 ini inside the Proton prefix) ----------------------------
def test_physx_level_read_write_and_auto_medium(env):
    ini = env.tmp / ".local/share/Steam/steamapps/compatdata/49520/pfx/drive_c/users/steamuser" / env.main.GAMES[49520]["ini"]
    ini.parent.mkdir(parents=True)
    ini.write_bytes(b"[Engine]\r\nPhysXLevel=0\r\nOther=1\r\n")
    assert game(env, 49520)["level"] == 0
    assert run(env.p.enable(49520, 0))["ok"]
    assert ini.read_bytes() == b"[Engine]\r\nPhysXLevel=2\r\nOther=1\r\n"  # CRLF kept, only the level changed
    assert ini.with_name("WillowEngine.ini.unhobblex.bak").read_bytes() == b"[Engine]\r\nPhysXLevel=0\r\nOther=1\r\n"
    assert run(env.p.set_level(49520, 99))["ok"] and game(env, 49520)["level"] == 3


def test_physx_level_without_prefix(env):
    assert game(env, 49520)["level"] is None
    assert run(env.p.set_level(49520, 2))["ok"] is False


def test_default_threads_never_exceed_cpu_count(env, monkeypatch):
    # expected values worked out from UnhobbleX's Cores.cs; 8 logical, 4 physical is a Steam Deck
    for logical, physical, metro, other in [(4, 4, 4, 4), (8, 4, 8, 8), (12, 6, 12, 8), (16, 8, 12, 12), (16, 16, 12, 8), (24, 12, 12, 8)]:
        monkeypatch.setattr(env.main.os, "cpu_count", lambda: logical)
        monkeypatch.setattr(env.main, "_physical_cores", lambda: physical)
        assert [env.main._default_threads(env.main.GAMES[a]) for a in (43160, 43110, 49520)] == [metro, metro, other]



def test_failed_download_keeps_the_old_install(env, monkeypatch):
    fake_release(monkeypatch, env.main, make_zip(), "0" * 64)
    assert run(env.p.install_tool())["ok"] is False
    assert env.main._tool_exe() and env.main._our_loader()  # the checksum failure did not touch the working copy
    def boom(url, timeout=0, context=None):
        raise OSError("network down")
    monkeypatch.setattr(env.main.urllib.request, "urlopen", boom)
    assert run(env.p.install_tool())["ok"] is False
    assert env.main._tool_exe() and env.main._our_loader()


def test_check_update_survives_offline(env, monkeypatch):
    def boom(url, timeout=0, context=None):
        raise OSError("offline")
    monkeypatch.setattr(env.main.urllib.request, "urlopen", boom)
    r = run(env.p.check_update())
    assert r["ok"] is False and "GitHub" in r["msg"] and "tag" not in env.main._LATEST


def test_disable_without_saved_original_explains_itself(env):
    run(env.p.enable(49520, 4))
    (env.bl2 / env.main.ORIG).unlink()
    r = run(env.p.disable(49520))
    assert r["ok"] is False and "verify game files" in r["msg"]
    assert env.main._is_ours(env.bl2 / "PhysXLoader.dll")  # nothing was half-removed


def test_diagnostics_lists_versions_and_games(env):
    r = run(env.p.diagnostics())
    assert r["ok"] and "Borderlands 2 (49520): off" in r["msg"] and "UnhobbleX 9.9.9" in r["msg"]


def test_no_gain_note_reaches_the_panel(env):
    assert game(env, 49520)["note"] == "Gain depends on the scene"


def test_download_progress_is_reported_and_cleared(env, monkeypatch):
    seen = []
    class R(io.BytesIO):
        headers = {"Content-Length": "8"}
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self, n=-1):
            seen.append(env.main._DL["pct"]); return super().read(4)
    monkeypatch.setattr(env.main, "_open", lambda url, timeout=0: R(b"12345678"))
    env.main._fetch("u", env.tmp / "out.bin")
    assert (env.tmp / "out.bin").read_bytes() == b"12345678" and 50 in seen and env.main._DL["pct"] is None


def test_release_without_a_windows_zip_says_so(env, monkeypatch):
    rel = {"tag_name": "v2", "assets": [{"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/villevu/UnhobbleX/s.txt"}]}
    monkeypatch.setattr(env.main.urllib.request, "urlopen", lambda url, timeout=0, context=None: io.BytesIO(json.dumps(rel).encode()))
    r = run(env.p.install_tool())
    assert r["ok"] is False and r["msg"] == "Unexpected release layout"


def test_update_swaps_the_tool_and_leaves_no_old_copy(env, monkeypatch):
    z = make_zip()
    fake_release(monkeypatch, env.main, z, hashlib.sha256(z).hexdigest())
    assert run(env.p.install_tool())["ok"]
    assert not env.main.TOOL_DIR.with_name(env.main.TOOL_DIR.name + ".old").exists()
    assert env.main._tool_exe()


def test_live_thread_write_survives_a_block_that_just_vanished(env, monkeypatch):
    run(env.p.enable(49520, 0))
    monkeypatch.setattr(env.main, "_running", lambda *_: True)
    monkeypatch.setattr(env.main, "_live_block", lambda: env.tmp / "gone")
    assert "next game start" in run(env.p.set_threads(49520, 5))["msg"]


def test_no_control_block_means_no_sweep_of_every_process(env, monkeypatch):
    monkeypatch.setattr(env.main, "CTL_DIR", env.tmp / "empty-shm")
    monkeypatch.setattr(env.main, "_mapped", lambda: (_ for _ in ()).throw(AssertionError("swept /proc")))
    assert env.main._live_block() is None


# ---- pre-releases ----------------------------------------------------------------------------------
@pytest.mark.parametrize("a,b,newer", [("0.5.0", "0.4.3", True), ("0.5.0-rc1", "0.5.0", False), ("0.5.0", "0.5.0-rc1", True),
                                        ("0.5.0-rc2", "0.5.0-rc1", True), ("0.4.3", "0.5.0-rc1", False), ("0.4.3", "0.4.3", False)])
def test_version_order_puts_a_pre_release_below_its_release(env, a, b, newer):
    assert env.main._newer(a, b) is newer


def release_list(monkeypatch, main, rels):
    seen = []

    def urlopen(url, timeout=0, context=None):
        seen.append(url)
        return io.BytesIO(json.dumps(rels if "per_page" in url else rels[1]).encode())
    monkeypatch.setattr(main.urllib.request, "urlopen", urlopen)
    return seen


def test_pre_releases_are_ignored_until_switched_on(env, monkeypatch):
    rels = [{"tag_name": "v2.0.0-rc1", "prerelease": True, "assets": []}, {"tag_name": "v1.9.0", "assets": []}]
    seen = release_list(monkeypatch, env.main, rels)
    (env.main.TOOL_DIR / "version.txt").write_text("1.0.0")
    run(env.p.check_update())
    assert env.main._LATEST["tag"] == "1.9.0" and seen[-1].endswith("/releases/latest")
    assert run(env.p.scan())["prerelease"] is False
    run(env.p.set_prerelease(True))
    assert run(env.p.scan())["prerelease"] is True
    run(env.p.check_update())  # UnhobbleX stays on the stable release even with the switch on
    assert env.main._LATEST["tag"] == "1.9.0" and seen[-1].endswith("/releases/latest")
    assert env.main._release(env.main.PLUGIN_API, env.main._prerelease())["tag_name"] == "v2.0.0-rc1"
    assert "per_page" in seen[-1]


def test_leaving_the_pre_release_channel_never_offers_a_downgrade(env, monkeypatch):
    mine = json.loads((ROOT / "package.json").read_text())["version"]
    sums = f"{'a' * 64}  decky-UnhobbleX.zip\n"
    rel = {"tag_name": "v0.0.1", "assets": [
        {"name": "decky-UnhobbleX.zip", "browser_download_url": "https://github.com/mazillka/Decky-UnhobbleX/releases/download/v0.0.1/decky-UnhobbleX.zip"},
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/mazillka/Decky-UnhobbleX/releases/download/v0.0.1/SHA256SUMS.txt"}]}
    monkeypatch.setattr(env.main.urllib.request, "urlopen",
                        lambda url, timeout=0, context=None: io.BytesIO(sums.encode() if url.endswith(".txt") else json.dumps(rel).encode()))
    r = run(env.p.plugin_update())
    assert r["version"] == mine and r["latest"] == mine


def test_demo_and_full_game_sharing_an_exe_are_told_apart(env, monkeypatch, tmp_path):
    env.install(50130, "Mafia II", "pc")
    env.install(50280, "Mafia II Demo", "pc")

    def fake_proc(cmd):
        d = tmp_path / "proc/1"
        d.mkdir(parents=True, exist_ok=True)
        (d / "cmdline").write_bytes(cmd)
        monkeypatch.setattr(env.main, "Path", lambda p: tmp_path / "proc" if p == "/proc" else Path(p))
    fake_proc(b"Z:\\run\\media\\deck\\steamapps\\common\\Mafia II Demo\\pc\\mafia2.exe\0")
    assert env.main._running(50280) is True
    assert env.main._running(50130) is False
    fake_proc(b"/home/deck/steamapps/common/Mafia II/pc/mafia2.exe\0")
    assert env.main._running(50130) is True
    assert env.main._running(50280) is False


# ---- audit fixes -------------------------------------------------------------------------------------
def test_failed_switch_off_keeps_the_saved_original(env, monkeypatch):
    m, d = env.main, env.bl2
    run(env.p.enable(49520, 5))
    copy = m.shutil.copyfile

    def disk_full(src, dst):
        Path(dst).write_bytes(Path(src).read_bytes()[:4])
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(m.shutil, "copyfile", disk_full)
    assert run(env.p.disable(49520))["ok"] is False
    assert game(env, 49520)["state"] == "enabled"  # not a cut-off file that looks like the game's own
    assert not list(d.glob("*.new"))
    monkeypatch.setattr(m.shutil, "copyfile", copy)
    assert run(env.p.disable(49520))["ok"]
    assert (d / "PhysXLoader.dll").read_bytes() == b"original loader"


def test_second_download_is_refused_and_the_lock_is_released(env, monkeypatch):
    m, z = env.main, make_zip()
    fake_release(monkeypatch, m, z, hashlib.sha256(z).hexdigest())
    fetch, second = m._fetch, []

    def during(url, dest):
        assert run(env.p.scan())["busy"] is True
        second.extend([run(env.p.install_tool()), run(env.p.plugin_download())])
        fetch(url, dest)
    monkeypatch.setattr(m, "_fetch", during)
    assert run(env.p.install_tool())["ok"]
    assert len(second) == 2 and all(not r["ok"] and "still running" in r["msg"] for r in second)
    assert run(env.p.scan())["busy"] is False
    fake_release(monkeypatch, m, z, "0" * 64)
    monkeypatch.setattr(m, "_fetch", fetch)
    run(env.p.install_tool())
    assert run(env.p.scan())["busy"] is False  # released after a failure too


def test_game_running_during_an_update_is_named_and_refreshed_once_closed(env, monkeypatch):
    m, z = env.main, make_zip()
    run(env.p.enable(49520, 5))
    fake_release(monkeypatch, m, z, hashlib.sha256(z).hexdigest())
    monkeypatch.setattr(m, "_running", lambda *_: True)
    r = run(env.p.install_tool())
    assert r["ok"] and "Borderlands 2" in r["msg"]
    run(env.p.scan())
    assert (env.bl2 / "PhysXLoader.dll").read_bytes().startswith(b"ours")  # still running: untouched
    monkeypatch.setattr(m, "_running", lambda *_: False)
    run(env.p.scan())
    assert (env.bl2 / "PhysXLoader.dll").read_bytes().startswith(b"new ") and not m.PENDING.exists()
    assert (env.bl2 / "physx_par.txt").read_text() == "5"  # the user's choice survives
    (env.bl2 / "PhysXLoader.dll").write_bytes(b"own build " + m.MARKER)
    run(env.p.scan())
    assert (env.bl2 / "PhysXLoader.dll").read_bytes().startswith(b"own build")  # a scan replaces nothing else


def test_one_unwritable_game_does_not_stop_the_others(env, monkeypatch):
    m, z = env.main, make_zip()
    arkham = env.install(200260, "Batman", "Binaries/Win32")
    for d in (env.bl2, arkham):
        (d / "PhysXLoader.dll").write_bytes(b"ours " + m.MARKER)
    fake_release(monkeypatch, m, z, hashlib.sha256(z).hexdigest())
    put = m._put

    def read_only_bl2(src, dst):
        if dst.parent == env.bl2:
            raise OSError("read-only")
        put(src, dst)
    monkeypatch.setattr(m, "_put", read_only_bl2)
    r = run(env.p.install_tool())
    assert r["ok"] and "Borderlands 2" in r["msg"] and "Batman" not in r["msg"]
    assert (arkham / "PhysXLoader.dll").read_bytes().startswith(b"new ")


@pytest.mark.parametrize("good", [True, False])
def test_plugin_zip_is_fetched_only_on_request_and_checked(env, monkeypatch, good):
    base = "https://github.com/mazillka/Decky-UnhobbleX/releases/download/v9.0.0/"
    rel = {"tag_name": "v9.0.0", "assets": [{"name": n, "browser_download_url": base + n} for n in ("decky-UnhobbleX.zip", "SHA256SUMS.txt")]}
    h = hashlib.sha256(b"zip").hexdigest() if good else "0" * 64
    seen = []

    def urlopen(url, timeout=0, context=None):
        seen.append(url)
        return io.BytesIO(b"zip" if url.endswith(".zip") else f"{h}  decky-UnhobbleX.zip".encode() if url.endswith(".txt") else json.dumps(rel).encode())
    monkeypatch.setattr(env.main.urllib.request, "urlopen", urlopen)
    assert run(env.p.plugin_update())["latest"] == "9.0.0"
    assert not any(u.endswith(".zip") for u in seen)
    r = run(env.p.plugin_download())
    staged = env.tmp / ".local/share/decky-unhobblex-plugin-update.zip"
    if good:
        assert r["ok"] and r["latest"] == "9.0.0" and r["hash"] == h and r["url"] == staged.as_uri() and staged.read_bytes() == b"zip"
    else:
        assert r["ok"] is False and "Checksum" in r["msg"] and not staged.exists()


def test_pre_release_switch_keeps_the_known_unhobblex_update(env):
    env.main._LATEST["tag"] = "10.0.0"
    run(env.p.set_prerelease(True))
    assert run(env.p.scan())["update"] is True


def test_game_whose_core_changed_while_on_can_still_be_switched_off(env):
    run(env.p.enable(49520, 5))
    for change in (lambda p: p.write_bytes(b"core from a game update"), lambda p: p.unlink()):
        change(env.bl2 / "PhysXCore.dll")
        g = game(env, 49520)
        assert g["state"] == "enabled" and "PhysX" in g["detail"]
        assert run(env.p.enable(49520, 0))["ok"] is False
    assert run(env.p.disable(49520))["ok"]
    assert (env.bl2 / "PhysXLoader.dll").read_bytes() == b"original loader"


def test_own_core_in_a_bundled_game_must_be_one_unhobblex_knows(env, metro, monkeypatch):
    (metro / "PhysXCore.dll").write_bytes(b"some other core")
    assert game(env, 43110)["state"] == "unsupported"
    assert run(env.p.enable(43110, 0))["ok"] is False and not (metro / "PhysXLoader.dll").exists()
    size = len(b"some other core")
    monkeypatch.setitem(env.main.LOCAL_CORES, "2.8.3", [(size, 1)])  # right size, wrong checksum
    assert game(env, 43110)["state"] == "unsupported"
    monkeypatch.setitem(env.main.LOCAL_CORES, "2.8.3", [(size, None)])
    assert run(env.p.enable(43110, 0))["ok"] and not (metro / "UnhobbleX_PhysX").exists()


def test_switching_off_during_the_unpack_is_refused(env, metro, monkeypatch):
    unpack, during = env.main.subprocess.run, []

    def slow_unpack(cmd, **kw):
        during.append(run(env.p.disable(43110)))
        unpack(cmd, **kw)
    monkeypatch.setattr(env.main.subprocess, "run", slow_unpack)
    assert run(env.p.enable(43110, 0))["ok"]
    assert during[0]["ok"] is False and game(env, 43110)["state"] == "enabled"
    assert run(env.p.disable(43110))["ok"]


def test_one_unreadable_game_does_not_break_the_panel_or_diagnostics(env, monkeypatch):
    env.install(43160, "Metro Last Light")
    status = env.main._status

    def failing_card(appid, d):
        if appid == 43160:
            raise OSError(5, "Input/output error")
        return status(appid, d)
    monkeypatch.setattr(env.main, "_status", failing_card)
    assert game(env, 49520)["state"] == "off"
    assert game(env, 43160)["state"] == "broken" and "Input/output error" in game(env, 43160)["detail"]
    assert "Input/output error" in run(env.p.diagnostics())["msg"]


def test_thread_count_survives_off_and_on(env):
    run(env.p.enable(49520))
    run(env.p.set_threads(49520, 5))
    run(env.p.disable(49520))
    assert not (env.bl2 / "physx_par.txt").exists()
    assert "(5 threads)" in run(env.p.enable(49520))["msg"]


def test_says_when_a_game_update_switched_it_off(env):
    run(env.p.enable(49520))
    (env.bl2 / "PhysXLoader.dll").write_bytes(b"original loader")  # Steam put it back
    g = game(env, 49520)
    assert g["state"] == "off" and g["reverted"] and "switched it off" in g["detail"]
    run(env.p.enable(49520))
    run(env.p.disable(49520))
    assert not game(env, 49520)["reverted"]  # the user's own switch-off is not reported


def test_game_already_on_is_remembered_and_old_settings_are_kept(env):
    run(env.p.set_prerelease(True))
    (env.bl2 / "PhysXLoader.dll").write_bytes(b"ours " + env.main.MARKER)  # switched on by an older version
    game(env, 49520)
    (env.bl2 / "PhysXLoader.dll").write_bytes(b"original loader")
    assert game(env, 49520)["reverted"]
    assert run(env.p.scan())["prerelease"] is True


@pytest.mark.parametrize("call", [lambda p: p.set_threads(49520, 4), lambda p: p.set_plus(49520, True)])
def test_advanced_changes_wait_for_the_running_job(env, call):
    env.main._BUSY.acquire()
    try:
        assert "still running" in run(call(env.p))["msg"]
    finally:
        env.main._BUSY.release()


def test_alice_keeps_loader_and_settings_in_physxlocal(env):
    d = env.install(19680, "Alice Madness Returns", "Binaries/Win32")
    ld = d / "PhysXLocal"
    ld.mkdir()
    (d / "PhysXCore.dll").write_bytes(CORE)
    env.main.GAMES[19680]["core"] = CORE_ID
    assert game(env, 19680)["state"] == "broken"  # no loader of its own: never add one
    assert run(env.p.enable(19680))["ok"] is False
    (ld / "PhysXLoader.dll").write_bytes(b"original loader")
    assert run(env.p.enable(19680, 6))["ok"]
    assert (ld / "PhysXLoader.dll").read_bytes().endswith(env.main.MARKER)
    assert (ld / env.main.ORIG).read_bytes() == b"original loader"
    assert run(env.p.set_plus(19680, True))["ok"] and run(env.p.set_threads(19680, 5))["ok"]
    g = game(env, 19680)
    assert g["state"] == "enabled" and g["plus_on"] and g["threads"] == 5
    assert (ld / "par_enhanced.txt").exists() and not (d / "par_enhanced.txt").exists()
    assert not (d / "PhysXLoader.dll").exists() and not (d / "physx_par.txt").exists()
    assert run(env.p.disable(19680))["ok"]
    assert (ld / "PhysXLoader.dll").read_bytes() == b"original loader"
    assert not (ld / "par_enhanced.txt").exists() and not (ld / "physx_par.txt").exists()
