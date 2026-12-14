# The nucleotide-input route: not reachable from here, Kaggle is the only proven one — 14 December 2026

`review/s4_is_one_fifth_done_20261214.md` found that the three unimplemented s4 features (Pangolin, Saluki,
RiboNN) are blocked a step earlier than GPU time: they need **nucleotide** sequence, and the project holds only
the 128 amino-acid sequences in `review/s4_sequences_20261212.tsv`. It named the open question as "from which
source, fetched through which route — UniProt was reachable only via the Mac, and **Ensembl has not been tried
from anywhere**."

Ensembl has now been tried. This note records the result so the question is not reopened from scratch.

## What was tried, and what happened

From the cloud session's shell, all three candidate sources were refused at the egress proxy before the request
reached them:

| host | result |
|---|---|
| `rest.ensembl.org` | `connect_rejected`, HTTP 403 — host not on this session's allowlist |
| `rest.uniprot.org` | `connect_rejected`, HTTP 403 — same |
| `eutils.ncbi.nlm.nih.gov` | `connect_rejected`, HTTP 403 — same |

This is a network-policy refusal, not a transient failure, so retrying or switching between `curl`, Python or any
other client in the same shell makes no difference — every route out of that shell goes through the same proxy.

The agent-side fetch tool was also tried against the Ensembl REST lookup endpoint. It requires a per-URL
permission from the user, and in an unattended scheduled run there is nobody to answer it; the request expired.
So that route exists interactively but **cannot be relied on from a scheduled run**.

## What this leaves

**Kaggle with internet on is the only proven route**, and it is proven: the s4 ESM-2 run pulled the 2.61 GB
`facebook/esm2_t33_650M_UR50D` checkpoint from HuggingFace during that run. Whether Ensembl specifically answers
from a Kaggle worker has not been tested — nothing here claims it does — but Kaggle is the only environment in
this project with demonstrated general outbound access.

The practical consequence for option (b) of `s4_is_one_fifth_done_20261214.md` — clear the nucleotide path and
run the three models before freezing — is that the fetch cannot be a local step feeding a Kaggle compute step,
the way s4a fed s4b. It has to be **a notebook that fetches its own transcripts**, which makes the
transcript-selection policy part of the notebook rather than part of a reviewable local table. That is worth
knowing before choosing (b): the s4a/s4b split put the input table under local review with a sha256 that the
run echoed back, and a self-fetching notebook gives that up unless it is deliberately rebuilt (fetch, write the
table, hash it, print the hash, then embed — all in one run).

The Mac remains a possible fetch host, as it was for UniProt. That was not tested here, because what the Mac can
reach is not stable across sessions and a route that has to be re-confirmed each time is not a route the protocol
can name.

## What was deliberately not done

No fetch step was written and no transcript-selection policy was chosen. Both are content of the hypothesis the
freeze is meant to bind, and the choice between (a), (b) and (c) is still the user's. This note only removes one
unknown from that choice.

## Unrelated, and still open: the npz is still single-copy

`s4_is_one_fifth_done_20261214.md` flagged that `s4_esm2.npz` exists only as the output of Kaggle notebook
`g112211/bioflow-s4-esm2-protein-liability` Version 2. It still does. The file was located on Kaggle during this
session and is intact in that notebook's output listing (`s4_esm2.npz`, beside `s4_composition.tsv` and
`s4_meta.json`), but bringing it into the repository means downloading it, and a download is an action that needs
the user's explicit go-ahead, which an unattended run cannot obtain. Left for the user to approve or to do.
