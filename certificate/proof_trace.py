"""Claude, 2026-12-06. Human-readable proof from a labelled no-show certificate (e.g. labelled_9.tsv).

Model (Brandt-Geist-Peters): a resolute rule f on labelled profiles (it may use voter identities) must elect the strict
Condorcet winner when there is one, and must satisfy participation: if E_j is E_i plus voter k with ranking r (all other
ballots equal), then voter k weakly prefers f(E_j) to f(E_i).

The script runs synchronous forced deletions (as in check_labelled_any.py), records for every deletion the edge that
forces it and the earlier deletions it relies on, slices backwards from the first emptied electorate, and replays only
the needed steps. Each replayed step is re-checked against the domains known at that point, so the printed list is a
complete proof on its own. Standard library only.
usage: python proof_trace.py certificate.tsv [--latex out.tex] [--text out.txt]
"""
import itertools, sys

A = "abcde"
args = sys.argv[1:]
path = args[0]
opt = {args[i]: args[i + 1] for i in range(1, len(args) - 1, 2)}
rows = [l.rstrip("\r\n").split("\t") for l in open(path, encoding="utf8") if l.strip()]
K = len(rows[0])
PERMS = {"".join(p) for p in itertools.permutations(A)}
assert all(len(r) == K and all(c == "-" or c in PERMS for c in r) for r in rows)


def cw(r):
    votes = [c for c in r if c != "-"]
    for a in A:
        if all(sum(v.index(a) < v.index(b) for v in votes) * 2 > len(votes) for b in A if b != a):
            return a
    return None


CW = [cw(r) for r in rows]
edges = []  # (i, j, voter k, ranking r): row j = row i + voter k with ranking r
for i, j in itertools.permutations(range(len(rows)), 2):
    diff = [k for k in range(K) if rows[i][k] != rows[j][k]]
    if len(diff) == 1 and rows[i][diff[0]] == "-" and rows[j][diff[0]] != "-":
        edges.append((i, j, diff[0], rows[j][diff[0]]))
init = [{c} if c else set(A) for c in CW]
pos = lambda r, a: r.index(a)

# forward pass: synchronous rounds; record (row, alt) -> (round, edge, side, deps)
dom = [set(d) for d in init]
event = {}
rnd = 0
empty_row = None
while empty_row is None:
    rnd += 1
    new = [set(d) for d in dom]
    for (i, j, k, r) in edges:
        for x in sorted(dom[i]):   # f(E_i) = x needs some y in D(E_j) with pos_r(y) <= pos_r(x)
            if x in new[i] and not any(pos(r, y) <= pos(r, x) for y in dom[j]):
                new[i].discard(x)
                deps = [(j, y) for y in init[j] if pos(r, y) <= pos(r, x)]
                event[(i, x)] = (rnd, (i, j, k, r), "small", deps)
        for y in sorted(dom[j]):   # f(E_j) = y needs some x in D(E_i) with pos_r(y) <= pos_r(x)
            if y in new[j] and not any(pos(r, y) <= pos(r, x) for x in dom[i]):
                new[j].discard(y)
                deps = [(i, x) for x in init[i] if pos(r, y) <= pos(r, x)]
                event[(j, y)] = (rnd, (i, j, k, r), "large", deps)
    if new == dom:
        sys.exit("fixpoint without contradiction: not a certificate")
    dom = new
    emp = [i for i, d in enumerate(dom) if not d]
    if emp:
        empty_row = emp[0]

# backward slice from the emptied row
need, stack = set(), [(empty_row, a) for a in init[empty_row]]
while stack:
    e = stack.pop()
    if e in need:
        continue
    need.add(e)
    stack.extend(event[e][3])
steps = sorted(need, key=lambda e: (event[e][0], e[0], A.index(e[1])))

# replay and re-check with only the sliced deletions
known = [set(d) for d in init]
E = lambda i: f"P{i + 1}"
fmt = lambda s: "{" + ", ".join(sorted(s)) + "}"
lines, tex = [], []
for n, (row, a) in enumerate(steps, 1):
    rd, (i, j, k, r), side, _ = event[(row, a)]
    if side == "small":   # exclude a = x at E_i: every outcome still possible at E_j is worse than x for r
        other = known[j]
        assert other and all(pos(r, y) > pos(r, a) for y in other), (n, row, a)
        why = (f"{E(j)} = {E(i)} + v{k + 1}[{r}], and f({E(j)}) is in {fmt(other)}, every element of which v{k + 1} ranks "
               f"below {a}. If f({E(i)}) = {a}, v{k + 1} would gain by abstaining from {E(j)}.")
        texwhy = (f"$P_{{{j + 1}}} = P_{{{i + 1}}} + v_{{{k + 1}}}$[\\texttt{{{r}}}]; $f(P_{{{j + 1}}})\\in\\{{{','.join(sorted(other))}\\}}$, "
                  f"all below ${a}$")
    else:                 # exclude a = y at E_j: v_k ranks y below every outcome still possible at E_i
        other = known[i]
        assert other and all(pos(r, a) > pos(r, x) for x in other), (n, row, a)
        why = (f"{E(j)} = {E(i)} + v{k + 1}[{r}], and f({E(i)}) is in {fmt(other)}, every element of which v{k + 1} ranks "
               f"above {a}. If f({E(j)}) = {a}, v{k + 1} would be worse off for joining.")
        texwhy = (f"$P_{{{j + 1}}} = P_{{{i + 1}}} + v_{{{k + 1}}}$[\\texttt{{{r}}}]; $f(P_{{{i + 1}}})\\in\\{{{','.join(sorted(other))}\\}}$, "
                  f"all above ${a}$")
    known[row].discard(a)
    lines.append(f"{n:3d}. f({E(row)}) != {a}.  {why}")
    tex.append(f"{n} & $P_{{{row + 1}}}$ & ${a}$ & {texwhy} \\\\")
assert not known[empty_row]

cond = [i for i, c in enumerate(CW) if c]
head = [f"Certificate {path}: {len(rows)} profiles on {K} voter ids, {len(edges)} single-voter additions, "
        f"{len(cond)} with a strict Condorcet winner.",
        "Condorcet winners (forced by the Condorcet axiom): " + ", ".join(f"f({E(i)}) = {CW[i]}" for i in cond) + ".",
        f"Forward propagation empties {E(empty_row)} in round {rnd}. Steps needed for that contradiction: {len(steps)} "
        f"(of {len(event)} deletions made). Each step below uses only the Condorcet facts and earlier steps.",
        ""]
tail = ["", f"After step {len(steps)}, no outcome is possible at {E(empty_row)}: no rule satisfies both axioms. QED"]
out = "\n".join(head + lines + tail)
print(out)
if "--text" in opt:
    open(opt["--text"], "w", encoding="utf8", newline="\n").write(out + "\n")
if "--latex" in opt:
    open(opt["--latex"], "w", encoding="utf8", newline="\n").write("\n".join(tex) + "\n")
