# Losing positions of CRIM for partitions with at most six parts

Sanjit Singh Mehat · Independent Researcher · Research preprint · Archival release v1.0.0

**Revised edition.** The [23 August 2026 Zenodo deposit](https://doi.org/10.5281/zenodo.22070744) includes the earlier 14-page article. The 15-page revision clarifies the counting conventions, the scope of the Lean proofs and the literature comparison. The classification and certificate are unchanged.

The classification is unbounded in total size. Its scope is at most six rows or at most six columns. It determines normal-play losing positions. It does not determine arbitrary Grundy values.

## Files and checks

[Manuscript](paper.pdf) · [LaTeX](source/paper.tex) · [Check script](supplement/check.py) · [Evidence ledger](REVIEW.md) · [Provenance](PROVENANCE.md) · [Contributions and AI use](CONTRIBUTIONS.md) · [Rights](RIGHTS.md) · [Citation](CITATION.cff)

Start in a fresh extraction. Check the files before building. Use Python 3.11 or later with its standard library and TeX Live 2025 with pdfTeX, latexmk and BibTeX.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -B supplement/check.py
(cd source && latexmk -pdf -halt-on-error -interaction=nonstopmode paper.tex)
~~~

The offline check authenticates the archival supplement and all 42 entries in its manifest. It checks the table domain, Lean bit masks, status closure by literal diagram moves, printed lists, the two-, three- and four-part formulas, parity and the small Grundy examples. It calls the historical independent checker as a second path. See [expected output](supplement/verification.log).

## Optional detailed reproduction

Use a separate copy. The archive retains the original certificate, checker sources and formal project. The earlier manuscript and the complete historical deposit remain available at the DOI above.

~~~sh
work=$(mktemp -d)
tar -xzf supplement/Run012-*.tar.gz -C "$work"
cd "$work"/Run012-*/
(cd certificate && python3 -B pass3_r5_cert.py 6 66)
(cd certificate && python3 -B c403_independent_checker.py certified_tables_r1_r6.json)
(cd certificate && python3 -B c403_scope_control.py certified_tables_r1_r6.json)
(cd formalization && lake -f lakefile.audit.toml exe cache get && lake -f lakefile.audit.toml build && lake -f lakefile.audit.toml env lean -s262144 IndependentChecks.lean)
~~~

The primary historical command uses a bounded pool to construct the table, then checks closure. The output is in supplement/primary.log. The proof uses closure and the reduction in the paper. The size-60 control is unnecessary for the proof. For its optional replay and mutation controls see REPRODUCIBILITY.md within the archive.

The pinned Lean build needs the large managed thread stack in lakefile.audit.toml. Its historical runtime exceeded five hours. This edition retains the original build and axiom records. The build was not repeated for archival packaging. See REVIEW.md for the exact limits.
