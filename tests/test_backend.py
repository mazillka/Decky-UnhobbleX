"""Run on any Linux box: python3 tests/test_backend.py [--net]. Stubs `decky`, uses a temp HOME.
--net also downloads the real UnhobbleX release."""
import asyncio, shutil, sys, tempfile, types, zlib
from pathlib import Path

home = Path(tempfile.mkdtemp())
stub = types.ModuleType("decky")
stub.DECKY_USER_HOME = str(home)
stub.logger = __import__("logging").getLogger("t")
sys.modules["decky"] = stub
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import main  # noqa: E402

p = main.Plugin()
run = asyncio.run

# fake Borderlands 2 install
lib = home / ".local/share/Steam"
(lib / "steamapps").mkdir(parents=True)
(lib / "steamapps/appmanifest_49520.acf").write_text('"AppState"\n{\n\t"installdir"\t\t"Borderlands 2"\n}\n')
d = lib / "steamapps/common/Borderlands 2/Binaries/Win32"
d.mkdir(parents=True)
core = b"fake physx core"
(d / "PhysXCore.dll").write_bytes(core)
(d / "PhysXLoader.dll").write_bytes(b"original loader")
main.GAMES[49520]["core"] = (len(core), zlib.crc32(core) & 0xFFFFFFFF)  # pretend this is the verified build

r = run(p.scan())
g = r["games"][0]
assert g["appid"] == 49520 and g["state"] == "off" and g["native"] and not g["prefix"], g
assert r["tool"] is False

# wrong PhysX build is refused
(d / "PhysXCore.dll").write_bytes(b"other")
assert run(p.scan())["games"][0]["state"] == "unsupported"
assert run(p.enable(49520, 0))["ok"] is False
(d / "PhysXCore.dll").write_bytes(core)

# fake downloaded tool, so enable() needs no network
tool = main.TOOL_DIR / "UnhobbleX-9.9.9"
(tool / "UnhobbleX-files/loader").mkdir(parents=True)
(tool / "UnhobbleX.exe").write_bytes(b"MZ")
(tool / "UnhobbleX-files/loader/PhysXLoader.dll").write_bytes(b"ours " + main.MARKER)

r = run(p.enable(49520, 6)); assert r["ok"], r
assert (d / "PhysXLoader.dll").read_bytes().endswith(main.MARKER)
assert (d / main.ORIG).read_bytes() == b"original loader"
assert (d / "physx_par.txt").read_text() == "6"
assert run(p.scan())["games"][0]["state"] == "enabled"
assert run(p.set_threads(49520, 99))["ok"] and (d / "physx_par.txt").read_text() == "32"
r = run(p.enable(49520, 0)); assert r["ok"] and (d / main.ORIG).read_bytes() == b"original loader"  # idempotent

r = run(p.disable(49520)); assert r["ok"], r
assert (d / "PhysXLoader.dll").read_bytes() == b"original loader"
assert not (d / "physx_par.txt").exists()
assert run(p.scan())["games"][0]["state"] == "off"
assert run(p.set_threads(49520, 4))["ok"] is False  # not enabled
assert run(p.disable(49999))["ok"] is False

if "--net" in sys.argv:
    shutil.rmtree(main.TOOL_DIR)
    r = run(p.install_tool()); print(r); assert r["ok"], r
    assert main._our_loader() and main._is_ours(main._our_loader())
    assert run(p.scan())["tool"] is True

shutil.rmtree(home, ignore_errors=True)
print("ok")
