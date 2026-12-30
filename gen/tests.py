"""Writes tests/known.fn, with true values rounded from 260 bits.

Run it in the root of the package, after the library in accuracy is built.
"""

import math, os, sys

sys.path.insert(0, "accuracy")
import compare as check
from compare import R, S, P, NAMES, mpf, bits

check.r.seed(99)
F = "Sin Cos Tan Asin Acos Atan Atan2 Exp ExpM1 Log Log1P Log2 Log10 Pow Sinh Cosh Tanh Cbrt Hypot Sqrt SoftSqrt".split()


def near(t):
    # the f64 closest to t, also below the normal numbers
    e = max(check.M.frexp(abs(t))[1] - 53, -1074)
    return math.copysign(math.ldexp(int(check.M.nint(t / mpf(2) ** e)), e), t)


out = [
    "package science.math\n",
    "fn same(got f64, wanted u64) bool {\n    Bits(got) == wanted\n}\n",
]
for n, name in zip(NAMES, F):
    gens = S.get(n) or P[n]
    ref = R[n]
    lines = []
    i = 0
    while len(lines) < 14:
        a = gens[i % len(gens)]()
        i += 1
        a = tuple(map(float, a)) if isinstance(a, tuple) else (a,)
        if (
            any(v == 0 or not math.isfinite(v) for v in a)
            or n in ("asin", "acos")
            and abs(a[0]) > 1
            or n == "log1p"
            and a[0] <= -1
        ):
            continue
        t = ref(*map(mpf, a))
        if abs(t) >= mpf(2) ** 1023:
            continue
        given = ",\n        ".join("FromBits(0x%016X)" % bits(v) for v in a)
        lines.append(f"    expect(same({name}({given}), 0x{bits(near(t)):016X}))")
    out.append(
        f'test "{name} gives the closest number" {{\n' + "\n".join(lines) + "\n}\n"
    )
out.append("""test "special values" {
    const none u64 = 0x7FF8000000000000
    const endless = FromBits(0x7FF0000000000000)
    const less = FromBits(0x8000000000000000)
    expect(Bits(Sin(endless)) == none)
    expect(Bits(Log(-1.0)) == none)
    expect(Bits(Sqrt(-1.0)) == none)
    expect(Bits(SoftSqrt(-1.0)) == none)
    expect(Bits(Pow(-2.0, 0.5)) == none)
    expect(Bits(Sin(less)) == Bits(less))
    expect(Bits(Atan2(less, 1.0)) == Bits(less))
    expect(Exp(-endless) == 0.0)
    expect(Log(0.0) == -endless)
    expect(Pow(none_(), 0.0) == 1.0)
    expect(Pow(-2.0, 3.0) == -8.0)
    expect(Hypot(3.0, 4.0) == 5.0)
    expect(Hypot(endless, none_()) == endless)
}

fn none_() f64 {
    FromBits(0x7FF8000000000000)
}
""")
os.makedirs("tests", exist_ok=True)
open("tests/known.fn", "w").write("\n".join(out))
