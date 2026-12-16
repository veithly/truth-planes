# Truth Planes

Evaluate small reversible Boolean networks on **all inputs at once** in pure Python.
Integer bit operations act on packed truth tables, so no NumPy or compiler is needed.
Requires Python 3.10 or newer. MIT license.

A gate is a tuple `(target_index, required_one_mask, required_zero_mask)`.
It toggles its target when all controls match. Masks must be disjoint and omit
the target. Indices start at zero, least significant bit first. Gate order matters.

```python
from truth_planes import evaluate, output, changes
planes = evaluate(3, [(2, 1, 2)])  # toggle bit 2 if bit 0 is on and bit 1 is off
assert output(planes, 1) == 5
assert changes(planes) == ((8, 0, 4), (0, 8, 4), (0, 0, 8))
```

Each returned integer is one output plane. Bit x of plane b is output bit b on
input x. Entry [a][b] of the changes matrix counts all inputs x where toggling
input bit a changes output bit b. The count includes both ends of each pair;
divide by `1 << width` for a probability. Internally we compare packed planes
shifted by `1 << a`, keep only pair representatives with a clear bit a, and
double their population count.

This is exact enumeration, not sampling. Width is limited to 1–18 for
predictable memory use. The output occupies width × 2^width bits before
interpreter overhead. Only use it on small networks.

Run `python -m unittest -v`. Tests include all 259 two-wire networks of length
at most three plus 250 seeded random networks of widths 1–10, comparing every
output, the full matrix and inverse composition with scalar references.
