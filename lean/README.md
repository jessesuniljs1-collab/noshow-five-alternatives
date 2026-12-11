# Lean 4 proof of Theorem 1 (nine voters)

`NoShow9.lean` proves, in the Lean 4 proof assistant:

```lean
theorem NoShow.no_show_five_alternatives_nine_voters :
    ¬ ∃ f : Profile → Alt, CondorcetConsistent f ∧ Participation f
```

In words: with five alternatives and a pool of nine named potential voters, no rule is both Condorcet-consistent and
satisfies participation. A rule here picks one winner for every labelled profile, in which each voter abstains or casts
a strict ranking, and it may use voter identities. For this pool the hypotheses are equivalent to those of Brandt,
Geist and Peters (2017). The extension to six or more alternatives (their Lemma 1) is not formalized.

It uses core Lean 4 only: no Mathlib, no other libraries, and no `native_decide`.

## What to read

- **Part 1** gives the model definitions in about 60 lines. To check that the formalization states the intended
  result, read these definitions and the declaration of `no_show_five_alternatives_nine_voters` in Part 3.
- **Part 2** contains the generated certificate data (made by `gen_lean.py` from `../certificate/labelled_9.tsv`) and
  the definitions and checks used to verify those data. The data need not be trusted. The kernel re-checks, with
  `decide +kernel`:
  - the 7 rows with a strict Condorcet winner;
  - the 28 single-voter additions;
  - each of the 9 rounds of forced deletions.
- **Part 3** proves once that a round never deletes a row's actual winner (`step_sound`), then derives the
  contradiction: row 12 of the certificate has no possible winner.

## Run

With [elan](https://github.com/leanprover/elan) installed, run from this folder (`lean-toolchain` selects Lean 4.36.0;
4.35.0 also works):

```bash
lean NoShow9.lean
```

It takes a few seconds and prints:

```
'NoShow.no_show_five_alternatives_nine_voters' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Check that the theorem reports exactly these three axioms: `propext`, `Classical.choice` and `Quot.sound`. An
unfinished proof adds `sorryAx`. On the tested Lean versions (4.35 and 4.36), `native_decide` introduces a
declaration-specific axiom.

To regenerate the Lean source from the certificate, run `python gen_lean.py` with Python 3.10 or later. The output is
byte-identical to `NoShow9.lean`. Checking the supplied proof needs only elan and the pinned toolchain.
`NoShow9.template.lean` is the hand-written part.

## Checks done before release (10–11 December 2026)

- Lean 4.35.0 and 4.36.0 compile the file, with the axioms above.
- `leanchecker` and `leanchecker-paranoid` replay the compiled `.olean`. nanoda 0.4.19, an independent type checker
  written in Rust, checks a `lean4export` export: "Checked 1748 declarations with no errors", with only the three
  axioms permitted.
- Removing any one of the 28 certificate rows breaks the deletion argument (28/28). Tampered files are rejected by the
  kernel: a wrong Condorcet winner, a bogus single-voter addition, a damaged round table, and a false "row 0 is empty"
  claim.
- Codex (OpenAI) independently checked the formal statement against BGP's model and against the definitions of Dominik
  Peters' [SocialChoiceLean](https://github.com/DominikPeters/SocialChoiceLean), which proves the four-alternative,
  twelve-voter case in Lean. Codex also recomputed the Condorcet winners in Lean and confirmed with Z3 that the 28 rows
  are unsatisfiable and that every row is needed. Its verdict was "confirmed".
