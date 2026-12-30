"""Small-vector reference for the frozen v2.1 ranking transform."""

from functools import lru_cache
import math


@lru_cache(maxsize=1)
def _boundaries():
    # k + 1/2 is a boundary between adjacent multiples of 1e-5.
    return (200000 ** 5, tuple((2 * k + 1) ** 5 for k in range(100000)))


def level(rank):
    """Return the integer in units of 1e-5, with historical half cases."""
    if type(rank) is not int or rank < 1:
        raise ValueError("rank must be a positive integer")
    if rank == 3200000:
        return 12
    numerator, bounds = _boundaries()
    cube = rank ** 3
    lo, hi = 0, len(bounds)
    while lo < hi:
        mid = (lo + hi) // 2
        if bounds[mid] * cube <= numerator:
            lo = mid + 1
        else:
            hi = mid
    return lo


def rank_scores(values):
    """Rank the concatenated plus / minus strands. Use None for masked N."""
    valid = []
    for i, value in enumerate(values):
        if value is not None:
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("finite scores or None required")
            valid.append(i)
    order = sorted(valid, key=lambda i: (-values[i], i))
    out = [0] * len(values)
    for rank, index in enumerate(order, 1):
        out[index] = level(rank)
    return out


def render(levels):
    """Serialize integers without a second floating-point rounding step."""
    for value in levels:
        if type(value) is not int or not 0 <= value <= 100000:
            raise ValueError("out-of-range quantized value")
        yield f"{value // 100000}.{value % 100000:05d}\n".encode("ascii")
