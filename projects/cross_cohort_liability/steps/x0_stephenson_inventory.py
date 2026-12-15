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
import re
import sys
import time
import urllib.request
from typing import Any

BIOSTUDIES_API = "https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-10026"
ACCESSION = "E-MTAB-10026"

# Tokens that, in a column name or a var name, suggest antibody-derived tags rather than RNA.
ADT_HINTS = (
    "adt", "protein", "citeseq", "cite_seq", "cite-seq", "totalseq", "total_seq",
    "antibody", "surface", "prot",
)

# "ab_" was in the list above until run 5. It matched nothing but "Swab_result",
# five times, and those five hits were the whole of that run's "ADT evidence".
# A token that short needs a boundary in front of it or it is noise.
ADT_HINT_RE = re.compile(r"(?:^|[^a-z])ab_", re.I)

# Phrases that contain a hint token but are ordinary RNA annotation. Anchoring
# "ab_" fixed the token that misfired in run 5; "protein" is the one that would
# misfire next, because "protein_coding" is a gene biotype and appears all over
# ordinary var annotation. Trading one false positive for a more convincing one
# is not a fix.
ADT_BENIGN = ("protein_coding", "protein-coding", "protein coding")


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


def mirror_urls(accession: str, path: str) -> list[str]:
    """Every address the same deposited file is served from.

    ftp.ebi.ac.uk refuses connections intermittently -- seen as an instant
    ECONNREFUSED from two independent clients on two different networks within
    the same hour, while other requests to the same URL succeeded. A second host
    serving the same bytes is cheaper than guessing how long the first one will
    be unwell.
    """
    # The www host 302-redirects to the ftp host, so this is not a second copy
    # of the bytes -- it is a second way in, kept because it costs one line and
    # the redirect target may be resolved differently from a given network.
    return [
        fire_url(accession, path),
        f"https://www.ebi.ac.uk/biostudies/files/{accession}/{path}",
    ]


def download(urls, dest: str, max_attempts: int = 60) -> dict:
    """Stream to disk, resuming with Range after a dropped connection.

    ftp.ebi.ac.uk refuses a large, random fraction of connections and cuts
    transfers part-way (run 1 stopped at 821 MB of 7.19 GB). A single stream
    therefore cannot finish this file. Each attempt appends from the byte we
    already have, so every attempt makes progress and the retry count is a
    budget for drops, not for restarts.
    """
    if isinstance(urls, str):
        urls = [urls]
    h = hashlib.sha256()
    total = 0
    t0 = time.time()
    last_report = t0
    declared = None
    attempts = []
    open(dest, "wb").close()

    for attempt in range(max_attempts):
        url = urls[attempt % len(urls)]
        headers = {"User-Agent": "bioflow-x0/1"}
        if total:
            headers["Range"] = f"bytes={total}-"
        req = urllib.request.Request(url, headers=headers)
        got_this_attempt = 0
        try:
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "ab") as fh:
                status = r.status
                if total and status != 206:
                    # The server ignored our Range. Appending its body would
                    # corrupt the file, so refuse rather than write garbage.
                    raise RuntimeError(f"resume refused: expected 206, got {status}")
                if declared is None:
                    cr = r.headers.get("Content-Range")
                    if cr and "/" in cr:
                        declared = int(cr.rsplit("/", 1)[1])
                    elif r.headers.get("Content-Length"):
                        declared = int(r.headers["Content-Length"])
                while True:
                    chunk = r.read(1 << 22)  # 4 MiB
                    if not chunk:
                        break
                    fh.write(chunk)
                    h.update(chunk)
                    total += len(chunk)
                    got_this_attempt += len(chunk)
                    now = time.time()
                    if now - last_report > 30:
                        mb = total / 1e6
                        rate = mb / max(now - t0, 1e-9)
                        pct = f" ({100 * total / declared:.1f}%)" if declared else ""
                        log(f"  {mb:,.0f} MB{pct} at {rate:.1f} MB/s overall")
                        last_report = now
        except Exception as e:  # noqa: BLE001 - a drop is expected here; record and resume
            attempts.append({"attempt": attempt, "url": url, "bytes": got_this_attempt,
                             "error": f"{type(e).__name__}: {e}"})
            log(f"  attempt {attempt}: +{got_this_attempt/1e6:,.0f} MB then {type(e).__name__}: {e}")
            time.sleep(min(20, 1.5 ** min(attempt, 8)))
            continue

        attempts.append({"attempt": attempt, "url": url, "bytes": got_this_attempt})
        if declared is not None and total >= declared:
            break
        if got_this_attempt == 0:
            # A clean EOF that delivered nothing, short of the declared size.
            log(f"  attempt {attempt}: clean EOF with 0 bytes at {total:,}")
            time.sleep(min(20, 1.5 ** min(attempt, 8)))
        if declared is None:
            break  # no declared size and a clean end: nothing to resume against

    out = {
        "urls": urls,
        "bytes": total,
        "declared_bytes": declared,
        "sha256": h.hexdigest(),
        "seconds": round(time.time() - t0, 1),
        "attempts": attempts,
        "n_attempts": len(attempts),
    }
    if declared is not None and declared != total:
        out["TRUNCATED"] = True
        log(f"WARNING: expected {declared} bytes, got {total} after {len(attempts)} attempts")
    log(f"downloaded {total/1e9:.2f} GB in {out['seconds']}s over {len(attempts)} attempt(s), "
        f"sha256 {out['sha256'][:16]}...")
    return out



def _decode(v) -> str:
    return v.decode() if isinstance(v, bytes) else str(v)


def read_legacy_categories(f, max_values: int = 200) -> dict:
    """Read <grp>/__categories/<col> -- the pre-0.8 AnnData place for category labels.

    Every one of these is tiny (the largest here is 130 patient ids), so all of them
    are read in full up to max_values. Reading them is what turns a column of int8
    codes into something a human can check.
    """
    out: dict[str, dict] = {}
    for grp in ("obs", "var", "raw/var"):
        node = f"{grp}/__categories"
        if node not in f:
            continue
        cats: dict[str, dict] = {}
        for col in list(f[node].keys()):
            d = f[node][col]
            n = int(d.shape[0])
            cats[col] = {
                "n": n,
                "values": [_decode(v) for v in d[: min(max_values, n)]],
                "truncated": n > max_values,
            }
        out[grp] = cats
    return out


def count_feature_types(f) -> dict:
    """How many features carry each feature_types label.

    Returns {} when the field is absent -- which is itself an answer: a file with no
    feature_types column and no antibody names is an RNA-only matrix.
    """
    for col, catpath in (
        ("var/feature_types", "var/__categories/feature_types"),
        ("raw/var/feature_types", "raw/var/__categories/feature_types"),
    ):
        if col not in f:
            continue
        codes = f[col][:]
        if catpath in f:
            labels = [_decode(v) for v in f[catpath][:]]
        else:
            # New layout: the labels sit beside the codes.
            grp = col.rsplit("/", 1)[0] + "/feature_types"
            labels = (
                [_decode(v) for v in f[grp]["categories"][:]]
                if grp in f and "categories" in f[grp]
                else []
            )
        counts: dict[str, int] = {}
        for i, lab in enumerate(labels):
            counts[lab] = int((codes == i).sum())
        return {"column": col, "labels": labels, "counts": counts,
                "n_features": int(codes.shape[0])}
    return {}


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

        # The decisive field. In a 10x CITE-seq h5ad var/feature_types separates
        # "Gene Expression" from "Antibody Capture", and that -- not a name scan --
        # settles whether ADT counts are in the file.
        #
        # Run 5 read the schema of this field and never read its values, because the
        # code below only looked for a per-column "categories" dataset. This file is
        # written in the OLD AnnData layout, where the labels live one level up, in
        # <grp>/__categories/<col>, and the column itself holds int8 codes. So the
        # one question the step exists to answer came back unanswered. Read both
        # layouts, and read the codes too: a label with zero features under it is
        # not evidence of anything.
        report["categories"] = read_legacy_categories(f)
        report["feature_type_counts"] = count_feature_types(f)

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
                n = int(d.shape[0])
                tail = [v.decode() if isinstance(v, bytes) else str(v)
                        for v in d[max(0, n - 120):]]
                report.setdefault("var_index", {})[vpath] = {
                    "n": n,
                    "first_60": names[:60],
                    # In a 10x multi-feature matrix the antibody features are appended
                    # after the genes. Run 5 read the head only, where they cannot be.
                    "last_120": tail,
                }

    return report


class RangeFile:
    """A read-only, seekable file over HTTP Range requests.

    h5py accepts any object with read/seek/tell, and reading an HDF5 file's
    structure touches only the superblock, the object headers and the group
    B-trees -- a few MB out of 7.19 GB. So the structure can be read without
    moving the matrix.

    Written against urllib on purpose. fsspec's HTTP filesystem goes through
    aiohttp, which ignores the http_proxy/https_proxy environment variables
    unless told to trust them; on Kaggle that turns into a bare
    ConnectionRefusedError against EBI's address while urllib, which does read
    those variables, reaches the same URL. Using one HTTP stack for the metadata
    probe and the file read removes that whole class of surprise.
    """

    def __init__(self, url, block: int = 4 * 1024 * 1024, max_blocks: int = 256):
        self.urls = [url] if isinstance(url, str) else list(url)
        self.url = self.urls[0]
        self.block = block
        self.max_blocks = max_blocks
        self._cache: dict[int, bytes] = {}
        self._pos = 0
        self.requests = 0
        self.bytes_fetched = 0
        self.size = self._head_size()

    def _head_size(self) -> int:
        errors = []
        for u in list(self.urls):
            try:
                req = urllib.request.Request(u, method="HEAD")
                with urllib.request.urlopen(req, timeout=120) as r:
                    n = r.headers.get("Content-Length")
                    if n is None:
                        raise RuntimeError("no Content-Length; cannot seek")
                    if r.headers.get("Accept-Ranges", "").lower() != "bytes":
                        log(f"WARNING: {u} does not advertise Accept-Ranges: bytes")
                self.url = u
                if u != self.urls[0]:
                    log(f"using mirror {u}")
                return int(n)
            except Exception as e:  # noqa: BLE001 - try the next mirror, report all
                errors.append(f"{u}: {type(e).__name__}: {e}")
        raise RuntimeError("no mirror answered HEAD:\n  " + "\n  ".join(errors))

    def _fetch(self, idx: int) -> bytes:
        if idx in self._cache:
            return self._cache[idx]
        start = idx * self.block
        end = min(start + self.block, self.size) - 1
        if end < start:
            return b""
        last = None
        # ftp.ebi.ac.uk refuses roughly four connections in ten, instantly and at
        # random: 6 of 10 identical range requests succeeded in a back-to-back
        # test, the failures all ECONNREFUSED within ~100 ms. Five tries left a
        # one-in-a-hundred chance of losing a block, and a run did lose one.
        # Twelve tries makes that about one in sixty thousand per block, and
        # costs nothing when the refusals are instant.
        attempts = 12
        for attempt in range(attempts):
            # Rotate through the mirrors rather than hammering one host that is
            # refusing connections: the refusal is per-host and comes back instantly.
            url = self.urls[attempt % len(self.urls)]
            try:
                req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    status, data = r.status, r.read()
                if url != self.url:
                    log(f"switched to mirror {url}")
                    self.url = url
                break
            except Exception as e:  # noqa: BLE001 - transient errors are retried, then reported
                last = e
                time.sleep(min(15, 1.5 ** attempt))
        else:
            raise RuntimeError(
                f"range {start}-{end} failed after {attempts} tries across "
                f"{len(self.urls)} mirrors: {last}"
            )

        if status == 200 and len(data) == self.size:
            # The server ignored Range and sent the whole file. Honour the request
            # by slicing, rather than failing: correct, if wasteful.
            if not getattr(self, "_warned_no_range", False):
                log("WARNING: server ignored Range and returned the whole file")
                self._warned_no_range = True
            data = data[start: end + 1]
        elif len(data) != end - start + 1:
            # Not transient: retrying a server that will not serve ranges wastes
            # time and hides the reason. Say what happened and stop.
            raise RuntimeError(
                f"range {start}-{end}: server returned status {status} with "
                f"{len(data)} bytes, expected {end - start + 1}"
            )
        self.requests += 1
        self.bytes_fetched += len(data)
        if len(self._cache) >= self.max_blocks:
            self._cache.pop(next(iter(self._cache)))
        self._cache[idx] = data
        return data

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = self.size - self._pos
        n = max(0, min(n, self.size - self._pos))
        out = bytearray()
        while n > 0:
            idx = self._pos // self.block
            off = self._pos % self.block
            chunk = self._fetch(idx)[off: off + n]
            if not chunk:
                break
            out += chunk
            self._pos += len(chunk)
            n -= len(chunk)
        return bytes(out)

    def seek(self, offset: int, whence: int = 0) -> int:
        base = {0: 0, 1: self._pos, 2: self.size}[whence]
        self._pos = max(0, min(base + offset, self.size))
        return self._pos

    def tell(self) -> int:
        return self._pos

    def seekable(self) -> bool:
        return True

    def readable(self) -> bool:
        return True

    def writable(self) -> bool:
        return False

    def close(self) -> None:
        self._cache.clear()


def open_remote(url) -> "RangeFile":
    """Open the deposited file over HTTP without downloading it."""
    fh = RangeFile(url)
    log(f"remote handle open: {fh.size:,} bytes declared, {fh.block//(1024*1024)} MB blocks")
    return fh


def find_adt_evidence(report: dict) -> dict:
    """Collect every place in the file that looks like it carries ADT, with the evidence."""
    hits: list[dict] = []

    seen: set = set()

    def note(where: str, what: str) -> None:
        low = what.lower()
        if any(b in low for b in ADT_BENIGN):
            return

        def record(token: str) -> None:
            # One name is one piece of evidence however many places in the file
            # it is reachable from. Run 5's "five hits" were one obs column
            # counted once per path that led to it, and a count inflated that
            # way reads like corroboration when there is none.
            if (what, token) in seen:
                return
            seen.add((what, token))
            hits.append({"where": where, "match": what, "token": token})

        for t in ADT_HINTS:
            if t in low:
                record(t)
                return
        if ADT_HINT_RE.search(low):
            record("ab_")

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
        for n in v.get("first_60", []) + v.get("last_120", []):
            note(f"var:{vpath}", n)
    for grp, cats in report.get("categories", {}).items():
        for col, c in cats.items():
            for val in c.get("values", []):
                note(f"category:{grp}/{col}", val)

    return {"n_hits": len(hits), "hits": hits[:200]}


def verdict(report: dict) -> dict:
    """Decide the one question, on the feature_types labels and nothing else.

    A name scan can only ever raise a suspicion. The labels, with a non-zero count
    under them, are the evidence. "unreadable" is a real outcome and is not the same
    as "no": it means the field was never read, and nothing follows from it.
    """
    ft = report.get("feature_type_counts") or {}
    if not ft:
        return {"has_adt": False, "basis": "no feature_types column in the file",
                "confident": bool(report.get("var_index"))}
    adt = {lab: n for lab, n in ft.get("counts", {}).items()
           if any(t in lab.lower() for t in ("antibody", "protein", "adt", "capture"))
           and not any(b in lab.lower() for b in ADT_BENIGN)
           and n > 0}
    if adt:
        return {"has_adt": True, "basis": "feature_types labels", "adt_labels": adt,
                "all_counts": ft["counts"], "column": ft["column"], "confident": True}
    return {"has_adt": False, "basis": "feature_types labels",
            "all_counts": ft["counts"], "column": ft["column"], "confident": True}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--keep-h5ad", action="store_true",
                    help="keep the downloaded matrix (it is ~7 GB; Kaggle output is capped)")
    ap.add_argument("--h5ad", default=None, help="use an already-downloaded file instead of fetching")
    ap.add_argument("--workdir", default="/tmp",
                    help="where the ~7 GB matrix is written while it is read")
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
        urls = mirror_urls(ACCESSION, target["path"])
        log(f"remote mode: reading structure over Range requests, mirrors: {urls}")
        result["download"] = {"mode": "remote_range", "urls": urls}
        local = None
        handle = open_remote(urls)
    elif args.h5ad:
        local = args.h5ad
        log(f"using existing file {local}")
        result["download"] = {"skipped": True, "path": local}
    else:
        local = os.path.join(args.workdir, os.path.basename(target["path"]))
        urls = mirror_urls(ACCESSION, target["path"])
        log(f"download mode: sequential with Range resume, mirrors: {urls}")
        try:
            result["download"] = download(urls, local)
        except Exception as e:  # noqa: BLE001 - the error text is the finding
            log(f"FAIL: download error: {type(e).__name__}: {e}")
            result["status"] = "DOWNLOAD_FAILED"
            result["download_error"] = f"{type(e).__name__}: {e}"
            result["attempted_url"] = urls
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
    result["verdict"] = verdict(report)
    log(f"feature_types: {json.dumps(result['verdict'].get('all_counts', {}))}")
    log(f"VERDICT has_adt={result['verdict']['has_adt']} "
        f"basis={result['verdict']['basis']}")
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
        log(f"range reads: {handle.requests} requests, {handle.bytes_fetched/1e6:.1f} MB "
            f"of {handle.size/1e9:.2f} GB")
        result["download"]["served_by"] = handle.url
        result["download"]["range_requests"] = handle.requests
        result["download"]["bytes_fetched"] = handle.bytes_fetched
        handle.close()
    if local and not args.keep_h5ad and not args.h5ad:
        os.remove(local)
        log("removed the downloaded matrix (pass --keep-h5ad to keep it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
