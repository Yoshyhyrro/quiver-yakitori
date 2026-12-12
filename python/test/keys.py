import json, math, random
from collections import Counter, defaultdict
t5 = {tuple(map(int, k.split(","))): v for k, v in json.load(open("t5.json")).items()}

# ---- 1. Check the H6 cross-pair closed form ----
def rule(i, j):
    di, dj = i % 8, j % 8
    bi, bj = i // 8, j // 8
    if (bi, bj) == (0, 2): return 0 if (i == 0 or j == 16 or di == dj) else 12
    if (bi, bj) == (1, 3): return 0 if di == dj else 12
    if (bi, bj) == (0, 3): return 0 if i == 0 else (12 if (dj == 0 or dj == di) else 4)
    if (bi, bj) == (1, 2): return 0 if j == 16 else (12 if (di == 0 or di == dj) else 4)
cross = [(i, j) for (i, j) in t5 if i < 16 <= j]
bad = [(c, t5[c], rule(*c)) for c in cross if t5[c] != rule(*c)]
print(f"H6 cross pairs: {len(cross)} checked, {len(bad)} mismatches vs the closed form")

# ---- 2. Golay frontier key, copied from core/golay_frontier.scm ----
GEN = [0xC75,0x63B,0xF68,0x7B4,0x3DA,0xD99,0x6CD,0x367,0xDC6,0xA97,0x93E,0x8EB]
def encode(info):
    p = 0
    for b in range(12):
        if (info >> b) & 1: p ^= GEN[b]
    return (info << 12) | p
wt = lambda x: bin(x).count("1")
dist = Counter(wt(encode(i)) for i in range(4096))
print("Golay weight distribution over all 4096 infos:", sorted(dist.items()))
mode = lambda tau: "stack" if min(tau, 24) / 24.0 < 0.5 else "queue"

cells = sorted(t5)                       # all 496 pairs i<j
nu = {c: t5[c] for c in cells}

def H(labels):
    n = len(labels); c = Counter(labels)
    return -sum(v / n * math.log2(v / n) for v in c.values())
def cond_H(keys, labels):
    g = defaultdict(list)
    for k, l in zip(keys, labels): g[k].append(l)
    n = len(labels)
    return sum(len(v) / n * H(v) for v in g.values())
labels = [nu[c] for c in cells]
H0 = H(labels)

def report(name, keyf):
    keys = [keyf(*c) for c in cells]
    h = cond_H(keys, labels)
    ncls = len(set(keys))
    # permutation baseline with the same class sizes
    rnd = []
    ks = keys[:]
    for _ in range(2000):
        random.shuffle(ks); rnd.append(cond_H(ks, labels))
    p = sum(1 for x in rnd if x <= h) / len(rnd)
    print(f"{name:46s} classes={ncls:3d}  H(nu|key)={h:5.3f} of {H0:5.3f}  "
          f"explained={(1-h/H0)*100:5.1f}%  shuffle-baseline={(1-sum(rnd)/len(rnd)/H0)*100:4.1f}%  P(shuffle>=)={p:.3f}")

random.seed(0)
info = lambda i, j: (i << 5) | j                      # 10 bits fit in the 12 info bits
report("Golay joint mode (stack/queue)",        lambda i, j: mode(wt(encode(info(i, j)))))
report("Golay joint weight class (0/8/12/16/24)", lambda i, j: wt(encode(info(i, j))))
report("Golay row-mode x col-mode",             lambda i, j: (mode(wt(encode(i))), mode(wt(encode(j)))))
report("Golay row-weight x col-weight",         lambda i, j: (wt(encode(i)), wt(encode(j))))

# ---- 3. Capped keys (M=16 makes cap the identity on 0..31; M=8 is the CD4 level) ----
def cap(x, M): return x if x < M else x % M + M
report("cap_8(i), cap_8(j)  (forgets the block)",       lambda i, j: (cap(i, 8), cap(j, 8)))
report("big_16(i), big_16(j)  (size bits only)",        lambda i, j: (i >= 16, j >= 16))
report("(big_16 i, big_16 j, i mod 8 == j mod 8)",      lambda i, j: (i >= 16, j >= 16, i % 8 == j % 8))
def struct(i, j):
    di, dj = i % 8, j % 8
    return (i // 8, j // 8, di == 0, dj == 0, di == dj)
report("structural: (blocks, di=0, dj=0, di=dj)",       struct)
print("capped carrier for M=16 is exactly 0..31:", all(cap(x, 16) == x for x in range(32)))
print("cap_8 merges 8,16,24:", {cap(x, 8) for x in (8, 16, 24)})
