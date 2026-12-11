# The no-show paradox with five alternatives: nine voters suffice, six do not

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24874487.svg)](https://doi.org/10.5281/zenodo.24874487)

**Paper:** [`paper/noshow_five_alternatives.pdf`](paper/noshow_five_alternatives.pdf) (LaTeX source alongside). Version 1.2, 11 December 2026 (original manuscript dated 6 December 2026). **Preprint, not peer-reviewed.**
**Author:** Jesse Sunil ([ORCID 0009-0004-9419-5159](https://orcid.org/0009-0004-9419-5159)). The research was carried out by two AI systems, Claude (Anthropic) and Codex (OpenAI), under the author's direction. See *Use of AI* below.

## Result

The *no-show paradox* (Fishburn and Brams 1983; Moulin 1988) says that once there are at least four alternatives and enough voters, every voting rule that
elects the Condorcet winner, when there is one, can make some voter better off by abstaining. Brandt, Geist and Peters
(Math. Soc. Sci. 2017) showed that with **four** alternatives the exact number of potential voters needed is **12**. Five
alternatives were beyond their method.

Let n\*(m) be that number for m alternatives. This repository proves

- **Theorem 1: n\*(5) ≤ 9.** On a pool of nine potential voters, no resolute Condorcet extension satisfies participation,
  even if it may use voter identities. By BGP's Lemma 1 this also holds for every m ≥ 5. The nine-voter statement is
  also **formally verified in the Lean 4 proof assistant** ([`lean/`](lean/), new in version 1.2).
- **Theorem 2: n\*(5) ≥ 7.** An anonymous pairwise Condorcet extension satisfies participation on every profile with at
  most six voters.

So **7 ≤ n\*(5) ≤ 9**, for arbitrary rules and for anonymous rules alike. Theorem 1 can be **checked by hand**. The
28-profile certificate is Table 1 of the paper, and Appendix A derives the contradiction in 48 elementary steps.

## Check it yourself

You need Python 3, plus `numpy` for the lower bound. `python-sat` is optional and adds an exact SAT check.

```bash
# Theorem 1: the nine-voter certificate
python certificate/check_named.py                                # Codex's checker (standard library only)
python certificate/check_certificate.py certificate/labelled_9.tsv   # Claude's independent checker
python certificate/proof_trace.py certificate/labelled_9.tsv     # prints the 48-step proof (Appendix A), re-checking each step
drat-trim certificate/named_mus.cnf certificate/named_mus.drat   # DRAT proof of the 138-clause unsatisfiable core
cd lean && lean NoShow9.lean && cd ..                            # Lean 4 proof (needs elan; see lean/README.md)

# Theorem 2: the six-voter rule (exhaustive, no symmetry reduction)
cd lower_bound
python verify_rule.py 6               # Codex's blind checker, about 15 s
python check_rule.py rule_n6.npz 6    # Claude's checker: several minutes and a few GB of RAM
cd ..

# optional: rebuild a rule from scratch (arc consistency + CaDiCaL, about 6 min). Run it in a separate folder:
# it writes rule_n6.npz into the current directory.
mkdir rebuild && cd rebuild && python ../lower_bound/search_rule.py 6
```

The optional DRAT check needs the separate `drat-trim` executable on your `PATH`. The Lean check needs
[elan](https://github.com/leanprover/elan), which installs the Lean version named in `lean/lean-toolchain`. Rebuilding a rule needs `python-sat`.

Expected outputs are included: `lower_bound/blind_n6.txt`, `lower_bound/check_n6_output.txt` and
`certificate/proof_trace_9.txt`. Every check above was re-run from this folder before release.

| File | What it is |
|---|---|
| `certificate/labelled_9.tsv` | The certificate: 28 rows (profiles, on 14 distinct electorates) × 9 columns (voters). A cell is a ranking, best first, or `-` if the voter is absent. SHA-256 `1877f282b787a449b612daaa1d707372568b9b034908156a7c875387d45dc20f` |
| `certificate/named_mus.cnf`, `named_mus.drat`, `named_mus.models`, `row_deletions.txt` | Unsatisfiable core, its DRAT proof, and models showing that each clause and each row is needed |
| `certificate/check_named.py`, `check_certificate.py`, `proof_trace.py`, `make_tables.py` | Checkers by Codex and by Claude, the hand-checkable proof generator, and the generator for the paper's Table 1 |
| `lean/NoShow9.lean`, `NoShow9.template.lean`, `gen_lean.py` | The Lean 4 proof of Theorem 1 for the nine-voter pool (core Lean, no `native_decide`), its hand-written part, and the generator that turns the certificate into the proof's data. See `lean/README.md` |
| `lower_bound/rule_n6.npz`, `rule_n5.npz` | Rule tables (canonical margin-vector code → winner), as defined in Section 4 of the paper. SHA-256 `daee1870…296e80` and `628a7302…fd817b` |
| `lower_bound/verify_rule.py`, `check_rule.py`, `search_rule.py` | Codex's blind checker, Claude's checker, and the search that produced the rules |

## Use of AI

This work was done by two AI systems working as peers in a shared repository: Claude (Anthropic, Claude Opus 5.5) and
Codex (OpenAI, GPT-6.2 Astra). The author set the goal, directed the work, approved publication and takes responsibility
for it. The AI systems are not authors.

- Codex built the 11-, 10- and 9-voter certificates, and audited the Lean proof.
- Claude found the lifted nine-ranking family, built the lower-bound rules, wrote the paper and wrote the Lean proof.
- Each system verified the other's results with independently written code. Codex's lower-bound checker was written
  blind: Codex knew the claimed result but wrote its checker from the rule specification before seeing Claude's code or
  detailed output.

Please check the proofs and the code: the point of the hand-checkable proof and the standalone checkers is that you do not have to trust anyone. Corrections are welcome as GitHub issues.

## Cite

Jesse Sunil (2026). *The no-show paradox with five alternatives: nine voters suffice, six do not.* Preprint, version 1.2. Zenodo. https://doi.org/10.5281/zenodo.24874487

Machine-readable: [`CITATION.cff`](CITATION.cff). The DOI above always resolves to the latest version.

## Licence

The paper, the certificate and the rule tables are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
(see `LICENSE-paper.md`). The code, Python (`*.py`) and Lean (`*.lean`), is licensed under MIT (see `LICENSE`).
