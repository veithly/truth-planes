"""Exact truth-table evaluation of small reversible Boolean networks.

Integers encode sets of inputs: the x-th bit of a plane is a wire's value at x.
No external dependency. Width is deliberately bounded; cost is exponential.
"""
from collections.abc import Iterable

Gate = tuple[int, int, int]   # target index, positive control mask, negative control mask
MAX_WIDTH = 18

def _size(width: int) -> int:
    if type(width) is not int or not 1 <= width <= MAX_WIDTH:
        raise ValueError(f"width must be an integer in [1,{MAX_WIDTH}]")
    return 1 << width

def _identity(width: int) -> tuple[int, ...]:
    full = (1 << _size(width)) - 1
    # Bit j is zero for 2**j entries, then one for 2**j entries.
    return tuple((full // ((1 << (1 << j)) + 1)) << (1 << j) for j in range(width))

def evaluate(width: int, gates: Iterable[Gate]) -> tuple[int, ...]:
    """Return one truth-table plane per output. A matching gate toggles its target."""
    size = _size(width)
    wires = list(_identity(width))
    full = (1 << size) - 1
    for target, positive, negative in gates:
        if (not all(type(v) is int for v in (target, positive, negative))
                or not 0 <= target < width or not 0 <= positive < size
                or not 0 <= negative < size or positive & negative
                or (positive | negative) & (1 << target)):
            raise ValueError("invalid target or inconsistent control masks")
        enabled = full
        controls = positive | negative
        while controls:
            bit = controls & -controls
            plane = wires[bit.bit_length()-1]
            enabled &= plane if positive & bit else full ^ plane
            controls ^= bit
        wires[target] ^= enabled
    return tuple(wires)

def _check(planes: tuple[int, ...]) -> int:
    size = _size(len(planes))
    if any(type(p) is not int or p < 0 or p.bit_length() > size for p in planes):
        raise ValueError("invalid truth table")
    return size

def output(planes: tuple[int, ...], x: int) -> int:
    """Read the output word for one input, numbered least significant bit first."""
    if type(x) is not int or not 0 <= x < _check(planes):
        raise ValueError("invalid input")
    return sum(((plane >> x) & 1) << j for j, plane in enumerate(planes))

def changes(planes: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
    """Entry [a][b] counts x for which output bit b changes upon toggling a."""
    size = _check(planes)
    full = (1 << size) - 1
    # Count each unordered input pair from its lower representative then double.
    return tuple(tuple(2 * (((w >> (1 << a)) ^ w) & (full ^ ones)).bit_count()
                       for w in planes)
                 for a, ones in enumerate(_identity(len(planes))))
