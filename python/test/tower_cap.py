"""(1) The statement that CappedResidue.agda leaves unproved: x |-> a^x mod m factors through the congruence of cap_M
        iff  M >= mu(a,m) and pi(a,m) divides M,   where mu is the index (pre-period) and pi the period of a^x mod m.
    (2) Towers a^^b (the second Knuth arrow) computed modulo m with cap along the chain m, phi(m), phi(phi(m)), ...
        compared with the exact value."""
from math import gcd
from sympy import totient

def cap(M, x): return x if x < M else x % M + M

def mu_pi(a, m):
    seen, x, v = {}, 0, 1 % m
    while v not in seen: seen[v] = x; v = v * a % m; x += 1
    return seen[v], x - seen[v]

# ---------------- (1) factorisation criterion, exhaustive on a small range ----------------
bad_suff = bad_nec = bad_phi = 0; checked = 0
for m in range(1, 61):
    ph = int(totient(m))
    for a in range(0, m + 1):
        mu, pi = mu_pi(a, m)
        s = [pow(a, x, m) if not (a == 0 and x == 0) else 1 % m for x in range(0, 4 * m + 8)]
        def factors(M):
            cls = {}
            for x in range(len(s)):
                k = cap(M, x)
                if cls.setdefault(k, s[x]) != s[x]: return False
            return True
        for M in range(1, 2 * m + 4):
            expect = (M >= mu and M % pi == 0)
            got = factors(M)
            checked += 1
            if expect and not got: bad_suff += 1
            if got and not expect: bad_nec += 1
        if not (ph >= mu and ph % pi == 0): bad_phi += 1
print(f"(1) {checked} cases (m<=60, 0<=a<=m, M<=2m+3)")
print(f"    'M >= index and period | M'  is sufficient: counterexamples = {bad_suff};  necessary: counterexamples = {bad_nec}")
print(f"    M = phi(m) is always valid (phi >= index and period | phi): counterexamples = {bad_phi}")

# ---------------- (2) towers modulo m with the cap trick along the phi-chain ----------------
def cap_pow(a, e, m):
    """cap_m(a^e) from the capped multiplication only (cap-mul): exact for the exponent e that is given."""
    r, base = cap(m, 1), cap(m, a)
    while e:
        if e & 1: r = cap(m, r * base)
        base = cap(m, base * base); e >>= 1
    return r

def tet_cap(a, b, m):
    if m == 1: return 1
    if b == 0: return cap(m, 1)
    return cap_pow(a, tet_cap(a, b - 1, int(totient(m))), m)

def tet_exact(a, b):
    v = 1
    for _ in range(b): v = a ** v
    return v

res_bad = cap_bad = total = 0; example = None
for (a, b) in [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (3, 1), (3, 2), (3, 3), (4, 1), (4, 2), (4, 3), (5, 2), (5, 3),
               (6, 2), (6, 3), (7, 2), (10, 2), (12, 2), (20, 2), (30, 2)]:
    T = tet_exact(a, b)
    for m in range(1, 201):
        got, true_cap = tet_cap(a, b, m), cap(m, T)
        total += 1
        if got % m != T % m: res_bad += 1
        if got != true_cap:
            cap_bad += 1
            if example is None and got % m == T % m: example = (a, b, m, got, true_cap)
print(f"\n(2) towers a^^b mod m, {total} cases:")
print(f"    residue differs from the exact value: {res_bad}")
print(f"    the capped value differs from the exact cap (residue right, size bit wrong): {cap_bad}   e.g. (a,b,m,got,true cap) = {example}")
