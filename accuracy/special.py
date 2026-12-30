"""Compares zeros, infinities, NaN and the ends of the ranges with glibc."""

import math
from compare import f, C, NAMES, bits, num, S, P

inf, nan, tiny, big = math.inf, math.nan, num(1), num(0x7FEFFFFFFFFFFFFF)
one = [
    0.0,
    -0.0,
    inf,
    -inf,
    nan,
    -nan,
    tiny,
    -tiny,
    num(0x000FFFFFFFFFFFFF),
    num(0x0010000000000000),
    big,
    -big,
    1.0,
    -1.0,
    2.0,
    -2.0,
    0.5,
    -0.5,
    1e-300,
    1e300,
    -1e300,
    710.0,
    -710.0,
    709.782712893384,
    709.7827128933841,
    -745.1332191019411,
    -745.1332191019412,
    -745.14,
    -746.0,
    710.4758600739439,
    710.475860073944,
    -710.4758600739439,
    710.4758600739441,
    1 + 2**-52,
    1 - 2**-53,
    8.0,
    27.0,
    1000.0,
    1024.0,
    1e22,
    2.0**53,
    -(2.0**53),
    2.0**53 + 2,
    3.0,
    -3.0,
    65536.0,
    65535.99999999999,
    1e-9,
    7.450580596923828e-09,
    22.0,
    40.0,
    60.0,
]
bad = 0
count = 0
for k, n in enumerate(NAMES):
    lib = getattr(C, "sqrt" if n == "softsqrt" else n)
    two = n in P
    for x in one:
        for y in (one if two else [0.0]):
            a = f(k, x, y)
            b = lib(x, y) if two else lib(x)
            count += 1
            if a != a and b != b:
                if bits(a) != 0x7FF8000000000000:
                    print(n, x, y, "gives another NaN", hex(bits(a)))
                    bad += 1
                continue
            if bits(a) != bits(b):
                # one place apart is the business of compare.py
                if (
                    a == a
                    and b == b
                    and not math.isinf(a)
                    and not math.isinf(b)
                    and a * b > 0
                    and abs(bits(a) - bits(b)) <= 1
                ):
                    continue
                print(
                    n,
                    x.hex(),
                    y.hex() if two else "",
                    "here",
                    a.hex(),
                    "C library",
                    b.hex(),
                )
                bad += 1
print(count, "cases,", bad, "different")
