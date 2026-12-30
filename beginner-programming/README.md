# Beginner programming snippets

Small, runnable examples for learners. These original AI-assisted educational examples use public mathematics or synthetic data, and are not claims of independent coding proficiency or production experience.

## Index

| Date | Lesson | Skills |
| --- | --- | --- |
| 2026-12-29 | [Draw a fractal with division and remainders](#2026-12-29-draw-a-fractal-with-division-and-remainders) | Loops, functions, `divmod`, base 3 |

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
