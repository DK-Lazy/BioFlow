"""x1 extraction, checked against a file whose answer is known by construction.

The point of these tests is not that the code runs. It is that the three things that went
wrong in x0 cannot go wrong here: the legacy `__categories` layout must be read (not just
counted), the antibody columns must be located by `var/feature_types` rather than by name,
and a requested gene that is absent must be reported as absent rather than dropped.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import h5py
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(HERE, "..", "projects", "cross_cohort_liability", "steps",
                    "x1_extract_adt_block.py")

N_CELLS, N_GENES, N_AB = 40, 25, 5
N_FEAT = N_GENES + N_AB


def build_file(path: str, legacy: bool = True, ab_at_tail: bool = True) -> dict:
    rng = np.random.default_rng(0)
    dense = (rng.random((N_CELLS, N_FEAT)) < 0.4) * rng.integers(1, 20, (N_CELLS, N_FEAT))
    dense = dense.astype(np.float32)
    ab_pos = np.arange(N_GENES, N_FEAT) if ab_at_tail else np.arange(0, N_AB)
    gene_pos = np.setdiff1d(np.arange(N_FEAT), ab_pos)
    # Make one antibody column unmistakable, so a silent column mix-up shows up as a number.
    dense[:, ab_pos[0]] = 777.0

    names = np.empty(N_FEAT, dtype=object)
    names[gene_pos] = [f"GENE{i}" for i in range(gene_pos.size)]
    names[ab_pos] = [f"AB_MARK{i}" for i in range(ab_pos.size)]
    # A gene named like an antibody: a name scan would misfile it, feature_types will not.
    names[gene_pos[0]] = "AB_LOOKALIKE"

    codes = np.ones(N_FEAT, dtype=np.int8)  # 1 = Gene Expression
    codes[ab_pos] = 0                       # 0 = Antibody Capture

    with h5py.File(path, "w") as f:
        indptr = [0]
        idx, val = [], []
        for r in range(N_CELLS):
            nz = np.flatnonzero(dense[r])
            idx.extend(nz.tolist())
            val.extend(dense[r, nz].tolist())
            indptr.append(len(idx))
        for grp_name in ("layers/raw", "X"):
            g = f.create_group(grp_name)
            g.create_dataset("data", data=np.asarray(val, dtype=np.float32))
            g.create_dataset("indices", data=np.asarray(idx, dtype=np.int32))
            g.create_dataset("indptr", data=np.asarray(indptr, dtype=np.int64))
            g.attrs["shape"] = np.array([N_CELLS, N_FEAT], dtype=np.int64)

        var = f.create_group("var")
        var.create_dataset("_index", data=np.array([str(n).encode() for n in names]))
        var.create_dataset("feature_types", data=codes)
        obs = f.create_group("obs")
        obs.create_dataset("_index", data=np.array([f"cell{i}".encode() for i in range(N_CELLS)]))
        obs.create_dataset("patient_id", data=np.arange(N_CELLS, dtype=np.int32) % 4)
        obs.create_dataset("n_counts", data=dense.sum(1).astype(np.float32))
        if legacy:
            vc = var.create_group("__categories")
            vc.create_dataset("feature_types",
                              data=np.array([b"Antibody Capture", b"Gene Expression"]))
            oc = obs.create_group("__categories")
            oc.create_dataset("patient_id", data=np.array([b"P1", b"P2", b"P3", b"P4"]))
        else:
            cats = f.create_dataset("_cats_ft",
                                    data=np.array([b"Antibody Capture", b"Gene Expression"]))
            var["feature_types"].attrs["categories"] = cats.ref
    return {"dense": dense, "ab_pos": ab_pos, "gene_pos": gene_pos, "names": names}


def run_step(h5path: str, outdir: str, extra: list[str] | None = None) -> dict:
    cmd = [sys.executable, STEP, "--h5ad", h5path, "--outdir", outdir, "--n-hvg", "10"]
    cmd += extra or []
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
    with open(os.path.join(outdir, "x1_extract_receipt.json")) as fh:
        return json.load(fh)


def test_legacy_layout_and_adt_block() -> None:
    with tempfile.TemporaryDirectory() as d:
        truth = build_file(os.path.join(d, "t.h5ad"))
        os.makedirs(os.path.join(d, "out"))
        genes_file = os.path.join(d, "genes.txt")
        with open(genes_file, "w") as fh:
            fh.write("GENE3\nGENE7\nNOT_A_REAL_GENE\n")
        r = run_step(os.path.join(d, "t.h5ad"), os.path.join(d, "out"),
                     ["--genes-file", genes_file])

        assert r["shape"]["n_antibody"] == N_AB, r["shape"]
        assert r["shape"]["n_gene"] == N_GENES, r["shape"]
        assert r["shape"]["antibody_contiguous"] is True

        adt = np.load(os.path.join(d, "out", "adt_counts.npy"))
        assert adt.shape == (N_CELLS, N_AB)
        # The sentinel column must arrive intact and in position 0 of the block.
        assert np.all(adt[:, 0] == 777.0), adt[:5, 0]
        np.testing.assert_allclose(adt, truth["dense"][:, truth["ab_pos"]])

        # A gene whose NAME looks like an antibody must not be in the antibody block.
        feats = open(os.path.join(d, "out", "adt_features.tsv")).read()
        assert "AB_LOOKALIKE" not in feats, "name scan leaked into the feature_types split"

        assert r["genes"]["requested_missing"] == ["NOT_A_REAL_GENE"], r["genes"]
        assert r["genes"]["n_requested_found"] == 2, r["genes"]
        assert r["adt"]["cells_with_any_adt"] == N_CELLS

        meta = open(os.path.join(d, "out", "cell_meta.tsv")).read().splitlines()
        assert meta[0].split("\t")[0] == "cell_index"
        assert "patient_id" in meta[0]
        assert meta[1].split("\t")[meta[0].split("\t").index("patient_id")] == "P1"
        assert len(meta) == N_CELLS + 1

        # Per-cell RNA totals must count genes only, never the antibody columns.
        tot_col = meta[0].split("\t").index("total_rna_counts")
        want = truth["dense"][:, truth["gene_pos"]].sum(1)
        got = np.array([float(line.split("\t")[tot_col]) for line in meta[1:]])
        np.testing.assert_allclose(got, want, rtol=0, atol=0.5)


def test_modern_layout_gives_the_same_answer() -> None:
    with tempfile.TemporaryDirectory() as d:
        build_file(os.path.join(d, "t.h5ad"), legacy=False)
        os.makedirs(os.path.join(d, "out"))
        r = run_step(os.path.join(d, "t.h5ad"), os.path.join(d, "out"))
        assert r["shape"]["n_antibody"] == N_AB
        assert r["shape"]["n_gene"] == N_GENES


def test_antibodies_not_at_tail_are_still_found() -> None:
    """x0 looked at the head of var/_index because antibodies 'are at the tail'. Position
    is a convention, not a guarantee; feature_types is the field, so this must still work."""
    with tempfile.TemporaryDirectory() as d:
        truth = build_file(os.path.join(d, "t.h5ad"), ab_at_tail=False)
        os.makedirs(os.path.join(d, "out"))
        r = run_step(os.path.join(d, "t.h5ad"), os.path.join(d, "out"))
        assert r["shape"]["n_antibody"] == N_AB, r["shape"]
        adt = np.load(os.path.join(d, "out", "adt_counts.npy"))
        np.testing.assert_allclose(adt, truth["dense"][:, truth["ab_pos"]])


def test_gene_subset_csr_round_trips() -> None:
    with tempfile.TemporaryDirectory() as d:
        truth = build_file(os.path.join(d, "t.h5ad"))
        os.makedirs(os.path.join(d, "out"))
        run_step(os.path.join(d, "t.h5ad"), os.path.join(d, "out"))
        z = np.load(os.path.join(d, "out", "gene_subset_csr.npz"))
        from scipy.sparse import csr_matrix
        m = csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
        cols = [int(ln.split("\t")[1]) for ln in
                open(os.path.join(d, "out", "gene_subset_features.tsv")).read().splitlines()[1:]]
        np.testing.assert_allclose(m.toarray(), truth["dense"][:, cols])


if __name__ == "__main__":
    for fn in (test_legacy_layout_and_adt_block, test_modern_layout_gives_the_same_answer,
               test_antibodies_not_at_tail_are_still_found, test_gene_subset_csr_round_trips):
        fn()
        print(f"ok {fn.__name__}")
