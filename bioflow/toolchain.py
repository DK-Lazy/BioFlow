"""Toolchain smoke test: install (optional) and import-and-run each registered tool, record resolved versions and
GPU visibility. Output is a receipt comparable across machines; `emit_kaggle` writes a shell script that runs the
same check inside a Kaggle GPU notebook."""
import json, subprocess, sys, time
from . import registry


def smoke(names=None, python=sys.executable, timeout=900):
    rows = []
    for n in (names or sorted(registry.TOOLS)):
        t = registry.TOOLS[n]
        t0 = time.time()
        if t["kind"] != "R" and not t.get("smoke"):
            rows.append(dict(tool=n, role=t["role"], gpu=t["gpu"], ok=None, seconds=0.0, output="",
                             error="registered, no automated smoke test yet", reference=t["ref"]))
            continue
        if t["kind"] == "R":
            cmd = ["Rscript", "-e", t["smoke_r"]]
        else:
            cmd = [python, "-c", t["smoke"]]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            ok, tail = p.returncode == 0, (p.stdout.strip().splitlines() or [""])[-1][:300]
            err = "" if ok else (p.stderr.strip().splitlines() or [""])[-1][:300]
        except Exception as e:
            ok, tail, err = False, "", repr(e)[:300]
        rows.append(dict(tool=n, role=t["role"], gpu=t["gpu"], ok=ok, seconds=round(time.time() - t0, 1),
                         output=tail, error=err, reference=t["ref"]))
    return rows


def emit_kaggle(names, out="/kaggle/working/toolchain"):
    lines = ["#!/bin/bash", "# BioFlow toolchain pressure test (Kaggle, GPU T4 x2, internet on)", "set -u",
             f"OUT={out}; mkdir -p $OUT; exec > >(tee -a $OUT/toolchain.log) 2>&1", "date; nvidia-smi -L",
             'S=$(dirname "$(find /kaggle/input -path "*bioflow/registry.py" | head -1)")/..',
             "export PYTHONPATH=$S; unset MPLBACKEND; export MPLBACKEND=Agg"]
    for n in names:
        t = registry.TOOLS[n]
        if t["kind"] in ("pip", "git", "hf") and (t.get("smoke") or t["kind"] != "git"):
            lines.append(f"echo '== install {n}'; timeout 900 pip install -q {t['pkg']} 2>&1 | tail -2")
    lines.append(f"python -m bioflow toolchain smoke {' '.join(names)} --json $OUT/toolchain_receipt.json")
    lines.append("date; echo TOOLCHAIN_DONE")
    return "\n".join(lines) + "\n"
