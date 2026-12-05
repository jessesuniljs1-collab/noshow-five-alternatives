"""Claude, 2026-12-05. Brute-force check of a rule saved by possibility2.py, over EVERY weighted tournament (no symmetry reduction).

The rule: f(M) = s_{p(M)}^{-1}(g(canon(M))). The checker:
  - enumerates all tournaments M reachable with exactly k voters, k = 1..n, by BFS on raw margin vectors;
  - checks Condorcet: a strict Condorcet winner of M is f(M);
  - checks participation: for every M reachable with 1..n-1 voters and every ranking r, pos_r f(M + v(r)) <= pos_r f(M).
Because the rule is pairwise, these tournament-level checks cover every profile of <= n voters (from any pool of n).
usage: python check_rule.py rule_n5.npz 5
"""
import itertools, sys
import numpy as np
rule = np.load(sys.argv[1]); n = int(sys.argv[2]); states, g = rule["states"], rule["g"]
m = 5
PAIRS = [(i, j) for i in range(m) for j in range(i + 1, m)]; PIDX = {p: t for t, p in enumerate(PAIRS)}
RANKS = list(itertools.permutations(range(m)))
POS = np.array([[r.index(a) for a in range(m)] for r in RANKS], np.int8)
V = np.array([[1 if r.index(i) < r.index(j) else -1 for i, j in PAIRS] for r in RANKS], np.int8)
PI, PS = [], []
for s in RANKS:
    idx = np.zeros(10, np.int64); sg = np.zeros(10, np.int8)
    for t, (i, j) in enumerate(PAIRS):
        a, b = s[i], s[j]
        if a < b: idx[PIDX[(a, b)]] = t; sg[PIDX[(a, b)]] = 1
        else:     idx[PIDX[(b, a)]] = t; sg[PIDX[(b, a)]] = -1
    PI.append(idx); PS.append(sg)
INV = np.array([[s.index(b) for b in range(m)] for s in RANKS], np.int8)
W = (21 ** np.arange(10)).astype(np.int64)
enc = lambda X: ((X.astype(np.int64) + 10) * W).sum(1)
def f(X, chunk=200_000):
    out = np.empty(len(X), np.int8)
    for s0 in range(0, len(X), chunk):
        Y = X[s0:s0 + chunk]; best = enc(Y); arg = np.zeros(len(Y), np.int16)
        for p in range(1, 120):
            c = enc(Y[:, PI[p]] * PS[p]); bt = c < best; best = np.where(bt, c, best); arg = np.where(bt, p, arg)
        k = np.searchsorted(states, best); assert (states[k] == best).all(), "tournament not covered by the rule table"
        out[s0:s0 + chunk] = INV[arg, g[k]]
    return out
def cw(X):
    res = np.full(len(X), -1, np.int8)
    for a in range(m):
        ok = np.ones(len(X), bool)
        for b in range(m):
            if b != a:
                t = PIDX[(min(a, b), max(a, b))]; ok &= (X[:, t] > 0) if a < b else (X[:, t] < 0)
        res[ok] = a
    return res
def next_codes(level, batch=8):
    # sorted distinct codes of all tournaments level + V[r], built in batches of rankings to keep memory low
    # (2026-12-05: the one-shot version needed 28.7 GiB at n = 6)
    acc = np.empty(0, np.int64)
    for r0 in range(0, 120, batch):
        acc = np.union1d(acc, np.concatenate([enc(level + V[r]) for r in range(r0, min(r0 + batch, 120))]))
    return acc
def dec(codes):
    X = np.empty((len(codes), 10), np.int8); c = codes.copy()
    for t in range(10): X[:, t] = (c % 21) - 10; c //= 21
    return X
def cw_chunked(X, chunk=2_000_000):
    return np.concatenate([cw(X[s0:s0 + chunk]) for s0 in range(0, len(X), chunk)])
level = np.zeros((1, 10), np.int8); fprev = None; viol_c = viol_p = checked_p = total = 0
for k in range(1, n + 1):
    codes = next_codes(level); nxt = dec(codes)                                    # codes sorted, aligned with nxt
    assert (enc(nxt[:1000]) == codes[:1000]).all()
    fv = f(nxt); c = cw_chunked(nxt); viol_c += int(((c >= 0) & (c != fv)).sum()); total += len(nxt); del c
    if k >= 2:   # participation from level k-1 to level k: f of each destination is looked up, computed once per tournament
        for r in range(120):
            j = np.searchsorted(codes, enc(level + V[r])); f2 = fv[j]
            viol_p += int((POS[r][f2] > POS[r][fprev]).sum()); checked_p += len(level)
    print(f"k={k}: tournaments {len(nxt):,}; Condorcet violations so far {viol_c}; participation checks {checked_p:,}, violations {viol_p}", flush=True)
    level, fprev = nxt, fv
print("RESULT:", "PASS" if viol_c == 0 and viol_p == 0 else "FAIL", f"(tournaments {total:,}, participation checks {checked_p:,})")
