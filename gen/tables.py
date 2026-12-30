"""Writes src/tables.fn. Every number is computed here with 1400 bits.

Run it in the root of the package.
"""

from mpmath import mp, mpf, pi, log, exp, sin, cos, atan, floor, nint
import struct

mp.prec = 1400


def pair(v):
    h = float(v)
    return h, float(v - mpf(h))


def cut(v, bits):
    # the first bits of v as a double
    import mpmath

    m, e = mpmath.frexp(v)
    return float(mpmath.ldexp(nint(mpmath.ldexp(m, bits)), e - bits))


def num(v):
    r = repr(v)
    return r if ("." in r or "e" in r) else r + ".0"


out = [
    "package science.math\n",
    "// Written by gen/tables.py. Each value is the closest f64, and the Low function\n// has what is missing to it.\n",
]


def match(name, doc, vals, kind="f64"):
    out.append(f"// {doc}\nfn {name}(i i64) {kind} {{\n    match i {{")
    for i, v in enumerate(vals[:-1]):
        out.append(f'        {i}: {num(v) if kind == "f64" else hex(v)}')
    out.append(
        f'        _: {num(vals[-1]) if kind == "f64" else hex(vals[-1])}\n    }}\n}}\n'
    )


def both(name, doc, vals):
    p = [pair(v) for v in vals]
    match(name + "High", doc, [a for a, b in p])
    match(name + "Low", doc + ", what is missing", [b for a, b in p])


def const(name, v):
    out.append(f"const {name} f64 = {num(v)}")


both("grow", "2 to i / 32", [mpf(2) ** (mpf(i) / 32) for i in range(32)])
both("sine", "The sine of i / 64 of half a turn", [sin(pi * i / 64) for i in range(64)])
both(
    "cosine",
    "The cosine of i / 64 of half a turn",
    [cos(pi * i / 64) if i != 32 else mpf(0) for i in range(64)],
)
both("angle", "The arctangent of i / 64", [atan(mpf(i) / 64) for i in range(65)])
CUT = 53
recip = []
for j in range(128):
    lo, hi = 1 + mpf(j) / 128, 1 + mpf(j + 1) / 128
    if j >= CUT:
        lo /= 2
        hi /= 2
    c = mpf(1) if j in (0, 127) else nint(1024 * 2 / (lo + hi)) / 1024
    assert max(abs(lo * c - 1), abs(hi * c - 1)) < mpf(1) / 127.9, j
    recip.append(c)
match(
    "share",
    "A short number close to 1 / m, where m is 1 + i / 128, or half\n// of it from 53 on",
    [float(c) for c in recip],
)
both("shareLog", "Minus the logarithm of share", [-log(c) for c in recip])
q = floor(2 / pi * mpf(2) ** (32 * 42))
words = []
for i in range(42):
    words.append(int(floor(q / mpf(2) ** (32 * (41 - i)))) % 2**32)
match("turnWord", "The bits of 2 / pi, 32 at a time", words, "u64")
l = log(mpf(2)) / 32
a = cut(l, 37)
const("stepsOfTwo", float(1 / l))
const("twoStepA", a)
const("twoStepB", float(l - mpf(a)))
l = log(mpf(2))
a = cut(l, 42)
const("logTwoA", a)
const("logTwoB", float(l - mpf(a)))
p = pi / 64
const("stepsOfPi", float(1 / p))
r = p
for n in "ABC":
    a = cut(r, 32)
    const("piStep" + n, a)
    r -= mpf(a)
const("piStepD", float(r))
for n, v in (
    ("piStep", p),
    ("halfPi", pi / 2),
    ("wholePi", pi),
    ("perLogTwo", 1 / log(mpf(2))),
    ("perLogTen", 1 / log(mpf(10))),
    ("third", mpf(1) / 3),
    ("sixth", mpf(1) / 6),
    ("part24", mpf(1) / 24),
):
    a, b = pair(v)
    const(n + "High", a)
    const(n + "Low", b)
open("src/tables.fn", "w").write("\n".join(out) + "\n")
