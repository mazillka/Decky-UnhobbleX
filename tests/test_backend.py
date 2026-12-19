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

# game without its own core (Metro 2033): the core is unpacked from the bundled installer (7z stubbed here)
(lib / "steamapps/appmanifest_43110.acf").write_text('"AppState"\n{\n\t"installdir"\t\t"Metro 2033"\n}\n')
m = lib / "steamapps/common/Metro 2033"
(m / "install").mkdir(parents=True)
inst = b"HEAD" + b"MSIBYTES"
(m / "install/x.exe").write_bytes(inst)
core2 = b"core 2.8.3"
main.GAMES[43110]["bundled"] = dict(path="install/x.exe", size=len(inst), msi=(4, 8), ver="2.8.3",
                                    core=(len(core2), zlib.crc32(core2) & 0xFFFFFFFF))


def fake7z(cmd, **kw):
    out = Path(next(a for a in cmd if a.startswith("-o"))[2:])
    assert Path(cmd[-1]).read_bytes() == b"MSIBYTES"
    out.mkdir()
    for n, b in {"PhysXCore.dll.G1": b"decoy", "PhysXCore.dll.G2": core2, "NxCooking.dll.G1": b"cook G1",
                 "NxCooking.dll.G2": b"cook G2", "cudart32_30_9.dll.H": b"c32", "physxcudart64_20.dll.I": b"c64",
                 "physxcudart_20.dll.J": b"cx"}.items():
        (out / n).write_bytes(b)


main.subprocess.run, main.shutil.which = fake7z, lambda n: "/usr/bin/7z"
g = next(x for x in run(p.scan())["games"] if x["appid"] == 43110)
assert g["state"] == "off" and g["native"], g
r = run(p.enable(43110, 0)); assert r["ok"], r
pin = m / "UnhobbleX_PhysX/v2.8.3"
assert (pin / "PhysXCore.dll").read_bytes() == core2 and (pin / "PhysXCooking.dll").read_bytes() == b"cook G2"
assert sorted(x.name for x in pin.iterdir()) == ["PhysXCooking.dll", "PhysXCore.dll", "cudart32_30_9.dll", "physxcudart_20.dll"]
assert (m / "PhysXLoader.dll").read_bytes().endswith(main.MARKER) and (m / main.ADDED).exists() and not (m / main.ORIG).exists()
assert run(p.enable(43110, 0))["ok"]  # idempotent
r = run(p.disable(43110)); assert r["ok"], r
assert not (m / "PhysXLoader.dll").exists() and not (m / "UnhobbleX_PhysX").exists() and not (m / main.ADDED).exists()
(m / "install/x.exe").write_bytes(b"other")
assert next(x for x in run(p.scan())["games"] if x["appid"] == 43110)["state"] == "unsupported"
assert run(p.enable(43110, 0))["ok"] is False

if "--net" in sys.argv:
    shutil.rmtree(main.TOOL_DIR)
    r = run(p.install_tool()); print(r); assert r["ok"], r
    assert main._our_loader() and main._is_ours(main._our_loader())
    assert run(p.scan())["tool"] is True
    assert (main.TOOL_DIR / "version.txt").exists()
    sc = run(p.scan()); assert sc["version"] and sc["update"] is False, sc
    (main.TOOL_DIR / "version.txt").write_text("0.0.0")
    run(p.check_update()); sc = run(p.scan()); assert sc["update"] is True, sc

shutil.rmtree(home, ignore_errors=True)
print("ok")
