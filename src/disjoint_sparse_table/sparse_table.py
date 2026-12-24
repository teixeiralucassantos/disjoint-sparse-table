"""A disjoint sparse table - built from scratch - for O(1) range
queries with any idempotent, associative binary operator (min,
max, gcd, bitwise and/or, ...).

Unlike a classic sparse table, whose levels are built from
*overlapping* power-of-two windows (which only works because the
operator tolerates overlap, i.e. is idempotent), a disjoint
sparse table builds levels whose blocks never overlap: at level
`k`, the array is partitioned into consecutive blocks of size
`2**(k+1)`, each split exactly in half at its midpoint. Every
block gets a prefix array (accumulated right-to-left from its
midpoint) covering its left half, and a suffix array (accumulated
left-to-right from its midpoint) covering its right half.

A query for `[left, right]` finds the single level at which
`left` and `right` first fall into *different* halves of the same
block - which is exactly `bit_length(left ^ right)`, the position
just above the highest bit where the two indices' binary
representations differ - and combines the precomputed suffix
value ending at `left` with the prefix value starting at `right`,
both already fully accumulated, giving an O(1) answer with no
decomposition into multiple sub-ranges. This bit-position trick is
only exact because blocks are aligned to power-of-two boundaries;
a naive `(lo + hi) // 2` recursive split over the raw array
bounds would not line up with it.
"""

from __future__ import annotations

from typing import Callable

__all__ = ["DisjointSparseTable"]


class DisjointSparseTable:
    """A disjoint sparse table over `values`, answering range
    queries with `operator` (an idempotent, associative binary
    function, e.g. `min`, `max`, or `math.gcd`)."""

    def __init__(self, values: list[int], operator: Callable[[int, int], int]) -> None:
        if not values:
            raise ValueError("values must be non-empty")

        self._values = list(values)
        self._operator = operator
        self._size = len(values)

        max_level = max(1, (self._size - 1).bit_length())
        self._levels: list[list[int]] = [list(values)]

        for level in range(1, max_level + 1):
            block_size = 1 << level
            level_array = list(self._values)

            for block_start in range(0, self._size, block_size):
                mid = block_start + (block_size // 2)
                if mid >= self._size:
                    continue
                block_end = min(block_start + block_size - 1, self._size - 1)

                level_array[mid - 1] = self._values[mid - 1]
                for i in range(mid - 2, block_start - 1, -1):
                    level_array[i] = self._operator(self._values[i], level_array[i + 1])

                level_array[mid] = self._values[mid]
                for i in range(mid + 1, block_end + 1):
                    level_array[i] = self._operator(level_array[i - 1], self._values[i])

            self._levels.append(level_array)

    def query(self, left: int, right: int) -> int:
        """Returns the combined result of `operator` applied
        across `values[left:right + 1]`."""
        if not (0 <= left <= right < self._size):
            raise IndexError(f"invalid range [{left}, {right}]")

        if left == right:
            return self._values[left]

        level = (left ^ right).bit_length()
        return self._operator(self._levels[level][left], self._levels[level][right])
