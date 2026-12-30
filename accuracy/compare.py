"""Compares every function, and the one of glibc, with values of 260 bits.

pip install mpmath
foundationc build-library . -o dist --kind shared
python3 compare.py 100000 [sin cos ...]
"""

import ctypes, struct, random, sys, math
from mpmath import mp, mpf
import mpmath as M

mp.prec = 260
import os

L = ctypes.CDLL(
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "dist/lib/libscience_accuracy.so"
    )
)
f = L.science_one
f.argtypes = [ctypes.c_int, ctypes.c_double, ctypes.c_double]
f.restype = ctypes.c_double
C = ctypes.CDLL("libm.so.6")
NAMES = "sin cos tan asin acos atan atan2 exp expm1 log log1p log2 log10 pow sinh cosh tanh cbrt hypot sqrt softsqrt".split()
for n in NAMES[:-1]:
    g = getattr(C, n)
    g.restype = ctypes.c_double
    g.argtypes = [ctypes.c_double] * (2 if n in ("atan2", "pow", "hypot") else 1)


def bits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def num(b):
    return struct.unpack("<d", struct.pack("<Q", b & (2**64 - 1)))[0]


def big(fn):
    # precision enough for huge angles and tiny results
    def go(*a):
        with mp.workprec(1400):
            return +fn(*a)

    return go


def expm1(x):
    return M.expm1(x)


def cbrt(x):
    return M.cbrt(x) if x >= 0 else -M.cbrt(-x)


R = dict(
    sin=big(M.sin),
    cos=big(M.cos),
    tan=big(M.tan),
    asin=M.asin,
    acos=M.acos,
    atan=M.atan,
    atan2=M.atan2,
    exp=M.exp,
    expm1=expm1,
    log=M.log,
    log1p=lambda x: M.log1p(x),
    log2=lambda x: M.log(x) / M.log(2),
    log10=lambda x: M.log(x) / M.log(10),
    pow=lambda x, y: M.power(x, y),
    sinh=M.sinh,
    cosh=M.cosh,
    tanh=M.tanh,
    cbrt=cbrt,
    hypot=lambda x, y: M.sqrt(x * x + y * y),
    sqrt=M.sqrt,
    softsqrt=M.sqrt,
)


def ulp(got, true):
    # error in units of the last place of the true value
    if true == 0:
        return 0.0 if got == 0 else 9e99
    e = max(M.frexp(abs(true))[1] - 53, -1074)
    if math.isinf(got):
        return (
            0.0
            if abs(true) >= mpf(2) ** 1024 - mpf(2) ** 970 and (got > 0) == (true > 0)
            else 9e99
        )
    if math.isnan(got):
        return 9e99
    return float(abs(mpf(got) - true) / mpf(2) ** e)


r = random.Random(7)


def u(a, b):
    return lambda: r.uniform(a, b)


def ex(lo, hi, sign=True):
    return lambda: math.ldexp(1 + r.random(), r.randint(lo, hi)) * (
        r.choice((1, -1)) if sign else 1
    )


def near(c, lo=-52, hi=-3):
    return lambda: c * (
        1 + math.ldexp(r.random(), r.randint(lo, hi)) * r.choice((1, -1))
    )


def multiple():
    return (
        float(r.randint(1, 1 << r.randint(1, 40)) * (mp.pi / 2))
        if r.random() < 0.8
        else math.ldexp(r.getrandbits(53) | 1 << 52, r.randint(0, 960))
    )


def short():
    return r.randint(1, 1 << r.randint(1, 26)) / (1 << r.randint(0, 12))


sub = lambda: num(r.getrandbits(r.randint(1, 52)))
anyb = lambda: num(r.getrandbits(63))
angles = [
    u(-3.2, 3.2),
    u(-100, 100),
    ex(-30, 20),
    ex(17, 1023),
    multiple,
    ex(-1022, -20),
    sub,
]
units = [
    u(-1, 1),
    near(1.0, -52, -1),
    near(-1.0),
    ex(-40, -1),
    near(0.5),
    ex(-1022, -30),
    sub,
]
pos = [
    u(0.5, 2),
    near(1.0),
    ex(-1022, 1023, False),
    sub,
    short,
    near(0.7071),
    near(1.4142),
]
S = dict(
    sin=angles,
    cos=angles,
    tan=angles,
    asin=units,
    acos=units,
    atan=[u(-3, 3), ex(-30, 60), near(1.0), ex(-1022, 1023)],
    exp=[u(-1, 1), u(-745, 709.7), ex(-60, 8), u(-746, -707), near(709.78, -40, -10)],
    expm1=[u(-1, 1), ex(-60, 5), u(-50, 709.7), near(0.0108)],
    log=pos,
    log2=pos,
    log10=pos,
    log1p=[u(-1, 1), ex(-55, 60), near(-1.0), ex(-1, 1023, False), near(-0.5)],
    sinh=[u(-1, 1), ex(-30, 8), u(-710, 710), near(40.0), near(710.47, -40, -14)],
    tanh=[u(-1, 1), ex(-30, 5), near(22.0)],
    cbrt=[
        ex(-1022, 1023),
        sub,
        short,
        u(1, 8),
        lambda: float(r.randint(1, 200000)) ** 3,
    ],
    sqrt=pos,
)
S["cosh"] = S["sinh"]
S["softsqrt"] = S["sqrt"]


def pairs(a, b):
    return lambda: (a(), b())


def powers():
    x = ex(-1022, 1023, False)()
    return x, r.uniform(-745, 709) / math.log(x) if x != 1 else 1.0


def closepow():
    x = near(1.0, -45, -3)()
    return x, r.uniform(-745, 709) / math.log(x) if x != 1 else 1.0


def exact():
    return r.randint(1, 1 << r.randint(1, 27)) / 1.0, r.choice(
        (2, 3, 4, 5, 0.5, 1.5, 0.25, -1, -2, 2.5, 0.75)
    )


def tiny():
    x = ex(-1022, 1023, False)()
    return x, r.uniform(-746, -707) / math.log(x) if x != 1 else 1.0


P = dict(
    atan2=[
        pairs(ex(-3, 3), ex(-3, 3)),
        pairs(ex(-60, 60), ex(-60, 60)),
        pairs(ex(-1022, 1023), ex(-1022, 1023)),
        pairs(sub, sub),
        pairs(ex(-1022, -960), ex(-40, 40)),
    ],
    hypot=[
        pairs(ex(-3, 3), ex(-3, 3)),
        pairs(ex(990, 1023), ex(990, 1023)),
        pairs(ex(-1022, -1000), ex(-1022, -1000)),
        pairs(sub, sub),
        pairs(short, short),
        pairs(ex(0, 30), ex(-30, 0)),
        lambda: (3.0 * (k := r.getrandbits(50)), 4.0 * k),
    ],
    pow=[
        powers,
        closepow,
        exact,
        tiny,
        pairs(u(0.1, 10), u(-10, 10)),
        lambda: (-float(r.randint(1, 99)), float(r.randint(-99, 99))),
    ],
)
if __name__ == "__main__":
    N = int(sys.argv[1])
    want = sys.argv[2:] or NAMES
    print(
        f'{"":9}{"worst":>9} {"not nearest":>12}   {"glibc worst":>11} {"not nearest":>12}   argument of the worst'
    )
    for n in want:
        k = NAMES.index(n)
        gens = S.get(n) or P[n]
        ref = R[n]
        lib = getattr(C, "sqrt" if n == "softsqrt" else n)
        worst = [0, None]
        other = [0, None]
        miss = om = 0
        total = 0
        for i in range(N):
            a = gens[i % len(gens)]()
            a = tuple(map(float, a)) if isinstance(a, tuple) else (a,)
            if n in ("asin", "acos") and abs(a[0]) > 1:
                continue
            if n == "log1p" and a[0] <= -1:
                continue
            if any(v == 0 or math.isinf(v) or math.isnan(v) for v in a):
                continue
            t = ref(*map(mpf, a))
            total += 1
            e = ulp(f(k, a[0], a[1] if len(a) > 1 else 0.0), t)
            o = ulp(lib(*a), t)
            miss += e > 0.5
            om += o > 0.5
            if e > worst[0]:
                worst = [e, a]
            if o > other[0]:
                other = [o, a]
        print(
            f'{n:9}{worst[0]:9.4f} {miss:6}/{total:<6} {other[0]:10.4f} {om:6}/{total:<6}   {" ".join(v.hex() for v in (worst[1] or ()))}',
            flush=True,
        )
