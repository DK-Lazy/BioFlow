#!/usr/bin/env python3
"""Paced UniProt queries for CD-antigen verification.

Per token:
  1. Direct fetch of current accession -> authoritative cdAntigenNames for it.
  2. protein_name:"<token>" AND organism_id:9606  (size=10)
  3. <token> AND organism_id:9606                 (size=10, plain full text)
Extra fallbacks only if still unresolved.

Every request/response is cached in query_cache.json so reruns never re-hit
UniProt and an unanswered query stays visibly unanswered.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://rest.uniprot.org/uniprotkb"
FIELDS = "accession,gene_primary,protein_name"
CACHE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "query_cache.json")
PACE = 1.05          # seconds between requests
TIMEOUT = 40
RETRIES = 4
BACKOFF = [5, 15, 30, 60]

cache = {}
if os.path.exists(CACHE_PATH):
    with open(CACHE_PATH) as fh:
        cache = json.load(fh)

last_request = [0.0]


def _pace():
    delta = time.time() - last_request[0]
    if delta < PACE:
        time.sleep(PACE - delta)
    last_request[0] = time.time()


def get_json(url, label):
    """Return (ok, data_or_error). Retries 429/5xx/timeouts with backoff."""
    for attempt in range(RETRIES + 1):
        _pace()
        req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                   "User-Agent": "cd-antigen-audit/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read()
                return True, json.loads(raw)
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            err = f"HTTP {exc.code} {body}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < RETRIES:
                time.sleep(BACKOFF[attempt])
                continue
            return False, err
        except Exception as exc:  # timeout, DNS, connection reset
            err = f"{type(exc).__name__}: {exc}"
            if attempt < RETRIES:
                time.sleep(BACKOFF[attempt])
                continue
            return False, err
    return False, "exhausted retries"


def slim(data):
    out = []
    for r in data.get("results", []):
        pd = r.get("proteinDescription", {}) or {}
        rec = ((pd.get("recommendedName") or {}).get("fullName") or {}).get("value")
        cd = [x.get("value") for x in (pd.get("cdAntigenNames") or [])]
        genes = []
        for g in r.get("genes", []) or []:
            gn = (g.get("geneName") or {}).get("value")
            if gn:
                genes.append(gn)
        out.append({
            "acc": r.get("primaryAccession"),
            "gene": genes[0] if genes else None,
            "all_genes": genes,
            "recname": rec,
            "cd": cd,
        })
    return out


def run_query(token, qstr, tag):
    key = f"{token}|{tag}"
    if key in cache and cache[key].get("ok"):
        return cache[key]
    url = (f"{BASE}/search?format=json&size=10&fields={FIELDS}"
           f"&query={urllib.parse.quote(qstr)}")
    ok, payload = get_json(url, tag)
    if ok:
        rec = {"ok": True, "query": qstr, "n": len(payload.get("results", [])),
               "results": slim(payload)}
    else:
        rec = {"ok": False, "query": qstr, "error": payload}
    cache[key] = rec
    with open(CACHE_PATH, "w") as fh:
        json.dump(cache, fh, indent=1)
    return rec


def run_accession(acc):
    key = f"{acc}|entry"
    if key in cache and cache[key].get("ok"):
        return cache[key]
    url = f"{BASE}/{acc}.json?fields={FIELDS}"
    ok, payload = get_json(url, key)
    if ok:
        pd = payload.get("proteinDescription", {}) or {}
        rec = {"ok": True,
               "acc": payload.get("primaryAccession", acc),
               "gene": ((payload.get("genes") or [{}])[0].get("geneName") or {}).get("value"),
               "recname": ((pd.get("recommendedName") or {}).get("fullName") or {}).get("value"),
               "cd": [x.get("value") for x in (pd.get("cdAntigenNames") or [])]}
    else:
        rec = {"ok": False, "acc": acc, "error": payload}
    cache[key] = rec
    with open(CACHE_PATH, "w") as fh:
        json.dump(cache, fh, indent=1)
    return rec


def main():
    rows = []
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "to_verify.tsv")) as fh:
        header = fh.readline()
        for line in fh:
            if line.strip():
                parts = line.rstrip("\n").split("\t")
                rows.append({"token": parts[0], "acc": parts[1],
                             "gene": parts[2], "protein": parts[3]})

    for i, row in enumerate(rows, 1):
        tok = row["token"]
        print(f"[{i}/{len(rows)}] {tok}", flush=True)
        entry = run_accession(row["acc"])
        print(f"   entry: ok={entry.get('ok')} cd={entry.get('cd')}", flush=True)
        a = run_query(tok, f'protein_name:"{tok}" AND organism_id:9606', "qname")
        print(f"   qname: ok={a.get('ok')} n={a.get('n')}", flush=True)
        b = run_query(tok, f'{tok} AND organism_id:9606', "qtext")
        print(f"   qtext: ok={b.get('ok')} n={b.get('n')}", flush=True)

        # Does any hit (entry, qname, qtext) carry tok exactly in cdAntigenNames?
        found = []
        pool = ([entry] if entry.get("ok") else []) + \
               (a.get("results", []) if a.get("ok") else []) + \
               (b.get("results", []) if b.get("ok") else [])
        seen = set()
        for h in pool:
            acc = h.get("acc")
            if acc in seen:
                continue
            seen.add(acc)
            cds = h.get("cd") or []
            if tok in cds:
                found.append({"acc": acc, "gene": h.get("gene"), "cd": cds})

        if not found:
            # last-ditch: unquoted token alone, and gene-symbol search
            c = run_query(tok, f'{tok}', "qbare")
            print(f"   qbare: ok={c.get('ok')} n={c.get('n')}", flush=True)
            for h in (c.get("results", []) if c.get("ok") else []):
                if h.get("acc") in seen:
                    continue
                seen.add(h.get("acc"))
                if tok in (h.get("cd") or []):
                    found.append({"acc": h["acc"], "gene": h.get("gene"), "cd": h["cd"]})

        print(f"   => exact matches: {found}", flush=True)

    print("DONE", flush=True)


if __name__ == "__main__":
    main()
