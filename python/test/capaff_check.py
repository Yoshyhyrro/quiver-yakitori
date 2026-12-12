"""A finite, non-commutative target monoid for Eval: the capped affine monoid CapAff_M.
Elements (a, b) with a, b capped numbers of the modulus M (2M values each).  Product (affine maps x -> a x + b):
    (a1, b1) . (a2, b2) = (cap(a1*a2), cap(a1*b2 + b1)).   Identity (1, 0).
Dual numbers (a + b eps), for comparison:  (a1, b1) * (a2, b2) = (cap(a1*a2), cap(a1*b2 + a2*b1)).
Everything is checked by exhaustion on small M; nothing here is a proof."""
import itertools, random
from collections import Counter

def cap(M, x): return x if x < M else x % M + M

def elems(M): return [(a, b) for a in range(2 * M) for b in range(2 * M)]      # cap is the identity on 0..2M-1
def aff(M, p, q): return (cap(M, p[0] * q[0]), cap(M, p[0] * q[1] + p[1]))
def dual(M, p, q): return (cap(M, p[0] * q[0]), cap(M, p[0] * q[1] + q[0] * p[1]))

print("== 1. monoid laws and (non-)commutativity")
print(f"{'M':>2} {'|Mo|':>5} {'assoc':>7} {'identity':>9} {'affine non-commuting pairs':>27} {'dual non-commuting':>19} {'translations (a=1) non-comm.':>29}")
for M in range(1, 6):
    E = elems(M)
    assoc = all(aff(M, aff(M, x, y), z) == aff(M, x, aff(M, y, z)) for x in E for y in E for z in E)
    ident = all(aff(M, (1, 0), x) == x == aff(M, x, (1, 0)) for x in E)
    nc = sum(1 for x in E for y in E if aff(M, x, y) != aff(M, y, x))
    ncd = sum(1 for x in E for y in E if dual(M, x, y) != dual(M, y, x))
    tr = [(1, b) for b in range(2 * M)]
    nct = sum(1 for x in tr for y in tr if aff(M, x, y) != aff(M, y, x))
    print(f"{M:2d} {len(E):5d} {str(assoc):>7} {str(ident):>9} {nc:>14} of {len(E)**2:<6d} {ncd:>13} {nct:>22}")

print("\n== 2. capacity: a finite target cannot separate more classes than it has elements")
print(f"{'L':>2} {'words of length <= L (4 letters)':>34} {'multisets (commutative bound)':>31}")
for L in range(1, 7):
    words = sum(4 ** l for l in range(L + 1)); multis = sum(len(list(itertools.combinations_with_replacement(range(4), l))) for l in range(L + 1))
    print(f"{L:2d} {words:34d} {multis:31d}")

print("\n== 3. radix encoding of a type word: letter t -> (r, t) with r = 4;  product = (r^k, sum r^(i-1) t_i)")
def word_image(M, w):
    x = (1, 0)
    for t in w: x = aff(M, x, (cap(M, 4), t))
    return x
def true_image(w):                       # the same product with no capping at all
    a, b = 1, 0
    for t in w: a, b = a * 4, a * t + b
    return (a, b)
for L in (2, 3, 4):
    M = 4 ** L
    words = [w for l in range(L + 2) for w in itertools.product(range(4), repeat=l)]
    exact_words = [w for w in words if word_image(M, w) == true_image(w) or all(true_image(w)[i] < M for i in (0, 1))]
    imgs = Counter(word_image(M, w) for w in words)
    short = [w for w in words if len(w) <= L]
    short_inj = len({word_image(M, w) for w in short}) == len(short)
    ov = [w for w in words if len(w) == L + 1]
    print(f"M = 4^{L} = {M:4d} (|Mo| = {4*M*M}): words of length <= {L}: {len(short)}, all separated: {short_inj};"
          f"  words of length {L+1}: {len(ov)}, distinct images {len({word_image(M, w) for w in ov})}, "
          f"images shared with a shorter word: {sum(1 for w in ov if word_image(M, w) in {word_image(M, v) for v in short})}")

print("\n== 4. loops: the cyclic submonoid of g = (a, b) has an index mu and a period pi (n -> g^n); statistics over CapAff_M")
def mu_pi(M, g):
    seen, x, n = {}, (1, 0), 0
    while x not in seen: seen[x] = n; x = aff(M, x, g); n += 1
    return seen[x], n - seen[x]
for M in range(2, 6):
    stats = [mu_pi(M, g) for g in elems(M)]
    print(f"M={M}: max index {max(s[0] for s in stats)}, max period {max(s[1] for s in stats)}, distinct (index, period): {sorted(set(stats))[:8]}...")

print("\n== 5. a uniform exponent cap for loops: E = a multiple of every period, at least every index;  then g^n = g^(cap_E n) for all g, n")
from math import gcd
def lcm(a, b): return a * b // gcd(a, b)
def power(M, g, n):
    x = (1, 0)
    for _ in range(n): x = aff(M, x, g)
    return x
for M in range(2, 6):
    stats = [mu_pi(M, g) for g in elems(M)]
    L = 1
    for (_, p) in stats: L = lcm(L, p)
    E = L * max(1, -(-max(mu for mu, _ in stats) // L))          # least multiple of L that is >= the largest index
    ok = all(power(M, g, n) == power(M, g, cap(E, n)) for g in elems(M) for n in range(0, 3 * E + 3))
    # the same with a too small exponent modulus (E - L, when it is still >= 1) must fail for some g
    small = E - L
    bad = None if small < 1 else any(power(M, g, n) != power(M, g, cap(small, n)) for g in elems(M) for n in range(0, 3 * E + 3))
    print(f"M={M}: lcm of the periods = {L}, largest index = {max(mu for mu, _ in stats)},  E = {E},  g^n = g^(cap_E n) for all g and n <= {3*E+2}: {ok};  with E-{L} = {small}: fails for some g: {bad}")
