#!/usr/bin/env python3
"""Shanks's arctan(1/239): every number in the paper, from the printed digits.

Only Python integers and fractions are used (floats appear once, in the
score of section 6, after all exact arithmetic is done).
Run:  python3 shanks239.py            (about 3 seconds)

Decimal place d means the coefficient of 10^-d.  P_n = 239^-n.
Term n of the series is P_n / n with sign + for n = 1, 5, 9, ... and
- for n = 3, 7, 11, ...
"""
import random
import sys
from fractions import Fraction as F
from math import log10

# ---------------------------------------------------------------- 1. data
# Proc. R. Soc. 21 (1873), p. 319, read from the scan.
A239_1873 = """
00418 40760 02074 72386 45382 14959 28545 27410 48065 30763 19508 27019
61288 71817 78341 42289 32737 82605 81362 29094 54975 45066 64448 63756
05245 83947 89311 86505 89221 28833 09280 08462 71962 33077 33759 47634
60331 84734 14570 33198 60154 54814 80599 24498 30211 46039 12539 49527
60779 68815 58881 27339 78533 46518 04574 25481 35867 46447 51979 10232
83097 70020 64652 82763 46532 96910 48183 86543 56078 91959 14512 32220
94463 68627 66155 20831 67964 26465 74655 11032 51034 35262 82445 12693
55670 49968 44452 47904 33177 28393 07086 31401 93869 51950 37058 64107
70855 85540 45223 55388 14237 67708 36515 69182 52702 00229 30895 44950
04358 54409 34496 44014 24187 24950 92283 86239 54553 33565 16494 21220
06852 38821 94006 45849 29313 23886 73467 64889 18731 81682 83021 21101
37897 11546 96191 84692 18237 33903 04682 04140 79985 6684"""
# Place 75 is printed 7 ("69977"); the 1853 book has 8 ("6997824"), as does
# the true value.
A5_1873 = """
19739 55598 49880 75837 00497 65194 79029 34475 85103 78785 21015 17688
94024 10339 69977 24378 57326 97828 03728 80441 12628 11807 36913 60104
45647 98867 94239 35574 75654 95216 30327 00522 10747 00156 45015 56006
12861 85526 63325 73186 92806 64389 68061 89528 40582 59311 24251 61329
73139 93397 11323 35378 21796 08417 66483 10525 47303 96657 25650 48887
81553 09384 29057 93116 95934 19285 18063 64919 69751 94017 08560 94952
73686 73738 50840 08123 67856 15800 93298 22514 02324 66755 49211 02670
45743 78815 47483 90799 78985 02007 52236 96837 96139 22783 54193 25572
23284 13846 47744 13529 09705 46512 24383 02697 56051 83776 17781 64242
33783 03370 18192 64880 28277 68611 91509 85606 75901 21359 85563 63034
32100 56649 97826 76360 88711 52327 56610 84900 93773 38023 19504 70687
65729 38513 59243 19759 37947 36057 50636 20935 07853 2833"""
PI_1873 = """
14159 26535 89793 23846 26433 83279 50288 41971 69399 37510 58209 74944
59230 78164 06286 20899 86280 34825 34211 70679 82148 08651 32823 06647
09384 46095 50582 23172 53594 08128 48111 74502 84102 70193 85211 05559
64462 29489 54930 38196 44288 10975 66593 34461 28475 64823 37867 83165
27120 19091 45648 56692 34603 48610 45432 66482 13393 60726 02491 41273
72458 70066 06315 58817 48815 20920 96282 92540 91715 36436 78925 90360
01133 05305 48820 46652 13841 46951 94151 16094 33057 27036 57595 91953
09218 61173 81932 61179 31051 18548 07446 23798 34749 56735 18857 52724
89122 79381 83011 94912 98336 73362 44193 66430 86021 39501 60924 48077
23094 36285 53096 62027 55693 97986 95022 24749 96206 07497 03041 23668
86199 51100 89202 38377 02131 41694 11902 98858 25446 81639 79990 46597
00081 70029 63123 77381 34208 41307 91451 18398 05709 85"""
# Contributions to Mathematics (1853), pp. 86 (left half of each line) and 87.
A239_1853 = """
0041840 7600207 4723864 5382149 5928545 2741048 0653076
3195082 7019612 8871817 7834142 2893273 7826058 1362290
9454975 4506664 4486375 6052458 3947893 1186505 8922128
8330928 0084627 1962330 7733759 4763460 3318473 4145703
3198601 5454814 8059924 4983021 1460391 2539495 2760779
6881558 8812733 9785334 6518045 7425481 3586746 4475197
9102328 3097700 2064652 8276346 5329691 0481838 6543560
7891959 1451232 2209446 3686276 6155208 3167964 2646574
6551103 2510343 5262824 4512693 5567049 9684445 2479043
3177283 9307086 3140193 8695195 0370586 4107708 5585540
4522355 3881423 7677083 6515691 8252702 0022930 8954495
0043585 4409344 9644014 2418724 9509228 3862395 4553335
6516494 2122006 8523882"""
A5_1853 = """
1973955 5984988 0758370 0497651 9479029 3447585 1037878
5210151 7688940 2410339 6997824 3785732 6978280 3728804
4112628 1180736 9136010 4456479 8867942 3935574 7565495
2163032 7005221 0747001 5645015 5600612 8618552 6633257
3186928 0664389 6806189 5284058 2593112 4251613 2973139
9339711 3233537 8217960 8417664 8310525 4730396 6572565
0488878 1553093 8429057 9311695 9341928 5180636 4919697
5194017 0856094 9527368 6737385 0840081 2367856 1580093
2982251 4023246 6755492 1102670 4574378 8154748 3907997
8985020 0752236 9683796 1392278 3541932 5572232 8413846
4774413 5290970 5465122 4383026 9756051 8377617 7816424
2337830 3370181 9264880 2827768 6119150 9856067 5901213
5985563 6303434 7839296"""
# The same book, terms of arctan(1/239) to 530 places: last four figures of
# each printed term, read from the scan.  Pages 71, 73 (n = 1, 5, 9, ...) and
# 83, 85 (n = 3, 7, 11, ...).
TERMS_PLUS = """0418 2520 4618 8356 0510 9476 9405 5600 8927 8098 8527 1339
4357 8793 7492 5992 4215 4058 5420 5675 8732 0128 9287 1668
5240 3791 0613 2712 0862 5850 1026 6223 7566 5765 3878 2020
7132 7554 9753 5407 7741 9618 8068 2964 1625 0946 1020 2112
8582 1969 6006 3067 3478 9996 7295 0107"""
TERMS_MINUS = """0742 8769 7864 4596 8202 3289 7891 1125 0075 3455 0006 6099
0423 3038 8270 4815 2658 4763 5135 1306 7697 8523 0234 5379
9781 6570 8798 1862 0267 4693 9758 5131 1360 5017 4047 9163
4154 1343 6708 4727 6855 0230 5895 5190 8204 4371 8257 1780
3025 0077 0381 4606 1061 3851 1853"""
A239_1873, A5_1873, PI_1873, A239_1853, A5_1853 = (
    "".join(s.split()) for s in (A239_1873, A5_1873, PI_1873, A239_1853, A5_1853))
A5_1873_CORR = A5_1873[:74] + "8" + A5_1873[75:]

N = 960                       # working places
SC = 10 ** N
Q = 57121                     # 239^2


def arctan_inv(q):
    """10^N * arctan(1/q); error far below 10^-900."""
    p, n, s = SC * 10 ** 20 // q, 1, 0
    while p:
        s += p // n if n % 4 == 1 else -(p // n)
        p //= q * q
        n += 2
    return s // 10 ** 20


T239, T5 = arctan_inv(239), arctan_inv(5)


def agree(a, b):
    """Number of leading places in which two digit strings agree."""
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def digits(x, places):
    return str(x // 10 ** (N - places)).zfill(places)


def sci(x, k=20):
    """An error (integer or Fraction in units of 10^-N) in scientific form."""
    v = int(x)
    if v == 0:
        return "0"
    s = str(abs(v))
    return ("-" if v < 0 else "+") + s[0] + "." + s[1:k] + "e-%d" % (N - len(s) + 1)


# ---------------------------------------------------- 2. error of a slip
def sign(n):
    return 1 if n % 4 == 1 else -1


def carried(n, c, d, q=Q):
    """Total error if the division of P_n by q (giving P_{n+2} when q = 57121)
    has its partial remainder at place d too large by c, everything after
    being computed correctly from the wrong value."""
    x, m, s = F(c * 10 ** (N - d), q), n + 2, F(0)
    while abs(x) > F(1, 10 ** 6):
        s += sign(m) * x / m
        x /= Q
        m += 2
    return s


def in_term(n, c, d):
    """Total error if only the division of P_n by n is wrong, by c at place d."""
    return F(sign(n) * c * 10 ** (N - d), n)


SLIPS = [
    ("P_31/57121: remainder at place 586 +9, carried on", carried(31, 9, 586)),
    ("P_83/83: +1 at place 628, that term only", in_term(83, 1, 628)),
    ("P_107/57121: remainder at place 665 +36, carried on", carried(107, 36, 665)),
    ("+2 at place 688, once", F(2 * 10 ** (N - 688))),
]


# ------------------------------------------- 3. forward long-hand computation
RULES = {"cut": lambda a, b: a // b, "round": lambda a, b: (2 * a + b) // (2 * b),
         "up": lambda a, b: -(-a // b)}


def forward(g, slips=(1, 2, 3, 4), powers="cut", terms="cut", extra=0):
    """Schoolbook computation with g places kept in every power and g - extra
    in every term.  Each power is the previous one divided by 57121.  Returns
    an integer in units of the last place of the terms."""
    div = RULES[powers]
    p, n, s = div(10 ** g, 239), 1, 0
    while p and n < 500:
        num = p + (10 ** (g - 628) if n == 83 and 2 in slips else 0)
        s += sign(n) * RULES[terms](num, n * 10 ** extra)
        if n == 31 and 1 in slips:
            p += 9 * 10 ** (g - 586)
        if n == 107 and 3 in slips:
            p += 36 * 10 ** (g - 665)
        p = div(p, Q)
        n += 2
    if 4 in slips:
        s += 2 * 10 ** (g - extra - 688)
    return s


# ------------------------------------------------------------ 4. searching
def shortness(x, maxd=4):
    """How close x > 0 is to (integer of at most maxd digits) * 10^k.
    Score = matching places minus digits of the integer."""
    v = abs(x)
    v = v.numerator * 10 ** 60 // v.denominator if v < 10 ** 60 else int(v)
    L, best = len(str(v)), (-99, 0, 0)
    for d in range(1, maxd + 1):
        u = 10 ** (L - d)
        a = (v + u // 2) // u
        diff = abs(v - a * u)
        sc = 99.0 if diff == 0 else log10(a) + (L - d) - log10(diff) - d
        if sc > best[0]:
            while a % 10 == 0:
                a //= 10
            best = (round(sc, 1), a)
    return best[:2]


UNIT = {}


def unit(n):
    """Total error, in units of the error of P_n, when it is carried on."""
    if n not in UNIT:
        x, m, s = 10 ** 230, n, 0
        while x:
            s += sign(m) * (x // m)
            x //= Q
            m += 2
        UNIT[n] = F(s, 10 ** 230)
    return UNIT[n]


def models(x, n):
    """Six ways in which one slip at index n could give the error x.  The value
    returned is the wrong amount itself, which should be a short integer."""
    u = unit(n)
    return (("carried, dividing by 57121", x / u * Q), ("carried, dividing by 239", x / u * 239),
            ("carried, digit of the power", x / u), ("one term, dividing by n", x * n),
            ("one term, dividing by 57121n", x * n * Q), ("one term, dividing by 239n", x * n * 239))


def search(x, nmax=299):
    out = []
    for n in range(1, nmax + 1, 2):
        for name, val in models(x, n):
            out.append((*shortness(val), name, n))
    return sorted(out, key=lambda t: -t[0])


# ---------------------------------------------------------- 5. slips of the pen
MISREAD = "one digit"


def pen(n, q, c, d, places=range(-1, 4)):
    """List ways in which +c at place d of the remainder of P_n / q can come
    from altering the partial dividend, the product or the remainder by one
    digit or by exchanging two adjacent digits."""
    out = []
    for k in places:
        num = F(c) * F(10) ** k
        if num.denominator != 1:
            continue
        e, place = int(num), d + k
        x = 10 ** place // 239 ** n
        rprev = (x // 10) % q
        dv = rprev * 10 + x % 10
        prod = dv // q * q
        rem = dv - prod
        for what, v, w in (("dividend", dv, dv + e), ("product", prod, prod - e), ("remainder", rem, rem + e)):
            a, b = str(v), str(w)
            if w < 0 or len(a) != len(b):
                continue
            df = [i for i in range(len(a)) if a[i] != b[i]]
            if len(df) == 1:
                out.append((place, what, v, w, MISREAD))
            elif len(df) == 2 and df[1] == df[0] + 1 and a[df[0]] == b[df[1]] and a[df[1]] == b[df[0]]:
                out.append((place, what, v, w, "two digits exchanged"))
    return out


def like(v, w):
    """v and w differ in one digit or by an exchange of two neighbours."""
    a, b = str(v), str(w)
    if w < 0 or len(a) != len(b):
        return False
    df = [i for i in range(len(a)) if a[i] != b[i]]
    return len(df) == 1 or (len(df) == 2 and df[1] == df[0] + 1 and a[df[0]] == b[df[1]] and a[df[1]] == b[df[0]])


def main():
    ok = True

    def check(label, cond):
        nonlocal ok
        ok &= bool(cond)
        print("  [%s] %s" % ("ok" if cond else "FAIL", label))

    print("1. The printed digits")
    check("lengths 709, 709, 707, 609, 609", [len(s) for s in
          (A239_1873, A5_1873, PI_1873, A239_1853, A5_1853)] == [709, 709, 707, 609, 609])
    check("arctan(1/239): 1853 = first 609 places of 1873", A239_1873[:609] == A239_1853)
    d5 = [i + 1 for i in range(609) if A5_1873[i] != A5_1853[i]]
    print("  arctan(1/5), places where 1853 and 1873 differ:", d5)
    p = 4 * (4 * int(A5_1873_CORR) - int(A239_1873)) % 10 ** 709
    s = str(p).zfill(709)
    print("  4(4a-b) from the 1873 arctangents (place 75 corrected) against the 1873 pi, places that differ:",
          [i + 1 for i in range(707) if s[i] != PI_1873[i]])
    print("    places 603-614: computed %s, printed %s" % (s[602:614], PI_1873[602:614]))
    print("  true arctan(1/5) agrees with 1873 (place 75 corrected) to", agree(A5_1873_CORR, digits(T5, 709)))

    print("2. The error of arctan(1/239)")
    print("  printed value correct to", agree(A239_1873, digits(T239, 709)), "places")
    e = int(A239_1873) * 10 ** (N - 709) - T239
    print("  printed - true =", sci(e, 40))

    print("3. Subtracting four slips")
    r, res = F(e), [F(e)]
    for name, x in SLIPS:
        r -= x
        res.append(r)
        print("  %-55s slip %s  left %s" % (name, sci(x, 14), sci(r, 26)))

    print("4. Forward computation, 6 guard places")
    P = int(A239_1873)
    for sl in ((), (1,), (1, 2), (1, 2, 3), (1, 2, 3, 4)):
        v = forward(715, sl) // 10 ** 6
        print("  slips %-13s agree with print to place %d" % (sl, agree(str(v).zfill(709), A239_1873)))
    v = forward(715) // 10 ** 6
    print("  computed ...%s  printed ...%s" % (str(v)[-12:], A239_1873[-12:]))
    check("707 places with the four slips", agree(str(v).zfill(709), A239_1873) == 707)
    check("591 places without them", agree(str(forward(715, ()) // 10 ** 6).zfill(709), A239_1873) == 591)
    v = forward(615, (1,)) // 10 ** 6
    print("  1853: slip 1 alone, computed to 609 places: agree to", agree(str(v).zfill(609), A239_1853))
    print("  printed - computed, in units of place 709, for the nine combinations of cutting off,")
    print("  rounding and rounding up in powers and terms:")
    for gp, gt in ((0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (2, 2)):
        v = [F(P * 10 ** gt - forward(709 + gp, powers=a, terms=b, extra=gp - gt), 10 ** gt) for a in RULES for b in RULES]
        print("    %d extra places in powers, %d in terms: from %.1f to %.1f" % (gp, gt, min(v), max(v)))

    cut = up = 0
    bad = []
    for first, row in ((1, TERMS_PLUS), (3, TERMS_MINUS)):
        for k, last in enumerate(row.split()):
            n = first + 4 * k
            x = 10 ** 531 // (n * 239 ** n)
            if last != str(x // 10 % 10 ** 4).zfill(4):
                bad.append((n, last))
            elif x % 10 >= 5:
                up += 1
            cut += 1
    print("  1853 printed terms to 530 places: %d read, %d with a next figure of 5 or more" % (cut, up))
    check("every one is simply cut off", not bad)
    if bad:
        print("    exceptions", bad)

    print("5. Is each slip the only one that fits?  Best six of 900 at each stage")
    for i in range(4):
        print("  error left after %d slips: %s" % (i, sci(res[i], 12)))
        for t in search(res[i])[:6]:
            print("     score %5.1f  wrong amount %-5d %s, n = %d" % t)
    random.seed(1)
    best = []
    for _ in range(150):
        x = F(random.randrange(10 ** 59, 10 ** 60), 10 ** 59) * 10 ** (N - 592)
        best.append(search(x)[0][0])
    best.sort()
    print("  150 random errors, best score each: median %.1f, largest %.1f" % (best[75], best[-1]))

    print("6. The divisions themselves (conjecture about the pen)")
    for n, d in ((31, 586), (107, 665)):
        x = 10 ** d // 239 ** n
        print("  P_%d: digits up to place %d ...%s; remainder mod 57121 there %d; mod 239 %d" % (
            n, d, str(x)[-8:], x % Q, x % 239))
    for lab, a in (("slip 1 by 57121", (31, Q, 9, 586)), ("slip 1 by 239", (31, 239, 9, 586)),
                   ("slip 2, n = 83", (83, 83, 1, 628)), ("slip 2, n = 249", (249, 249, -3, 628)),
                   ("slip 3 by 57121", (107, Q, 36, 665)), ("slip 3 by 239", (107, 239, 36, 665))):
        print("  %-16s" % lab, pen(*a) or "no single-digit or exchange explanation")
    random.seed(3)
    for lab, q, c in (("+9, dividing by 57121", Q, 9), ("+36, dividing by 239", 239, 36)):
        hit = 0
        for _ in range(20000):
            dv = random.randrange(q) * 10 + random.randrange(10)
            prod = dv // q * q
            rem = dv - prod
            hit += any(like(v, w) for v, w in ((dv, dv + c), (prod, prod - c), (rem, rem + c)))
        print("  random divisions in which %s has a one-figure or exchange reading: %d%%" % (lab, round(hit / 200)))
    print("ALL CHECKS PASSED" if ok else "SOME CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
