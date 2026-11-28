"""Striver sheets batch 12: DP gaps (triangle, cherry pickup II, subset differences, supersequence, string chain...), the DSU / BFS graph
problems still missing, and a few array / string / bit problems.

Every expected output comes from a different method than the optimal C++ answer (brute-force enumeration, memoised recursion
instead of tables, a relaxation loop instead of a queue), so the answers are checked independently.
"""
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations

MOD = 1_000_000_007


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    word = lambda n, alpha="abc": "".join(rng.choice(alpha) for _ in range(n))

    # ------------------------------------------------------------------ DP references
    def triangle_min(tri):
        @lru_cache(None)
        def f(r, c):
            if r == len(tri) - 1:
                return tri[r][c]
            return tri[r][c] + min(f(r + 1, c), f(r + 1, c + 1))
        return f(0, 0)

    def cherry2(grid):
        R, C = len(grid), len(grid[0])

        @lru_cache(None)
        def f(r, a, b):
            if a < 0 or b < 0 or a >= C or b >= C:
                return -10 ** 9
            here = grid[r][a] + (grid[r][b] if a != b else 0)
            if r == R - 1:
                return here
            return here + max(f(r + 1, a + da, b + db) for da in (-1, 0, 1) for db in (-1, 0, 1))
        return f(0, 0, C - 1)

    def min_subset_diff(nums):
        total, sums = sum(nums), {0}
        for x in nums:
            sums |= {s + x for s in sums}
        return min(abs(total - 2 * s) for s in sums)

    def count_partitions(nums, d):  # enumerate every assignment of the stones to two groups
        total, count = sum(nums), 0
        n = len(nums)
        for mask in range(1 << n):
            s1 = sum(nums[i] for i in range(n) if mask >> i & 1)
            if s1 - (total - s1) == d:
                count += 1
        return count

    def scs_len(a, b):
        @lru_cache(None)
        def f(i, j):
            if i == len(a):
                return len(b) - j
            if j == len(b):
                return len(a) - i
            if a[i] == b[j]:
                return 1 + f(i + 1, j + 1)
            return 1 + min(f(i + 1, j), f(i, j + 1))
        return f(0, 0)

    def ins_del(a, b):  # edit distance where only insert and delete exist
        @lru_cache(None)
        def f(i, j):
            if i == len(a):
                return len(b) - j
            if j == len(b):
                return len(a) - i
            if a[i] == b[j]:
                return f(i + 1, j + 1)
            return 1 + min(f(i + 1, j), f(i, j + 1))
        return f(0, 0)

    def string_chain(words):
        ws = set(words)

        @lru_cache(None)
        def f(w):
            best = 1
            for i in range(len(w)):
                p = w[:i] + w[i + 1:]
                if p in ws:
                    best = max(best, 1 + f(p))
            return best
        return max(f(w) for w in ws)

    def divisible_subset_size(nums):
        n, best = len(nums), 1
        for mask in range(1, 1 << n):
            chosen = [nums[i] for i in range(n) if mask >> i & 1]
            if len(chosen) > best and all(a % b == 0 or b % a == 0 for a, b in combinations(chosen, 2)):
                best = len(chosen)
        return best

    def partition_max_sum(a, k):
        n = len(a)

        @lru_cache(None)
        def f(i):
            if i == n:
                return 0
            best, mx = 0, 0
            for j in range(i, min(n, i + k)):
                mx = max(mx, a[j])
                best = max(best, mx * (j - i + 1) + f(j + 1))
            return best
        return f(0)

    def square_submatrices(m):
        R, C, count = len(m), len(m[0]), 0
        for r in range(R):
            for c in range(C):
                for s in range(1, min(R - r, C - c) + 1):
                    if all(m[i][j] == 1 for i in range(r, r + s) for j in range(c, c + s)):
                        count += 1
                    else:
                        break
        return count

    def bool_ways(expr):  # enumerate every parenthesisation and count the ones that evaluate to true
        ops = [expr[i] for i in range(1, len(expr), 2)]
        vals = [expr[i] == "T" for i in range(0, len(expr), 2)]

        @lru_cache(None)
        def results(i, j):
            if i == j:
                return (vals[i],)
            out = []
            for k in range(i, j):
                for a in results(i, k):
                    for b in results(k + 1, j):
                        o = ops[k]
                        out.append((a and b) if o == "&" else (a or b) if o == "|" else (a != b))
            return tuple(out)
        return sum(1 for r in results(0, len(vals) - 1) if r) % MOD

    def word_break_all(s, words):
        ws, out = set(words), []

        def go(i, parts):
            if i == len(s):
                out.append(" ".join(parts))
                return
            for j in range(i + 1, len(s) + 1):
                if s[i:j] in ws:
                    go(j, parts + [s[i:j]])
        go(0, [])
        return out

    # ------------------------------------------------------------------ graph references
    def stones_removed(stones):
        n, seen, comps = len(stones), set(), 0
        for i in range(n):
            if i in seen:
                continue
            comps += 1
            stack = [i]
            seen.add(i)
            while stack:
                u = stack.pop()
                for v in range(n):
                    if v not in seen and (stones[v][0] == stones[u][0] or stones[v][1] == stones[u][1]):
                        seen.add(v)
                        stack.append(v)
        return n - comps

    def island_size(g, r, c):
        R, C, seen, stack = len(g), len(g[0]), {(r, c)}, [(r, c)]
        while stack:
            x, y = stack.pop()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < R and 0 <= ny < C and g[nx][ny] == 1 and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    stack.append((nx, ny))
        return len(seen)

    def large_island(g):
        R, C = len(g), len(g[0])
        best = max([island_size(g, r, c) for r in range(R) for c in range(C) if g[r][c] == 1] or [0])
        for r in range(R):
            for c in range(C):
                if g[r][c] == 0:
                    g[r][c] = 1
                    best = max(best, island_size(g, r, c))
                    g[r][c] = 0
        return best

    def flood(img, sr, sc, color):
        img = [row[:] for row in img]
        old = img[sr][sc]
        if old == color:
            return img
        q = deque([(sr, sc)])
        img[sr][sc] = color
        while q:
            x, y = q.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < len(img) and 0 <= ny < len(img[0]) and img[nx][ny] == old:
                    img[nx][ny] = color
                    q.append((nx, ny))
        return img

    def distinct_islands(g):
        R, C, seen, shapes = len(g), len(g[0]), set(), set()
        for r in range(R):
            for c in range(C):
                if g[r][c] == 1 and (r, c) not in seen:
                    cells, stack = [], [(r, c)]
                    seen.add((r, c))
                    while stack:
                        x, y = stack.pop()
                        cells.append((x, y))
                        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                            if 0 <= nx < R and 0 <= ny < C and g[nx][ny] == 1 and (nx, ny) not in seen:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                    shapes.add(tuple(sorted((x - r, y - c) for x, y in cells)))
        return len(shapes)

    def ways_to_arrive(n, roads):
        INF = float("inf")
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        w = {}
        for u, v, t in roads:
            d[u][v] = d[v][u] = min(d[u][v], t)
            w[(u, v)] = w[(v, u)] = t
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        ways = [0] * n
        ways[0] = 1
        for v in sorted(range(n), key=lambda x: d[0][x]):
            for u in range(n):
                if (u, v) in w and d[0][u] != INF and d[0][u] + w[(u, v)] == d[0][v] and u != v:
                    ways[v] = (ways[v] + ways[u]) % MOD
        return ways[n - 1]

    def min_multiplications(a, start, end):
        dist, q = {start % 100000: 0}, deque([start % 100000])
        while q:
            u = q.popleft()
            if u == end % 100000:
                return dist[u]
            for x in a:
                v = u * x % 100000
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return -1

    def snakes(board):
        n = len(board)
        cell = {}
        num = 1
        for r in range(n - 1, -1, -1):
            cols = range(n) if (n - 1 - r) % 2 == 0 else range(n - 1, -1, -1)
            for c in cols:
                cell[num] = board[r][c]
                num += 1
        goal = n * n
        best = {1: 0}
        changed = True
        while changed:  # repeat relaxations until the move counts stop improving
            changed = False
            for s in sorted(best):
                for step in range(1, 7):
                    t = s + step
                    if t > goal:
                        break
                    t = cell[t] if cell[t] != -1 else t
                    if best[s] + 1 < best.get(t, 10 ** 9):
                        best[t] = best[s] + 1
                        changed = True
        return best.get(goal, -1)

    # ------------------------------------------------------------------ other references
    def binary_subarrays(a, goal):
        return sum(1 for i in range(len(a)) for j in range(i, len(a)) if sum(a[i:j + 1]) == goal)

    def rank_transform(a):
        order = {v: i + 1 for i, v in enumerate(sorted(set(a)))}
        return [order[v] for v in a]

    def single_number_iii(a):
        c = Counter(a)
        return sorted(v for v, k in c.items() if k == 1)

    def valid_paren_string(s):
        @lru_cache(None)
        def f(i, bal):
            if bal < 0:
                return False
            if i == len(s):
                return bal == 0
            if s[i] == "(":
                return f(i + 1, bal + 1)
            if s[i] == ")":
                return f(i + 1, bal - 1)
            return f(i + 1, bal + 1) or f(i + 1, bal - 1) or f(i + 1, bal)
        return f(0, 0)

    def shortest_palindrome(s):
        for i in range(len(s), 0, -1):
            if s[:i] == s[:i][::-1]:
                return s[i:][::-1] + s
        return s

    def max_xor_queries(nums, queries):
        out = []
        for x, m in queries:
            ys = [y for y in nums if y <= m]
            out.append(max(x ^ y for y in ys) if ys else -1)
        return out

    # ------------------------------------------------------------------ cases
    def c_triangle():
        out = [[[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]], [[-10]]]
        for n in [2, 3, 5, 8, 12, 20, 30]:
            out.append([arr(i + 1, -20, 50) for i in range(n)])
        return out

    def c_cherry():
        out = [[[3, 1, 1], [2, 5, 1], [1, 5, 5], [2, 1, 1]], [[1, 0, 0, 0, 0, 0, 1], [2, 0, 0, 0, 0, 3, 0], [2, 0, 9, 0, 0, 0, 0], [0, 3, 0, 5, 4, 0, 0], [1, 0, 2, 3, 0, 0, 6]]]
        for r, c in [(1, 2), (2, 2), (3, 3), (4, 5), (6, 4), (8, 8), (10, 6), (14, 9)]:
            out.append([arr(c, 0, 9) for _ in range(r)])
        return out

    def c_subset_diff():
        out = [[1, 6, 11, 5], [3, 9, 7, 3], [4]]
        for n in [2, 3, 5, 8, 12, 16, 20]:
            out.append(arr(n, 1, 30))
        return out

    def c_partitions():
        out = [([5, 2, 6, 4], 3), ([1, 1, 1, 1], 0), ([0, 0, 1], 1)]
        for n in [3, 5, 7, 9, 12, 15]:
            nums = arr(n, 0, 9)
            out.append((nums, rng.choice([0, 1, 2, rng.randint(0, sum(nums))])))
        return out

    def c_two_strings(alpha="abc"):
        out = [("abac", "cab"), ("a", "a"), ("abc", "def")]
        for a, b in [(2, 3), (4, 4), (6, 5), (8, 10), (12, 9), (15, 15), (25, 20), (40, 35)]:
            out.append((word(a, alpha), word(b, alpha)))
        return out

    def c_chain():
        out = [["a", "b", "ba", "bca", "bda", "bdca"], ["abcd", "dbqca"], ["a"]]
        for k, alpha in [(4, "ab"), (6, "abc"), (10, "abc"), (14, "ab"), (20, "abcd"), (30, "abc")]:
            ws = {word(rng.randint(1, 6), alpha) for _ in range(k)}
            base = word(rng.randint(2, 4), alpha)
            for i in range(len(base) + 1, 0, -1):  # make sure a real chain exists
                ws.add(base[:i])
            out.append(sorted(ws, key=lambda x: (rng.random())))
        return out

    def c_divisible():
        out = [[1, 2, 3], [1, 2, 4, 8], [5]]
        for n in [4, 6, 8, 10, 12, 14, 16]:
            out.append(rng.sample(range(1, 61), n))
        return out

    def c_partition_sum():
        out = [([1, 15, 7, 9, 2, 5, 10], 3), ([1, 4, 1, 5, 7, 3, 6, 1, 9, 9, 3], 4), ([1], 1)]
        for n in [2, 4, 7, 12, 20, 40, 80]:
            out.append((arr(n, 0, 50), rng.randint(1, min(n, 8))))
        return out

    def c_squares():
        out = [[[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]], [[1, 0, 1], [1, 1, 0], [1, 1, 0]], [[1]]]
        for r, c, p in [(2, 3, 0.7), (4, 4, 0.6), (5, 7, 0.8), (7, 5, 0.5), (9, 9, 0.85), (12, 10, 0.75), (15, 15, 0.9)]:
            out.append([[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)])
        return out

    def c_bool():
        out = ["T|T&F^T", "T^F|F", "T", "F"]
        for k in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]:
            e = rng.choice("TF")
            for _ in range(k - 1):
                e += rng.choice("&|^") + rng.choice("TF")
            out.append(e)
        return out

    def c_word_break2():
        out = [("catsanddog", ["cat", "cats", "and", "sand", "dog"]), ("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"]), ("catsandog", ["cats", "dog", "sand", "and", "cat"])]
        for n in [3, 5, 7, 9, 11, 12, 13]:
            s = word(n, "ab")
            words = {word(rng.randint(1, 4), "ab") for _ in range(rng.randint(3, 8))} | {"a"}
            while len(word_break_all(s, list(words))) > 150:
                words.discard(max(words, key=len))
                words.add("ab" * rng.randint(1, 2))
                if len(words) > 12:
                    break
            out.append((s, sorted(words)))
        return out

    def c_stones():
        out = [[[0, 0], [0, 1], [1, 0], [1, 2], [2, 1], [2, 2]], [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]], [[0, 0]]]
        for n, side in [(2, 3), (5, 4), (8, 5), (12, 7), (20, 8), (30, 12)]:
            cells = rng.sample([(r, c) for r in range(side) for c in range(side)], min(n, side * side))
            out.append([list(x) for x in cells])
        return out

    def c_island_grid(p_list=None):
        out = []
        for r, c, p in [(1, 1, 0.5), (2, 3, 0.6), (3, 3, 0.5), (4, 5, 0.5), (5, 5, 0.6), (6, 7, 0.5), (7, 7, 0.45), (8, 8, 0.6), (10, 9, 0.5)]:
            out.append([[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)])
        return out

    def c_large_island():
        return [[[1, 0], [0, 1]], [[1, 1], [1, 1]], [[0, 0], [0, 0]]] + c_island_grid()

    def c_distinct():
        return [[[1, 1, 0, 1, 1], [1, 0, 0, 0, 0], [0, 0, 0, 0, 1], [1, 1, 0, 1, 1]], [[1]]] + c_island_grid()

    def c_flood():
        out = [([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2), ([[0, 0, 0], [0, 0, 0]], 0, 0, 0)]
        for r, c in [(1, 1), (2, 3), (3, 3), (5, 5), (7, 6), (9, 9)]:
            g = [[rng.randint(0, 2) for _ in range(c)] for _ in range(r)]
            out.append((g, rng.randrange(r), rng.randrange(c), rng.randint(0, 3)))
        return out

    def c_ways():
        out = [(7, [[0, 6, 7], [0, 1, 2], [1, 2, 3], [1, 3, 3], [6, 3, 3], [3, 5, 1], [6, 5, 1], [2, 5, 1], [0, 4, 5], [4, 6, 2]]), (2, [[1, 0, 10]])]
        for n in [3, 4, 6, 9, 14, 20, 30]:
            have = set()
            roads = []
            order = list(range(n))
            rng.shuffle(order)
            for i in range(1, n):  # a spanning tree keeps the graph connected
                a, b = order[i], order[rng.randrange(i)]
                have.add((min(a, b), max(a, b)))
                roads.append([a, b, rng.randint(1, 2)])
            for _ in range(rng.randint(n, 3 * n)):
                a, b = rng.sample(range(n), 2)
                if (min(a, b), max(a, b)) not in have:
                    have.add((min(a, b), max(a, b)))
                    roads.append([a, b, rng.randint(1, 2)])
            out.append((n, roads))
        for r, c in [(3, 3), (4, 5), (5, 5)]:  # grid graphs: many equally short routes
            roads = []
            for i in range(r):
                for j in range(c):
                    if j + 1 < c:
                        roads.append([i * c + j, i * c + j + 1, 1])
                    if i + 1 < r:
                        roads.append([i * c + j, (i + 1) * c + j, 1])
            rng.shuffle(roads)
            out.append((r * c, roads))
        return out

    def c_mult():
        out = [([2, 5, 7], 3, 30), ([3, 4, 65], 7, 66175), ([2], 5, 5), ([2, 4], 1, 3)]
        for k in [1, 2, 3, 4, 5, 6, 3, 4]:
            a = arr(k, 2, 50)
            s0 = rng.randint(1, 99999)
            e = s0
            for _ in range(rng.randint(1, 6)):
                e = e * rng.choice(a) % 100000
            out.append((a, s0, e))
        out.append(([2, 4, 8], 3, 5))  # unreachable on purpose
        out.append(([10, 20], 7, 99999))
        return out

    def c_snakes():
        out = [[[-1, -1], [-1, 3]], [[-1, 1, 2, -1], [2, 13, 15, -1], [-1, 10, -1, -1], [-1, 6, 2, 8]]]
        for n in [2, 3, 4, 5, 6, 7]:
            b = [[-1] * n for _ in range(n)]
            cells = [(r, c) for r in range(n) for c in range(n)]
            for r, c in rng.sample(cells, rng.randint(0, max(1, n * n // 4))):
                b[r][c] = rng.randint(2, n * n - 1) if (r, c) != (n - 1, 0) else -1
            out.append(b)
        return out

    def c_binsub():
        out = [([1, 0, 1, 0, 1], 2), ([0, 0, 0, 0, 0], 0), ([1], 1)]
        for n in [4, 7, 12, 20, 40, 80]:
            a = [rng.choice([0, 1]) for _ in range(n)]
            out.append((a, rng.randint(0, max(1, sum(a) // 2 + 1))))
        return out

    def c_rank():
        out = [[40, 10, 20, 30], [100, 100, 100], [37, 12, 28, 9, 100, 56, 80, 5, 12], [7]]
        for n in [5, 10, 25, 60, 120]:
            out.append(arr(n, -30, 30))
        return out

    def c_single3():
        out = [[1, 2, 1, 3, 2, 5], [-1, 0], [7, 7, 8, 9]]
        for k in [2, 3, 5, 8, 15, 30]:
            vals = rng.sample(range(-100, 101), k + 1)
            a = vals[:2] + [v for v in vals[2:] for _ in range(2)]
            rng.shuffle(a)
            out.append(a)
        return out

    def c_paren():
        out = ["()", "(*)", "(*))", ")(", "*", "(((*)"]
        for n in [4, 6, 9, 12, 16, 22, 30]:
            s = "".join(rng.choice("()*") for _ in range(n))
            out.append(s)
            t = "".join(rng.choice("(*") if i < n // 2 else rng.choice(")*") for i in range(n))
            out.append(t)
        return out

    def c_shortp():
        out = ["aacecaaa", "abcd", "a", "aba"]
        for n in [2, 3, 5, 8, 12, 20, 40]:
            out.append(word(n, "ab"))
            half = word(n // 2 + 1, "abc")
            out.append(half + word(rng.randint(0, 3), "abc") + half[::-1][1:])
        return out

    def c_maxxor():
        out = [([0, 1, 2, 3, 4], [[3, 1], [1, 3], [5, 6]]), ([5, 2, 4, 6, 6, 3], [[12, 4], [8, 1], [6, 3]])]
        for n, q in [(1, 2), (3, 4), (6, 6), (12, 10), (25, 15), (60, 25)]:
            nums = arr(n, 0, 200)
            out.append((nums, [[rng.randint(0, 255), rng.randint(0, 220)] for _ in range(q)]))
        return out

    GRID_IN = "Line 1: `rows`.\nNext `rows` lines: the cells of that row separated by spaces."
    ARR = "Line 1: `n`.\nLine 2: `n` space-separated integers."

    return [
        mk("triangle", "Triangle", "MEDIUM", ["dynamic-programming"], [("triangle", "int[][]")], "int", triangle_min, c_triangle(),
           "A triangle of numbers has `i + 1` numbers in row `i`. Start at the top and move down; from position `j` in a row you may step to position `j` or `j + 1` in the next row. "
           "Return the smallest possible sum of the numbers on the way to the bottom.",
           "Line 1: `n`, the number of rows.\nNext `n` lines: row `i` has `i + 1` integers.", "The minimum path sum.", ["`1 <= n <= 30`", "`-20 <= value <= 50`"]),
        mk("cherry-pickup-ii", "Cherry Pickup II", "HARD", ["dynamic-programming", "matrix"], [("grid", "int[][]")], "int", cherry2, c_cherry(),
           "Two robots collect cherries from a grid. Robot 1 starts at the top-left cell and robot 2 at the top-right cell. Each step both robots move down one row and may also shift one column "
           "left, stay or shift one column right (they must stay inside the grid). They pick up the cherries of every cell they stand on, and a cell shared by both robots is counted once. "
           "Return the maximum number of cherries they can collect by the time they reach the last row.",
           GRID_IN, "The maximum number of cherries.", ["`1 <= rows <= 14`", "`2 <= cols <= 9`", "`0 <= cell <= 9`"]),
        mk("minimum-subset-sum-difference", "Minimum Subset Sum Difference", "MEDIUM", ["dynamic-programming"], [("nums", "int[]")], "int", min_subset_diff, c_subset_diff(),
           "Split the numbers into two groups (every number goes to exactly one group) so that the absolute difference between the two group sums is as small as possible. Return that difference.",
           ARR, "The minimum absolute difference.", ["`1 <= n <= 20`", "`1 <= nums[i] <= 30`"]),
        mk("count-partitions-with-given-difference", "Count Partitions With Given Difference", "MEDIUM", ["dynamic-programming"], [("nums", "int[]"), ("d", "int")], "int", count_partitions, c_partitions(),
           "Count the ways to split the numbers into two groups `S1` and `S2` (by position, so equal values at different positions count separately) with `sum(S1) - sum(S2) = d`. "
           "Zeros may go to either group.", "Line 1: `n`.\nLine 2: `n` integers.\nLine 3: `d`.", "The number of ways.",
           ["`1 <= n <= 15`", "`0 <= nums[i] <= 9`", "`0 <= d <= 135`"]),
        mk("shortest-common-supersequence", "Shortest Common Supersequence (Length)", "HARD", ["dynamic-programming", "string"], [("s1", "str"), ("s2", "str")], "int", scs_len, c_two_strings(),
           "A common supersequence of two strings contains both of them as subsequences. Return the length of the shortest one.",
           "Line 1: `s1`.\nLine 2: `s2`.", "The length of the shortest common supersequence.", ["`1 <= length <= 40`", "Lowercase letters `a`-`c`"]),
        mk("minimum-number-of-deletions-and-insertions", "Minimum Insertions and Deletions to Convert String", "MEDIUM", ["dynamic-programming", "string"], [("s", "str"), ("t", "str")], "int", ins_del,
           c_two_strings(), "Return the minimum number of single-character insertions and deletions needed to turn string `s` into string `t`.",
           "Line 1: `s`.\nLine 2: `t`.", "The minimum number of operations.", ["`1 <= length <= 40`", "Lowercase letters `a`-`c`"]),
        mk("longest-string-chain", "Longest String Chain", "MEDIUM", ["dynamic-programming", "string", "sorting"], [("words", "strs")], "int", string_chain, c_chain(),
           "Word `a` is a predecessor of word `b` when inserting exactly one letter anywhere into `a` gives `b`. A chain is a sequence of words where each word is a predecessor of the next. "
           "Return the length of the longest chain you can build from the given words.",
           "Line 1: `k`, the number of words.\nNext `k` lines: one word each.", "The length of the longest chain.", ["`1 <= k <= 40`", "`1 <= length <= 16`", "Lowercase letters"]),
        mk("largest-divisible-subset", "Largest Divisible Subset (Size)", "MEDIUM", ["dynamic-programming", "sorting"], [("nums", "int[]")], "int", divisible_subset_size, c_divisible(),
           "A subset is *divisible* when for every two of its numbers one divides the other. Return the size of the largest divisible subset of the distinct positive integers.",
           ARR, "The size of the largest divisible subset.", ["`1 <= n <= 16`", "`1 <= nums[i] <= 60`, all different"]),
        mk("partition-array-for-maximum-sum", "Partition Array for Maximum Sum", "MEDIUM", ["dynamic-programming", "array"], [("arr", "int[]"), ("k", "int")], "int", partition_max_sum, c_partition_sum(),
           "Split the array into contiguous parts, each at most `k` long. Every element of a part is then replaced by the maximum of that part. Return the largest possible sum of the array afterwards.",
           "Line 1: `n`.\nLine 2: `n` integers.\nLine 3: `k`.", "The maximum sum.", ["`1 <= n <= 80`", "`0 <= arr[i] <= 50`", "`1 <= k <= n`"]),
        mk("count-square-submatrices-with-all-ones", "Count Square Submatrices with All Ones", "MEDIUM", ["dynamic-programming", "matrix"], [("matrix", "int[][]")], "int", square_submatrices,
           c_squares(), "Return how many square submatrices of the binary matrix contain only `1`s (squares of every size, at every position).",
           GRID_IN, "The number of all-ones squares.", ["`1 <= rows, cols <= 15`", "Cells are `0` or `1`"]),
        mk("boolean-parenthesization", "Boolean Parenthesization", "HARD", ["dynamic-programming", "string"], [("expr", "str")], "int", bool_ways, c_bool(),
           "An expression alternates the operands `T` (true) and `F` (false) with the operators `&`, `|` and `^` (and, or, xor). Count the ways to fully parenthesise it so that it evaluates to `T`. "
           "Return the count modulo `1000000007`.", "A single line: the expression, for example `T|T&F^T`.", "The number of ways modulo `1000000007`.", ["`1 <= operands <= 11`"]),
        mk("word-break-ii", "Word Break II", "HARD", ["dynamic-programming", "backtracking", "string"], [("s", "str"), ("wordDict", "strs")], "strs", word_break_all, c_word_break2(),
           "Insert spaces into `s` to build sentences in which every word is in `wordDict` (words may be reused). Return all such sentences. If there are none, return nothing.",
           "Line 1: `s`.\nLine 2: `k`, the number of dictionary words.\nNext `k` lines: one word each.", "One sentence per line, in any order (a judge sorts them).",
           ["`1 <= length(s) <= 20`", "At most 150 sentences"]),
        mk("most-stones-removed-with-same-row-or-column", "Most Stones Removed with Same Row or Column", "MEDIUM", ["graph", "union-find"], [("stones", "int[][]")], "int", stones_removed, c_stones(),
           "Stones sit at distinct grid points. A stone can be removed if another stone is still in its row or in its column. Return the largest number of stones that can be removed.",
           "Line 1: `n`.\nNext `n` lines: `row col`.", "The maximum number of stones removed.", ["`1 <= n <= 30`", "All points are different"]),
        mk("making-a-large-island", "Making A Large Island", "HARD", ["graph", "matrix", "union-find"], [("grid", "int[][]")], "int", large_island, c_large_island(),
           "In a binary grid you may change at most one `0` into `1`. An island is a group of `1`s joined up, down, left or right. Return the size of the largest island you can make.",
           GRID_IN, "The largest island size.", ["`1 <= rows, cols <= 10`", "Cells are `0` or `1`"]),
        mk("flood-fill", "Flood Fill", "EASY", ["graph", "matrix", "dfs"], [("image", "int[][]"), ("sr", "int"), ("sc", "int"), ("color", "int")], "int[][]", flood, c_flood(),
           "Starting at pixel `(sr, sc)`, recolour it and every pixel joined to it up, down, left or right that has the same original colour, using `color`. Return the changed image.",
           "Line 1: `rows`.\nNext `rows` lines: the pixels of each row.\nThen three lines: `sr`, `sc` and `color`.", "The image, one row per line.",
           ["`1 <= rows, cols <= 10`", "`0 <= pixel, color <= 3`"]),
        mk("number-of-distinct-islands", "Number of Distinct Islands", "MEDIUM", ["graph", "matrix", "dfs", "hash-table"], [("grid", "int[][]")], "int", distinct_islands, c_distinct(),
           "Count the islands of `1`s (joined up, down, left or right) that have different shapes. Two islands have the same shape if one can be moved onto the other by sliding it (no rotating or flipping).",
           GRID_IN, "The number of distinct island shapes.", ["`1 <= rows, cols <= 10`", "Cells are `0` or `1`"]),
        mk("number-of-ways-to-arrive-at-destination", "Number of Ways to Arrive at Destination", "MEDIUM", ["graph", "shortest-path", "dynamic-programming"], [("n", "int"), ("roads", "int[][]")], "int",
           ways_to_arrive, c_ways(),
           "A city has `n` intersections (`0` to `n - 1`) and two-way roads `u v time`. Return how many different paths take the minimum possible time from intersection `0` to intersection `n - 1`, "
           "modulo `1000000007`.", "Line 1: `n`.\nLine 2: `m`.\nNext `m` lines: `u v time`.", "The number of shortest paths modulo `1000000007`.",
           ["`2 <= n <= 30`", "`1 <= time <= 2`", "The graph is connected, with no repeated roads"]),
        mk("minimum-multiplications-to-reach-end", "Minimum Multiplications to Reach End", "MEDIUM", ["graph", "bfs"], [("arr", "int[]"), ("start", "int"), ("end", "int")], "int", min_multiplications,
           c_mult(),
           "Start with the number `start`. In one step multiply the current number by any element of `arr` and keep only the remainder modulo `100000`. "
           "Return the minimum number of steps needed to reach `end`, or `-1` if it cannot be reached.",
           "Line 1: `k`.\nLine 2: `k` integers.\nLine 3: `start`.\nLine 4: `end`.", "The minimum number of steps, or `-1`.", ["`1 <= k <= 6`", "`2 <= arr[i] <= 50`", "`1 <= start, end < 100000`"]),
        mk("snakes-and-ladders", "Snakes and Ladders", "MEDIUM", ["graph", "bfs", "matrix"], [("board", "int[][]")], "int", snakes, c_snakes(),
           "An `n x n` board is numbered `1` to `n * n` in a zig-zag, starting at the bottom-left and going right, then left on the next row up, and so on. A cell holding `-1` is plain; otherwise "
           "it holds the square you jump to. You start on square `1`; each turn you roll a die and move `1` to `6` squares forward (never past the last square), then follow a snake or ladder "
           "if you land on one (only one jump per turn). Return the minimum number of turns to reach square `n * n`, or `-1`.",
           GRID_IN, "The minimum number of turns, or `-1`.", ["`2 <= n <= 7`", "`2 <= jump <= n * n`", "The first square has no snake or ladder"]),
        mk("binary-subarrays-with-sum", "Binary Subarrays With Sum", "MEDIUM", ["array", "sliding-window", "hash-table"], [("nums", "int[]"), ("goal", "int")], "int", binary_subarrays, c_binsub(),
           "Given a binary array and an integer `goal`, return the number of non-empty subarrays whose sum equals `goal`.",
           "Line 1: `n`.\nLine 2: `n` values (`0` or `1`).\nLine 3: `goal`.", "The number of subarrays.", ["`1 <= n <= 80`", "`0 <= goal <= n`"]),
        mk("rank-transform-of-an-array", "Rank Transform of an Array", "EASY", ["array", "sorting", "hash-table"], [("arr", "int[]")], "int[]", rank_transform, c_rank(),
           "Replace every element by its rank: the smallest value gets rank `1`, equal values share a rank, and each rank is as small as possible (no gaps).",
           ARR, "The ranks, space separated.", ["`1 <= n <= 120`", "`-30 <= arr[i] <= 30`"]),
        mk("single-number-iii", "Single Number III", "MEDIUM", ["bit-manipulation", "array"], [("nums", "int[]")], "int[]", single_number_iii, c_single3(),
           "In an array exactly two values appear once and every other value appears exactly twice. Return the two single values in ascending order. Aim for linear time and constant extra space.",
           ARR, "The two values, ascending, separated by a space.", ["`2 <= n <= 62`", "`-100 <= nums[i] <= 100`"]),
        mk("valid-parenthesis-string", "Valid Parenthesis String", "MEDIUM", ["string", "greedy", "dynamic-programming"], [("s", "str")], "bool", valid_paren_string, c_paren(),
           "A string holds `(`, `)` and `*`, where `*` can stand for `(`, `)` or nothing. Return `true` if the string can be made a valid parentheses sequence.",
           "A single line: the string.", "`true` or `false`.", ["`1 <= length <= 30`"]),
        mk("shortest-palindrome", "Shortest Palindrome", "HARD", ["string", "kmp"], [("s", "str")], "str", shortest_palindrome, c_shortp(),
           "You may add characters only at the **front** of `s`. Return the shortest palindrome you can make this way.",
           "A single line: the string `s`.", "The shortest palindrome.", ["`1 <= length <= 40`", "Lowercase letters"]),
        mk("maximum-xor-with-an-element-from-array", "Maximum XOR With an Element From Array", "HARD", ["bit-manipulation", "trie", "array"], [("nums", "int[]"), ("queries", "int[][]")], "int[]",
           max_xor_queries, c_maxxor(),
           "For each query `[x, m]` find the largest value of `x XOR y` over all `y` in `nums` with `y <= m`, or `-1` when no element is at most `m`.",
           "Line 1: `n`.\nLine 2: `n` integers.\nLine 3: `q`.\nNext `q` lines: `x m`.", "`q` integers, one answer per query, space separated.",
           ["`1 <= n <= 60`", "`1 <= q <= 25`", "`0 <= nums[i], x, m <= 255`"]),
    ]
