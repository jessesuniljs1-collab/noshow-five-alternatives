"""Claude, 2026-12-05. Lower bounds for n*(5) (m = 5): search for a pairwise Condorcet extension that satisfies participation for
every profile of at most n voters. If one exists, then n*(5) > n.

Rule class (complete for "canonical-form" pairwise rules). For a weighted majority tournament M, let C = canon(M) be the
lexicographically least relabelling of M, and p(M) the first permutation index with relabel_p(M) = C. The rule is
f(M) = s_{p(M)}^{-1}(g(C)), with g free per class. It is well defined on every tournament and anonymous. (Exact neutrality is impossible
for resolute rules: the all-tie tournament has no fixed alternative.)
Condorcet: g(C) = the Condorcet winner of C forces f(M) = the Condorcet winner of M for every member M.
Participation: for every M reachable with <= n-1 voters and every ranking rho, pos_rho f(M + v(rho)) <= pos_rho f(M).
 - If C and the destination class both have trivial stabilizer, f is equivariant there, and the canonical edge (C, r) represents all
   members.
 - Otherwise every member of C is enumerated with every ranking (symmetric C), or every member with the relabelled ranking
   (symmetric destination).
Method: arc consistency on winner domains, then exact SAT (CaDiCaL) on the residual. If SAT, the rule table is saved.
usage: python possibility2.py n
"""
import itertools, sys, time
import numpy as np
t0 = time.time()
n = int(sys.argv[1]); m = 5
PAIRS = [(i, j) for i in range(m) for j in range(i + 1, m)]; PIDX = {p: t for t, p in enumerate(PAIRS)}
RANKS = list(itertools.permutations(range(m))); RIDX = {r: t for t, r in enumerate(RANKS)}
POS = np.array([[r.index(a) for a in range(m)] for r in RANKS], np.int8)
V = np.array([[1 if r.index(i) < r.index(j) else -1 for i, j in PAIRS] for r in RANKS], np.int8)
PERMS = RANKS                                  # s_p: a -> PERMS[p][a]; PERMS[0] is the identity
PI, PS = [], []
for s in PERMS:
    idx = np.zeros(10, np.int64); sg = np.zeros(10, np.int8)
    for t, (i, j) in enumerate(PAIRS):
        a, b = s[i], s[j]
        if a < b: idx[PIDX[(a, b)]] = t; sg[PIDX[(a, b)]] = 1
        else:     idx[PIDX[(b, a)]] = t; sg[PIDX[(b, a)]] = -1
    PI.append(idx); PS.append(sg)
PI = np.stack(PI); PS = np.stack(PS)
INV = np.array([[s.index(b) for b in range(m)] for s in PERMS], np.int8)        # s_p^{-1}(b)
RELRANK = np.array([[RIDX[tuple(s[x] for x in r)] for r in RANKS] for s in PERMS], np.int16)   # ranking relabelled by s
B = 21; OFF = 10; W = (B ** np.arange(10)).astype(np.int64)
enc = lambda X: ((X.astype(np.int64) + OFF) * W).sum(1)
def dec(c):
    out = np.zeros((len(c), 10), np.int8); c = c.copy()
    for t in range(10): out[:, t] = (c % B) - OFF; c //= B
    return out
relabel = lambda X, p: X[:, PI[p]] * PS[p]
def canon(X, chunk=100_000):
    code = np.empty(len(X), np.int64); arg = np.empty(len(X), np.int16)
    for s0 in range(0, len(X), chunk):
        Y = X[s0:s0 + chunk]; best = enc(Y); ba = np.zeros(len(Y), np.int16)
        for p in range(1, 120):
            c = enc(relabel(Y, p)); better = c < best
            best = np.where(better, c, best); ba = np.where(better, p, ba)
        code[s0:s0 + chunk] = best; arg[s0:s0 + chunk] = ba
    return code, arg
levels = [enc(np.zeros((1, 10), np.int8))]
for k in range(1, n + 1):
    X = dec(levels[-1]); levels.append(np.unique(np.concatenate([np.unique(canon(X + V[r])[0]) for r in range(120)])))
states = np.unique(np.concatenate(levels[1:])); S = len(states)
srcs = np.searchsorted(states, np.unique(np.concatenate(levels[1:n])))
Ms = dec(states)
stab = np.zeros(S, np.int16)
for p in range(120): stab += (enc(relabel(Ms, p)) == states)
sym = stab > 1
cw = np.full(S, -1, np.int8)
for a in range(m):
    ok = np.ones(S, bool)
    for b in range(m):
        if b != a:
            t = PIDX[(min(a, b), max(a, b))]; ok &= (Ms[:, t] > 0) if a < b else (Ms[:, t] < 0)
    cw[ok] = a
dom = np.full(S, 31, np.uint8); dom[cw >= 0] = (1 << cw[cw >= 0].astype(np.uint8))
print(f"n={n}: classes {S:,} (symmetric {sym.sum():,}); sources {len(srcs):,}; Condorcet classes {(cw>=0).sum():,}  [{time.time()-t0:.0f}s]", flush=True)
ES, EA, ED, EB, ER = [], [], [], [], []
def add(src, a, M2, rho):
    code, b = canon(M2); ES.append(src); EA.append(a); ED.append(np.searchsorted(states, code)); EB.append(b); ER.append(rho)
    return ED[-1]
Xs = Ms[srcs]; asym_src = srcs[~sym[srcs]]; sym_src = srcs[sym[srcs]]
# base edges from every canonical source (member = C itself, p = 0)
for r in range(120):
    d = add(srcs, np.zeros(len(srcs), np.int16), Xs + V[r], np.full(len(srcs), r, np.int16))
    hit = sym[d] & ~sym[srcs]                  # asymmetric source -> symmetric destination: expand over all members
    if hit.any():
        C = srcs[hit]; MC = Ms[C]
        for q in range(1, 120):
            Mq = relabel(MC, q); rho = np.full(len(C), RELRANK[q][r], np.int16)
            add(C, canon(Mq)[1], Mq + V[RELRANK[q][r]], rho)
# symmetric sources: every distinct member with every ranking
if len(sym_src):
    MC = Ms[sym_src]
    for q in range(1, 120):
        Mq = relabel(MC, q); a = canon(Mq)[1]
        for r in range(120):
            add(sym_src, a, Mq + V[r], np.full(len(sym_src), r, np.int16))
ES = np.concatenate(ES).astype(np.int32); EA = np.concatenate(EA).astype(np.int16); ED = np.concatenate(ED).astype(np.int32)
EB = np.concatenate(EB).astype(np.int16); ER = np.concatenate(ER).astype(np.int16)
print(f"edges {len(ES):,}  [{time.time()-t0:.0f}s]", flush=True)
POSX = np.array([[[POS[rho][INV[a][x]] for x in range(m)] for a in range(120)] for rho in range(120)], np.int8)
mk = np.arange(32)
bits = ((mk[:, None] >> np.arange(m)[None, :]) & 1).astype(bool)                 # 32 x 5
MINX = np.where(bits[None, None], POSX[:, :, None, :], 99).min(-1).astype(np.int8)   # [rho][b][mask]
MAXX = np.where(bits[None, None], POSX[:, :, None, :], -1).max(-1).astype(np.int8)   # [rho][a][mask]
KGE = np.array([[(np.left_shift(1, np.arange(m)) * (POSX[rho, a] >= t)).sum() for t in range(6)] for rho in range(120) for a in range(120)], np.uint8).reshape(120, 120, 6)
KLE = np.array([[(np.left_shift(1, np.arange(m)) * (POSX[rho, b] <= t)).sum() for t in range(6)] for rho in range(120) for b in range(120)], np.uint8).reshape(120, 120, 6)
rnd = 0
while True:
    rnd += 1; before = dom.copy()
    t = MINX[ER, EB, dom[ED]]
    np.bitwise_and.at(dom, ES, np.where(t == 99, 0, KGE[ER, EA, np.clip(t, 0, 5)]).astype(np.uint8))
    t2 = MAXX[ER, EA, dom[ES]]
    np.bitwise_and.at(dom, ED, np.where(t2 < 0, 0, KLE[ER, EB, np.clip(t2, 0, 5)]).astype(np.uint8))
    empty = int((dom == 0).sum()); changed = int((dom != before).sum())
    if empty or not changed: break
single = np.isin(dom, [1, 2, 4, 8, 16])
print(f"arc consistency: {rnd} rounds; empty {empty}; decided {single.sum():,} of {S:,}  [{time.time()-t0:.0f}s]", flush=True)
if empty:
    print(f"RESULT: no canonical-form pairwise rule at n={n} (forced deletions). Inconclusive for general rules."); sys.exit(0)
from pysat.solvers import Cadical153
sol = Cadical153(); ncl = 0
for s_ in range(S):
    sol.add_clause([s_ * 5 + x + 1 for x in range(m) if dom[s_] >> x & 1]); ncl += 1
live = ~(single[ES] & single[ED])
es, ea, ed, eb, er = ES[live], EA[live], ED[live], EB[live], ER[live]
for x in range(m):
    has = (dom[es] >> x & 1).astype(bool)
    bad = (dom[ed] & ~KLE[er, eb, POSX[er, ea, x].clip(0, 5)]) & 31
    for y in range(m):
        sel = has & ((bad >> y) & 1).astype(bool)
        for u, v in zip(es[sel].tolist(), ed[sel].tolist()):
            sol.add_clause([-(u * 5 + x + 1), -(v * 5 + y + 1)]); ncl += 1
print(f"SAT clauses {ncl:,}  [{time.time()-t0:.0f}s]", flush=True)
ok = sol.solve()
print("RESULT:", f"SAT - a pairwise Condorcet extension with participation EXISTS for all profiles of <= {n} voters, so n*(5) > {n}" if ok else f"UNSAT - no canonical-form pairwise rule at n={n}", f"[{time.time()-t0:.0f}s]")
if ok:
    mdl = set(l for l in sol.get_model() if l > 0)   # only values still in the domain are admissible (unused vars may default to true)
    g = np.array([next(x for x in range(m) if (dom[s_] >> x & 1) and (s_ * 5 + x + 1) in mdl) for s_ in range(S)], np.int8)
    np.savez_compressed(f"rule_n{n}.npz", states=states, g=g)
    print(f"rule saved: rule_n{n}.npz")
