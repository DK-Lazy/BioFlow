"""Recomputations for the manuscript's panel-level claims.

Each recipe derives its value from the frozen artifacts. Nothing here copies a number out of the manuscript,
so a recipe that agrees with the text is evidence and not an echo."""
import collections, csv, statistics

PRIMARY = ["cd27", "cd28", "cd62l"]
D_DEV = 2.3108639451043658          # frozen full-development zero-difference MSE (manuscript Methods)


def _pairs(artifacts):
    with open(artifacts["pairs"]) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _scores(artifacts):
    with open(artifacts["scores"]) as f:
        return {(r["scope"], r["method"]): r for r in csv.DictReader(f, delimiter="\t")}


def _panel_mse(rows, markers, col, drop_pool=None):
    """Pools equal within an endpoint, endpoints equal across the panel: the manuscript's own rule."""
    per_endpoint = []
    for m in markers:
        pools = collections.defaultdict(list)
        for r in rows:
            if r["endpoint"] == m and r["pool"] != drop_pool:
                pools[r["pool"]].append(float(r[col]))
        if not pools:
            raise ValueError(f"no rows for endpoint '{m}'")
        per_endpoint.append(statistics.fmean(statistics.fmean(v) for v in pools.values()))
    return statistics.fmean(per_endpoint)


def panel_gain(artifacts, markers=None, method="B_star", scale="confirmation"):
    rows = _pairs(artifacts)
    markers = markers or PRIMARY
    z = _panel_mse(rows, markers, "zero")
    m = _panel_mse(rows, markers, method)
    return (z - m) / (z if scale == "confirmation" else D_DEV)


def marker_gain(artifacts, marker, method="B_star", scale="confirmation"):
    return panel_gain(artifacts, markers=[marker], method=method, scale=scale)


def leave_one_pool_out(artifacts, which="min", markers=None, method="B_star"):
    rows = _pairs(artifacts)
    markers = markers or PRIMARY
    vals = []
    for p in sorted({r["pool"] for r in rows}):
        z = _panel_mse(rows, markers, "zero", drop_pool=p)
        m = _panel_mse(rows, markers, method, drop_pool=p)
        vals.append((z - m) / z)
    return min(vals) if which == "min" else max(vals)


def direction(artifacts, scope="primary_panel", method="B_star"):
    """A sign comparison, which squared losses do not determine, so it is read from the frozen score table."""
    return float(_scores(artifacts)[(scope, method)]["direction"])


def n_pairs(artifacts, endpoint="cd27"):
    return len([r for r in _pairs(artifacts) if r["endpoint"] == endpoint])


def n_donors(artifacts, endpoint="cd27"):
    rows = [r for r in _pairs(artifacts) if r["endpoint"] == endpoint]
    return len({x for r in rows for x in (r["i"], r["j"])})


def marker_weight_in_panel(artifacts, marker, markers=None):
    """The share of the panel denominator one marker carries. The panel gain is a ratio of averaged MSEs, so a
    marker's influence is proportional to its own zero-difference MSE, not equal across markers."""
    rows = _pairs(artifacts)
    markers = markers or PRIMARY
    w = {m: _panel_mse(rows, [m], "zero") for m in markers}
    return w[marker] / sum(w.values())
