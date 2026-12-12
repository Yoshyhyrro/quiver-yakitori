"""Reproduce the Cayley-Dickson pair-seed nullity table (Carabiner H5/H6)
and compare the Golay-weight frontier key with structural keys."""
from fractions import Fraction
from collections import Counter, defaultdict
import math, random, itertools, json

def conj(a): return [a[0]] + [-x for x in a[1:]]

def cd_mul(a, b):
    n = len(a)
    if n == 1: return [a[0] * b[0]]
    h = n // 2
    a1, a2, c, d = a[:h], a[h:], b[:h], b[h:]
    ac = cd_mul(a1, c); ds_b = cd_mul(conj(d), a2)
    da = cd_mul(d, a1); b_cs = cd_mul(a2, conj(c))
    return [x - y for x, y in zip(ac, ds_b)] + [x + y for x, y in zip(da, b_cs)]

def rank(rows):
    m = [[Fraction(x) for x in r] for r in rows]
    r = 0
    for col in range(len(m[0])):
        piv = next((i for i in range(r, len(m)) if m[i][col] != 0), None)
        if piv is None: continue
        m[r], m[piv] = m[piv], m[r]
        for i in range(len(m)):
            if i != r and m[i][col] != 0:
                f = m[i][col] / m[r][col]
                m[i] = [x - f * y for x, y in zip(m[i], m[r])]
        r += 1
    return r

def nullity_table(k):
    n = 2 ** k
    tab = {}
    for i in range(n):
        for j in range(i + 1, n):
            a = [0] * n; a[i] = 1; a[j] = 1
            cols = []
            for x in range(n):
                e = [0] * n; e[x] = 1
                cols.append(cd_mul(a, e))
            tab[(i, j)] = n - rank(cols)        # nullity of L_a
    return tab

t4 = nullity_table(4)
print("k=4:", sum(1 for v in t4.values() if v > 0), "zero divisors of", len(t4), Counter(t4.values()))
t5 = nullity_table(5)
print("k=5:", sum(1 for v in t5.values() if v > 0), "zero divisors of", len(t5), sorted(Counter(t5.values()).items()))
json.dump({f"{i},{j}": v for (i, j), v in t5.items()}, open("t5.json", "w"))
