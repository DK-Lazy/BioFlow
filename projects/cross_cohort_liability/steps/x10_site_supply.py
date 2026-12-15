"""x10_site_supply -- count healthy and COVID donors per collection site. CPU, seconds.

This answers the ONE question the x9 verdict left open, and nothing else. x9 showed that
swapping the collection site, with disease state held at COVID on both sides, produces
POOLED_GAP +0.3126 -- larger than the state gap it was supposed to be a control for. The
only experiment that can still separate disease state from site is a site-MATCHED state
arm: COVID reference and healthy query drawn from the same site. Whether that arm exists
is a supply question about the 28 healthy controls, whose distribution across sites has
never been logged.

This script counts. It fits no model, correlates nothing and decides nothing beyond the
pre-registered feasibility floor below, which is stated here before the counts are seen:

  a site supplying >= MIN_HEALTHY healthy donors AND >= MIN_COVID COVID donors can carry
  a site-matched state arm at K = min(healthy_at_site, floor(covid_at_site / 4)).
  No site clears both -> `site_matched_state_arm_infeasible_by_supply`, and the x9
  verdict's section 5 stands as the result.

K = 4 * COVID per side because the x7/x9 geometry needs four disjoint COVID subsets
(S_A..S_D) plus one query set; in the site-matched arm the query is healthy, so the COVID
requirement is 4K and the healthy requirement is K.

Usage:
  python x10_site_supply.py --c1-dir /kaggle/input/x1 --outdir /kaggle/working
"""
import argparse, json, os, sys

MIN_HEALTHY = 8
MIN_COVID = 32  # 4 * MIN_HEALTHY, so a site that clears both supports K >= 8
CASE_STATES = ["Asymptomatic", "Mild", "Moderate", "Severe", "Critical"]
CONTROL_STATES = ["Healthy"]
EXCLUDED_STATES = ["LPS_90mins", "LPS_10hours", "Non_covid"]


def log(m): print(m, flush=True)


def read_tsv(path):
    with open(path) as fh:
        head = fh.readline().rstrip("\n").split("\t")
        rows = [ln.rstrip("\n").split("\t") for ln in fh]
    return head, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--c1-dir", default="/kaggle/input/x1")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--status-key", default="Status_on_day_collection_summary")
    ap.add_argument("--site-key", default="Site")
    a = ap.parse_args()

    head, rows = read_tsv(os.path.join(a.c1_dir, "cell_meta.tsv"))
    for need in (a.donor_key, a.status_key, a.site_key):
        if need not in head:
            raise SystemExit(f"cell_meta.tsv has no {need} column; x10 will not guess one")
    di, si, ti = head.index(a.donor_key), head.index(a.status_key), head.index(a.site_key)

    # donor -> status (must be unique), donor -> {site: cells}
    dstat, dsite = {}, {}
    for r in rows:
        d, st, site = r[di], r[si], r[ti]
        if d in dstat and dstat[d] != st:
            raise SystemExit(f"donor {d} carries two statuses: {dstat[d]} and {st}")
        dstat[d] = st
        dsite.setdefault(d, {})
        dsite[d][site] = dsite[d].get(site, 0) + 1

    unknown = sorted(set(dstat.values()) - set(CASE_STATES) - set(CONTROL_STATES)
                     - set(EXCLUDED_STATES))
    if unknown:
        raise SystemExit(f"unclassified status values {unknown}")

    # same modal-site rule as x9: most cells, ties alphabetical; ambiguity logged
    ambiguous = {d: sorted(v) for d, v in dsite.items() if len(v) > 1}
    site_of = {d: sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
               for d, v in dsite.items()}

    def cls(st):
        if st in CASE_STATES: return "covid"
        if st in CONTROL_STATES: return "healthy"
        return "excluded"

    table = {}
    for d, st in dstat.items():
        c = cls(st)
        table.setdefault(site_of[d], {"covid": [], "healthy": [], "excluded": []})
        table[site_of[d]][c].append(d)

    log("=" * 70)
    log("DONORS BY SITE (modal site by cell count, ties alphabetical)")
    log("=" * 70)
    log(f"{'site':<16}{'healthy':>9}{'covid':>8}{'excluded':>10}   K if arm feasible")
    out_sites = {}
    feasible = []
    for site in sorted(table):
        h, c, x = (len(table[site][k]) for k in ("healthy", "covid", "excluded"))
        ok = h >= MIN_HEALTHY and c >= MIN_COVID
        K = min(h, c // 4) if ok else None
        log(f"{site:<16}{h:>9}{c:>8}{x:>10}   {('K=' + str(K)) if ok else '-'}")
        out_sites[site] = {"healthy": h, "covid": c, "excluded": x,
                           "healthy_donors": sorted(table[site]["healthy"]),
                           "feasible": bool(ok), "K": K}
        if ok:
            feasible.append((site, K))

    tot_h = sum(v["healthy"] for v in out_sites.values())
    tot_c = sum(v["covid"] for v in out_sites.values())
    log(f"{'TOTAL':<16}{tot_h:>9}{tot_c:>8}")
    if ambiguous:
        log(f"donors whose cells span >1 site: {len(ambiguous)} -> {ambiguous}")
    else:
        log("no donor's cells span more than one site")

    log("")
    log("PRE-REGISTERED FLOOR (fixed in this file before the counts were seen):")
    log(f"  a site needs >= {MIN_HEALTHY} healthy AND >= {MIN_COVID} COVID donors")
    if feasible:
        best = max(feasible, key=lambda kv: kv[1])
        verdict = "site_matched_state_arm_feasible"
        log(f"  -> {verdict}: " + ", ".join(f"{s} (K={k})" for s, k in feasible))
        log(f"  largest: {best[0]} at K={best[1]}. x10 is pre-registrable; write the "
            f"prereg before running it.")
    else:
        verdict = "site_matched_state_arm_infeasible_by_supply"
        log(f"  -> {verdict}")
        log("  No site can hold both sides. Disease state and collection site are not "
            "separable in this cohort, and the x9 verdict's section 5 is the result.")

    out = {"min_healthy": MIN_HEALTHY, "min_covid": MIN_COVID, "sites": out_sites,
           "totals": {"healthy": tot_h, "covid": tot_c},
           "donor_site_ambiguous": ambiguous, "verdict": verdict,
           "feasible_sites": {s: k for s, k in feasible}}
    with open(os.path.join(a.outdir, "x10_site_supply.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("wrote x10_site_supply.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
