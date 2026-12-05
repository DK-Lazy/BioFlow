"""Adapter for the RNA_Research frozen CD4 confirmation bundle.

Everything specific to the RNA_Research layout lives here: where the frozen inputs are, how they are joined,
and which original function scores them. Step scripts only call these helpers, so another study plugs into the
same BioFlow steps by supplying its own adapter."""
import gzip, hashlib, json, sys
from pathlib import Path

import numpy as np
import pandas as pd


class Bundle:
    def __init__(self, repo):
        self.repo = Path(repo).resolve()
        self.pipe = self.repo / "pipeline"
        self.lock = self.pipe / "confirmation_preflight"
        self.data = self.pipe / "data"
        self.baseline = self.repo / "results" / "cd4" / "confirmation"
        if not (self.lock / "confirmation_freeze.json").is_file():
            sys.exit(f"not an RNA_Research checkout with the frozen bundle: {self.repo}")
        if str(self.pipe) not in sys.path:
            sys.path.insert(0, str(self.pipe))

    # --- original code, imported from the repository, never copied -------------------------------------
    def scorer(self):
        from confirmation_preflight.score_on_original_adt import digest, score
        return digest, score

    # --- paths -----------------------------------------------------------------------------------------
    @property
    def paths(self):
        return dict(
            export_receipt=self.data / "export_receipt.json",
            freeze=self.lock / "confirmation_freeze.json",
            labels=self.lock / "confirm_cell_keys.tsv.gz",
            well_map=self.data / "well_map.tsv",
            counts=self.data / "confirmation_adt.tsv.gz",
            prediction_config=self.lock / "prediction_config.json",
            predictions=self.lock / "confirmation_predictions.tsv",
            support=self.lock / "support_donors.tsv",
            scorer_source=self.lock / "score_on_original_adt.py",
            baseline_scores=self.baseline / "confirmation_scores.tsv",
            baseline_pairs=self.baseline / "confirmation_pair_losses.tsv",
        )

    def json(self, key):
        return json.loads(self.paths[key].read_text())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gz_sha256(path):
    h = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def read_tsv(path, **kw):
    return pd.read_csv(path, sep="\t", float_precision="round_trip", **kw)
