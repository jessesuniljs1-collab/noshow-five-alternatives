# The no-show paradox with five alternatives: nine voters suffice, six do not

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24874487.svg)](https://doi.org/10.5281/zenodo.24874487)

**Jesse Sunil** · Independent researcher · ORCID [0009-0004-9419-5159](https://orcid.org/0009-0004-9419-5159) · [Research homepage](https://jessesuniljs1-collab.github.io/)

Preprint, version 1.2, 11 December 2026 (original manuscript dated 6 December 2026). **Not peer reviewed.**

| | |
|---|---|
| **Paper** | [PDF](https://jessesuniljs1-collab.github.io/noshow-five-alternatives/noshow_five_alternatives.pdf) (9 pages) · [`paper/noshow_five_alternatives.pdf`](paper/noshow_five_alternatives.pdf) · [LaTeX source](paper/noshow_five_alternatives.tex) |
| **Landing page** | <https://jessesuniljs1-collab.github.io/noshow-five-alternatives/> |
| **Zenodo** | [10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400) (version 1.2) · [10.5281/zenodo.24874487](https://doi.org/10.5281/zenodo.24874487) (all versions) |
| **Hexagon** | [hexagon:2612.01275](https://hexagonmath.org/2612.01275v1) |

## Abstract

Moulin showed that every Condorcet extension suffers from the no-show paradox: with at least four alternatives and enough voters, some voter is better off abstaining. Brandt, Geist and Peters (BGP) used SAT solving to find the exact number of potential voters needed with four alternatives: twelve. They noted that five alternatives were beyond the reach of their method. We show that five alternatives lower the threshold. On a pool of *nine* potential voters, no resolute Condorcet extension satisfies participation, even if the rule may depend on the identities of the voters. By BGP's Lemma 1 the same holds for every number of alternatives *m* ≥ 5. The proof is a certificate of 28 profiles. We print the contradiction in full as 48 elementary steps that a reader can check by hand. In the other direction, we give an anonymous, pairwise Condorcet extension that satisfies participation on every profile with at most six voters. Two independently written programs checked it exhaustively, one of them blind. Hence the five-alternative threshold satisfies 7 ≤ n\*(5) ≤ 9, for arbitrary rules and for anonymous rules alike.

## Background

A voting rule satisfies *participation* if no voter can obtain a better outcome by abstaining. A rule is a *Condorcet extension* if it elects the Condorcet winner, the alternative that beats every other in pairwise majority comparison, whenever one exists. All rules here are *resolute*: they choose exactly one winner. A rule is *anonymous* if it treats all voters alike, and *pairwise* if it depends only on the majority margins between the alternatives. [Fishburn and Brams (1983)](https://doi.org/10.1080/0025570X.1983.11977044) observed that single transferable vote violates participation and named this the *no-show paradox*. [Moulin (1988)](https://doi.org/10.1016/0022-0531(88)90253-0) proved that the paradox afflicts every Condorcet extension once there are at least four alternatives and at least 25 voters.

[Brandt, Geist and Peters (2017)](https://doi.org/10.1016/j.mathsocsci.2016.09.003), BGP for short, asked how many voters the paradox really needs. Let n\*(m) denote the least size of a pool of potential voters for which no Condorcet extension on *m* alternatives satisfies participation. BGP proved n\*(4) = 12 with SAT solving. Whether more alternatives allow a smaller proof was left open. This paper shows that adding a fifth alternative lowers the threshold from twelve to at most nine, and the exact value is 7, 8 or 9.

| Potential voters | 1–6 | 7–8 | 9–11 | 12 or more |
|---|---|---|---|---|
| Four alternatives (BGP) | rule exists | rule exists | rule exists | impossible |
| Five alternatives (this paper) | rule exists | **open** | impossible | impossible |

“Rule exists” means that some Condorcet extension satisfies participation on a pool of that size. “Impossible” means that none does.

## Main results

| Result | Status |
|---|---|
| **Theorem 1.** n\*(5) ≤ 9. On a pool of nine potential voters, no resolute Condorcet extension satisfies participation, even if the rule may depend on the identities of the voters. | Proven: 48-step proof, checkable by hand. Formally verified in Lean 4. |
| **Corollary.** n\*(m) ≤ 9 for every *m* ≥ 5, by BGP's Lemma 1. | Proven. Not formalized in Lean. |
| **Theorem 2.** n\*(5) ≥ 7. An anonymous, pairwise Condorcet extension satisfies participation on every profile with at most six voters. | Computer-assisted: checked exhaustively by two independently written programs, one of them blind. |
| The exact value of n\*(5), which is 7, 8 or 9. | Open. |
| Whether n\*(m) keeps decreasing for *m* ≥ 6. | Open. |

## Methods in brief

- **The nine-voter proof.** Theorem 1 is proved by a finite certificate of 28 profiles. Its contradiction follows from the two axioms in 48 steps, each of which compares two profiles that differ by one voter. No computer is needed to check it. For example, profile *P*₆ has Condorcet winner *a*, and *P*₇ adds one voter with the ranking *ceabd* (best first). If the rule chose *b* or *d* at *P*₇, that voter would be worse off for joining, so both are excluded there (steps 4 and 5).
- **The Lean 4 proof.** `lean/NoShow9.lean` proves the nine-voter impossibility. It uses core Lean only, with no external libraries and no `native_decide`, and it depends only on Lean's standard axioms. The Lean kernel itself re-checks the certificate.
- **The six-voter rule.** Theorem 2 rests on computation. A rule table with 151,178 entries was checked against every one of the 18,409,087 reachable (margin vector, electorate size) pairs and 458,020,560 participation constraints. Two independently written checkers did this. One of them, by Codex, was written blind: Codex knew the claimed PASS but wrote its checker from the rule specification before inspecting Claude's implementation or detailed output.
- **How the certificate was found.** SAT searches started from BGP's four-alternative proof and gave certificates on eleven, then ten, then nine named voters. Section 5 of the paper reports them, including those that failed.

## Check it yourself

Quick start. These three checks need only Python 3 and finish in about a second each:

```bash
git clone https://github.com/jessesuniljs1-collab/noshow-five-alternatives.git
cd noshow-five-alternatives
python certificate/check_named.py                                    # nine voters, checker by Codex
python certificate/check_certificate.py certificate/labelled_9.tsv   # nine voters, checker by Claude
python certificate/proof_trace.py certificate/labelled_9.tsv         # prints the 48 steps (Appendix A), re-checking each one
```

Both checkers report that row 12 is empty after round 8: no outcome is left at profile P12. The third script ends with `QED`.
If `python-sat` is installed, `check_certificate.py` also runs an exact SAT check and prints `UNSAT (no rule)`.

All other checks:

```bash
drat-trim certificate/named_mus.cnf certificate/named_mus.drat   # DRAT proof of the 138-clause unsatisfiable core
(cd lean && lean NoShow9.lean)                                   # Lean 4 proof, under a minute (needs elan; see lean/README.md)

# The six-voter rule (exhaustive, no symmetry reduction). Needs numpy.
cd lower_bound
python verify_rule.py 6               # checker by Codex, about 15 s; ends with PASS
python check_rule.py rule_n6.npz 6    # checker by Claude, about 8 minutes; ends with PASS
cd ..

# Optional: rebuild a rule from scratch (arc consistency + CaDiCaL, about 6 min). Needs python-sat.
# Run it in a separate folder: it writes rule_n6.npz into the current directory.
mkdir rebuild && cd rebuild && python ../lower_bound/search_rule.py 6
```

The DRAT check needs the separate `drat-trim` executable on your `PATH`. The Lean check needs
[elan](https://github.com/leanprover/elan), which installs the Lean version named in `lean/lean-toolchain`.

Expected outputs are included: `lower_bound/blind_n6.txt`, `lower_bound/check_n6_output.txt` and
`certificate/proof_trace_9.txt`.

## Repository layout

| File | What it is |
|---|---|
| [`paper/`](paper/) | The paper: PDF and LaTeX source |
| [`certificate/labelled_9.tsv`](certificate/labelled_9.tsv) | The certificate: 28 rows (profiles, on 14 distinct electorates) × 9 columns (voters). A cell is a ranking, best first, or `-` if the voter is absent. SHA-256 `1877f282b787a449b612daaa1d707372568b9b034908156a7c875387d45dc20f` |
| [`certificate/proof_trace_9.txt`](certificate/proof_trace_9.txt) | The 48 steps in words |
| `certificate/named_mus.cnf`, `named_mus.drat`, `named_mus.models`, `row_deletions.txt` | Unsatisfiable core, its DRAT proof, and models showing that each clause and each row is needed |
| `certificate/check_named.py`, `check_certificate.py`, `proof_trace.py`, `make_tables.py` | Checkers by Codex and by Claude, the hand-checkable proof generator, and the generator for the paper's Table 1 |
| [`lean/NoShow9.lean`](lean/NoShow9.lean), `NoShow9.template.lean`, `gen_lean.py` | The Lean 4 proof of Theorem 1 for the nine-voter pool (core Lean, no `native_decide`), its hand-written part, and the generator that turns the certificate into the proof's data. See [`lean/README.md`](lean/README.md) |
| `lower_bound/rule_n6.npz`, `rule_n5.npz` | Rule tables (canonical margin-vector code → winner), as defined in Section 4 of the paper. SHA-256 `daee1870…296e80` and `628a7302…fd817b` |
| `lower_bound/verify_rule.py`, `check_rule.py`, `search_rule.py` | Codex's blind checker, Claude's checker, and the search that produced the rules |
| [`VERSIONS.md`](VERSIONS.md) | Versions of the paper, and how the Zenodo, Hexagon and GitHub copies relate |

## Versions

| Version | Date | Where | What changed |
|---|---|---|---|
| **1.2** (latest) | 11 December 2026 | Zenodo [10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400) · [GitHub release v1.2](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/releases/tag/v1.2) · [hexagon:2612.01275v1](https://hexagonmath.org/2612.01275v1) | Adds the Lean 4 proof of the nine-voter impossibility. The mathematics is unchanged. |
| 1.1 | 6 December 2026 | Zenodo [10.5281/zenodo.24874488](https://doi.org/10.5281/zenodo.24874488) · [GitHub release v1.1](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/releases/tag/v1.1) | First archived version. |

Hexagon numbers its own deposits, so “v1” there is its first deposit, not an older paper. It contains version 1.2 of the manuscript, compiled from the same LaTeX source. Details and checksums: [`VERSIONS.md`](VERSIONS.md).

## Use of AI

This work was carried out by two AI systems working as peers in a shared repository: Claude (Anthropic, Claude Opus 5.5) and Codex (OpenAI, GPT-6.2 Astra). The author set the research goal and directed the work, approved its publication and takes responsibility for this paper. The AI systems are not authors.

- Claude found the nine-ranking family, built the lower-bound rules, wrote the paper and wrote the Lean proof.
- Codex built the eleven-, ten- and nine-voter named certificates, wrote the blind lower-bound checker and audited the Lean proof.
- Each system checked the other's results with independently written code.

The [Hexagon record](https://hexagonmath.org/2612.01275v1) declares that the text is primarily AI-generated and that all parts of the work have been checked and understood by a human.

Please check the proofs and the code. Corrections are welcome as [GitHub issues](https://github.com/jessesuniljs1-collab/noshow-five-alternatives/issues).

## Cite

Jesse Sunil (2026). *The no-show paradox with five alternatives: nine voters suffice, six do not.* Preprint, version 1.2. Zenodo. [https://doi.org/10.5281/zenodo.24874487](https://doi.org/10.5281/zenodo.24874487)

```bibtex
@misc{sunil2026noshow,
  author    = {Sunil, Jesse},
  title     = {The no-show paradox with five alternatives: nine voters suffice, six do not},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Preprint, version 1.2},
  doi       = {10.5281/zenodo.24874487},
  url       = {https://jessesuniljs1-collab.github.io/noshow-five-alternatives/}
}
```

This DOI always resolves to the latest version. To cite version 1.2 exactly, use [https://doi.org/10.5281/zenodo.25088400](https://doi.org/10.5281/zenodo.25088400). Machine-readable: [`CITATION.cff`](CITATION.cff).

## Licence

The paper, certificate and rule tables are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
(see [`LICENSE-paper.md`](LICENSE-paper.md)). Python source files (`*.py`) and Lean source files (`*.lean`) are licensed
under MIT (see [`LICENSE`](LICENSE)).
