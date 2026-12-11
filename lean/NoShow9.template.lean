/-!
# The no-show paradox with five alternatives and nine named voters

Claude, 2026-12-10. Core Lean 4 only (no Mathlib). Check with `lean NoShow9.lean`.

**Claim.** Fix a pool of nine named voters and five alternatives. A rule `f` picks one winner for every labelled
profile (each voter abstains or casts a strict ranking); it may use voter identities. No such rule is both
Condorcet-consistent and satisfies participation, with the definitions of Brandt, Geist and Peters (2017).

Part 1 gives the model definitions in about 60 lines. To check that the formalization states the intended result,
read these definitions and the declaration of `no_show_five_alternatives_nine_voters` in Part 3. Part 2 contains the
generated certificate data (made by `gen_lean.py` from `{{SRC}}`) and the definitions and checks used to verify those
data. The data are not trusted: the kernel re-checks every Condorcet row, every single-voter edge and every round of
forced deletions. Part 3 proves that a round never deletes a row's actual winner, and then the theorem.
-/

namespace NoShow

/-! ## Part 1: definitions and statement -/

/-- The five alternatives `a b c d e` are `0 1 2 3 4`. -/
abbrev Alt := Fin 5

/-- Position of `a` in a ballot listed best first (`0` = top). -/
def pos : List Alt → Alt → Nat
  | [], _ => 0
  | x :: xs, a => if x = a then 0 else pos xs a + 1

/-- A strict ranking of the five alternatives, best first. -/
structure Ranking where
  order : List Alt
  nodup : order.Nodup
  len : order.length = 5
deriving DecidableEq

/-- `r.Prefers a b`: the ballot `r` ranks `a` strictly above `b`. -/
def Ranking.Prefers (r : Ranking) (a b : Alt) : Prop := pos r.order a < pos r.order b

instance (r : Ranking) (a b : Alt) : Decidable (r.Prefers a b) :=
  inferInstanceAs (Decidable (pos r.order a < pos r.order b))

/-- The pool of nine named voters. -/
abbrev Voter := Fin 9

/-- A labelled profile: each voter in the pool abstains (`none`) or casts a ranking. -/
abbrev Profile := Voter → Option Ranking

def voters : List Voter := [0, 1, 2, 3, 4, 5, 6, 7, 8]

/-- Number of voters who take part. -/
def size (P : Profile) : Nat := (voters.filter fun v => (P v).isSome).length

/-- Number of participating voters who rank `a` above `b`. -/
def support (P : Profile) (a b : Alt) : Nat :=
  (voters.filter fun v => match P v with
    | some r => decide (r.Prefers a b)
    | none => false).length

/-- `c` beats every other alternative by a strict majority of the participating voters. -/
def StrictCondorcetWinner (P : Profile) (c : Alt) : Prop :=
  ∀ b : Alt, b ≠ c → 2 * support P c b > size P

instance (P : Profile) (c : Alt) : Decidable (StrictCondorcetWinner P c) :=
  inferInstanceAs (Decidable (∀ b : Alt, b ≠ c → 2 * support P c b > size P))

/-- Condorcet extension: a strict Condorcet winner always wins. -/
def CondorcetConsistent (f : Profile → Alt) : Prop :=
  ∀ P c, StrictCondorcetWinner P c → f P = c

/-- Participation: when voter `k` with ballot `r` joins a nonempty electorate `P` (giving `Q`), the voter never
ranks the old winner `f P` strictly above the new winner `f Q`. -/
def Participation (f : Profile → Alt) : Prop :=
  ∀ (P Q : Profile) (k : Voter) (r : Ranking),
    (∃ v, P v ≠ none) → P k = none → Q k = some r → (∀ v, v ≠ k → Q v = P v) →
    ¬ r.Prefers (f P) (f Q)

/-! ## Part 2: the certificate (generated data, re-checked by the kernel) -/

abbrev Table := List (List Alt)

/-- A single-voter edge: row `j` is row `i` plus voter `k`. -/
structure Edge where
  i : Nat
  j : Nat
  k : Voter

{{DATA}}

def prof (i : Nat) : Profile := fun v => (rows.getD i []).getD v.val none

/-- The ballot of the joining voter on an edge. -/
def Edge.ord (e : Edge) : List Alt :=
  match prof e.j e.k with
  | some r => r.order
  | none => []

def all5 : List Alt := [0, 1, 2, 3, 4]

/-- Can row `i` still have winner `a`, given edge `e` and the current domains `D`? -/
def okAt (D : Table) (i : Nat) (a : Alt) (e : Edge) : Bool :=
  (e.i != i || (D.getD e.j []).any (fun y => pos e.ord y ≤ pos e.ord a)) &&
  (e.j != i || (D.getD e.i []).any (fun y => pos e.ord a ≤ pos e.ord y))

/-- One synchronous round of forced deletions. -/
def stepRow (D : Table) (i : Nat) : List Alt :=
  (D.getD i []).filter fun a => cws.all (fun p => p.1 != i || p.2 == a) && edges.all (okAt D i a)

def step (D : Table) : Table := (List.range N).map (stepRow D)

/-- The facts the kernel checks about the data. -/
def EdgeValid (e : Edge) : Prop :=
  e.i < N ∧ e.j < N ∧ (∃ v, prof e.i v ≠ none) ∧ prof e.i e.k = none ∧ (prof e.j e.k).isSome = true ∧
    (∀ v, v ≠ e.k → prof e.j v = prof e.i v)

instance (e : Edge) : Decidable (EdgeValid e) := by unfold EdgeValid; infer_instance

theorem cws_valid : ∀ p ∈ cws, StrictCondorcetWinner (prof p.1) p.2 := by decide +kernel
theorem edges_valid : ∀ e ∈ edges, EdgeValid e := by decide +kernel
theorem all5_complete : ∀ a : Alt, a ∈ all5 := by decide
theorem D0_full : ∀ i, i < N → D0.getD i [] = all5 := by decide +kernel
{{ROUNDS}}
theorem final_empty : D{{T}}.getD {{EMPTY}} [] = [] := by decide +kernel

/-! ## Part 3: soundness of forced deletions, and the theorem -/

/-- Every row's winner lies in its domain. -/
def Inv (x : Nat → Alt) (D : Table) : Prop := ∀ i, i < N → x i ∈ D.getD i []

theorem step_sound (x : Nat → Alt)
    (hcw : ∀ p ∈ cws, x p.1 = p.2)
    (hed : ∀ e ∈ edges, pos e.ord (x e.j) ≤ pos e.ord (x e.i))
    (hidx : ∀ e ∈ edges, e.i < N ∧ e.j < N)
    (D : Table) (h : Inv x D) : Inv x (step D) := by
  intro i hi
  have hget : (step D).getD i [] = stepRow D i := by
    simp [step, List.getD_eq_getElem?_getD, List.getElem?_map, List.getElem?_range hi]
  rw [hget, stepRow, List.mem_filter]
  refine ⟨h i hi, ?_⟩
  simp only [Bool.and_eq_true, List.all_eq_true]
  refine ⟨?_, ?_⟩
  · intro p hp
    by_cases hpi : p.1 = i
    · subst hpi; simp [hcw p hp]
    · simp [hpi]
  · intro e he
    obtain ⟨hei, hej⟩ := hidx e he
    unfold okAt
    simp only [Bool.and_eq_true, Bool.or_eq_true, bne_iff_ne, ne_eq, List.any_eq_true, decide_eq_true_eq]
    constructor
    · by_cases h1 : e.i = i
      · right; subst h1; exact ⟨x e.j, h e.j hej, hed e he⟩
      · left; exact h1
    · by_cases h2 : e.j = i
      · right; subst h2; exact ⟨x e.i, h e.i hei, hed e he⟩
      · left; exact h2

/-- **Main theorem.** With five alternatives and a pool of nine named voters, no rule (even one that uses voter
identities) is both Condorcet-consistent and satisfies participation. -/
theorem no_show_five_alternatives_nine_voters :
    ¬ ∃ f : Profile → Alt, CondorcetConsistent f ∧ Participation f := by
  rintro ⟨f, hC, hP⟩
  let x : Nat → Alt := fun i => f (prof i)
  have hcw : ∀ p ∈ cws, x p.1 = p.2 := fun p hp => hC _ _ (cws_valid p hp)
  have hidx : ∀ e ∈ edges, e.i < N ∧ e.j < N := fun e he =>
    ⟨(edges_valid e he).1, (edges_valid e he).2.1⟩
  have hed : ∀ e ∈ edges, pos e.ord (x e.j) ≤ pos e.ord (x e.i) := by
    intro e he
    obtain ⟨_, _, hne, hk, hsome, hrest⟩ := edges_valid e he
    unfold Edge.ord
    cases hq : prof e.j e.k with
    | none => rw [hq] at hsome; simp at hsome
    | some r => exact Nat.not_lt.mp (hP (prof e.i) (prof e.j) e.k r hne hk hq hrest)
  have h0 : Inv x D0 := fun i hi => (D0_full i hi) ▸ all5_complete (x i)
{{CHAIN}}
  have hlast := h{{T}} {{EMPTY}} (by decide)
  rw [final_empty] at hlast
  simp at hlast

end NoShow

/-! The theorem must report exactly `propext`, `Classical.choice` and `Quot.sound`. An unfinished proof adds `sorryAx`,
and on Lean 4.35 and 4.36 `native_decide` adds a declaration-specific axiom. -/
#print axioms NoShow.no_show_five_alternatives_nine_voters
