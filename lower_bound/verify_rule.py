"""Independent deterministic verifier. Run through run.ps1 for resource limits."""
import argparse
import hashlib
import itertools
from pathlib import Path

import numpy as np

PAIRS = list(itertools.combinations(range(5), 2))
RANKS = list(itertools.permutations(range(5)))
POS = np.array([[r.index(a) for a in range(5)] for r in RANKS], dtype=np.int8)
VOTES = np.array([POS[:, a] < POS[:, b] for a, b in PAIRS], dtype=np.int32).T
BATCH = 200_000


def digits(ids, base):
    """Least significant digit first, pair order as in the certificate."""
    left = ids.copy()
    d = np.empty((len(ids), 10), dtype=np.int8)
    for t in range(10):
        d[:, t] = left % base
        left //= base
    assert not left.any()
    return d


def chunks(length):
    for start in range(0, length, BATCH):
        yield slice(start, min(start + BATCH, length))


def reachable(parents, k):
    # Digit t counts the voters preferring the smaller alternative in pair t.
    # Change radix before adding the new vote, so no digit ever carries.
    radix = k + 1
    powers = np.array([radix**t for t in range(10)], dtype=np.int32)
    repacked = np.zeros_like(parents)
    if k > 1:
        for sl in chunks(len(parents)):
            repacked[sl] = digits(parents[sl], k) @ powers
    deltas = VOTES @ powers
    seen = np.zeros(radix**10, dtype=bool)
    # Each translated list is sorted. Merge into a bitmap one ranking at a time.
    for delta in deltas:
        seen[repacked + delta] = True
    return np.flatnonzero(seen).astype(np.int32), repacked, deltas


def expand(keys, margins, choices, k):
    # Expand inverse images of canonical rows. Every relabelled code is also
    # checked against the alleged minimum, so distinct rows have disjoint orbits.
    selected = np.all((abs(margins) <= k) & ((margins + k) % 2 == 0), axis=1)
    keys, margins, choices = keys[selected], margins[selected], choices[selected]
    counts = np.zeros((5, 5, len(keys)), dtype=np.int8)
    for t, (a, b) in enumerate(PAIRS):
        counts[a, b] = (margins[:, t] + k) // 2
        counts[b, a] = k - counts[a, b]
    winners = np.full((k + 1)**10, -1, dtype=np.int8)
    for p in reversed(range(120)):
        s = RANKS[p]  # maps raw labels to canonical labels
        raw_id = np.zeros(len(keys), dtype=np.int32)
        raw_key = np.zeros(len(keys), dtype=np.int64)
        for a, b in reversed(PAIRS):
            d = counts[s[a], s[b]]
            raw_id *= k + 1
            raw_id += d
            raw_key *= 21
            raw_key += 2 * d - k + 10
        assert np.all(keys <= raw_key), "table contains a noncanonical key"
        winners[raw_id] = POS[p, choices]  # s inverse, smallest p writes last
    return winners


def margins_at(raw_id, k):
    return (2 * digits(np.array([raw_id]), k + 1)[0] - k).tolist()


def check_condorcet(ids, winners, k):
    forced = 0
    for sl in chunks(len(ids)):
        raw = ids[sl]
        result = winners[raw]
        missing = np.flatnonzero(result < 0)
        if missing.size:
            raise ValueError(f"missing reachable margin {margins_at(raw[missing[0]], k)}")
        m = 2 * digits(raw, k + 1) - k
        for a in range(5):
            beats_all = np.ones(len(raw), dtype=bool)
            for t, (i, j) in enumerate(PAIRS):
                if a == i:
                    beats_all &= m[:, t] > 0
                elif a == j:
                    beats_all &= m[:, t] < 0
            forced += np.count_nonzero(beats_all)
            bad = np.flatnonzero(beats_all & (result != a))
            if bad.size:
                i = bad[0]
                raise ValueError(f"margin {m[i].tolist()}, winner {result[i]}, CW {a}")
    return forced


def check_joins(parents, old_outcomes, repacked, deltas, winners, k):
    checks = 0
    for p, delta in enumerate(deltas):
        for sl in chunks(len(parents)):
            after = winners[repacked[sl] + delta]
            before = old_outcomes[sl]
            bad = np.flatnonzero(POS[p, after] > POS[p, before])
            if bad.size:
                i = bad[0]
                m = margins_at(parents[sl][i], k - 1)
                raise ValueError(f"margin {m}, ranking {RANKS[p]}, "
                                 f"before {before[i]}, after {after[i]}")
            checks += len(after)
    return checks


def main(n):
    path = Path(__file__).resolve().parent / f"rule_n{n}.npz"  # path adapted for this release
    print(f"n={n} sha256={hashlib.sha256(path.read_bytes()).hexdigest()}")
    with np.load(path, allow_pickle=False) as data:
        keys, choices = data["states"], data["g"]
    assert keys.dtype == np.int64 and choices.dtype == np.int8
    assert keys.ndim == 1 and keys.shape == choices.shape and (keys >= 0).all()
    assert (keys[1:] > keys[:-1]).all() and ((0 <= choices) & (choices < 5)).all()
    margins = digits(keys, 21) - 10
    print(f"rows={len(keys)}")
    parents = np.array([0], dtype=np.int32)
    old_outcomes = None
    total = np.zeros(3, dtype=np.int64)
    for k in range(1, n + 1):
        ids, repacked, deltas = reachable(parents, k)
        winners = expand(keys, margins, choices, k)
        forced = check_condorcet(ids, winners, k)
        joins = check_joins(parents, old_outcomes, repacked, deltas, winners, k) if k > 1 else 0
        print(f"k={k} reachable={len(ids)} strict_CW={forced} incoming_joins={joins} "
              "missing=0 CW_violations=0 join_violations=0")
        total += (len(ids), forced, joins)
        parents, old_outcomes = ids, winners[ids]
        del winners, repacked
    print(f"PASS state_levels={total[0]} strict_CW={total[1]} joins={total[2]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int, choices=(5, 6))
    main(parser.parse_args().n)
