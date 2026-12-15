# Versions of the paper

**The no-show paradox with five alternatives: nine voters suffice, six do not**

| Version | Date | Where | What changed |
|---|---|---|---|
| **1.2** (latest) | 11 December 2026 | Zenodo [10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400) · [GitHub release v1.2](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/releases/tag/v1.2) · [hexagon:2612.01275v1](https://hexagonmath.org/2612.01275v1) | Adds the Lean 4 proof of the nine-voter impossibility. The mathematics is unchanged. |
| 1.1 | 6 December 2026 | Zenodo [10.5281/zenodo.24874488](https://doi.org/10.5281/zenodo.24874488) · [GitHub release v1.1](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/releases/tag/v1.1) | First archived version. |

All archived versions: <https://doi.org/10.5281/zenodo.24874487>

## Which copy is which

Hexagon numbers its own deposits, so “v1” there is its first deposit, not an older paper. It contains version 1.2 of the manuscript, compiled from the same LaTeX source.

| Copy of version 1.2 | What it holds | SHA-256 of the PDF |
|---|---|---|
| [Zenodo 10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400) | The whole repository at tag `v1.2`: paper, certificate, DRAT proof, Lean 4 proof, rule tables, checkers | `4a7d1b147a1af0bd6a5233196b8b788185595d793f86b1fc042200abe3870e14` |
| [GitHub release v1.2](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/releases/tag/v1.2) | The same files | the same file |
| [Landing page](https://jessesuniljs1-collab.github.io/noshow-five-alternatives/) | The PDF | the same file |
| [hexagon:2612.01275v1](https://hexagonmath.org/2612.01275v1) | The paper, the certificate table and three nine-voter scripts | `a8bd92b1f05789e844be986653eaaa1f2f2d5ebf48e31fc91576cf8a71f3850c` |

The LaTeX source is the same file everywhere (SHA-256 `6d2cf2446de8ea244a05a09d0819f4fb42f0ddedb7d315b954c6e0234bfd567d`), so the title, abstract, theorems, proofs, tables and
references are the same. Hexagon compiles the PDF itself and prints `hexagon:2612.01275v1` in the margin of page 1, which is
why its PDF has a different checksum. In Hexagon's copy, the three scripts have a licence header and default file names added,
and `check_named.py` leaves out two audits whose input files Hexagon does not accept. The complete materials are on Zenodo
and GitHub.

## From version 1.1 to version 1.2

- **Unchanged:** the abstract, every theorem and bound, the 28-profile certificate, the 48-step proof, the rule tables and the
  Python checkers.
- **Added:** the Lean 4 proof in `lean/`, its description in the paper, two references (Lean 4 and Peters' SocialChoiceLean),
  and the author's ORCID iD.
- **Updated:** the version date, the prior-art paragraph and the AI contribution statement, which now cover the Lean proof.

## Which version to cite

Jesse Sunil (2026). *The no-show paradox with five alternatives: nine voters suffice, six do not.* Preprint, version 1.2. Zenodo. [https://doi.org/10.5281/zenodo.24874487](https://doi.org/10.5281/zenodo.24874487)

This DOI always resolves to the latest version. To cite version 1.2 exactly, use [https://doi.org/10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400).
