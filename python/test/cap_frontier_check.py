"""Checks behind the idea of keeping a cached state in the capped semiring.

1. cap m x = x if x < m else x mod m + m  makes the natural numbers a finite
   commutative semiring with 2m elements. For m = 1 it is the Boolean semiring.
2. Its normal form cannot be decremented: x and y with the same normal form
   have predecessors with different ones.
3. Counters that also shrink. A wrapped normal form frees too early; a sticky
   counter (stops at the frontier, ignores later changes) never does, and its
   leak is bounded by a trace.
4. Bracket texts. The summary of a text is the pair (unmatched closes, unmatched
   opens); the combination of two summaries is associative. Capping the
   components breaks the combination: the capped result can claim a balanced
   text that is not.
5. Any recogniser of balanced brackets up to depth n needs more than n states.
"""
import random


def cap(m, x):
    return x if x < m else x % m + m


# --- 1. semiring -----------------------------------------------------------

def check_semiring(m):
    els = range(2 * m)
    add = lambda a, b: cap(m, a + b)
    mul = lambda a, b: cap(m, a * b)
    ok = all(cap(m, e) == e for e in els)
    for a in els:
        ok &= add(a, 0) == a and mul(a, 1) == a and mul(a, 0) == 0
        for b in els:
            ok &= add(a, b) == add(b, a) and mul(a, b) == mul(b, a)
            for c in els:
                ok &= add(add(a, b), c) == add(a, add(b, c))
                ok &= mul(mul(a, b), c) == mul(a, mul(b, c))
                ok &= mul(a, add(b, c)) == add(mul(a, b), mul(a, c))
    # The congruence: cap is compatible with + and * on all naturals.
    for x in range(80):
        for y in range(80):
            ok &= cap(m, x + y) == cap(m, cap(m, x) + cap(m, y))
            ok &= cap(m, x * y) == cap(m, cap(m, x) * cap(m, y))
    return ok


for m in range(1, 9):
    assert check_semiring(m), m
print("1. semiring laws hold for m = 1..8; m = 1 has elements",
      sorted({cap(1, x) for x in range(20)}), "with 1+1 =", cap(1, 2), "and 1*1 =", cap(1, 1))

# --- 2. no predecessor -------------------------------------------------------

m = 4
same = [(x, y) for x in range(40) for y in range(x + 1, 40)
        if x > 0 and y > 0 and cap(m, x) == cap(m, y) and cap(m, x - 1) != cap(m, y - 1)]
print(f"2. m = {m}: {same[0]} have the same normal form {cap(m, same[0][0])}, "
      f"but their predecessors have {cap(m, same[0][0] - 1)} and {cap(m, same[0][1] - 1)}")

# --- 3. counters that shrink -------------------------------------------------
# Each object is referenced up to some peak and then released again. Peaks are
# heavy tailed: most are small and a few are large, as with reference counts.


def lifetime(m, peak):
    """Wrapped normal form and sticky counter over one object's life."""
    true = wrapped = sticky = 0
    freed_early = False
    for _ in range(peak):
        true += 1
        wrapped = cap(m, wrapped + 1)
        sticky = min(sticky + 1, m)
    for _ in range(peak):
        true -= 1
        wrapped = wrapped - 1 if wrapped > 0 else 0
        sticky = sticky - 1 if sticky < m else sticky          # stuck at m
        freed_early |= wrapped == 0 and true > 0               # wrapped form would free it too early
    return freed_early, sticky == 0, sticky == m, true


m, objects = 16, 100_000
rng3 = random.Random(1)
peaks = [min(int(1 / (1 - rng3.random())), 5000) for _ in range(objects)]   # P(peak >= k) = 1/k
early = leaked = right = 0
for peak in peaks:
    freed_early, sticky_zero, stuck, true = lifetime(m, peak)
    assert true == 0
    early += freed_early
    leaked += stuck
    right += sticky_zero
print(f"3. m = {m}, {objects} objects; {sum(p >= m for p in peaks)} of them have a peak at or above the frontier,"
      f" {sum(p >= 2 * m for p in peaks)} at or above twice the frontier:")
print(f"   wrapped normal form: {early} objects reach zero while still referenced (freed too early)")
print(f"   sticky counter:      0 freed too early; {right} freed by the count; "
      f"{leaked} stuck at the frontier and left for a trace to reclaim")

# --- 4. bracket summaries ----------------------------------------------------


def summary(text):
    closes = opens = 0
    for c in text:
        if c == "(":
            opens += 1
        elif opens:
            opens -= 1
        else:
            closes += 1
    return closes, opens


def combine(s, t, sat=None):
    (a1, b1), (a2, b2) = s, t
    a, b = a1 + max(0, a2 - b1), b2 + max(0, b1 - a2)
    return (min(a, sat), min(b, sat)) if sat else (a, b)


rng = random.Random(2)
rand = lambda: "".join(rng.choice("()") for _ in range(rng.randrange(0, 12)))
assert all(summary(u + v) == combine(summary(u), summary(v))
           for u, v in ((rand(), rand()) for _ in range(5000)))
print("4. summary(u + v) = combine(summary(u), summary(v)) on 5000 random pairs")
M = 4
u, v = "(" * 5, ")" * 4
capped = combine(tuple(min(x, M) for x in summary(u)), tuple(min(x, M) for x in summary(v)), M)
print(f"   with the components stopped at {M}: {u!r} then {v!r} gives {capped}, "
      f"but the text has {summary(u + v)}")

# --- 5. balanced brackets need more than n states ----------------------------

n = 40
balanced = lambda t: summary(t) == (0, 0)
distinct = all(balanced("(" * k + ")" * k) and not balanced("(" * l + ")" * k)
               for k in range(n + 1) for l in range(n + 1) if k != l)
print(f"5. the {n + 1} prefixes '('*k, k = 0..{n}, are pairwise told apart by a suffix: {distinct}")
