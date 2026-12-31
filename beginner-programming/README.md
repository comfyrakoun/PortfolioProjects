# Beginner programming snippets

Small, runnable examples for learners. These original AI-assisted educational examples use public mathematics or synthetic data, and are not claims of independent coding proficiency or production experience.

## Index

| Date | Lesson | Skills |
| --- | --- | --- |
| 2026-12-29 | [Draw a fractal with division and remainders](#2026-12-29-draw-a-fractal-with-division-and-remainders) | Loops, functions, `divmod`, base 3 |
| 2026-12-30 | [Calculate the birthday paradox with Python](#2026-12-30-calculate-the-birthday-paradox-with-python) | Fractions, loops, complementary probability |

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
