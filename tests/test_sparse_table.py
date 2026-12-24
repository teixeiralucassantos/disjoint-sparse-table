import math
import random

import pytest

from disjoint_sparse_table import DisjointSparseTable


def _brute_force_range(values, operator, left, right):
    result = values[left]
    for i in range(left + 1, right + 1):
        result = operator(result, values[i])
    return result


class TestDisjointSparseTable:
    def test_every_range_matches_a_brute_force_scan_with_min(self):
        values = [5, 3, 8, 1, 9, 2, 7]
        table = DisjointSparseTable(values, min)
        for left in range(len(values)):
            for right in range(left, len(values)):
                assert table.query(left, right) == _brute_force_range(values, min, left, right)

    def test_every_range_matches_a_brute_force_scan_with_max(self):
        values = [5, 3, 8, 1, 9, 2, 7]
        table = DisjointSparseTable(values, max)
        for left in range(len(values)):
            for right in range(left, len(values)):
                assert table.query(left, right) == _brute_force_range(values, max, left, right)

    def test_works_with_gcd(self):
        values = [12, 18, 24, 30, 36]
        table = DisjointSparseTable(values, math.gcd)
        assert table.query(0, 4) == 6
        assert table.query(0, 1) == 6

    def test_a_single_element_range_returns_that_element(self):
        table = DisjointSparseTable([5, 3, 8], min)
        assert table.query(1, 1) == 3

    def test_a_size_that_is_not_a_power_of_two_still_works(self):
        values = list(range(13))
        table = DisjointSparseTable(values, min)
        assert table.query(0, 12) == 0
        assert table.query(5, 9) == 5

    def test_rejects_an_empty_values_list(self):
        with pytest.raises(ValueError):
            DisjointSparseTable([], min)

    def test_rejects_an_invalid_range(self):
        table = DisjointSparseTable([1, 2, 3], min)
        with pytest.raises(IndexError):
            table.query(2, 1)
        with pytest.raises(IndexError):
            table.query(0, 99)


class TestRandomStressAgainstBruteForce:
    def test_many_random_arrays_and_operators_match_brute_force(self):
        """The core correctness property: every query must match a
        brute-force scan, across many random array sizes
        (including non-power-of-two ones) and operators - the
        strongest available check that the bit-position level
        selection lines up exactly with how the blocks were built."""
        rng = random.Random(1)
        for _ in range(30):
            size = rng.randint(1, 60)
            raw_values = [rng.randint(-100, 100) for _ in range(size)]

            for operator, make_values in [
                (min, lambda v: v),
                (max, lambda v: v),
                (math.gcd, lambda v: [abs(x) + 1 for x in v]),
            ]:
                values = make_values(raw_values)
                table = DisjointSparseTable(values, operator)

                for _ in range(50):
                    left = rng.randint(0, size - 1)
                    right = rng.randint(left, size - 1)
                    expected = _brute_force_range(values, operator, left, right)
                    assert table.query(left, right) == expected
