# Retrieving `rna_atlas.tsv`: the file is pinned, the transfer is not — 13 December 2026

> **Resolved, 13 December 2026.** The download dialog was answered; the file reached `~/Downloads`, its
> sha256 matched the hash below exactly, and it is now committed as `results/rna_atlas.tsv`. See
> `review/rna_atlas_committed_20261213.md`. What this note establishes about the file's identity and about
> which routes do not work is unchanged and still worth keeping.

`review/s5_blocker_corrected_20261213.md` names this as worth doing regardless of the open questions: the
outcome variable of the whole confirmatory design (`rna_gain`, 140 channels, full precision) exists only as a
Kaggle notebook output and not in the repository. This run attempted the transfer. It got as far as proving
exactly which bytes are wanted, and stopped one click short of having them.

## What was done

A new Kaggle notebook, `g112211/notebookdc4aa9ff54` (CPU, draft session, zero GPU hours), with the output of
`g112211/notebook2bb1a118d4` attached as an input. It located the file and measured it:

| | value |
|---|---|
| path | `/kaggle/input/notebooks/g112211/notebook2bb1a118d4/results_s2/s2/rna_atlas.tsv` |
| bytes | 46,544 |
| sha256 | `9a0c2b04d29e422b127256202b28e0b7c325e24c07c95bf52a4852d8afd784b3` |
| lines | 141 — a header plus **140** channels |

The header it printed is, in order:

```
feature  isotype_control  mean_count  detection  rna_gain  rna_gain_lo  rna_gain_hi
repeat_gain  repeat_gain_lo  repeat_gain_hi  rna_r  rna_r_lo  rna_r_hi
repeat_r  repeat_r_lo  repeat_r_hi  cell_r_wellA
```

That is the same 17 columns the earlier note read off the output viewer, now confirmed by the file itself
rather than by a rendered page, and the 46,544 bytes match the size the viewer reported. The sha256 is the
useful part: whenever this file does reach the repository, by any route, it can be checked against this hash,
and a transfer that silently mangled or truncated it will not pass.

## Why it is still not here, and what the remaining step is

Three routes were tried.

1. **Reading the value out of the notebook log.** The cell printed the whole file as gzip+base64 (28,852
   characters, 145 chunks) so it could be transcribed and verified against the hash. The notebook editor runs
   in a cross-origin iframe, so the log text cannot be read programmatically — only photographed. Transcribing
   28,852 characters from screenshots is not a transfer, it is a source of errors with a checksum attached,
   so it was not attempted.
2. **The output file preview.** The file was copied to `/kaggle/working/rna_atlas.tsv` (same sha256, checked)
   so it would appear in the editor's Output panel. That panel lists the file but renders no readable preview
   of its contents.
3. **Download.** The panel's own Download action was used. It raised a save dialog on the Mac. **This session
   was scheduled and unattended, so nobody answered it**, and the file is not in `~/Downloads`.

**The remaining step is one click, and it needs a person at the machine.** The notebook is saved with the input
already attached and the file already written, so:

> open `https://www.kaggle.com/code/g112211/notebookdc4aa9ff54/edit`, find `rna_atlas.tsv` under Output →
> `/kaggle/working` in the right sidebar, use its ⋮ → Download, and accept the save.

The file then lands in `~/Downloads`, which is a connected folder, and a later session can check it against the
hash above and commit it to `results/`. A save dialog may still be sitting open on the Mac from this run.

## What was not done

No decision was taken about the three open questions in `s5_blocker_corrected_20261213.md` — whether cognate-gene
detection stays in the baseline, whether s5 is written against the committed tables or s2's raw path, and where
the exposure ledger should live. Nothing in `protocol.json` was touched. No s5 code was written. The notebook
was left private.
