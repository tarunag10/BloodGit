import json, pathlib, subprocess, tempfile
app = pathlib.Path(__file__).resolve().parents[1] / "app"
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td)
    subprocess.run(["git","init","-q",td],check=True)
    (root/"tracked.txt").write_text("tracked")
    (root/"untracked.txt").write_text("untracked")
    subprocess.run(["git","-C",td,"add","tracked.txt"],check=True)
    r=json.loads(subprocess.run([str(app),"tracked",td],text=True,capture_output=True,check=True,timeout=10).stdout)
    assert r=={"ok":True,"error":"","paths":["tracked.txt"]},r
print("host integration: real native Git index read passed")
