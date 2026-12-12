#!/usr/bin/env python3
"""Fetch canonical UniProt sequences for the s4 protein units.

Paced at one request per second, because the s3 run showed that unpaced queries
draw HTTP 429 and the matcher recorded throttling as "no such protein". Fails
loudly: a row that cannot be fetched after the retries is written with status
FETCH_FAILED and the script exits non-zero, so a partial map can never be
mistaken for a complete one.
"""
import argparse, csv, json, sys, time, urllib.error, urllib.request

API = "https://rest.uniprot.org/uniprotkb/{acc}?fields=accession,id,protein_name,sequence,length&format=json"
TRIES = 5


class FetchFailed(RuntimeError):
    pass


def fetch(acc, pace):
    last = None
    for i in range(TRIES):
        try:
            time.sleep(pace)
            with urllib.request.urlopen(API.format(acc=acc), timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:                      # noqa: BLE001 - reported, not swallowed
            last = e
            if i < TRIES - 1:
                time.sleep(2 ** i)
    raise FetchFailed(f"{acc}: {type(last).__name__}: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--units", required=True, help="s4_protein_units tsv")
    ap.add_argument("--out", required=True, help="output tsv")
    ap.add_argument("--fasta", help="optional fasta output")
    ap.add_argument("--pace", type=float, default=1.0, help="seconds between requests")
    a = ap.parse_args()

    with open(a.units) as f:
        units = list(csv.DictReader(f, delimiter="\t"))
    rows, failures = [], []
    for n, u in enumerate(units, 1):
        acc = u["uniprot"]
        try:
            d = fetch(acc, a.pace)
            seq = d["sequence"]["value"]
            got = d.get("primaryAccession", "")
            rows.append({
                "uniprot": acc, "fetched_accession": got, "entry": d.get("uniProtkbId", ""),
                "gene": u.get("gene", ""), "declared_length": u.get("length", ""),
                "fetched_length": str(d["sequence"]["length"]), "sequence": seq,
                "status": "OK" if got == acc else "ACCESSION_REDIRECTED",
            })
            if got != acc:
                failures.append(f"{acc}: UniProt returned {got}")
        except FetchFailed as e:
            rows.append({"uniprot": acc, "fetched_accession": "", "entry": "",
                         "gene": u.get("gene", ""), "declared_length": u.get("length", ""),
                         "fetched_length": "", "sequence": "", "status": "FETCH_FAILED"})
            failures.append(str(e))
        if n % 20 == 0:
            print(f"  {n}/{len(units)}", flush=True)

    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    if a.fasta:
        with open(a.fasta, "w") as f:
            for r in rows:
                if r["sequence"]:
                    f.write(f">{r['uniprot']}|{r['entry']}|{r['gene']}\n")
                    for i in range(0, len(r["sequence"]), 60):
                        f.write(r["sequence"][i:i + 60] + "\n")

    ok = sum(1 for r in rows if r["status"] == "OK")
    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None

    # compare numerically: the map stores length as "106.0" and UniProt returns 106,
    # so a string comparison flags every row.
    mism = [r for r in rows if r["sequence"] and num(r["declared_length"]) is not None
            and num(r["fetched_length"]) != num(r["declared_length"])]
    print(f"\nfetched {ok}/{len(rows)} cleanly")
    print(f"length disagreements vs the map: {len(mism)}")
    for r in mism[:10]:
        print(f"  {r['uniprot']} map={r['declared_length']} uniprot={r['fetched_length']}")
    if failures:
        print(f"\n{len(failures)} problems:", file=sys.stderr)
        for x in failures:
            print("  " + x, file=sys.stderr)
        sys.exit(1)
    print("all accessions resolved to themselves")


if __name__ == "__main__":
    main()
