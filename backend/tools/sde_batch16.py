"""Striver sheets batch 16: remaining recursion, binary-search, bit-manipulation, DP and sliding-window classics.

N-Queens and Palindrome Partitioning return lists, which the judge sorts itself (`rows` / `strs`), so any order is accepted.
Each expected output comes from a plain reference implementation; the optimal C++ answers are checked against it.
"""
import heapq
from collections import Counter


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    word = lambda n, alpha: "".join(rng.choice(alpha) for _ in range(n))

    # ------------------------------------------------------------------ references
    def n_queens(n):
        out, cols, d1, d2, cur = [], set(), set(), set(), []

        def go(r):
            if r == n:
                out.append([c + 1 for c in cur])
                return
            for c in range(n):
                if c in cols or r - c in d1 or r + c in d2:
                    continue
                cols.add(c); d1.add(r - c); d2.add(r + c); cur.append(c)
                go(r + 1)
                cols.discard(c); d1.discard(r - c); d2.discard(r + c); cur.pop()
        go(0)
        return out

    def palindrome_partitions(s):
        out = []

        def go(i, cur):
            if i == len(s):
                out.append(" ".join(cur))
                return
            for j in range(i + 1, len(s) + 1):
                piece = s[i:j]
                if piece == piece[::-1]:
                    go(j, cur + [piece])
        go(0, [])
        return out

    def painters(boards, k):
        def painters_needed(limit):
            used, load = 1, 0
            for b in boards:
                if load + b > limit:
                    used, load = used + 1, b
                else:
                    load += b
            return used
        lo, hi = max(boards), sum(boards)
        while lo < hi:
            mid = (lo + hi) // 2
            if painters_needed(mid) <= k:
                hi = mid
            else:
                lo = mid + 1
        return lo

    def gas_stations(stations, k):
        gaps = [stations[i + 1] - stations[i] for i in range(len(stations) - 1)]
        parts = [1] * len(gaps)                         # each gap is split into parts[i] equal pieces
        heap = [(-g, i) for i, g in enumerate(gaps)]
        heapq.heapify(heap)
        for _ in range(k):                              # always split the currently longest piece further
            _, i = heapq.heappop(heap)
            parts[i] += 1
            heapq.heappush(heap, (-gaps[i] / parts[i], i))
        return max(g / p for g, p in zip(gaps, parts))

    def merge_no_space(a, b):
        merged = sorted(a + b)
        return [merged[:len(a)], merged[len(a):]]

    def xor_upto(n):
        return [n, 1, n + 1, 0][n % 4]

    def xor_range(l, r):
        return xor_upto(r) ^ xor_upto(l - 1)

    def set_bits_upto(n):
        total, i = 0, 0
        while (1 << i) <= n:
            cycle = 1 << (i + 1)
            total += (n + 1) // cycle * (1 << i) + max(0, (n + 1) % cycle - (1 << i))
            i += 1
        return total

    def frog_k(heights, k):
        n = len(heights)
        best = [0] + [10**18] * (n - 1)
        for i in range(1, n):
            for j in range(max(0, i - k), i):
                best[i] = min(best[i], best[j] + abs(heights[i] - heights[j]))
        return best[-1]

    def cherry(grid):
        n = len(grid)
        NEG = -10**9
        dp = [[NEG] * n for _ in range(n)]              # dp[r1][r2] for the current step t, columns derived from t
        dp[0][0] = grid[0][0]
        for t in range(1, 2 * n - 1):
            nd = [[NEG] * n for _ in range(n)]
            for r1 in range(max(0, t - n + 1), min(n - 1, t) + 1):
                for r2 in range(max(0, t - n + 1), min(n - 1, t) + 1):
                    c1, c2 = t - r1, t - r2
                    if grid[r1][c1] == -1 or grid[r2][c2] == -1:
                        continue
                    best = max(dp[r1][r2], dp[r1 - 1][r2] if r1 else NEG, dp[r1][r2 - 1] if r2 else NEG,
                               dp[r1 - 1][r2 - 1] if r1 and r2 else NEG)
                    if best < 0:
                        continue
                    nd[r1][r2] = best + grid[r1][c1] + (grid[r2][c2] if (r1, c1) != (r2, c2) else 0)
            dp = nd
        return max(0, dp[n - 1][n - 1])

    def min_diff_subset(nums):
        total = sum(nums)
        reach = 1
        for x in nums:
            reach |= reach << x
        return min(abs(total - 2 * s) for s in range(total // 2 + 1) if reach >> s & 1)

    def min_window(s, t):
        need, best = Counter(t), ""
        for i in range(len(s)):
            for j in range(i + len(t), len(s) + 1):
                if best and j - i >= len(best):
                    break
                if not (need - Counter(s[i:j])):
                    best = s[i:j]
                    break
        return best

    # ------------------------------------------------------------------ cases
    def c_queens():
        return [4, 1, 2, 3, 5, 6, 7, 8, 9]

    def c_partitions():
        cases = ["aab", "a", "aaa", "abba", "ab", "abc", "racecar", "aabb", "abacaba", "aaaaaaaaaa"]
        for n, alpha in ((6, "ab"), (8, "ab"), (9, "abc"), (10, "ab"), (12, "ab")):
            cases.append(word(n, alpha))
        return cases

    def c_painters():
        cases = [([10, 20, 30, 40], 2), ([5, 5, 5, 5], 4), ([1], 1), ([7], 3), ([1, 2, 3, 4, 5], 2), ([100, 200, 300, 400, 500, 600, 700, 800, 900], 3),
                 ([10, 10, 10, 10, 10], 1), ([4, 3, 2, 7, 1, 8], 6), ([2, 3], 5)]
        for n, hi, k in ((8, 20, 3), (15, 50, 4), (40, 100, 6), (100, 500, 10), (250, 1000, 17), (500, 1000, 50), (1000, 1000, 100)):
            cases.append((arr(n, 1, hi), k))
        return cases

    def stable(x):
        """Keep answers whose 5th decimal is not near a rounding tie (users binary-search to ~1e-6)."""
        scaled = x * 1e5
        return abs((scaled - int(scaled)) - 0.5) > 0.3

    def c_gas():
        cases = [([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 9), ([3, 6, 12, 19, 33, 44, 67, 72, 89, 95], 2), ([1, 13], 2), ([0, 100], 1), ([2, 7, 9, 20], 5),
                 ([1, 2], 1), ([5, 10, 20], 3)]
        cases = [c for c in cases if stable(gas_stations(*c))]
        while len(cases) < 18:
            n = rng.randint(2, [8, 15, 40, 100][len(cases) % 4])
            stations = sorted(rng.sample(range(0, 5 * n + 40), n))
            k = rng.randint(1, [5, 10, 30, 100][len(cases) % 4])
            if stable(gas_stations(stations, k)):
                cases.append((stations, k))
        return cases

    def c_merge():
        cases = [([1, 4, 8, 10], [2, 3, 9]), ([1, 3, 5, 7], [0, 2, 6, 8, 9]), ([1], [2]), ([5], [1]), ([1, 2, 3], [4, 5, 6]), ([4, 5, 6], [1, 2, 3]), ([2, 2, 2], [2, 2])]
        for n, m, hi in ((6, 5, 20), (15, 12, 50), (40, 60, 100), (100, 100, 1000), (300, 250, 100000), (500, 500, 10**6)):
            cases.append((sorted(arr(n, 0, hi)), sorted(arr(m, 0, hi))))
        return cases

    def c_xor():
        cases = [(1, 1), (1, 10), (3, 9), (4, 8), (1, 4), (5, 5), (2, 2), (10, 10**9), (10**9, 10**9), (1, 10**9), (7, 100), (123456, 654321)]
        for _ in range(8):
            l = rng.randint(1, 10**9)
            cases.append((l, rng.randint(l, 10**9)))
        return cases

    def c_set_bits():
        cases = [1, 2, 3, 4, 5, 6, 7, 8, 10, 15, 16, 17, 31, 100, 1000, 12345, 10**6, 10**7, 10**8, 99999999, 2**26, 2**26 - 1]
        return cases

    def c_frog():
        cases = [([10, 20, 30, 10], 1), ([10, 20, 10], 2), ([30, 10, 60, 10, 60, 50], 2), ([7], 3), ([1, 5], 1), ([3, 3, 3, 3], 2), ([10, 5, 20, 0, 15], 4)]
        for n, hi, k in ((8, 20, 3), (15, 100, 4), (40, 1000, 10), (100, 10000, 20), (300, 10000, 50), (1000, 10000, 100)):
            cases.append((arr(n, 0, hi), k))
        return cases

    def c_cherry():
        cases = [[[0, 1, -1], [1, 0, -1], [1, 1, 1]], [[1, 1, -1], [1, -1, 1], [-1, 1, 1]], [[1]], [[0]], [[1, 1], [1, 1]], [[0, 0], [0, 0]], [[1, -1], [-1, 1]],
                 [[1, 1, 1, 1], [0, 0, 0, 1], [0, 0, 0, 1], [1, 1, 1, 1]]]
        for n, density in ((4, 0.15), (5, 0.2), (6, 0.1), (8, 0.15), (10, 0.2), (12, 0.1), (12, 0.25)):
            while True:
                g = [[(-1 if rng.random() < density else rng.randint(0, 1)) for _ in range(n)] for _ in range(n)]
                g[0][0] = g[n - 1][n - 1] = rng.randint(0, 1)
                if cherry(g) > 0 or rng.random() < 0.1:
                    break
            cases.append(g)
        return cases

    def c_min_diff():
        cases = [[1, 6, 11, 5], [1, 2, 3, 9], [3, 1, 4, 2, 2, 1], [5], [1, 1], [2, 4, 6], [10, 20, 15, 5, 25]]
        for n, hi in ((8, 20), (15, 30), (30, 50), (50, 50), (50, 100), (45, 40)):
            cases.append(arr(n, 1, hi))
        return cases

    def c_window():
        cases = [("ADOBECODEBANC", "ABC"), ("a", "a"), ("ab", "b"), ("aa", "aa"), ("abcabdebac", "cda"), ("xyz", "x"), ("aabdec", "abc"), ("bbaa", "aba"), ("cabwefgewcwaefgcf", "cae")]
        for n, m, alpha in ((12, 3, "abc"), (30, 4, "abcd"), (60, 5, "abcde"), (150, 6, "abc"), (300, 8, "abcdef"), (500, 10, "abcdefgh")):
            while True:
                s = word(n, alpha)
                t = "".join(rng.sample(s, m))
                if min_window(s, t):
                    break
            cases.append((s, t))
        return cases

    return [
        mk("n-queens", "N-Queens", "HARD", ["backtracking"], [("n", "int")], "rows", n_queens, c_queens(),
           "Place `n` queens on an `n x n` chessboard so that no two attack each other (no shared row, column or diagonal). "
           "Return every distinct solution. A solution is a list of `n` numbers: the column (from 1 to n) of the queen in row 1, row 2, and so on.",
           "A single line with `n`.", "One solution per line, each with `n` space-separated columns. The starter code sorts the lines for you; print nothing when there is no solution.",
           ["`1 <= n <= 9`"]),
        mk("palindrome-partitioning", "Palindrome Partitioning", "MEDIUM", ["string", "backtracking"], [("s", "str")], "strs", palindrome_partitions, c_partitions(),
           "Split `s` into consecutive pieces so that every piece is a palindrome. Return all possible splits. "
           "Write each split as one string with its pieces separated by a single space, for example `a a b` and `aa b` for `aab`.",
           "A line with the string `s`.", "One split per line. The starter code sorts the lines for you.", ["`1 <= s.length <= 12`", "Lowercase English letters"]),
        mk("painters-partition-problem", "Painter's Partition Problem", "HARD", ["array", "binary-search"], [("boards", "int[]"), ("k", "int")], "int", painters, c_painters(),
           "You must paint `n` boards in a row; board `i` takes `boards[i]` units of time. `k` painters work at the same time, and each painter paints one "
           "**contiguous** group of boards (a painter may get none). Return the smallest possible time until everything is painted.",
           "Line 1: `n`.\nLine 2: the `n` board lengths.\nLine 3: `k`.", "The minimum time.", ["`1 <= n <= 1000`", "`1 <= boards[i] <= 1000`", "`1 <= k <= 100`"]),
        mk("merge-sorted-arrays-without-extra-space", "Merge Two Sorted Arrays Without Extra Space", "MEDIUM", ["array", "two-pointers"], [("a", "int[]"), ("b", "int[]")], "int[][]", merge_no_space, c_merge(),
           "Both arrays are sorted. Rearrange the numbers so that the first array holds the `n` smallest values of both arrays (sorted) and the second array holds "
           "the remaining `m` largest values (sorted). Try to do it without a third array (for example with the gap method). Print the two arrays, one per line.",
           "Line 1: `n`.\nLine 2: the first array.\nLine 3: `m`.\nLine 4: the second array.", "Two lines: the first array, then the second array.",
           ["`1 <= n, m <= 500`", "`0 <= value <= 10^6`"]),
        mk("count-total-set-bits", "Count Total Set Bits", "MEDIUM", ["bit-manipulation"], [("n", "int")], "int", set_bits_upto, c_set_bits(),
           "Return the total number of `1` bits in the binary representations of all numbers from `1` to `n`. Looping over every number is too slow for large `n`.",
           "A single line with `n`.", "The total count of set bits.", ["`1 <= n <= 10^8`"]),
        mk("frog-jump-with-k-distance", "Frog Jump with K Distance", "MEDIUM", ["array", "dynamic-programming"], [("heights", "int[]"), ("k", "int")], "int", frog_k, c_frog(),
           "A frog starts on stone 0 and wants to reach the last stone. From stone `i` it can jump to any stone `i + 1` up to `i + k`; a jump from `i` to `j` costs "
           "`abs(heights[i] - heights[j])`. Return the smallest total cost.",
           "Line 1: `n`.\nLine 2: the `n` heights.\nLine 3: `k`.", "The minimum total cost.", ["`1 <= n <= 1000`", "`0 <= heights[i] <= 10^4`", "`1 <= k <= 100`"]),
        mk("cherry-pickup", "Cherry Pickup", "HARD", ["dynamic-programming", "matrix"], [("grid", "int[][]")], "int", cherry, c_cherry(),
           "In an `n x n` grid, `1` is a cherry, `0` an empty cell and `-1` a thorn you cannot step on. Walk from the top-left to the bottom-right moving only "
           "right or down, then walk back to the top-left moving only left or up. Every cherry you step on is picked (the cell becomes empty). Return the most "
           "cherries you can collect, or `0` if no path exists.",
           "Line 1: `n`.\nThen `n` lines, each with `n` space-separated values.", "The maximum number of cherries.", ["`1 <= n <= 12`", "`grid[i][j]` is `-1`, `0` or `1`", "The first and last cells are not `-1`"]),
        mk("minimum-difference-subset-sum", "Partition into Two Subsets with Minimum Sum Difference", "MEDIUM", ["array", "dynamic-programming"], [("nums", "int[]")], "int", min_diff_subset, c_min_diff(),
           "Split the numbers into two groups (either may be empty) so that the absolute difference of the two group sums is as small as possible. Return that difference.",
           "Line 1: `n`.\nLine 2: `n` space-separated integers.", "The minimum absolute difference.", ["`1 <= n <= 50`", "`1 <= nums[i] <= 100`"]),
        mk("minimum-window-substring", "Minimum Window Substring", "HARD", ["string", "sliding-window", "hash-table"], [("s", "str"), ("t", "str")], "str", min_window, c_window(),
           "Return the shortest substring of `s` that contains every character of `t`, counting repeated characters (if `t` has two `a`, the window needs two `a`). "
           "If several windows have the same shortest length, return the leftmost one.",
           "Line 1: `s`.\nLine 2: `t`.", "The shortest window.", ["`1 <= t.length <= s.length <= 500`", "Letters only", "A valid window always exists"]),
    ]
