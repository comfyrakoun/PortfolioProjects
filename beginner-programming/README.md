# Beginner programming snippets

Small, runnable examples for learners. These original AI-assisted educational examples use public mathematics or synthetic data, and are not claims of independent coding proficiency or production experience.

## Index

| Date | Lesson | Skills |
| --- | --- | --- |
| 2026-12-29 | [Draw a fractal with division and remainders](#2026-12-29-draw-a-fractal-with-division-and-remainders) | Loops, functions, `divmod`, base 3 |
| 2026-12-30 | [Calculate the birthday paradox with Python](#2026-12-30-calculate-the-birthday-paradox-with-python) | Fractions, loops, complementary probability |
| 2026-12-31 | [Change one variable, measure what changes](#2026-12-31-change-one-variable-measure-what-changes) | Arrays, copying, controlled experiments, RMSE |
| 2027-01-01 | [Check range boundaries with exact decimals](#2027-01-01-check-range-boundaries-with-exact-decimals) | Comparisons, decimal arithmetic, boundary tests |

## 2026-12-29: Draw a fractal with division and remainders

A Sierpiński carpet begins with a square divided into nine equal tiles. Remove the middle tile, then repeat on each remaining tile. You can decide whether a grid cell survives without storing the grid!

`divmod(7, 3)` returns `(2, 1)`: the quotient and remainder. For each digit of a cell's base-3 coordinates, a remainder pair of `(1, 1)` identifies a removed middle tile. Our loop checks every digit from least significant to most significant. Any such pair means the cell is removed. Coordinates must be nonnegative integers inside the grid.

Copy the code into a file named `fractal_carpet.py` and run it with `python fractal_carpet.py` (Python 3, no packages required):

```python
def survives(x, y):
    """Return whether a nonnegative grid coordinate survives."""
    while x or y:
        x, column = divmod(x, 3)
        y, row = divmod(y, 3)
        if (column, row) == (1, 1):
            return False
    return True


if __name__ == "__main__":
    depth = 2
    size = 3 ** depth
    for y in range(size):
        print("".join("#" if survives(x, y) else "." for x in range(size)))
```

Expected result (`#` means retained and `.` means removed):

```text
#########
#.##.##.#
#########
###...###
#.#...#.#
###...###
#########
#.##.##.#
#########
```

**Common mistake:** checking only whether the first remainder pair is `(1, 1)`. This misses holes at larger scales. The loop checks all coordinate digits.

**Try it:** change `depth = 2` to `depth = 3`. Count the retained cells; each retained square produces eight smaller ones. Predict the answer before running it.

**Check your understanding:** At depth 2, `survives(4, 4)` is false, `survives(1, 1)` is false, and `survives(4, 0)` is true.

Validated against an independently generated recursive grid at depths 0–5; all 66,430 cells matched. At depth 2, 64 cells survived.

## 2026-12-30: Calculate the birthday paradox with Python

How many people do you need in a room for the chance of a shared birthday to exceed 50%? Surprisingly, just 23, assuming independent, equally likely birthdays across 365 days. The program calculates the chance that **at least two** people share a date, not that someone shares your birthday.

Instead of counting all possible matches, calculate the probability that *all* birthdays are different, then subtract it from 1. The first person can have any birthday (365/365); the second must avoid that date (364/365); the third must avoid two (363/365). The loop multiplies these fractions. `Fraction` keeps the arithmetic exact until we display the result.

Copy the code into `birthday_probability.py` and run `python birthday_probability.py`. Use nonnegative integer `people` and positive integer `days`.

```python
from fractions import Fraction


def shared_birthday(people, days=365):
    """Probability of at least one match for independent uniform birthdays."""
    if days < 1 or people < 0:
        raise ValueError("Use at least one day and zero or more people.")
    if people > days:
        return Fraction(1)

    all_different = Fraction(1)
    for seen in range(people):
        all_different *= Fraction(days - seen, days)
    return 1 - all_different


if __name__ == "__main__":
    for people in (22, 23):
        probability = shared_birthday(people)
        print(f"{people} people: {float(probability):.4%}")
```

Expected output:

```text
22 people: 47.5695%
23 people: 50.7297%
```

**Common mistake:** adding the chance of every pair matching. Pair events overlap, so this can double-count outcomes. The complement avoids that problem. In real populations birthdays are not perfectly uniform and independent, and the simplified calendar ignores leap day.

**Try it:** set `days=7`. Predict the first group size with a greater-than-50% chance of a shared day, then check it using the function.

**Validation:** 7 local Python unit tests passed, including exact comparison with enumeration of 2,601,562 assignments across 54 small-calendar cases. These are mathematical examples, not a real-world birthday dataset.

## 2026-12-31: Change one variable, measure what changes

Two simulated racecars can finish the same track without driving equally well. How can we tell which follows the centerline more closely?

Root mean square error (RMSE) measures the typical size of the distance error: square each error, take the mean, then take the square root. A smaller RMSE is better **for this metric on the same course**. Finishing is a separate measurement.

Try this with our [Racecar Learner](../creative-lab/racecar-learner/README.md). Download its `index.html` to a folder, save the following code as `one_change.cjs` in that same folder, and run `node one_change.cjs` with Node.js. No third-party packages are needed. The setup lines load the numerical model from our own local HTML file (do not execute scripts from unknown files). Focus on the lines from `const intact` onward:

```js
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync(__dirname + "/index.html", "utf8");
const ctx = { module: { exports: {} } };
vm.runInNewContext(html.match(/<script id="race-core">([\s\S]*?)<\/script>/)[1], ctx);
const Race = ctx.module.exports;

const intact = Race.train(42).weights;
const changed = intact.slice();  // Copy the array first.
changed[3] = 0;                  // Remove the track-shape term only.

const track = Race.randomTrack(443779575);
for (const [name, weights] of [
  ["Intact", intact],
  ["Changed", changed],
]) {
  const result = Race.simulate(track, weights);
  console.log(name, result.failed ? "off track" : "finished",
              result.rmse.toFixed(5));
}
```

Expected output:

```text
Intact finished 0.10418
Changed finished 0.23796
```

**Common mistake:** `const changed = intact` does not copy the array. Both names then point to the same array, so changing one changes both! Use `slice()` to create a separate array of these numeric values.

**Try it:** change the track seed or set `changed[3] = intact[3]` to restore the original coefficient. What do you predict? Keep the training seed and every other coefficient fixed for a fair comparison.

**Validation:** Both versions completed all 128 sampled procedural courses (seeds generated by `Math.imul(2654435761, i) >>> 0` for i=1 through 128); the intact model had lower centerline RMSE in each. The featured course completed 800 simulated steps for each run. We changed an existing fitted coefficient at inference, not the training procedure. This is an AI-assisted educational simulation, not a real-world driving test.

## 2027-01-01: Check range boundaries with exact decimals

Suppose a game awards a bonus when a value is between 0.10 and 0.30, including both endpoints. Python lets you write `low <= value <= high` instead of two comparisons joined by `and`. But ordinary binary floating-point numbers cannot represent every decimal exactly. A value calculated as `0.1 + 0.2` can be slightly larger than `0.3`.

For exact decimal comparisons, construct `Decimal` values from strings. This example uses small, finite decimal strings and the standard library; larger or more complicated calculations may require an explicit precision and rounding policy.

Save as `decimal_range.py` and run `python decimal_range.py`:

```python
from decimal import Decimal

low = Decimal("0.10")
high = Decimal("0.30")

def in_range(text):
    value = Decimal(text)
    return low <= value <= high

if __name__ == "__main__":
    for text in ("0.09", "0.10", "0.20", "0.30", "0.31"):
        print(text, in_range(text))
    print("float:", 0.1 + 0.2 <= 0.3)
    print("decimal:", Decimal("0.1") + Decimal("0.2") <= high)
```

Expected output:

```text
0.09 False
0.10 True
0.20 True
0.30 True
0.31 False
float: False
decimal: True
```

**Common mistake:** `Decimal(0.1)` converts the already approximated float, not the exact decimal text. Use `Decimal("0.1")` when exact decimal input is intended. `<=` includes the boundary; `<` excludes it.

**Try it:** make the range exclusive. Predict which of the five values change result before running the code. This example assumes valid finite inputs; a program that accepts arbitrary user input also needs error handling.

**Validation:** the Python example ran as shown. All 201 comparisons against an independent integer-cent oracle (−1.00 through 1.00) and six additional boundary/addition checks passed. This is an original AI-assisted teaching example, not a production acceptance rule.
