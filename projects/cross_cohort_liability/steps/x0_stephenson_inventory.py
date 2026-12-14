"""x0: find out what is actually inside the Stephenson E-MTAB-10026 matrix.

This step downloads the deposited .h5ad and reports its structure. It does NOT compute
anything scientific and it does NOT decide anything. Its only job is to replace guesses
about the file's schema with the schema itself, so that the analysis step can be written
against something real.

Why it is a separate step: the file is ~7.19 GB. Writing an analysis against an assumed
layout and discovering at runtime that the ADT counts live somewhere else -- or are not
deposited at all -- wastes the download. The protocol text for E-MTAB-10026 says CITE-seq
ADT libraries were sequenced, but no deposited file NAME mentions ADT; the evidence is in
the protocol prose only. That gap is exactly what this step closes.

Run anywhere with ~20 GB of free disk and outbound HTTPS to EBI. On Kaggle, CPU is enough:
this step reads the file's structure, never its full contents, so a GPU would idle.

Usage:
    python x0_stephenson_inventory.py --remote --outdir /kaggle/working   # reads ~MB, not 7 GB
    python x0_stephenson_inventory.py --outdir /kaggle/working [--keep-h5ad]  # full download
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
from typing import Any

BIOSTUDIES_API = "https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-10026"
ACCESSION = "E-MTAB-10026"

# Tokens that, in a column name or a var name, suggest antibody-derived tags rather than RNA.
ADT_HINTS = (
    "adt", "protein", "citeseq", "cite_seq", "cite-seq", "totalseq", "total_seq",
    "antibody", "ab_", "surface", "prot",
)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def fetch_json(url: str) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def walk_files(node: Any, out: list[dict]) -> None:
    """BioStudies nests files under section.subsections to arbitrary depth."""
    if isinstance(node, dict):
        if "files" in node and isinstance(node["files"], list):
            for f in node["files"]:
                items = f if isinstance(f, list) else [f]
                for it in items:
                    if isinstance(it, dict) and "path" in it:
                        out.append(it)
        for v in node.values():
            walk_files(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_files(v, out)


def fire_url(accession: str, path: str) -> str:
    """BioStudies FIRE layout: .../fire/E-MTAB-/NNN/E-MTAB-NNNNN/Files/<path>.

    The middle directory is the last three digits of the numeric part of the accession.
    """
    num = accession.split("-")[-1]
    return f"https://ftp.ebi.ac.uk/biostudies/fire/E-MTAB-/{num[-3:]}/{accession}/Files/{path}"


def download(url: str, dest: str) -> dict:
    """Stream to disk, hashing as we go. Never loads the file into memory."""
    log(f"downloading {url}")
    h = hashlib.sha256()
    total = 0
    t0 = time.time()
    last_report = t0
    req = urllib.request.Request(url, headers={"User-Agent": "bioflow-x0/1"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as fh:
        declared = r.headers.get("Content-Length")
        declared = int(declared) if declared else None
        while True:
            chunk = r.read(1 << 22)  # 4 MiB
            if not chunk:
                break
            fh.write(chunk)
            h.update(chunk)
            total += len(chunk)
            now = time.time()
            if now - last_report > 30:
                mb = total / 1e6
                rate = mb / max(now - t0, 1e-9)
                pct = f" ({100 * total / declared:.1f}%)" if declared else ""
                log(f"  {mb:,.0f} MB{pct} at {rate:.1f} MB/s")
                last_report = now
    out = {
        "url": url,
        "bytes": total,
        "declared_bytes": declared,
        "sha256": h.hexdigest(),
        "seconds": round(time.time() - t0, 1),
    }
    if declared is not None and declared != total:
        # Report it rather than raising: a short read is a finding, and the caller
        # decides. Silently accepting a truncated 7 GB file would be the real failure.
        out["TRUNCATED"] = True
        log(f"WARNING: expected {declared} bytes, got {total}")
    log(f"downloaded {total/1e9:.2f} GB in {out['seconds']}s, sha256 {out['sha256'][:16]}...")
    return out


def describe_h5(path) -> dict:
    """Walk the HDF5 tree without materialising any matrix.

    `path` may be a local filename or an open file-like object. h5py accepts both,
    which is what lets the remote mode work: an fsspec HTTP file serves the handful
    of metadata blocks h5py asks for as Range requests, so the structure can be read
    without transferring the matrix.
    """
    import h5py

    report: dict[str, Any] = {"groups": [], "datasets": [], "attrs": {}}

    def visit(name: str, obj) -> None:
        if isinstance(obj, h5py.Group):
            report["groups"].append({
                "name": name,
                "keys": list(obj.keys())[:64],
                "attrs": {k: str(v)[:200] for k, v in obj.attrs.items()},
            })
        elif isinstance(obj, h5py.Dataset):
            report["datasets"].append({
                "name": name,
                "shape": list(obj.shape),
                "dtype": str(obj.dtype),
            })

    with h5py.File(path, "r") as f:
        report["attrs"] = {k: str(v)[:200] for k, v in f.attrs.items()}
        report["root_keys"] = list(f.keys())
        f.visititems(visit)

        # obs columns and their categories, read cheaply.
        if "obs" in f:
            obs = f["obs"]
            cols = []
            for k in list(obs.keys()):
                node = obs[k]
                entry: dict[str, Any] = {"name": k}
                if isinstance(node, h5py.Dataset):
                    entry["shape"] = list(node.shape)
                    entry["dtype"] = str(node.dtype)
                elif isinstance(node, h5py.Group):
                    entry["kind"] = "categorical"
                    entry["subkeys"] = list(node.keys())
                    if "categories" in node:
                        cats = node["categories"]
                        entry["n_categories"] = int(cats.shape[0])
                        vals = cats[: min(60, cats.shape[0])]
                        entry["categories_sample"] = [
                            v.decode() if isinstance(v, bytes) else str(v) for v in vals
                        ]
                cols.append(entry)
            report["obs_columns"] = cols

        # var columns. In a 10x CITE-seq h5ad the decisive field is usually
        # var/feature_types, whose categories separate "Gene Expression" from
        # "Antibody Capture". A name scan alone would miss it.
        for vgrp in ("var", "raw/var"):
            if vgrp in f and isinstance(f[vgrp], h5py.Group):
                vcols = []
                for k in list(f[vgrp].keys()):
                    node = f[vgrp][k]
                    entry: dict[str, Any] = {"name": k}
                    if isinstance(node, h5py.Dataset):
                        entry["shape"] = list(node.shape)
                        entry["dtype"] = str(node.dtype)
                    elif isinstance(node, h5py.Group):
                        entry["kind"] = "categorical"
                        entry["subkeys"] = list(node.keys())
                        if "categories" in node:
                            cats = node["categories"]
                            entry["n_categories"] = int(cats.shape[0])
                            vals = cats[: min(60, cats.shape[0])]
                            entry["categories_sample"] = [
                                v.decode() if isinstance(v, bytes) else str(v) for v in vals
                            ]
                    vcols.append(entry)
                report.setdefault("var_columns", {})[vgrp] = vcols

        # var names: the decisive question is whether antibody names appear anywhere.
        for vpath in ("var/_index", "var/index", "raw/var/_index"):
            if vpath in f:
                d = f[vpath]
                names = [v.decode() if isinstance(v, bytes) else str(v) for v in d[: min(400, d.shape[0])]]
                report.setdefault("var_index", {})[vpath] = {
                    "n": int(d.shape[0]),
                    "first_60": names[:60],
                }

    return report


def open_remote(url: str):
    """Open the deposited file over HTTP without downloading it.

    EBI's server answers Range requests (verified: 206 with Content-Range on this
    exact URL), so h5py can read the superblock, the object headers and the group
    B-trees -- a few MB -- and leave the ~7 GB of matrix data on the server. The
    first attempt at this step downloaded the whole file and the transfer was cut
    off at 0.82 GB, which is the failure this mode removes rather than retries.
    """
    import fsspec

    fs = fsspec.filesystem("http", block_size=4 * 1024 * 1024)
    return fs.open(url, "rb")


def find_adt_evidence(report: dict) -> dict:
    """Collect every place in the file that looks like it carries ADT, with the evidence."""
    hits: list[dict] = []

    def note(where: str, what: str) -> None:
        low = what.lower()
        for t in ADT_HINTS:
            if t in low:
                hits.append({"where": where, "match": what, "token": t})
                return

    for g in report.get("groups", []):
        note("group", g["name"])
        for k in g.get("keys", []):
            note(f"group:{g['name']}", k)
    for d in report.get("datasets", []):
        note("dataset", d["name"])
    for c in report.get("obs_columns", []):
        note("obs_column", c["name"])
        for cat in c.get("categories_sample", []):
            note(f"obs_category:{c['name']}", cat)
    for vgrp, vcols in report.get("var_columns", {}).items():
        for c in vcols:
            note(f"var_column:{vgrp}", c["name"])
            for cat in c.get("categories_sample", []):
                note(f"var_category:{vgrp}/{c['name']}", cat)
    for vpath, v in report.get("var_index", {}).items():
        for n in v.get("first_60", []):
            note(f"var:{vpath}", n)

    return {"n_hits": len(hits), "hits": hits[:200]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--keep-h5ad", action="store_true",
                    help="keep the downloaded matrix (it is ~7 GB; Kaggle output is capped)")
    ap.add_argument("--h5ad", default=None, help="use an already-downloaded file instead of fetching")
    ap.add_argument("--remote", action="store_true",
                    help="read the structure over HTTP Range requests instead of downloading")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    result: dict[str, Any] = {"accession": ACCESSION, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    log("fetching study metadata from BioStudies")
    study = fetch_json(BIOSTUDIES_API)
    files: list[dict] = []
    walk_files(study, files)
    result["files"] = [{"path": f.get("path"), "size": f.get("size"), "type": f.get("type")} for f in files]
    log(f"study lists {len(files)} files")
    for f in result["files"]:
        log(f"  {f['size']:>14} {f['path']}")

    h5ads = [f for f in result["files"] if str(f["path"]).endswith(".h5ad")]
    if not h5ads:
        log("FAIL: no .h5ad in the study file list. Nothing to inventory.")
        result["status"] = "NO_H5AD_IN_STUDY"
        with open(os.path.join(args.outdir, "x0_inventory.json"), "w") as fh:
            json.dump(result, fh, indent=1)
        return 2

    target = max(h5ads, key=lambda f: int(f["size"] or 0))
    result["target_file"] = target
    log(f"target: {target['path']} ({int(target['size'])/1e9:.2f} GB)")

    handle = None
    if args.remote:
        url = fire_url(ACCESSION, target["path"])
        log(f"remote mode: reading structure over Range requests from {url}")
        result["download"] = {"mode": "remote_range", "url": url}
        local = None
        handle = open_remote(url)
    elif args.h5ad:
        local = args.h5ad
        log(f"using existing file {local}")
        result["download"] = {"skipped": True, "path": local}
    else:
        local = os.path.join("/tmp", os.path.basename(target["path"]))
        url = fire_url(ACCESSION, target["path"])
        try:
            result["download"] = download(url, local)
        except Exception as e:  # noqa: BLE001 - the error text is the finding
            log(f"FAIL: download error: {type(e).__name__}: {e}")
            result["status"] = "DOWNLOAD_FAILED"
            result["download_error"] = f"{type(e).__name__}: {e}"
            result["attempted_url"] = url
            with open(os.path.join(args.outdir, "x0_inventory.json"), "w") as fh:
                json.dump(result, fh, indent=1)
            return 3

    # A truncated download is not a file to describe. The first run of this step
    # went on to h5py anyway and died inside it; the status below says what happened.
    if not args.remote and result.get("download", {}).get("TRUNCATED"):
        log("FAIL: the transfer was short. Not describing a truncated file.")
        result["status"] = "DOWNLOAD_TRUNCATED"
        with open(os.path.join(args.outdir, "x0_inventory.json"), "w") as fh:
            json.dump(result, fh, indent=1)
        return 4

    log("describing HDF5 structure")
    report = describe_h5(handle if handle is not None else local)
    result["h5"] = report
    result["adt_evidence"] = find_adt_evidence(report)
    log(f"ADT-looking names found: {result['adt_evidence']['n_hits']}")
    for h in result["adt_evidence"]["hits"][:40]:
        log(f"  {h['where']}: {h['match']}")

    result["status"] = "OK"
    result["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = os.path.join(args.outdir, "x0_inventory.json")
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1)
    log(f"wrote {out}")

    # A compact human-readable summary, so the log alone answers the question.
    log("--- SUMMARY ---")
    log(f"root keys: {report.get('root_keys')}")
    for vgrp, vcols in report.get("var_columns", {}).items():
        for c in vcols:
            note(f"var_column:{vgrp}", c["name"])
            for cat in c.get("categories_sample", []):
                note(f"var_category:{vgrp}/{c['name']}", cat)
    for vpath, v in report.get("var_index", {}).items():
        log(f"{vpath}: n={v['n']} first={v['first_60'][:12]}")
    log(f"obs columns: {[c['name'] for c in report.get('obs_columns', [])]}")
    log(f"datasets: {len(report.get('datasets', []))}, groups: {len(report.get('groups', []))}")

    for vgrp, vcols in report.get("var_columns", {}).items():
        log(f"{vgrp} columns: {[c['name'] for c in vcols]}")
        for c in vcols:
            if c.get("categories_sample"):
                log(f"  {vgrp}/{c['name']} categories: {c['categories_sample'][:12]}")

    if handle is not None:
        handle.close()
    if local and not args.keep_h5ad and not args.h5ad:
        os.remove(local)
        log("removed the downloaded matrix (pass --keep-h5ad to keep it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
