"""Claude, 2026-12-05. Fresh, standalone checker for a labelled no-show certificate with any number of voter columns.
Written without reading Codex's check_named.py.

Input TSV: one labelled electorate per row, one column per voter id. A cell is '-' (absent) or a strict order of a..e,
best first.
Model (BGP, potential voters): a resolute rule f on labelled profiles may use voter identities. Its axioms are the Condorcet
extension property (a strict Condorcet winner must win) and participation (if profile j is profile i plus one voter k with
ranking r, and all other cells are equal, then f(j) is weakly better than f(i) for r).
Check 1: synchronous forced deletions until some domain is empty, or until a fixpoint.
Check 2 (optional, needs python-sat): exact SAT encoding, expected UNSAT.
usage: python check_labelled_any.py certificate.tsv
"""
import itertools, sys
A = "abcde"
rows = [l.rstrip("\r\n").split("\t") for l in open(sys.argv[1], encoding="utf8") if l.strip()]
K = len(rows[0]); assert all(len(r) == K for r in rows), "ragged rows"
PERMS = {"".join(p) for p in itertools.permutations(A)}
for r in rows:
    assert all(c == "-" or c in PERMS for c in r), "bad cell"
    assert any(c != "-" for c in r), "empty electorate"
assert len({tuple(r) for r in rows}) == len(rows), "duplicate rows"
def cw(r):
    votes = [c for c in r if c != "-"]
    for a in A:
        if all(sum(v.index(a) < v.index(b) for v in votes) * 2 > len(votes) for b in A if b != a):
            return a
    return None
CW = [cw(r) for r in rows]
edges = []   # (i, j, ranking): j = i + one voter with that ranking
for i, j in itertools.permutations(range(len(rows)), 2):
    diff = [k for k in range(K) if rows[i][k] != rows[j][k]]
    if len(diff) == 1 and rows[i][diff[0]] == "-" and rows[j][diff[0]] != "-":
        edges.append((i, j, rows[j][diff[0]]))
sizes = [K - r.count("-") for r in rows]
print(f"voter ids: {K}; rows: {len(rows)}; electorate sizes {min(sizes)}..{max(sizes)}; "
      f"strict Condorcet rows: {sum(c is not None for c in CW)}; participation edges: {len(edges)}")
dom = [{c} if c else set(A) for c in CW]
rnd = 0
while True:
    rnd += 1
    new = [set(d) for d in dom]
    for i, j, r in edges:
        # need pos_r(f(j)) <= pos_r(f(i)), using the domains at the start of the round (synchronous)
        new[i] = {x for x in new[i] if any(r.index(y) <= r.index(x) for y in dom[j])}
        new[j] = {y for y in new[j] if any(r.index(y) <= r.index(x) for x in dom[i])}
    changed = new != dom; dom = new
    empty = [i + 1 for i, d in enumerate(dom) if not d]
    if empty or not changed:
        break
print(f"forced deletions: {'EMPTY DOMAIN at rows ' + str(empty) + f' after round {rnd}' if empty else f'fixpoint after round {rnd}, no contradiction'}")
try:
    from pysat.solvers import Cadical153
    var = lambda i, a: i * 5 + A.index(a) + 1
    s = Cadical153()
    for i, c in enumerate(CW):
        s.add_clause([var(i, c)] if c else [var(i, a) for a in A])
    for i, j, r in edges:
        for x in A:
            for y in A:
                if r.index(y) > r.index(x):          # f(i) = x and f(j) = y would hurt the joining voter
                    s.add_clause([-var(i, x), -var(j, y)])
    print("exact SAT check:", "SAT (a rule exists on these rows)" if s.solve() else "UNSAT (no rule)")
except ImportError:
    print("exact SAT check skipped (python-sat not installed)")
