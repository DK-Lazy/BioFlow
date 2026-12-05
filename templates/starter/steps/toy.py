import hashlib, json, sys
from pathlib import Path
import numpy as np
cmd = sys.argv[1]
if cmd == "simulate":
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); r = np.random.default_rng(0)
    x = r.normal(size=(200, 5)); y = x @ np.array([1, .5, 0, 0, 0]) + r.normal(scale=.7, size=200)
    json.dump({"synthetic_fixture": True, "x": x.tolist(), "y": y.tolist(), "train": 120}, open(out / "data.json", "w"))
elif cmd == "fit":
    from sklearn.linear_model import Ridge
    d = json.load(open(Path(sys.argv[2]) / "data.json")); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    x, y, n = np.array(d["x"]), np.array(d["y"]), d["train"]
    json.dump({"pred": Ridge(alpha=1).fit(x[:n], y[:n]).predict(x[n:]).tolist()}, open(out / "pred.json", "w"))
elif cmd == "lock":
    out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256((Path(sys.argv[2]) / "pred.json").read_bytes()).hexdigest()
    json.dump({"pred_sha256": h}, open(out / "freeze.json", "w"))
elif cmd == "score":
    d = json.load(open(Path(sys.argv[2]) / "data.json")); p = Path(sys.argv[3]) / "pred.json"; out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == json.load(open(Path(sys.argv[4]) / "freeze.json"))["pred_sha256"], "predictions changed after freeze"
    y = np.array(d["y"])[d["train"]:]; pr = np.array(json.load(open(p))["pred"])
    json.dump({"gain": float(1 - ((pr - y) ** 2).mean() / (y ** 2).mean()), "synthetic_fixture": True}, open(out / "score.json", "w"))
