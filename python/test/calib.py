"""Calibration of EXISTING methods: how much does the signal that crosses a layer boundary matter?
Network 64 - H - 10 (ReLU, softmax). The output layer always learns from its own local error.
The hidden layer receives either the true backpropagated error (BP), a fixed random projection of an
error signal that was quantised to few levels (DFA-*), or nothing (readout only)."""
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X = X / 16.0
Y = np.eye(10)[y]

def softmax(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)

def quantise(e, levels):
    if levels is None: return e                     # real valued
    if levels == "ternary": t = 0.1; return (e > t).astype(float) - (e < -t).astype(float)
    if levels == "sign": return np.where(e >= 0, 1.0, -1.0)
    return np.round(e * levels) / levels            # uniform, 'levels' steps on each side of 0

def train(method, H, lr, seed, Xtr, Ytr, epochs=60, bs=32):
    r = np.random.default_rng(seed)
    W1 = r.normal(0, np.sqrt(2 / 64), (64, H)); b1 = np.zeros(H)
    W2 = r.normal(0, np.sqrt(1 / H), (H, 10)); b2 = np.zeros(10)
    B = r.normal(0, 1 / np.sqrt(10), (10, H))       # fixed random feedback (never trained)
    kind = {"readout": None, "BP": "bp", "DFA-real": None, "DFA-8lvl": 4, "DFA-ternary": "ternary", "DFA-sign": "sign"}[method]
    n = len(Xtr)
    for _ in range(epochs):
        idx = r.permutation(n)
        for i in range(0, n, bs):
            j = idx[i:i + bs]; xb, yb = Xtr[j], Ytr[j]
            a = xb @ W1 + b1; h = np.maximum(a, 0); p = softmax(h @ W2 + b2)
            e = (p - yb)                              # local error of the output layer
            if method == "BP": d = (e @ W2.T) * (a > 0)
            elif method == "readout": d = None
            else: d = (quantise(e, kind) @ B) * (a > 0)
            W2 -= lr * h.T @ e / len(j); b2 -= lr * e.mean(0)
            if d is not None: W1 -= lr * xb.T @ d / len(j); b1 -= lr * d.mean(0)
    return W1, b1, W2, b2

def acc(par, Xs, ys):
    W1, b1, W2, b2 = par
    return float((np.argmax(np.maximum(Xs @ W1 + b1, 0) @ W2 + b2, 1) == ys).mean())

methods = ["readout", "DFA-sign", "DFA-ternary", "DFA-8lvl", "DFA-real", "BP"]
for H in (64, 16):
    print(f"\nhidden units H = {H}   (test accuracy %, mean +- sd over 5 seeds; lr chosen on a validation split)")
    res = {m: [] for m in methods}
    for seed in range(5):
        Xtv, Xte, ytv, yte = train_test_split(X, y, test_size=0.3, random_state=seed, stratify=y)
        Xtr, Xva, ytr, yva = train_test_split(Xtv, ytv, test_size=0.2, random_state=seed, stratify=ytv)
        Ytr = np.eye(10)[ytr]
        for m in methods:
            best = max(((acc(train(m, H, lr, seed, Xtr, Ytr), Xva, yva), lr) for lr in (0.01, 0.03, 0.1, 0.3)))
            par = train(m, H, best[1], seed, np.vstack([Xtr, Xva]), np.eye(10)[np.concatenate([ytr, yva])])
            res[m].append(100 * acc(par, Xte, yte))
    for m in methods:
        v = np.array(res[m]); print(f"  {m:12s} {v.mean():6.2f} +- {v.std():4.2f}")
