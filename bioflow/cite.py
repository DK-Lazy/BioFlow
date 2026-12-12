"""The measurement conventions a between-donor CITE-seq benchmark rests on.

These four operations decide what a "donor contrast" is, and every study that compares people on surface protein
repeats them. Keeping them here, rather than in each project's adapter, is what makes two studies comparable:
they share the definition, not just the shape of the pipeline.

  readout          counts -> a per-cell value on a fixed panel denominator
  compose          per-cell values -> one value per donor, at a FIXED cell composition
  within_pool_pairs  donors -> the contrasts that are scored (same batch only)
  donor_weights    the resampling scheme that respects donors shared across pairs

Projects own where their files live and which model emits predictions. They do not own these.
"""
import numpy as np
import pandas as pd

__all__ = ["readout", "compose", "within_pool_pairs", "donor_weights", "pair_weights",
           "pooled_mean", "gain", "interval", "direction_agreement"]


def readout(counts, panel_sum, scale=1000.0):
    """log1p(scale * count / panel_sum), the relative surface readout.

    `panel_sum` is the total over the panel's non-isotype channels, clipped at 1 so an empty cell cannot divide
    by zero. Pass counts as (cells, channels) and panel_sum as (cells,)."""
    counts = np.asarray(counts, dtype=np.float64)
    ps = np.asarray(panel_sum, dtype=np.float64)
    # A cell with no panel counts has no defined relative readout. Clipping the denominator to 1 would turn
    # counts/0 into a large positive value that looks like high expression, so those cells become nan and the
    # caller has to decide what to do with them. An all-zero cell is a true zero and stays one.
    bad = ps <= 0
    safe = np.where(bad, 1.0, ps)
    out = np.log1p(scale * counts / (safe if counts.ndim == 1 else safe[:, None]))
    if bad.any():
        nonzero = (counts > 0) if counts.ndim == 1 else (counts > 0).any(1)
        kill = bad & nonzero
        if kill.any():
            out = out.astype(np.float64, copy=True)
            out[kill] = np.nan
    return out


def compose(values, labels, weights, group=("pool", "donor", "well_role"), label_col="rna_label",
            allow_missing_strata=False):
    """Average within each (group, label) stratum, then combine strata at a FIXED composition.

    This is the step that stops a change in cell proportions from being read as a change in protein level. The
    composition `weights` must be estimated on development donors and frozen before scoring; passing the
    composition of the donors being scored defeats the purpose.

    `values` is (cells, channels) or a DataFrame; `labels` carries one row per cell with the group and label
    columns. Returns a DataFrame indexed by `group`.
    """
    group = list(group)
    if not isinstance(values, pd.DataFrame):
        values = pd.DataFrame(np.asarray(values))
    if len(values) != len(labels):
        raise ValueError(f"values has {len(values)} rows, labels has {len(labels)}")
    missing = [c for c in group + [label_col] if c not in labels.columns]
    if missing:
        raise ValueError(f"labels is missing column(s): {', '.join(missing)}")
    unseen = set(labels[label_col].unique()) - set(weights)
    if unseen:
        raise ValueError(f"no composition weight for label(s): {sorted(unseen)}")
    total = float(sum(weights.values()))
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"composition weights sum to {total:g}, not 1. Donor summaries would be on that "
                         f"scale, so contrasts between donors would be silently rescaled.")
    cols = list(values.columns)
    frame = pd.concat([labels[group + [label_col]].reset_index(drop=True),
                       values.reset_index(drop=True)], axis=1)
    strata = frame.groupby(group + [label_col], observed=True)[cols].mean()

    # A group that has no cells of some label contributes nothing for it, and a plain sum would read that
    # absence as a protein value of zero: the donor's summary is pulled toward zero in proportion to the
    # weight it is missing, and the gap shows up in every contrast as if it were biology. Refuse it.
    present = strata.index.droplevel(label_col).unique()
    have = {g: set() for g in present}
    for key in strata.index:
        have[key[:-1]].add(key[-1])
    want = set(weights)
    short = {g: sorted(want - h) for g, h in have.items() if want - h}
    if short and not allow_missing_strata:
        g, miss = next(iter(short.items()))
        raise ValueError(
            f"{len(short)} group(s) have no cells of some weighted label, e.g. {g} is missing {miss}. "
            f"Summing over the labels that are present would weight that group to "
            f"{1 - sum(weights[m] for m in miss):.3g} instead of 1, which reads as a lower protein value "
            f"rather than as a missing measurement. Drop these groups, or pass "
            f"allow_missing_strata=True to renormalise over the labels each group actually has.")

    w = strata.index.get_level_values(label_col).map(weights)
    summed = strata.mul(w, axis=0).groupby(level=group, observed=True).sum()
    if short:
        # renormalise each group over the weight it actually carries, so its value stays on the same scale
        carried = pd.Series(w, index=strata.index).groupby(level=group, observed=True).sum()
        summed = summed.div(carried, axis=0)
    return summed


def within_pool_pairs(pools):
    """Every unordered pair of donors inside the same pool, in index order.

    Contrasts are taken within a batch because a difference across batches confounds the donors with the
    processing. Returns (i, j, pool_of_pair) as integer arrays indexing the donor summaries."""
    pools = np.asarray(pools)
    i_all, j_all, p_all = [], [], []
    for p in pd.unique(pools):
        loc = np.flatnonzero(pools == p)
        i, j = np.triu_indices(len(loc), 1)
        i_all.append(loc[i]); j_all.append(loc[j]); p_all.append(np.full(len(i), p))
    if not i_all:
        return np.array([], int), np.array([], int), np.array([])
    return np.concatenate(i_all), np.concatenate(j_all), np.concatenate(p_all)


def donor_weights(n_donors, draws=10000, seed=613):
    """Bayesian bootstrap weights, with row 0 the unweighted point estimate.

    Donors are the independent unit; pairs are not, because they share donors. Returns (draws + 1, n_donors)."""
    rng = np.random.default_rng(seed)
    return np.vstack([np.ones(n_donors), rng.exponential(size=(draws, n_donors))])


def pair_weights(w, i, j):
    """A pair's weight is the product of its two donors' weights, so a pair counts only when both do."""
    return w[:, i] * w[:, j]


def pooled_mean(loss, pools, pw):
    """Mean loss with pools weighted equally, under each resampling draw.

    Equal pool weight stops a larger batch from dominating. `loss` is (pairs,), `pw` is (draws + 1, pairs)."""
    loss = np.asarray(loss, dtype=np.float64)
    if len(loss) == 0:
        raise ValueError("no pairs to average: a contrast score needs at least one within-pool pair")
    out = []
    for p in pd.unique(pools):
        m = pools == p
        sub = pw[:, m]                      # materialised once, not once per use: ~1.7x, same bits
        out.append((sub * loss[m]).sum(1) / sub.sum(1))
    return np.mean(out, axis=0)


def interval(v, lo=0.025, hi=0.975):
    """(point estimate, lower, upper) from a draw vector whose first entry is the point estimate.

    With no resampling draws the bounds are nan rather than the point estimate, so that a point reported
    without uncertainty cannot be mistaken for one with a zero-width interval."""
    v = np.asarray(v, dtype=np.float64)
    if v.size < 2:
        return float(v[0]), float("nan"), float("nan")
    return float(v[0]), float(np.quantile(v[1:], lo)), float(np.quantile(v[1:], hi))


def gain(zero_loss, model_loss, pools, pw, denominator=None):
    """Share of contrast error a predictor removes, with its interval.

    denominator=None scores on the confirmation scale (divide by the zero-difference error measured on the same
    pairs). Pass a frozen development denominator to report the pre-specified scale instead; the two differ
    whenever the scored donors carry more contrast variance than the donors the scale was fixed on, so a study
    that reports one should say which."""
    z = pooled_mean(zero_loss, pools, pw)
    m = pooled_mean(model_loss, pools, pw)
    return interval((z - m) / (z if denominator is None else float(denominator)))


def direction_agreement(predicted, measured, pools, pw):
    """How often the predictor orders two donors the way the reference does, with its interval.

    A shrunken predictor can keep almost every sign while explaining little variance, so this is reported
    beside `gain`, never instead of it. Ties in the reference count as half agreement."""
    predicted, measured = np.asarray(predicted, float), np.asarray(measured, float)
    # No claim is not a wrong claim: a predicted (or measured) value of exactly zero, and a nan either side,
    # order nothing, so they count as half. Scoring a zero as a miss would put a predictor that abstains below
    # one that guesses signs at random.
    undecided = (measured == 0) | (predicted == 0) | np.isnan(measured) | np.isnan(predicted)
    agree = np.where(undecided, 0.5, (np.sign(predicted) == np.sign(measured)).astype(float))
    return interval(pooled_mean(agree, pools, pw))
