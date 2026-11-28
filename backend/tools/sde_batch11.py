"""Striver A2Z sheet batch 11: graph grid problems, DP on grids, stocks, strings and partitions, and two bit problems.

Every expected output comes from a deliberately plain reference (exhaustive search or direct simulation), so the optimal
answers in answers/a2z-13-batch11*.txt are checked against an independent method. Inputs stay small enough for that.
"""
import itertools
from functools import lru_cache


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    grid = lambda r, c, lo, hi: [arr(c, lo, hi) for _ in range(r)]
    word = lambda n, a="abc": "".join(rng.choice(a) for _ in range(n))
    ARR = "Line 1: `n`.\nLine 2: `n` space-separated integers."
    MAT = "Line 1: `m`, the number of rows.\nNext `m` lines: the space-separated values of one row."

    # ---------------------------------------------------------------- references
    def paren_string(s):
        open_counts = {0}
        for ch in s:
            step = {"(": (1,), ")": (-1,), "*": (1, -1, 0)}[ch]
            open_counts = {c + d for c in open_counts for d in step if c + d >= 0}
        return 0 in open_counts

    def flood(image, sr, sc, color):
        old = image[sr][sc]
        region = {(sr, sc)}
        grew = True
        while grew:  # grow the region until nothing new touches it
            grew = False
            for r, row in enumerate(image):
                for c, v in enumerate(row):
                    if (r, c) not in region and v == old and {(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} & region:
                        region.add((r, c))
                        grew = True
        return [[color if (r, c) in region else v for c, v in enumerate(row)] for r, row in enumerate(image)]

    def enclaves(g):
        m, n = len(g), len(g[0])
        free = {(r, c) for r in range(m) for c in range(n) if g[r][c] and (r in (0, m - 1) or c in (0, n - 1))}
        grew = True
        while grew:
            grew = False
            for r in range(m):
                for c in range(n):
                    if g[r][c] and (r, c) not in free and {(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} & free:
                        free.add((r, c))
                        grew = True
        return sum(map(sum, g)) - len(free)

    def stones(points):
        groups = []
        for r, c in points:
            touching = [g for g in groups if any(r == a or c == b for a, b in g)]
            merged = [(r, c)] + [p for g in touching for p in g]
            groups = [g for g in groups if g not in touching] + [merged]
        return len(points) - len(groups)

    def frog(h):
        @lru_cache(maxsize=None)
        def cost(i):
            if i == len(h) - 1:
                return 0
            return min(abs(h[i] - h[j]) + cost(j) for j in (i + 1, i + 2) if j < len(h))
        return cost(0)

    def training(points):
        return max(sum(points[d][a] for d, a in enumerate(plan))
                   for plan in itertools.product(range(3), repeat=len(points))
                   if all(x != y for x, y in zip(plan, plan[1:])))

    def squares(g):
        m, n = len(g), len(g[0])
        return sum(all(g[i][j] for i in range(r, r + k) for j in range(c, c + k))
                   for k in range(1, min(m, n) + 1) for r in range(m - k + 1) for c in range(n - k + 1))

    def stock_iv(k, prices):
        @lru_cache(maxsize=None)
        def best(day, left, holding):
            if day == len(prices):
                return 0
            res = best(day + 1, left, holding)
            if holding:
                res = max(res, prices[day] + best(day + 1, left, False))
            elif left:
                res = max(res, best(day + 1, left - 1, True) - prices[day])
            return res
        return best(0, k, False)

    def stock_fee(prices, fee):
        @lru_cache(maxsize=None)
        def best(start):  # most profit from trades that begin on day `start` or later
            res = 0
            for b in range(start, len(prices)):
                for s in range(b + 1, len(prices)):
                    res = max(res, prices[s] - prices[b] - fee + best(s + 1))
            return res
        return best(0)

    def delete_ops(a, b):
        subs = lambda s: {"".join(c) for k in range(len(s) + 1) for c in itertools.combinations(s, k)}
        return len(a) + len(b) - 2 * max(map(len, subs(a) & subs(b)))

    def chain(words):
        pool = set(words)

        @lru_cache(maxsize=None)
        def length(w):
            return 1 + max((length(w[:i] + w[i + 1:]) for i in range(len(w)) if w[:i] + w[i + 1:] in pool), default=0)
        return max(map(length, words))

    def cut_stick(n, cuts):
        @lru_cache(maxsize=None)
        def cost(lo, hi, left):
            inside = [c for c in left if lo < c < hi]
            if not inside:
                return 0
            return hi - lo + min(cost(lo, c, left) + cost(c, hi, left) for c in inside)
        return cost(0, n, tuple(sorted(cuts)))

    def partition_max(a, k):
        n = len(a)
        best = 0
        for bars in itertools.product((False, True), repeat=n - 1):
            edges = [0] + [i + 1 for i, bar in enumerate(bars) if bar] + [n]
            parts = [a[i:j] for i, j in zip(edges, edges[1:])]
            if all(len(p) <= k for p in parts):
                best = max(best, sum(max(p) * len(p) for p in parts))
        return best

    def singles(nums):
        return sorted(v for v in set(nums) if nums.count(v) == 1)

    def xor_range(lo, hi):
        res = 0
        for v in range(lo, hi + 1):
            res ^= v
        return res

    # ---------------------------------------------------------------- cases
    c_paren = ["()", "(*)", "(*))", ")(", "*", "((", "(((*)", "**((", "(**))", "*)(*"] + [word(n, "()*") for n in (4, 6, 8, 12, 20, 40, 60, 100, 100, 100)]
    c_flood = [([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2), ([[0, 0, 0], [0, 0, 0]], 0, 0, 0), ([[5]], 0, 0, 9)]
    for m, n in ((2, 3), (3, 3), (4, 5), (6, 6), (8, 3), (10, 10), (12, 12), (15, 9)):
        c_flood.append((grid(m, n, 0, 1), rng.randrange(m), rng.randrange(n), rng.randint(0, 3)))
    c_enc = [[[0, 0, 0, 0], [1, 0, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]], [[0, 1, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]], [[1]], [[0]]]
    c_enc += [grid(m, n, 0, 1) for m, n in ((3, 3), (4, 4), (5, 7), (6, 6), (8, 8), (10, 10), (12, 15), (20, 20))]
    c_stones = [[[0, 0], [0, 1], [1, 0], [1, 2], [2, 1], [2, 2]], [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]], [[0, 0]]]
    for count, side in ((2, 3), (5, 4), (8, 6), (12, 8), (20, 10), (30, 25), (50, 40), (80, 60)):
        c_stones.append([list(p) for p in rng.sample([(r, c) for r in range(side) for c in range(side)], min(count, side * side))])
    c_frog = [[10, 20, 30, 10], [10, 50, 10], [7], [5, 5]] + [arr(n, 1, 1000) for n in (3, 5, 8, 20, 50, 100, 150, 200)]
    c_train = [[[10, 40, 70], [20, 50, 80], [30, 60, 90]], [[10, 50, 1], [5, 100, 11]], [[1, 2, 3]], [[5, 5, 5], [5, 5, 5]]]
    c_train += [grid(n, 3, 1, 100) for n in (2, 3, 4, 5, 6, 7, 8, 9)]
    c_sq = [[[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]], [[1, 0, 1], [1, 1, 0], [1, 1, 0]], [[0]], [[1]]]
    c_sq += [grid(m, n, 0, 1) for m, n in ((2, 2), (3, 4), (5, 5))] + [[[1] * 6 for _ in range(6)]]
    c_sq += [[[1 if rng.random() < 0.8 else 0 for _ in range(n)] for _ in range(m)] for m, n in ((6, 8), (10, 10), (15, 12), (20, 20))]
    c_k = [(2, [2, 4, 1]), (2, [3, 2, 6, 5, 0, 3]), (1, [1]), (1, [7, 1, 5, 3, 6, 4]), (3, [5, 4, 3, 2, 1])]
    c_k += [(rng.randint(1, 5), arr(n, 0, 100)) for n in (4, 6, 8, 10, 15, 25, 40, 60)]
    c_fee = [([1, 3, 2, 8, 4, 9], 2), ([1, 3, 7, 5, 10, 3], 3), ([5], 1), ([9, 8, 7], 0)]
    c_fee += [(arr(n, 1, 50), rng.randint(0, 10)) for n in (2, 4, 6, 8, 12, 20, 30, 40)]
    c_del = [("sea", "eat"), ("leetcode", "etco"), ("a", "a"), ("a", "b"), ("abc", "cba")]
    c_del += [(word(rng.randint(1, n), "abcd"), word(rng.randint(1, n), "abcd")) for n in (3, 5, 6, 8, 9, 10, 11, 12, 12)]
    c_chain = [["a", "b", "ba", "bca", "bda", "bdca"], ["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"], ["abcd", "dbqca"], ["a"]]
    for n, longest in ((5, 3), (10, 4), (20, 4), (30, 5), (50, 6), (80, 6), (100, 7), (200, 8)):
        c_chain.append(sorted({word(rng.randint(1, longest), "ab" if longest > 4 else "abc") for _ in range(n)}))
    c_cut = [(7, [1, 3, 4, 5]), (9, [5, 6, 1, 4, 2]), (2, [1]), (10, [5])]
    for n, k in ((10, 3), (20, 4), (30, 5), (100, 6), (500, 7), (1000, 7), (10000, 8), (1000000, 8)):
        c_cut.append((n, rng.sample(range(1, min(n, 100000)), k)))
    c_part = [([1, 15, 7, 9, 2, 5, 10], 3), ([1, 4, 1, 5, 7, 3, 6, 1, 9, 9, 3], 4), ([1], 1), ([5, 4, 3], 3)]
    c_part += [(arr(n, 0, 100), rng.randint(1, n)) for n in (2, 4, 6, 8, 9, 10, 11, 12)]

    def two_singles(pairs):
        vals = rng.sample(range(-10 ** 6, 10 ** 6), pairs + 2)
        nums = vals[:pairs] * 2 + vals[pairs:]
        rng.shuffle(nums)
        return nums
    c_single = [[1, 2, 1, 3, 2, 5], [-1, 0], [0, 1], [2, 2, -2147483648, 7]] + [two_singles(p) for p in (1, 2, 3, 5, 10, 40, 150, 400)]
    c_xor = [(1, 4), (3, 5), (0, 0), (5, 5), (0, 7), (4, 4), (1, 1000)]
    c_xor += [(lo, lo + rng.randint(0, 3000)) for lo in (2, 17, 255, 1000, 65535, 999999, 100000000)]

    ints = lambda name: (name, "int")
    return [
        mk("valid-parenthesis-string", "Valid Parenthesis String", "MEDIUM", ["string", "greedy"], [("s", "str")], "bool", paren_string, c_paren,
           "`s` holds `(`, `)` and `*`. Each `*` may stand for `(`, `)` or nothing. Return `true` if the brackets can be made balanced.",
           "A single line containing `s`.", "`true` or `false`.", ["`1 <= s.length <= 100`"]),
        mk("flood-fill", "Flood Fill", "EASY", ["matrix", "graph"], [("image", "int[][]"), ints("sr"), ints("sc"), ints("color")], "int[][]", flood, c_flood,
           "Starting at pixel `(sr, sc)`, recolour it and every pixel of the same colour connected to it (up, down, left, right) to `color`. Return the image.",
           MAT + "\nThen one line each: `sr`, `sc`, `color`.", "The image, one row per line.", ["`1 <= m, n <= 50`", "`0 <= image[i][j], color <= 65535`"]),
        mk("number-of-enclaves", "Number of Enclaves", "MEDIUM", ["matrix", "graph"], [("grid", "int[][]")], "int", enclaves, c_enc,
           "`1` is land and `0` is sea. Count the land cells from which you can never walk off the edge of the grid moving up, down, left or right over land.",
           MAT, "The number of enclosed land cells.", ["`1 <= m, n <= 500`"]),
        mk("most-stones-removed-with-same-row-or-column", "Most Stones Removed with Same Row or Column", "MEDIUM", ["graph", "union-find"],
           [("stones", "int[][]")], "int", stones, c_stones,
           "Each stone sits at a distinct point. A stone may be removed if another stone still on the board shares its row or column. Return the most stones you can remove.",
           "Line 1: `n`.\nNext `n` lines: `row col`.", "The largest number of stones that can be removed.", ["`1 <= n <= 1000`", "`0 <= row, col <= 10^4`"]),
        mk("frog-jump", "Frog Jump", "EASY", ["array", "dynamic-programming"], [("heights", "int[]")], "int", frog, c_frog,
           "A frog on stair `0` wants the last stair. It jumps 1 or 2 stairs at a time and a jump from `i` to `j` costs `|heights[i] - heights[j]|` energy. Return the least total energy.",
           ARR, "The minimum energy.", ["`1 <= n <= 10^5`", "`1 <= heights[i] <= 10^4`"]),
        mk("ninjas-training", "Ninja's Training", "MEDIUM", ["matrix", "dynamic-programming"], [("points", "int[][]")], "int", training, c_train,
           "Each day a ninja does one of 3 activities and earns `points[day][activity]`. The same activity cannot be done on two days in a row. Return the most points possible.",
           MAT.replace("`m`, the number of rows", "`n`, the number of days").replace("`m` lines", "`n` lines"), "The maximum total points.",
           ["`1 <= n <= 10^5`", "`1 <= points[i][j] <= 100`"]),
        mk("count-square-submatrices-with-all-ones", "Count Square Submatrices with All Ones", "MEDIUM", ["matrix", "dynamic-programming"],
           [("matrix", "int[][]")], "int", squares, c_sq,
           "Given a binary matrix, count the square submatrices (of every size) that contain only ones.",
           MAT, "The number of all-ones squares.", ["`1 <= m, n <= 300`"]),
        mk("best-time-to-buy-and-sell-stock-iv", "Best Time to Buy and Sell Stock IV", "HARD", ["array", "dynamic-programming"],
           [ints("k"), ("prices", "int[]")], "int", stock_iv, c_k,
           "Make at most `k` buy-then-sell transactions, holding at most one share at a time. Return the maximum profit.",
           "Line 1: `k`.\nLine 2: `n`.\nLine 3: the `n` prices.", "The maximum profit.", ["`1 <= k <= 100`", "`1 <= n <= 1000`", "`0 <= prices[i] <= 1000`"]),
        mk("best-time-to-buy-and-sell-stock-with-transaction-fee", "Best Time to Buy and Sell Stock with Transaction Fee", "MEDIUM",
           ["array", "dynamic-programming"], [("prices", "int[]"), ints("fee")], "int", stock_fee, c_fee,
           "Trade as often as you like, holding at most one share, and pay `fee` once per completed transaction. Return the maximum profit.",
           ARR + "\nLine 3: `fee`.", "The maximum profit.", ["`1 <= n <= 5 * 10^4`", "`1 <= prices[i] < 5 * 10^4`", "`0 <= fee < 5 * 10^4`"]),
        mk("delete-operation-for-two-strings", "Delete Operation for Two Strings", "MEDIUM", ["string", "dynamic-programming"],
           [("word1", "str"), ("word2", "str")], "int", delete_ops, c_del,
           "In one step you may delete one character from either string. Return the fewest steps that make the two strings equal.",
           "Line 1: `word1`.\nLine 2: `word2`.", "The minimum number of deletions.", ["`1 <= length <= 500`", "Lowercase English letters"]),
        mk("longest-string-chain", "Longest String Chain", "MEDIUM", ["string", "dynamic-programming"], [("words", "strs")], "int", chain, c_chain,
           "Word `a` comes before word `b` if inserting exactly one letter into `a` gives `b`. Return the length of the longest chain you can build from `words`.",
           "Line 1: `n`.\nNext `n` lines: one word each.", "The length of the longest chain.", ["`1 <= n <= 1000`", "`1 <= word length <= 16`"]),
        mk("minimum-cost-to-cut-a-stick", "Minimum Cost to Cut a Stick", "HARD", ["array", "dynamic-programming"], [ints("n"), ("cuts", "int[]")], "int",
           cut_stick, c_cut,
           "A stick runs from `0` to `n` and must be cut at every position in `cuts`, in any order. A cut costs the length of the piece being cut. Return the minimum total cost.",
           "Line 1: `n`.\nLine 2: the number of cuts.\nLine 3: the cut positions.", "The minimum total cost.",
           ["`2 <= n <= 10^6`", "`1 <= cuts.length <= 100`", "Cut positions are distinct and inside the stick"]),
        mk("partition-array-for-maximum-sum", "Partition Array for Maximum Sum", "MEDIUM", ["array", "dynamic-programming"],
           [("arr", "int[]"), ints("k")], "int", partition_max, c_part,
           "Split `arr` into contiguous parts of length at most `k`, then change every value in a part to that part's maximum. Return the largest possible sum.",
           ARR + "\nLine 3: `k`.", "The largest sum.", ["`1 <= n <= 500`", "`0 <= arr[i] <= 10^6`", "`1 <= k <= n`"]),
        mk("single-number-iii", "Single Number III", "MEDIUM", ["array", "bit-manipulation"], [("nums", "int[]")], "int[]", singles, c_single,
           "Exactly two values appear once and every other value appears twice. Return those two values **in ascending order**, using `O(1)` extra space.",
           ARR, "The two single values, smaller first.", ["`2 <= n <= 3 * 10^4`", "`-2^31 <= nums[i] <= 2^31 - 1`"]),
        mk("xor-of-numbers-in-a-range", "XOR of Numbers in a Given Range", "EASY", ["math", "bit-manipulation"], [ints("l"), ints("r")], "int",
           xor_range, c_xor,
           "Return `l XOR (l+1) XOR ... XOR r`. Aim for `O(1)` time.", "Line 1: `l`.\nLine 2: `r`.", "The XOR of the whole range.",
           ["`0 <= l <= r <= 10^9`"]),
    ]
