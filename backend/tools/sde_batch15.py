"""Striver sheets batch 15: graph (flood fill, islands, shortest-path counting, stones, BFS on numbers), arrays, strings, DP, bits, greedy.

Each expected output comes from a plainly different method than the optimal C++ answer (BFS instead of DSU, brute force
instead of sliding windows, memoised recursion instead of tables, simulation instead of formulas).
"""
import heapq
from collections import Counter, deque
from functools import lru_cache


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    MOD = 10 ** 9 + 7

    # ============================================================ graph references
    def flood_fill(image, sr, sc, color):
        img = [row[:] for row in image]
        old = img[sr][sc]
        if old == color:
            return img
        queue = deque([(sr, sc)])
        img[sr][sc] = color
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < len(img) and 0 <= nc < len(img[0]) and img[nr][nc] == old:
                    img[nr][nc] = color
                    queue.append((nr, nc))
        return img

    def distinct_islands(grid):
        rows, cols = len(grid), len(grid[0])
        seen, shapes = set(), set()
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1 and (r, c) not in seen:
                    cells, queue = [], deque([(r, c)])
                    seen.add((r, c))
                    while queue:
                        a, b = queue.popleft()
                        cells.append((a - r, b - c))
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            na, nb = a + dr, b + dc
                            if 0 <= na < rows and 0 <= nb < cols and grid[na][nb] == 1 and (na, nb) not in seen:
                                seen.add((na, nb))
                                queue.append((na, nb))
                    shapes.add(tuple(sorted(cells)))
        return len(shapes)

    def ways_to_arrive(n, roads):
        INF = float("inf")
        dist = [INF] * n
        dist[0] = 0
        for _ in range(n):
            for u, v, t in roads:
                if dist[u] + t < dist[v]:
                    dist[v] = dist[u] + t
                if dist[v] + t < dist[u]:
                    dist[u] = dist[v] + t
        ways = [0] * n
        ways[0] = 1
        for u in sorted(range(n), key=lambda x: dist[x]):
            if u == 0:
                continue
            for a, b, t in roads:
                for x, y in ((a, b), (b, a)):
                    if y == u and dist[x] + t == dist[u] and dist[x] < dist[u]:
                        ways[u] = (ways[u] + ways[x]) % MOD
        return ways[n - 1]

    def stones_removed(stones):
        n = len(stones)
        seen, comps = [False] * n, 0
        for i in range(n):
            if not seen[i]:
                comps += 1
                stack = [i]
                seen[i] = True
                while stack:
                    a = stack.pop()
                    for b in range(n):
                        if not seen[b] and (stones[a][0] == stones[b][0] or stones[a][1] == stones[b][1]):
                            seen[b] = True
                            stack.append(b)
        return n - comps

    def min_multiplications(nums, start, end):
        if start == end:
            return 0
        dist, queue = {start: 0}, deque([start])
        while queue:
            x = queue.popleft()
            for m in nums:
                y = x * m % 100000
                if y not in dist:
                    dist[y] = dist[x] + 1
                    if y == end:
                        return dist[y]
                    queue.append(y)
        return -1

    # ---- graph cases
    def c_flood():
        out = [([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2), ([[0, 0, 0], [0, 0, 0]], 0, 0, 0), ([[5]], 0, 0, 9)]
        for r, c, k in [(2, 3, 3), (4, 4, 3), (6, 8, 2), (10, 10, 3), (12, 7, 4)]:
            img = [[rng.randint(0, k - 1) for _ in range(c)] for _ in range(r)]
            out.append((img, rng.randrange(r), rng.randrange(c), rng.randint(0, k)))
        return out

    def c_islands():
        out = [[[1, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 0, 1, 1], [0, 0, 0, 1, 1]],
               [[1, 1, 0, 1, 1], [1, 0, 0, 0, 0], [0, 0, 0, 0, 1], [1, 1, 0, 1, 1]], [[1]], [[0, 0], [0, 0]]]
        for r, c, p in [(4, 4, .4), (6, 6, .45), (8, 9, .4), (12, 12, .35), (15, 15, .4)]:
            out.append([[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)])
        return out

    def c_ways():
        out = [(7, [[0, 6, 7], [0, 1, 2], [1, 2, 3], [1, 3, 3], [6, 3, 3], [3, 5, 1], [6, 5, 1], [2, 5, 1], [0, 4, 5], [4, 6, 2]]), (2, [[1, 0, 10]])]
        for n in [3, 5, 8, 12, 16]:
            edges = {(rng.randrange(i), i) for i in range(1, n)}
            for _ in range(rng.randint(0, n)):
                a, b = sorted(rng.sample(range(n), 2))
                edges.add((a, b))
            out.append((n, [[a, b, rng.randint(1, 5)] for a, b in sorted(edges)]))
        return out

    def c_stones():
        out = [[[0, 0], [0, 1], [1, 0], [1, 2], [2, 1], [2, 2]], [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]], [[0, 0]]]
        for n, side in [(4, 5), (8, 6), (15, 8), (30, 12), (50, 20)]:
            pts = set()
            while len(pts) < n:
                pts.add((rng.randrange(side), rng.randrange(side)))
            out.append([list(p) for p in sorted(pts)])
        return out

    def c_mult():
        out = [([2, 5, 7], 3, 30), ([3, 4, 65], 7, 66175), ([5, 7], 5, 5), ([2, 4], 1, 3)]
        for _ in range(6):
            out.append((arr(rng.randint(2, 5), 2, 100), rng.randint(0, 99999), rng.randint(0, 99999)))
        return out

    # ============================================================ arrays
    def divisible_by_k(nums, k):
        return sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if sum(nums[i:j + 1]) % k == 0)

    def single_number_iii(nums):
        return sorted(v for v, c in Counter(nums).items() if c == 1)

    def reconstruct_queue(people):
        order = sorted(people, key=lambda p: (p[0], -p[1]))
        out = [None] * len(people)
        for h, k in order:
            seen = -1
            for i in range(len(out)):
                if out[i] is None:
                    seen += 1
                    if seen == k:
                        out[i] = [h, k]
                        break
        return out

    def duplicates(nums):
        return sorted(v for v, c in Counter(nums).items() if c > 1)

    def c_divisible():
        out = [([4, 5, 0, -2, -3, 1], 5), ([5], 9), ([1, 2, 3], 3)]
        for n in [4, 9, 20, 60, 150]:
            out.append((arr(n, -30, 30), rng.randint(2, 9)))
        return out

    def c_single3():
        out = [[1, 2, 1, 3, 2, 5], [-1, 0], [0, 1]]
        for pairs in [2, 5, 12, 40, 100]:
            vals = rng.sample(range(-500, 500), pairs + 2)
            nums = vals[:2] + vals[2:] * 2
            rng.shuffle(nums)
            out.append(nums)
        return out

    def c_queue():
        out = [[[7, 0], [4, 4], [7, 1], [5, 0], [6, 1], [5, 2]], [[6, 0], [5, 0], [4, 0], [3, 2], [2, 2], [1, 4]]]
        for n in [1, 3, 6, 12, 25, 60]:
            hs = arr(n, 1, max(2, n // 2 + 1))
            people = [[h, sum(1 for x in hs[:i] if x >= h)] for i, h in enumerate(hs)]
            rng.shuffle(people)
            out.append(people)
        return out

    def c_dups():
        out = [[4, 3, 2, 7, 8, 2, 3, 1], [1, 1, 2], [1]]
        for n in [4, 9, 20, 60, 150]:
            dup = rng.randint(0, n // 2)  # every value appears once or twice
            vals = rng.sample(range(1, n + 1), n - dup)
            nums = vals + rng.sample(vals, dup)
            rng.shuffle(nums)
            out.append(nums)
        return out

    # ============================================================ strings
    def decode(s):
        pos = 0

        def parse():
            nonlocal pos
            out = ""
            while pos < len(s) and s[pos] != "]":
                if s[pos].isdigit():
                    k = 0
                    while s[pos].isdigit():
                        k = k * 10 + int(s[pos])
                        pos += 1
                    pos += 1  # [
                    inner = parse()
                    pos += 1  # ]
                    out += inner * k
                else:
                    out += s[pos]
                    pos += 1
            return out
        return parse()

    def zigzag(s, rows):
        if rows == 1:
            return s
        lines, row, step = [""] * rows, 0, 1
        for ch in s:
            lines[row] += ch
            if row == 0:
                step = 1
            elif row == rows - 1:
                step = -1
            row += step
        return "".join(lines)

    def calculator(s):
        tokens, num = [], ""
        for ch in s:
            if ch.isdigit():
                num += ch
            else:
                tokens += [int(num), ch]
                num = ""
        tokens.append(int(num))
        # first pass: * and /, second pass: + and -
        stage = [tokens[0]]
        i = 1
        while i < len(tokens):
            op, val = tokens[i], tokens[i + 1]
            if op == "*":
                stage[-1] *= val
            elif op == "/":
                stage[-1] = int(stage[-1] / val)
            else:
                stage += [op, val]
            i += 2
        total, i = stage[0], 1
        while i < len(stage):
            total = total + stage[i + 1] if stage[i] == "+" else total - stage[i + 1]
            i += 2
        return total

    def rand_encoded(depth):
        parts = []
        for _ in range(rng.randint(1, 3)):
            if depth > 0 and rng.random() < 0.5:
                parts.append(str(rng.randint(1, 4)) + "[" + rand_encoded(depth - 1) + "]")
            else:
                parts.append("".join(rng.choice("abcdxyz") for _ in range(rng.randint(1, 3))))
        return "".join(parts)

    def c_decode():
        out = ["3[a]2[bc]", "3[a2[c]]", "2[abc]3[cd]ef", "abc", "10[a]", "2[2[2[b]]]"]
        while len(out) < 14:
            s = rand_encoded(rng.randint(1, 3))
            if len(decode(s)) <= 300:
                out.append(s)
        return out

    def c_zigzag():
        out = [("PAYPALISHIRING", 3), ("PAYPALISHIRING", 4), ("A", 1), ("AB", 1), ("AB", 5)]
        for n in [6, 15, 40, 100]:
            out.append(("".join(rng.choice("ABCDEFGHIJ.,") for _ in range(n)), rng.randint(1, 8)))
        return out

    def c_calc():
        out = ["3+2*2", "3/2", "14-3/2", "42", "100/7*7-5", "2*3*4/5+6-7"]
        for terms in [3, 5, 8, 12, 20]:
            s = str(rng.randint(1, 99))
            for _ in range(terms - 1):
                s += rng.choice("+-*/") + str(rng.randint(1, 99))
            if abs(calculator(s)) < 2 ** 31:
                out.append(s)
        return out

    # ============================================================ dynamic programming
    def triangle_min(tri):
        @lru_cache(maxsize=None)
        def go(r, c):
            if r == len(tri) - 1:
                return tri[r][c]
            return tri[r][c] + min(go(r + 1, c), go(r + 1, c + 1))
        return go(0, 0)

    def min_partition(nums):
        total = sum(nums)
        sums = {0}
        for x in nums:
            sums |= {s + x for s in sums}
        return min(abs(total - 2 * s) for s in sums)

    def string_chain(words):
        words = sorted(words, key=len)
        longest = {}
        best = 0
        for w in words:
            cur = 1
            for i in range(len(w)):
                prev = w[:i] + w[i + 1:]
                if prev in longest:
                    cur = max(cur, longest[prev] + 1)
            longest[w] = max(longest.get(w, 0), cur)
            best = max(best, longest[w])
        return best

    def ones_zeroes(strs, m, n):
        counts = [(s.count("0"), s.count("1")) for s in strs]

        @lru_cache(maxsize=None)
        def go(i, zeros, ones):
            if i == len(counts):
                return 0
            best = go(i + 1, zeros, ones)
            z, o = counts[i]
            if z <= zeros and o <= ones:
                best = max(best, 1 + go(i + 1, zeros - z, ones - o))
            return best
        return go(0, m, n)

    def repeated_subarray(a, b):
        best = 0
        for i in range(len(a)):
            for j in range(len(b)):
                k = 0
                while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                    k += 1
                best = max(best, k)
        return best

    def count_squares(matrix):
        rows, cols, total = len(matrix), len(matrix[0]), 0
        for r in range(rows):
            for c in range(cols):
                size = 1
                while r + size <= rows and c + size <= cols and all(matrix[i][j] == 1 for i in range(r, r + size) for j in range(c, c + size)):
                    total += 1
                    size += 1
        return total

    def c_triangle():
        out = [[[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]], [[-10]], [[1], [2, 3]]]
        for n in [4, 8, 15, 30, 60]:
            out.append([arr(i + 1, -50, 50) for i in range(n)])
        return out

    def c_minpart():
        out = [[1, 6, 11, 5], [3, 9, 7, 3], [5], [2, 2]]
        for n in [4, 8, 15, 25, 40]:
            out.append(arr(n, 1, 60))
        return out

    def c_chain():
        out = [["a", "b", "ba", "bca", "bda", "bdca"], ["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"], ["abcd", "dbqca"], ["a"]]
        for n, ln in [(5, 4), (10, 5), (20, 6), (40, 6), (60, 7)]:
            ws = {"".join(rng.choice("abc") for _ in range(rng.randint(1, ln))) for _ in range(n)}
            out.append(sorted(ws))
        return out

    def c_ones():
        out = [(["10", "0001", "111001", "1", "0"], 5, 3), (["10", "0", "1"], 1, 1), (["0"], 0, 0)]
        for n, m, k in [(4, 3, 3), (8, 6, 5), (15, 10, 9), (25, 15, 12), (40, 20, 20)]:
            strs = ["".join(rng.choice("01") for _ in range(rng.randint(1, 6))) for _ in range(n)]
            out.append((strs, m, k))
        return out

    def c_repeated():
        out = [([1, 2, 3, 2, 1], [3, 2, 1, 4, 7]), ([0, 0, 0, 0, 0], [0, 0, 0, 0, 0]), ([1], [2])]
        for n, m in [(4, 5), (8, 8), (15, 12), (25, 30), (40, 40)]:
            out.append((arr(n, 0, 3), arr(m, 0, 3)))
        return out

    def c_squares():
        out = [[[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]], [[1, 0, 1], [1, 1, 0], [1, 1, 0]], [[1]], [[0]]]
        for r, c, p in [(3, 3, .7), (5, 6, .75), (8, 8, .8), (12, 10, .8), (20, 20, .85)]:
            out.append([[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)])
        return out

    # ============================================================ bits / math
    def gray_code(n):
        return [i ^ (i >> 1) for i in range(1 << n)]

    def xor_range(l, r):
        x = 0
        for v in range(l, r + 1):
            x ^= v
        return x

    def c_gray():
        return [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    def c_xor():
        out = [(3, 5), (4, 7), (1, 1), (1, 100), (5, 5)]
        for hi in [30, 500, 10 ** 4, 10 ** 5, 10 ** 6]:
            a = rng.randint(1, hi)
            out.append((a, rng.randint(a, hi)))
        return out

    # ============================================================ greedy
    def boats(people, limit):
        pool, count = sorted(people), 0
        while pool:
            heavy = pool.pop()
            if pool and pool[0] + heavy <= limit:
                pool.pop(0)
            count += 1
        return count

    def max_units(box_types, truck):
        units = []
        for count, per in box_types:
            units += [per] * count
        units.sort(reverse=True)
        return sum(units[:truck])

    def valid_paren_star(s):
        @lru_cache(maxsize=None)
        def go(i, open_count):
            if open_count < 0:
                return False
            if i == len(s):
                return open_count == 0
            if s[i] == "(":
                return go(i + 1, open_count + 1)
            if s[i] == ")":
                return go(i + 1, open_count - 1)
            return go(i + 1, open_count + 1) or go(i + 1, open_count - 1) or go(i + 1, open_count)
        return go(0, 0)

    def c_boats():
        out = [([1, 2], 3), ([3, 2, 2, 1], 3), ([3, 5, 3, 4], 5), ([5], 5)]
        for n in [4, 9, 20, 60, 150]:
            lim = rng.randint(20, 50)
            out.append((arr(n, 1, lim), lim))
        return out

    def c_truck():
        out = [([[1, 3], [2, 2], [3, 1]], 4), ([[5, 10], [2, 5], [4, 7], [3, 9]], 10), ([[2, 4]], 5)]
        for n in [3, 6, 12, 25]:
            out.append(([[rng.randint(1, 20), rng.randint(1, 50)] for _ in range(n)], rng.randint(1, 100)))
        return out

    def c_paren():
        out = ["()", "(*)", "(*))", ")(", "*", "(((*)", "*(", "(*()", "**(()", "((*)(*))((*"]
        for n in [4, 8, 14, 24, 40]:
            out.append("".join(rng.choice("()*") for _ in range(n)))
        return out

    ST = "`1 <= n <= 100`"
    return [
        # ---------------------------------------------------------------- graph
        mk("flood-fill", "Flood Fill", "EASY", ["graph", "matrix", "bfs", "dfs"],
           [("image", "int[][]"), ("sr", "int"), ("sc", "int"), ("color", "int")], "int[][]", flood_fill, c_flood(),
           "Starting at cell `(sr, sc)`, repaint it and every cell connected to it (up, down, left, right) that has the same colour with `color`. Return the image.",
           "Line 1: `rows`.\nNext `rows` lines: that row's values.\nThen `sr`, `sc` and `color`, one per line.", "The image, one row per line.",
           ["`1 <= rows, cols <= 12`", "`0 <= image[i][j], color <= 9`"]),
        mk("number-of-distinct-islands", "Number of Distinct Islands", "MEDIUM", ["graph", "matrix", "dfs", "hash-table"], [("grid", "int[][]")], "int",
           distinct_islands, c_islands(),
           "An island is a group of `1`s connected up, down, left and right. Two islands are the same if one can be moved (not rotated or flipped) to cover the other. "
           "Return the number of distinct island shapes.", "Line 1: `rows`.\nNext `rows` lines: that row's cells.", "The number of distinct islands.",
           ["`1 <= rows, cols <= 15`", "Cells are `0` or `1`"]),
        mk("number-of-ways-to-arrive-at-destination", "Number of Ways to Arrive at Destination", "MEDIUM", ["graph", "dijkstra", "shortest-path"],
           [("n", "int"), ("roads", "int[][]")], "int", ways_to_arrive, c_ways(),
           "A city has `n` intersections `0 .. n - 1` and two-way roads `u v time`. Count the different ways to travel from `0` to `n - 1` in the **shortest** possible time. "
           "Return it modulo `10^9 + 7`.", "Line 1: `n`.\nLine 2: `m`.\nNext `m` lines: `u v time`.", "The number of shortest paths modulo `10^9 + 7`.",
           ["`2 <= n <= 16`", "The graph is connected", "`1 <= time <= 5`"]),
        mk("most-stones-removed-with-same-row-or-column", "Most Stones Removed with Same Row or Column", "MEDIUM", ["graph", "union-find", "dfs"],
           [("stones", "int[][]")], "int", stones_removed, c_stones(),
           "Stones sit on distinct cells. A stone can be removed if another stone is still in its row or column. Return the largest number of stones that can be removed.",
           "Line 1: `n`.\nNext `n` lines: `row col`.", "The most stones that can be removed.", ["`1 <= n <= 50`", "`0 <= row, col < 20`", "All positions are different"]),
        mk("minimum-multiplications-to-reach-end", "Minimum Multiplications to Reach End", "MEDIUM", ["graph", "bfs"],
           [("arr", "int[]"), ("start", "int"), ("end", "int")], "int", min_multiplications, c_mult(),
           "Start with the number `start`. In one step multiply the current number by any value of `arr` and take the result modulo `100000`. "
           "Return the minimum number of steps to reach `end`, or `-1` if it is impossible.", "Line 1: `n`.\nLine 2: `n` multipliers.\nLine 3: `start`.\nLine 4: `end`.",
           "The minimum number of steps, or `-1`.", ["`1 <= n <= 5`", "`2 <= arr[i] <= 100`", "`0 <= start, end < 100000`"]),
        # ---------------------------------------------------------------- arrays
        mk("subarray-sums-divisible-by-k", "Subarray Sums Divisible by K", "MEDIUM", ["array", "prefix-sum", "hash-table"], [("nums", "int[]"), ("k", "int")], "int",
           divisible_by_k, c_divisible(), "Return the number of non-empty subarrays whose sum is divisible by `k`.", "Line 1: `n`.\nLine 2: `n` integers.\nLine 3: `k`.",
           "The number of subarrays.", ["`1 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`", "`2 <= k <= 10^4`"]),
        mk("single-number-iii", "Single Number III", "MEDIUM", ["array", "bit-manipulation"], [("nums", "int[]")], "int[]", single_number_iii, c_single3(),
           "Exactly two numbers appear once and every other number appears twice. Return the two single numbers in increasing order. Use linear time and constant extra space.",
           "Line 1: `n`.\nLine 2: `n` integers.", "The two numbers, smaller first.", ["`2 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`"]),
        mk("queue-reconstruction-by-height", "Queue Reconstruction by Height", "MEDIUM", ["array", "greedy", "sorting"], [("people", "int[][]")], "int[][]",
           reconstruct_queue, c_queue(),
           "Each person is `[h, k]`: their height and the number of people **in front** of them who are at least as tall. Rebuild the queue (it is unique).",
           "Line 1: `n`.\nNext `n` lines: `h k`.", "The queue, one `h k` pair per line.", ["`1 <= n <= 60`", "`1 <= h <= 10^6`", "A valid queue always exists"]),
        mk("find-all-duplicates-in-an-array", "Find All Duplicates in an Array", "MEDIUM", ["array", "hash-table"], [("nums", "int[]")], "int[]", duplicates, c_dups(),
           "Every value of `nums` is in `[1, n]` and appears once or twice. Return every value that appears twice, in increasing order. Aim for linear time and constant extra space.",
           "Line 1: `n`.\nLine 2: `n` integers.", "The duplicated values, increasing (a blank line if none).", ["`1 <= n <= 1000`", "`1 <= nums[i] <= n`"]),
        # ---------------------------------------------------------------- strings
        mk("decode-string", "Decode String", "MEDIUM", ["string", "stack", "recursion"], [("s", "str")], "str", decode, c_decode(),
           "Decode `k[encoded]`, which means the `encoded` text repeated `k` times. Brackets can be nested.", "Line 1: the encoded string.", "The decoded string.",
           ["`1 <= length <= 60`", "The string is valid", "The decoded length is at most 300", "`1 <= k <= 99`"]),
        mk("zigzag-conversion", "Zigzag Conversion", "MEDIUM", ["string", "simulation"], [("s", "str"), ("numRows", "int")], "str", zigzag, c_zigzag(),
           "Write `s` in a zigzag down and up across `numRows` rows (`PAYPALISHIRING` on 3 rows is `PAHN / APLSIIG / YIR`), then read it row by row.",
           "Line 1: `s`.\nLine 2: `numRows`.", "The string read row by row.", ["`1 <= length <= 100`", "`1 <= numRows <= 8`"]),
        mk("basic-calculator-ii", "Basic Calculator II", "MEDIUM", ["string", "stack", "math"], [("s", "str")], "int", calculator, c_calc(),
           "Evaluate an expression of non-negative integers and `+ - * /` (no spaces). Division truncates toward zero and `*` `/` bind tighter than `+` `-`.",
           "Line 1: the expression.", "The value.", ["`1 <= length <= 100`", "The expression is valid and every number is at least `1`"]),
        # ---------------------------------------------------------------- dp
        mk("triangle", "Triangle", "MEDIUM", ["dynamic-programming", "matrix"], [("triangle", "int[][]")], "int", triangle_min, c_triangle(),
           "From the top of a triangle move to an adjacent number on the next row (the same index or the next one). Return the minimum path sum from top to bottom.",
           "Line 1: `n`, the number of rows.\nNext `n` lines: row `i` has `i + 1` numbers.", "The minimum path sum.", ["`1 <= n <= 60`", "`-100 <= value <= 100`"]),
        mk("minimum-sum-partition", "Minimum Sum Partition", "MEDIUM", ["dynamic-programming"], [("nums", "int[]")], "int", min_partition, c_minpart(),
           "Split `nums` into two subsets so that the absolute difference of their sums is as small as possible. Return that difference.", "Line 1: `n`.\nLine 2: `n` integers.",
           "The minimum difference.", ["`1 <= n <= 40`", "`1 <= nums[i] <= 60`"]),
        mk("longest-string-chain", "Longest String Chain", "MEDIUM", ["dynamic-programming", "string", "hash-table"], [("words", "strs")], "int", string_chain, c_chain(),
           "Word `a` is a predecessor of `b` if adding exactly one letter anywhere in `a` makes `b`. Return the length of the longest chain of words where each is a predecessor of the next.",
           "Line 1: `k`, the number of words.\nNext `k` lines: one word each.", "The longest chain length.", ["`1 <= k <= 60`", "`1 <= length <= 7`", "Lowercase letters, all words different"]),
        mk("ones-and-zeroes", "Ones and Zeroes", "MEDIUM", ["dynamic-programming", "string"], [("strs", "strs"), ("m", "int"), ("n", "int")], "int", ones_zeroes, c_ones(),
           "Each string is made of `0`s and `1`s. Return the size of the largest subset of the strings that uses at most `m` zeros and at most `n` ones in total.",
           "Line 1: `k`, the number of strings.\nNext `k` lines: one string each.\nThen `m` and `n`, one per line.", "The size of the largest subset.",
           ["`1 <= k <= 40`", "`1 <= length <= 6`", "`0 <= m, n <= 20`"]),
        mk("maximum-length-of-repeated-subarray", "Maximum Length of Repeated Subarray", "MEDIUM", ["dynamic-programming", "array"], [("nums1", "int[]"), ("nums2", "int[]")], "int",
           repeated_subarray, c_repeated(), "Return the length of the longest contiguous subarray that appears in both arrays.",
           "Line 1: `n`.\nLine 2: `n` integers.\nLine 3: `m`.\nLine 4: `m` integers.", "The longest common subarray length.", ["`1 <= n, m <= 40`", "`0 <= value <= 3`"]),
        mk("count-square-submatrices-with-all-ones", "Count Square Submatrices with All Ones", "MEDIUM", ["dynamic-programming", "matrix"], [("matrix", "int[][]")], "int",
           count_squares, c_squares(), "Return how many square submatrices (of any size) are made only of `1`s.", "Line 1: `rows`.\nNext `rows` lines: that row's cells.",
           "The number of squares.", ["`1 <= rows, cols <= 20`", "Cells are `0` or `1`"]),
        # ---------------------------------------------------------------- bits / math
        mk("gray-code", "Gray Code", "MEDIUM", ["bit-manipulation", "math"], [("n", "int")], "int[]", gray_code, c_gray(),
           "Return the `2^n` numbers of the binary reflected Gray code starting at `0`, where each number differs from the previous one in exactly one bit.",
           "Line 1: `n`.", "The sequence, space separated.", ["`1 <= n <= 10`"]),
        mk("xor-of-numbers-in-a-range", "XOR of Numbers in a Range", "MEDIUM", ["bit-manipulation", "math"], [("l", "int"), ("r", "int")], "int", xor_range, c_xor(),
           "Return `l ^ (l + 1) ^ ... ^ r`. Try to do it without looping over the whole range.", "Line 1: `l`.\nLine 2: `r`.", "The XOR of the range.", ["`1 <= l <= r <= 10^6`"]),
        # ---------------------------------------------------------------- greedy
        mk("boats-to-save-people", "Boats to Save People", "MEDIUM", ["greedy", "two-pointers", "sorting"], [("people", "int[]"), ("limit", "int")], "int", boats, c_boats(),
           "Each boat carries at most two people with a combined weight of at most `limit`. Return the minimum number of boats.", "Line 1: `n`.\nLine 2: `n` weights.\nLine 3: `limit`.",
           "The minimum number of boats.", ["`1 <= n <= 1000`", "`1 <= weight <= limit <= 50`"]),
        mk("maximum-units-on-a-truck", "Maximum Units on a Truck", "EASY", ["greedy", "sorting"], [("boxTypes", "int[][]"), ("truckSize", "int")], "int", max_units, c_truck(),
           "`boxTypes[i] = [count, units]`: `count` boxes, each holding `units` units. A truck takes at most `truckSize` boxes. Return the maximum number of units.",
           "Line 1: `n`.\nNext `n` lines: `count units`.\nThen `truckSize`.", "The maximum units.", ["`1 <= n <= 25`", "`1 <= count <= 20`", "`1 <= units <= 50`", "`1 <= truckSize <= 100`"]),
        mk("valid-parenthesis-string", "Valid Parenthesis String", "MEDIUM", ["greedy", "string", "dynamic-programming"], [("s", "str")], "bool", valid_paren_star, c_paren(),
           "`s` has `(`, `)` and `*`, where `*` can be `(`, `)` or empty. Return `true` if `s` can be made a valid bracket string.", "Line 1: `s`.", "`true` or `false`.",
           ["`1 <= length <= 100`"]),
    ]
