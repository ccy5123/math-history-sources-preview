#!/usr/bin/env python3
"""Shanks's arctan(1/5): the known slips, and a bounded search for the slip(s)
behind the error that starts at place 602.   Needs numpy.
Run:  python3 shanks5.py              (about three minutes)

RANGE OF THE SEARCH (fixed before it was run)
  terms n = 1, 3, ..., 1011 (all terms above 10^-709); first wrong place
  p = 590..606; error of either sign.
  a  c/n * 10^-d         wrong remainder c = 1..n-1 in dividing 5^-n by n, d = 600..606
  b  the digits of term n from place p on: drop g digits, insert g zeros,
     write a block of g digits twice (g = 1..10), leave the rest out, or
     add the rest twice
  c  carried on: digits of 5^-n (n = 595..1011) wrong by c = 1..99 at
     d = 600..606, and the operations b on the digits of 5^-n, all later
     powers being got from the wrong one by dividing by 25
  d  whole terms: omitted, added twice, wrong sign, moved 1..5 places either
     way, 5^-n divided by n-2 or n+2
  e  c * 10^-d in a sum, c = 1..999, d = 600..612
  Each slip either goes on to the end or stops at place 609 (the length of
  the 1853 value); likewise the two known slips.
  Test 1: one slip.  Test 2: any two slips.  Test 3: any number of slips in
  recurring decimals (continued fraction).
"""
import random
import sys

import numpy as np

from shanks239 import A5_1853, A5_1873_CORR, N, SC, T5, digits, sci, sign

HI, LO = 617, 632                    # window: hi in 10^-617, lo in 10^-632
BASE = 10 ** 15
U_LO = 10 ** (N - LO)
LIMIT = 10 ** (HI - 600)             # keep slips smaller than 10^-600
TERMS = range(1, 1012, 2)


def power(n):
    return SC // 5 ** n


def term(n):
    return SC // (n * 5 ** n)


def tail(t, p):
    """The part of t from place p on."""
    return t % 10 ** (N - p + 1)


def drop(t, p, g):
    return t - tail(t, p) + tail(t, p + g) * 10 ** g


def operations(t, p):
    """(name, altered value) for the operations of kind b."""
    a = tail(t, p)
    yield "rest left out", t - a
    yield "rest twice", t + a
    for g in range(1, 11):
        yield "drop %d" % g, drop(t, p, g)
        yield "insert %d zeros" % g, t - a + a // 10 ** g
        block = (a - tail(t, p + g))
        yield "block of %d twice" % g, t - a + block + a // 10 ** g


def carry_unit(n):
    """Sum of sign/(25^j (n+2j)), in units of 10^-N."""
    x, m, s = SC, n, 0
    while x:
        s += sign(m) * (x // m)
        x //= 25
        m += 2
    return s


# ---------------------------------------------------------------- known slips
A = drop(term(497), 531, 1) - term(497) + 10 ** (N - 533)
B = -tail(term(29), 569)
B_HAYES = drop(term(145), 569, 5) - term(145)
E73 = int(A5_1873_CORR) * 10 ** (N - 709) - T5
E53 = int(A5_1853) * 10 ** (N - 609) - T5


def stop(x, up=0):
    """The slip x as it stands if the digits after place 609 are right."""
    u = 10 ** (N - 609)
    return (x // u + up) * u


def baselines(e):
    for na, a in (("A goes on", A), ("A stops at 609", stop(A))):
        for nb, b in (("B goes on", B), ("B stops at 609", stop(B))):
            yield na + ", " + nb, e - a - b


# ------------------------------------------------------------ list of slips
def build():
    his, los, names = [], [], []      # names: list of (start index, describer)
    count = 0
    seen = set()
    buf_h, buf_l, buf_n = [], [], []

    def add(x, name):
        h, l = divmod(x // U_LO, BASE)
        if x and -LIMIT < h < LIMIT and (h, l) not in seen:
            seen.add((h, l))
            buf_h.append(h)
            buf_l.append(l)
            buf_n.append(name)

    for n in TERMS:
        t, pw, s = term(n), power(n), sign(n)
        for p in range(590, 607):
            for nm, v in operations(t, p):
                add(s * (v - t), ("b", n, p, nm))
        for nm, v in (("omitted", 0), ("twice", 2 * t), ("wrong sign", -t), ("over n-2", pw // max(n - 2, 1)),
                      ("over n+2", pw // (n + 2)), *(("moved %+d" % k, t * 10 ** k) for k in range(1, 6)),
                      *(("moved %+d" % -k, t // 10 ** k) for k in range(1, 6))):
            add(s * (v - t), ("d", n, nm))
        if n >= 595:
            u = carry_unit(n)
            for p in range(590, 607):
                for nm, v in operations(pw, p):
                    add((v - pw) * u // SC, ("c", n, p, nm))
            for d in range(600, 607):
                y = 10 ** (N - d) * u // SC
                for c in range(1, 100):
                    add(c * y, ("c", n, d, c))
                    add(-c * y, ("c", n, d, -c))
    for d in range(600, 613):
        for c in range(1, 1000):
            add(c * 10 ** (N - d), ("e", d, c))
            add(-c * 10 ** (N - d), ("e", d, -c))
    his.append(np.array(buf_h, dtype=np.int64))
    los.append(np.array(buf_l, dtype=np.int64))
    names.append((0, lambda i: buf_n[i]))
    count = len(buf_h)
    # kind a, vectorised
    for n in TERMS:
        c = np.arange(1, n, dtype=np.int64)
        c = c[np.gcd(c, n) == 1] if n > 1 else c
        for d in range(600, 607):
            h, l = divmod(10 ** (LO - d) // n, BASE)
            hh, ll = c * h, c * l
            hh, ll = hh + ll // BASE, ll % BASE
            for sg in (1, -1):
                H, L = (hh, ll) if sg == 1 else (-hh - 1, BASE - 1 - ll)
                k = np.abs(H) < LIMIT
                his.append(H[k])
                los.append(L[k])
                names.append((count, lambda i, n=n, d=d, cc=c[k], sg=sg: ("a", n, d, int(sg * cc[i]))))
                count += len(H[k])
    h, l = np.concatenate(his), np.concatenate(los)
    starts = np.array([s for s, _ in names])

    def describe(i):
        m = len(h)
        kind = i // m
        i %= m
        j = int(np.searchsorted(starts, i, side="right")) - 1
        return names[j][1](i - int(starts[j])), ("goes on", "stops at 609", "stops at 609, +1")[kind]

    # variants that stop at place 609
    q = 10 ** (HI - 609)
    f = np.floor_divide(h, q) * q
    z = np.zeros_like(l)
    return np.concatenate([h, f, f + q]), np.concatenate([l, z, z]), describe


def split(x):
    return divmod(x // U_LO, BASE)


def test_one(r, H, L, keep):
    """Slips that leave less than |r| / 10^keep."""
    h, _ = split(r)
    lim = max(abs(h) // 10 ** keep, 1)
    i = np.nonzero(np.abs(H - h) <= lim)[0]
    return sorted(i, key=lambda j: abs(int(H[j]) - h))


def test_two(r, H, L, order, tol=2000):
    """Pairs whose sum is r to within tol units of place 632 (a true pair is
    found if the next slip is below about 10^-629)."""
    rh, rl = split(r)
    Hs, Ls = H[order], L[order]
    want = rh - Hs
    out = []
    for dlt in (-1, 0, 1):
        a = np.searchsorted(Hs, want + dlt, side="left")
        b = np.searchsorted(Hs, want + dlt, side="right")
        idx = np.nonzero(b > a)[0]
        while len(idx):
            j = a[idx]
            diff = (Hs[idx] + Hs[j] - rh) * BASE + Ls[idx] + Ls[j] - rl
            for x, y in zip(idx[np.abs(diff) <= tol], j[np.abs(diff) <= tol]):
                if x <= y:
                    out.append((int(order[x]), int(order[y])))
            a[idx] += 1
            idx = idx[b[idx] > a[idx]]
    return out


def continued(x, place, least=10 ** 8):
    """Partial quotients >= least of |x| * 10^place, with the convergent
    before them: a large one means that x is a fraction with that small
    denominator up to a much smaller error."""
    a, b = abs(x), 10 ** (N - place)
    h0, h1, k0, k1, i, out = 0, 1, 1, 0, 0, []
    while b and k1 < 10 ** 25:
        q, (a, b) = a // b, (b, a % b)
        if i and q >= least:
            out.append((q, h1, k1))
        h0, h1, k0, k1, i = h1, q * h1 + h0, k1, q * k1 + k0, i + 1
    return out


def main():
    print("1. Known slips")
    print("  1873 - true =", sci(E73), "  1853 - true =", sci(E53))
    print("  A: term 497, the 0 at place 531 dropped, and +1 at place 533; left (1873)", sci(E73 - A))
    print("  B: term 29 left out from place 569; left (1873) %s, (1853) %s" % (sci(E73 - A - B, 24), sci(E53 - A - B, 8)))
    print("  Hayes's five digits dropped in term 145 give the same error as B to place",
          N - len(str(abs(B - B_HAYES))) if B != B_HAYES else N)
    print("  1873 - 1853 =", sci(E73 - E53, 8), "(places 602-609)")
    print("  continued fraction of the whole error from place 530:",
          [(q if q < 10 ** 12 else "%.1e" % q, a, b) for q, a, b in continued(E73, 530)][:3])
    print("  the same after A, from place 569:",
          [("%.1e" % q, a, b) for q, a, b in continued(E73 - A, 569, 10 ** 6)][:3])

    H, L, describe_all = build()
    listed = len(H) // 3
    # different slips often give the same error: keep one of each value
    first = np.lexsort((L, H))
    new = np.ones(len(first), dtype=bool)
    new[1:] = (np.diff(H[first]) != 0) | (np.diff(L[first]) != 0)
    first = first[new]
    H, L = H[first], L[first]
    order = np.arange(len(H))
    describe = lambda i: describe_all(int(first[i]))
    print("2. Search: %d slips, each in three variants; %d different errors" % (listed, len(H)))

    print("  Controls: planted slips, each class (a-e) drawn equally often, and a further error at place t")
    random.seed(2)
    pool = {k: [] for k in "abcde"}
    while min(len(v) for v in pool.values()) < 20:
        i = random.randrange(len(H))
        pool[describe(i)[0][0]].append(i)
    val = lambda k: (int(H[k]) * BASE + int(L[k])) * U_LO
    jobs = []
    for t in (612, 620, 626, 628, 630, 640):
        for trial in range(10):
            i = random.choice(pool["abcde"[trial % 5]])
            j = random.choice(pool["abcde"[(trial * 2 + 1) % 5]])
            jobs.append((t, i, j, val(i), val(j), random.choice((1, -1)) * 10 ** (N - t)))

    res = []
    for t, i, j, vi, vj, third in jobs:
        # slips below 10^-603 cannot be seen singly to seven figures; skip them
        one = i in test_one(vi + third, H, L, 7) if abs(int(H[i])) > 10 ** 14 else None
        two = any(abs(val(u) + val(v) - vi - vj) < 10 * U_LO for u, v in test_two(vi + vj + third, H, L, order))
        res.append((t, one, two))
    for t in (612, 620, 626, 628, 630, 640):
        o = [x for tt, x, _ in res if tt == t and x is not None]
        w = [x for tt, _, x in res if tt == t]
        print("    t = %d: one slip recovered %d of %d, two slips recovered %d of %d" % (t, sum(o), len(o), sum(w), len(w)))

    for name, r in baselines(E73):
        print("  1873, %s: error %s" % (name, sci(r, 16)))
        one = test_one(r, H, L, 7)
        print("    one slip, agreeing to 7 figures or more: %d" % len(one))
        for j in one[:4]:
            print("       left %.1e of it:" % (abs(int(H[j]) - split(r)[0]) / abs(split(r)[0])), describe(int(j)))
        two = test_two(r, H, L, order)
        print("    two slips, agreeing to place 628: %d" % len(two), [(describe(i), describe(j)) for i, j in two[:3]])
        print("    fraction with a small denominator:", continued(r, 600) or "none")
    r = E53 - A - B
    one = test_one(r, H, L, 6)
    print("  1853: error %s known to 7 figures only; single slips agreeing to 6 figures: %d" % (
        sci(r, 8), len(one)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
