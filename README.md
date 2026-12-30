# science.math

Sine, exponential, logarithm and the other functions of a scientific program, with the same result on every system.

A C library gives slightly different values on Linux, on Windows and in a browser. In a long simulation the difference grows until the results have nothing in common. These functions use only additions, subtractions, multiplications, divisions and square roots, which IEEE 754 fixes to the last bit.

```foundation
package orbit

import science.math

fn main() i32 {
    print(f"${math.Sin(1.25)}")
    0
}
```

Add it to `foundation.package`:

```text
dependency science.math ^0.1.0 registry foundation
```

The package has `Sin`, `Cos`, `Tan`, `Asin`, `Acos`, `Atan`, `Atan2`, `Exp`, `ExpM1`, `Log`, `Log1P`, `Log2`, `Log10`, `Pow`, `Sinh`, `Cosh`, `Tanh`, `Cbrt`, `Hypot` and `Sqrt` for `f64`, and `SinCos` for the sine and the cosine of the same angle. `Bits` and `FromBits` read and write the 64 bits of a number.

It needs Foundation 1.7.6 or newer. It works in native programs and on the freestanding target, for example in WebAssembly. JavaScript output does not work, because it cannot read the bits of a number.

## Accuracy

I compared 1,952,656 results with values calculated to more than 70 digits. All of them were the closest `f64`. This is a test and not a proof, so an argument with the second closest can exist.

To repeat it you need Python with mpmath:

```sh
cd accuracy
foundationc build-library . -o dist --kind shared
python3 compare.py 1000
```

## The same bits everywhere

The program in `digest` calculates 4,200,000 results and prints a digest for each function. The one in `pendulum` moves a double pendulum by 32,000 steps, where one different digit in a sine changes everything that follows. The workflow of this repository runs both and stops if one digit differs from the files `expected.txt`. It uses Linux and Windows with x86-64 and ARM64, macOS with ARM64, and WebAssembly in Node, Chromium, Firefox and WebKit.

To run them yourself:

```sh
cd digest
foundationc run . | diff - expected.txt
```

For the browsers you need clang, lld and Node:

```sh
web/build.sh
cd web
npm ci
npx playwright install firefox
node run.mjs firefox
```

`pendulum` also prints the angle with the sine and cosine of the system it runs on. That number is not the same everywhere.

## Speed

With the LLVM backend most functions take two to five times as long as those of glibc 2.43. `Asin` and `Acos` take about ten times as long. `Sqrt` uses the square root of the processor. On the freestanding target it is calculated and takes about twelve times as long.

## Your own code

Foundation does not reorder calculations and does not join a multiplication and an addition, so the rest of your program gives the same bits too when it uses only the five operations above. Avoid `std.math` for everything else, and avoid sums whose order depends on threads.

If you compile the output of `foundationc emit-c` yourself, turn off `-ffast-math` and `-ffp-contract`.

## Tables

`gen/tables.py` writes `src/tables.fn` and `gen/tests.py` writes `tests/known.fn`.

## License

MIT or Apache 2.0.
