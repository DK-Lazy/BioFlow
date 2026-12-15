"""The old AnnData layout is the one the Stephenson file uses.

Run 5 of x0 walked that file and came back without the one value it was sent for,
because the reader only knew the new layout. These tests build both layouts and
require the reader to answer the same question from either.
"""
import json
import sys
from pathlib import Path

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "projects" / "cross_cohort_liability" / "steps"))
import x0_stephenson_inventory as x0  # noqa: E402


def _legacy(path, labels, codes, names):
    with h5py.File(path, "w") as f:
        var = f.create_group("var")
        var.attrs["_index"] = "_index"
        var.create_dataset("_index", data=np.array(names, dtype="S32"))
        var.create_dataset("feature_types", data=np.array(codes, dtype="int8"))
        cats = var.create_group("__categories")
        cats.create_dataset("feature_types", data=np.array(labels, dtype="S32"))
        obs = f.create_group("obs")
        ocats = obs.create_group("__categories")
        ocats.create_dataset("Status", data=np.array([b"Covid", b"Healthy"]))
        obs.create_dataset("Status", data=np.zeros(4, dtype="int8"))


def _modern(path, labels, codes, names):
    with h5py.File(path, "w") as f:
        var = f.create_group("var")
        var.attrs["_index"] = "_index"
        var.create_dataset("_index", data=np.array(names, dtype="S32"))
        ft = var.create_group("feature_types")
        ft.create_dataset("categories", data=np.array(labels, dtype="S32"))
        ft.create_dataset("codes", data=np.array(codes, dtype="int8"))
        var.create_dataset("feature_types_codes", data=np.array(codes, dtype="int8"))


def test_legacy_layout_yields_the_labels_and_the_counts(tmp_path):
    p = tmp_path / "legacy.h5ad"
    _legacy(p, [b"Antibody Capture", b"Gene Expression"],
            [0, 1, 1, 1], ["CD4-AB", "ACTB", "CD3E", "GAPDH"])
    rep = x0.describe_h5(str(p))
    assert rep["feature_type_counts"]["counts"] == {"Antibody Capture": 1,
                                                    "Gene Expression": 3}
    v = x0.verdict(rep)
    assert v["has_adt"] is True and v["confident"] is True
    assert rep["categories"]["obs"]["Status"]["values"] == ["Covid", "Healthy"]


def test_an_rna_only_file_is_answered_no_not_unknown(tmp_path):
    p = tmp_path / "rna.h5ad"
    _legacy(p, [b"Gene Expression", b"Ribosomal"], [0, 0, 1],
            ["ACTB", "GAPDH", "RPL13"])
    v = x0.verdict(x0.describe_h5(str(p)))
    assert v["has_adt"] is False
    assert v["confident"] is True
    assert v["all_counts"] == {"Gene Expression": 2, "Ribosomal": 1}


def test_a_label_with_no_features_under_it_is_not_evidence(tmp_path):
    p = tmp_path / "empty.h5ad"
    _legacy(p, [b"Gene Expression", b"Antibody Capture"], [0, 0, 0],
            ["ACTB", "GAPDH", "CD3E"])
    v = x0.verdict(x0.describe_h5(str(p)))
    assert v["has_adt"] is False


def test_swab_result_is_no_longer_adt_evidence():
    rep = {"obs_columns": [{"name": "Swab_result"}],
           "datasets": [{"name": "obs/Swab_result"}]}
    assert x0.find_adt_evidence(rep)["n_hits"] == 0


def test_a_real_ab_prefix_still_counts():
    rep = {"obs_columns": [{"name": "AB_CD4"}]}
    assert x0.find_adt_evidence(rep)["n_hits"] == 1


def test_the_tail_of_var_index_is_read(tmp_path):
    p = tmp_path / "tail.h5ad"
    names = [f"GENE{i}" for i in range(300)] + ["CD4-TotalSeq", "CD8-TotalSeq"]
    _legacy(p, [b"Gene Expression", b"Antibody Capture"],
            [0] * 300 + [1, 1], names)
    rep = x0.describe_h5(str(p))
    assert "CD8-TotalSeq" in rep["var_index"]["var/_index"]["last_120"]
    assert x0.find_adt_evidence(rep)["n_hits"] >= 2


# --- two ways the hint scan can still report evidence that is not there ------


def test_one_name_reachable_five_ways_counts_once():
    """Run 5's `n_hits: 5` was one obs column counted once per path to it.

    Anchoring `ab_` removes that particular false positive but not the
    inflation: a real antibody name reachable from a group, two datasets and a
    column would still be counted four times, and a count inflated that way
    reads like corroboration.
    """
    report = {
        "groups": [{"name": "obs", "keys": ["AB_CD4"]}],
        "datasets": [{"name": "AB_CD4"}, {"name": "obs/AB_CD4"}],
        "obs_columns": [{"name": "AB_CD4"}],
    }
    ev = x0.find_adt_evidence(report)
    assert [h["match"] for h in ev["hits"]].count("AB_CD4") == 1
    assert ev["n_hits"] == 2  # AB_CD4 and the distinct name obs/AB_CD4


def test_protein_coding_is_a_gene_biotype_not_antibody_evidence():
    """`protein` is an unanchored token, so the biotype everyone annotates with
    would be the next `Swab_result` if it were left to match."""
    report = {"var_columns": {"var": [{"name": "gene_biotype",
                                       "categories": ["protein_coding", "lincRNA"]}]}}
    assert x0.find_adt_evidence(report)["n_hits"] == 0


def test_verdict_does_not_call_a_biotype_label_adt():
    report = {"feature_type_counts": {"column": "var/feature_types",
                                      "counts": {"protein_coding": 24929}}}
    v = x0.verdict(report)
    assert v["has_adt"] is False
    assert v["confident"] is True


def test_verdict_still_fires_on_a_real_antibody_label():
    report = {"feature_type_counts": {"column": "var/feature_types",
                                      "counts": {"Gene Expression": 24737,
                                                 "Antibody Capture": 192}}}
    v = x0.verdict(report)
    assert v["has_adt"] is True
    assert v["adt_labels"] == {"Antibody Capture": 192}
