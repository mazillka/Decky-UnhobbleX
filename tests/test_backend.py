"""Run on any Linux box: python3 tests/test_backend.py [--net]. Stubs `decky`, uses a temp HOME."""
import asyncio, os, sys, tempfile, types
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

# fake Borderlands 2 install, set up by UnhobbleX
lib = home / ".local/share/Steam"
(lib / "steamapps").mkdir(parents=True)
(lib / "steamapps/appmanifest_49520.acf").write_text('"AppState"\n{\n\t"installdir"\t\t"Borderlands 2"\n}\n')
d = lib / "steamapps/common/Borderlands 2/Binaries/Win32"
d.mkdir(parents=True)
(d / "PhysXLoader.dll").write_text("ours")
(d / "PhysXLoader.dll.orig").write_text("original")

r = run(p.scan())
assert r["games"] == [{"appid": 49520, "name": "Borderlands 2", "setup": True, "prefix": False}], r
assert r["tool"] is False
assert run(p.open_panel(49520))["ok"] is False  # no tool yet
assert run(p.restore(49520))["ok"] is True
assert (d / "PhysXLoader.dll").read_text() == "original"
assert run(p.restore(49999))["ok"] is False
if "--net" in sys.argv:
    r = run(p.install_tool()); print(r); assert r["ok"], r
    assert run(p.scan())["tool"] is True
print("tool at", main._tool_exe())
import shutil; shutil.rmtree(home, ignore_errors=True)
print("ok")
