"""For the 120 pair seeds x = e_i + c*e_j of the 16-dimensional Cayley-Dickson algebra (k = 4), compute det(L_x)
exactly and compare its prime factors with the factorisation of c^2 - 1 and c^2 + 1 (decided in advance)
and with a fixed grid of primes (a sample, as in the notes: all primes below 100)."""
from sympy import factorint, primerange
from collections import defaultdict

def conj(a): return [a[0]] + [-x for x in a[1:]]
def cd_mul(a, b):
    n = len(a)
    if n == 1: return [a[0] * b[0]]
    h = n // 2
    a1, a2, c, d = a[:h], a[h:], b[:h], b[h:]
    ac = cd_mul(a1, c); ds_b = cd_mul(conj(d), a2); da = cd_mul(d, a1); b_cs = cd_mul(a2, conj(c))
    return [x - y for x, y in zip(ac, ds_b)] + [x + y for x, y in zip(da, b_cs)]

def det_bareiss(M):
    """Exact integer determinant (fraction-free elimination)."""
    n = len(M); A = [r[:] for r in M]; sign = 1; prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if A[i][k] != 0), None)
            if sw is None: return 0
            A[k], A[sw] = A[sw], A[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]

N = 16
def Lx(i, j, c):
    x = [0] * N; x[i] += 1; x[j] += c
    cols = []
    for t in range(N):
        e = [0] * N; e[t] = 1
        cols.append(cd_mul(x, e))
    return [[cols[t][r] for t in range(N)] for r in range(N)]      # columns = x * e_t

def primes_of(n): return set(factorint(abs(n))) if abs(n) > 1 else set()

GRID = list(primerange(2, 100))
rows = []
for c in range(2, 13):
    pred_minus, pred_plus = primes_of(c * c - 1), primes_of(c * c + 1)
    by_class = defaultdict(list)
    for i in range(N):
        for j in range(i + 1, N):
            d = det_bareiss(Lx(i, j, c))
            by_class[frozenset(factorint(abs(d)))].append((i, j, d))
    # exceptional prime sets that occur, with how many seeds have each set
    sets = sorted(((sorted(s), len(v)) for s, v in by_class.items()), key=lambda t: -t[1])
    union = set().union(*[set(s) for s, _ in sets])
    in_pred = union <= (pred_minus | pred_plus)
    grid_seen = union & set(GRID)
    rows.append((c, sets, sorted(pred_minus), sorted(pred_plus), in_pred, sorted(union - set(GRID))))
    zero_det = sum(1 for v in by_class.values() for (_, _, d) in v if d == 0)
    print(f"c={c:2d}  c^2-1={c*c-1:4d} {sorted(pred_minus)!s:12s} c^2+1={c*c+1:4d} {sorted(pred_plus)!s:12s}"
          f" | exceptional sets (seeds): {sets} | all in prediction: {in_pred} | missed by the grid <100: {sorted(union - set(GRID))} | det=0: {zero_det}")

print("\n--- exact determinant shape: det(L_x) = +-(c^2+1)^b * (c^2-1)^a ?  (k = 4, c = 2..12)")
from collections import Counter
ok_all = True
shape = Counter()
for c in range(2, 13):
    n_plus, n_minus = c * c + 1, c * c - 1
    for i in range(N):
        for j in range(i + 1, N):
            d = abs(det_bareiss(Lx(i, j, c)))
            found = None
            for a in range(0, 13):
                for b in range(0, 13):
                    if n_minus ** a * n_plus ** b == d: found = (a, b); break
                if found: break
            if found is None: ok_all = False; print("no (a,b) for", (i, j, c), d)
            else: shape[(found, "ZD seed" if (i % 8 != 0 and j % 8 != 0 and 0) else "")] += 0; shape[found] += 1
print("every determinant has the form (c^2-1)^a (c^2+1)^b:", ok_all)
print("(a, b) -> number of (seed, c) pairs:", sorted(((k, v) for k, v in shape.items() if isinstance(k[0], int)), key=lambda t: t[0]))
# equality (not only inclusion) of the exceptional set with the prediction, for the two classes
eq = True
for c in range(2, 13):
    zd_pairs = set()
    for i in range(N):
        for j in range(i + 1, N):
            d = abs(det_bareiss(Lx(i, j, c))); s = set(factorint(d)) if d > 1 else set()
            plus = primes_of(c * c + 1); minus = primes_of(c * c - 1)
            if s != plus and s != (plus | minus): eq = False; print("neither class:", c, (i, j), sorted(s))
print("exceptional set equals primes(c^2+1) or primes(c^2+1) U primes(c^2-1) for every seed and c:", eq)
