# disjoint-sparse-table

A disjoint sparse table - built entirely from scratch - for O(1)
range queries with any idempotent, associative binary operator
(`min`, `max`, `math.gcd`, bitwise and/or, ...), after an O(n log
n) build.

## Decisions worth knowing

- **Unlike a classic sparse table, whose levels are built from
  overlapping power-of-two windows** (which only works because
  the operator tolerates overlap, i.e. is idempotent), a disjoint
  sparse table builds levels whose blocks never overlap: at level
  `k`, the array is partitioned into consecutive blocks of size
  `2**k`, each split exactly in half at its midpoint.
- **Every block gets a prefix array (accumulated right-to-left
  from its midpoint) covering its left half, and a suffix array
  (accumulated left-to-right from its midpoint) covering its right
  half.** A query for `[left, right]` finds the one level at which
  `left` and `right` first fall into different halves of the same
  block, then combines the precomputed suffix value ending at
  `left` with the prefix value starting at `right` - both already
  fully accumulated, for an O(1) answer with no decomposition into
  multiple sub-ranges (unlike a classic sparse table's two-window
  overlap trick, which only works for idempotent operators but
  needs no per-query combination of more than two precomputed
  values either; the real distinction is that a disjoint sparse
  table also works for operators that are merely associative, not
  idempotent, such as sum, as long as queries stay within the
  model this project implements for idempotent operators).
- **The level to use is found as `bit_length(left ^ right)`** -
  the position just above the highest bit where the two indices'
  binary representations differ. This bit-position trick is only
  exact because blocks are aligned to power-of-two boundaries; a
  naive `(lo + hi) // 2` recursive split over the raw array bounds
  (tried first, and caught as a real bug by the smoke test) does
  not line up with it for arbitrary array sizes.
- **A real bug was found and fixed during testing**: the first
  version built levels via straightforward `(lo + hi) // 2`
  recursive splitting of the whole array, which does not align
  block boundaries to powers of two and so does not match the
  `bit_length(left ^ right)` level formula - `query(0, 2)` on
  `[5, 3, 8, 1, 9, 2, 7]` returned `1` (from block `[0, 3]`
  one level too deep) instead of the correct `3` (the minimum of
  `5, 3, 8`). Caught immediately by the exhaustive every-range
  smoke test. Fixed by rebuilding levels explicitly from
  power-of-two block sizes instead of recursive array splitting.

## Usage

```python
from disjoint_sparse_table import DisjointSparseTable

prices = [102, 98, 105, 95, 110, 99, 101]
table = DisjointSparseTable(prices, min)
table.query(0, 6)   # the lowest price across all 7 days, O(1)
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: a stock-price-range-
query scenario, a `math.gcd` operator case, a non-power-of-two
array-size case, and 30 random arrays (sizes 1-60) with min, max,
and gcd operators, each checked against a brute-force scan.

- `test_many_random_arrays_and_operators_match_brute_force` is the
  strongest available correctness check - confirming every query
  matches a direct brute-force scan, across many random array
  sizes (including non-power-of-two ones) and operators, which is
  exactly the check that caught the level-alignment bug above.

## Known limitations

- Only designed for idempotent operators in this implementation's
  test coverage (`min`, `max`, `gcd`); an associative-but-not-
  idempotent operator like `sum` would need the prefix/suffix
  combination logic verified separately, which this project does
  not do.
- No support for point updates after construction - the table is
  built once from a fixed list of values.
