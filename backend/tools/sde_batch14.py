"""Striver A2Z batch 14: sheet problems that were still missing (recursion, strings, stacks, heaps, greedy, bits, maths, graphs, DP).

Expected outputs come from plain brute force or direct simulation, independent of the optimal C++ in answers/a2z-16-batch14.txt.
"""
import itertools
from collections import deque
from fractions import Fraction


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    word = lambda n, a="abc": "".join(rng.choice(a) for _ in range(n))
    ARR = "Line 1: `n`.\nLine 2: `n` space-separated integers."

    # ---------------------------------------------------------------- references
    def fib(n):
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        return a

    def freq_sort(s):
        return "".join(c * s.count(c) for c in sorted(set(s), key=lambda c: (-s.count(c), c)))

    def good_numbers(n):
        res = 1
        for i in range(n):
            res = res * (5 if i % 2 == 0 else 4) % 1000000007
        return res

    def add_operators(num, target):
        out = []
        for ops in itertools.product(["", "+", "-", "*"], repeat=len(num) - 1):
            expr = num[0] + "".join(o + d for o, d in zip(ops, num[1:]))
            parts = expr.replace("+", " ").replace("-", " ").replace("*", " ").split()
            if any(len(p) > 1 and p[0] == "0" for p in parts):
                continue
            if eval(expr) == target:
                out.append(expr)
        return out

    def random_tree(depth):
        if depth == 0 or rng.random() < 0.25:
            return rng.choice("abcdefg")
        return (rng.choice("+-*/^"), random_tree(depth - 1), random_tree(depth - 1))

    prefix_of = lambda t: t if isinstance(t, str) else t[0] + prefix_of(t[1]) + prefix_of(t[2])
    infix_full = lambda t: t if isinstance(t, str) else "(" + infix_full(t[1]) + t[0] + infix_full(t[2]) + ")"

    def prefix_to_infix(s):
        def read(i):
            if s[i].isalpha():
                return s[i], i + 1
            left, j = read(i + 1)
            right, k = read(j)
            return "(" + left + s[i] + right + ")", k
        return read(0)[0]

    def infix_to_prefix(s):
        prec = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}

        def split(e):
            depth, best = 0, None
            for i, c in enumerate(e):
                depth += (c == "(") - (c == ")")
                if depth == 0 and c in prec:
                    # the operator applied last: lowest precedence; rightmost if left-associative, leftmost for ^
                    if best is None or prec[c] < prec[e[best]] or (prec[c] == prec[e[best]] and c != "^"):
                        best = i
            if best is not None:
                return e[best] + split(e[:best]) + split(e[best + 1:])
            return split(e[1:-1]) if e[0] == "(" else e
        return split(s)

    def minimal_infix(t, parent=0, right=False):
        if isinstance(t, str):
            return t
        p = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}[t[0]]
        s = minimal_infix(t[1], p, False) + t[0] + minimal_infix(t[2], p, True)
        need = p < parent or (p == parent and (right != (p == 3)))
        return "(" + s + ")" if need or rng.random() < 0.1 else s

    def nges(nums, indices):
        return [sum(v > nums[i] for v in nums[i + 1:]) for i in indices]

    def is_min_heap(nums):
        return all(nums[(i - 1) // 2] <= nums[i] for i in range(1, len(nums)))

    def stream_kth(k, nums, adds):
        seen, out = list(nums), []
        for v in adds:
            seen.append(v)
            out.append(sorted(seen, reverse=True)[k - 1])
        return out

    def sjf(jobs):
        order = sorted(jobs)
        return sum(sum(order[:i]) for i in range(len(order))) // len(order)

    def lru_faults(pages, capacity):
        faults = 0
        for i, p in enumerate(pages):
            recent = []
            for q in reversed(pages[:i]):
                if q not in recent:
                    recent.append(q)
            faults += p not in recent[:capacity]
        return faults

    def alien(words):
        letters = sorted(set("".join(words)))
        for perm in itertools.permutations(letters):
            rank = {c: i for i, c in enumerate(perm)}
            keys = [[rank[c] for c in w] for w in words]
            if all(a <= b for a, b in zip(keys, keys[1:])):
                return "".join(perm)
        return "-1"

    def dag_paths(n, edges):
        inf = 10 ** 12
        d = [inf] * n
        d[0] = 0
        for _ in range(n):
            for u, v, w in edges:
                if d[u] + w < d[v]:
                    d[v] = d[u] + w
        return [x if x < inf else -1 for x in d]

    def ladders(begin, end, words):
        pool = set(words) - {begin}
        near = lambda a, b: sum(x != y for x, y in zip(a, b)) == 1
        paths = [[begin]]
        while paths:
            done = [" ".join(p) for p in paths if p[-1] == end]
            if done:
                return done
            grown = [p + [w] for p in paths for w in pool if near(p[-1], w) and w not in p]
            used = {p[-1] for p in grown}
            paths = grown
            pool -= used
        return []

    def islands2(m, n, positions):
        land, out = set(), []
        for r, c in positions:
            land.add((r, c))
            seen, count = set(), 0
            for cell in land:
                if cell in seen:
                    continue
                count += 1
                stack = [cell]
                seen.add(cell)
                while stack:
                    x, y = stack.pop()
                    for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if nb in land and nb not in seen:
                            seen.add(nb)
                            stack.append(nb)
            out.append(count)
        return out

    def pal_subseq(s):
        total = 0
        for mask in range(1, 1 << len(s)):
            t = [s[i] for i in range(len(s)) if mask >> i & 1]
            total += t == t[::-1]
        return total % 1000000007

    def happy_prefix(s):
        for k in range(len(s) - 1, 0, -1):
            if s[:k] == s[-k:]:
                return s[:k]
        return ""

    def repeated_match(a, b):
        for times in range(1, len(b) // len(a) + 3):
            if b in a * times:
                return times
        return -1

    def reversals(s):
        if len(s) % 2:
            return -1
        # cheapest way to reach a balanced string: try every balance count position by position
        best = {0: 0}
        for c in s:
            nxt = {}
            for bal, cost in best.items():
                for ch, step in (("{", 1), ("}", -1)):
                    b = bal + step
                    if b >= 0:
                        value = cost + (ch != c)
                        nxt[b] = min(value, nxt.get(b, 10 ** 9))
            best = nxt
        return best[0]

    def unique_tree(a, b):
        return a != b and 2 in (a, b)

    def reverse_stack(stack):
        return stack[::-1]

    def prime_factors(n):
        return [p for p in range(2, n + 1) if n % p == 0 and all(p % q for q in range(2, int(p ** 0.5) + 1))]

    def bit_set(n, i):
        text = bin(n)[2:][::-1]
        return i < len(text) and text[i] == "1"

    def set_unset(n):
        text = list(bin(n)[2:][::-1])
        if "0" not in text:
            return n
        text[text.index("0")] = "1"
        return int("".join(reversed(text)), 2)

    def primes_in_ranges(queries):
        prime = lambda v: v > 1 and all(v % q for q in range(2, int(v ** 0.5) + 1))
        return [sum(prime(v) for v in range(lo, hi + 1)) for lo, hi in queries]

    def sorted_pairs(head, target):
        return [[a, b] for a, b in itertools.combinations(head, 2) if a + b == target]

    def tree_values(level):
        return [v for v in level if v is not None]

    def merge_bsts(root1, root2):
        return sorted(tree_values(root1) + tree_values(root2))

    def gas(stations, k):
        gaps = [b - a for a, b in zip(stations, stations[1:])]
        options = sorted({Fraction(g, j) for g in gaps for j in range(1, k + 2)})
        need = lambda d: sum(-((-g) // d) - 1 for g in gaps)
        lo, hi = 0, len(options) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if need(options[mid]) <= k:
                hi = mid
            else:
                lo = mid + 1
        return float(options[lo])

    # ---------------------------------------------------------------- cases
    def bst_level(values):
        root = None
        for v in values:
            if root is None:
                root = [v, None, None]
                continue
            cur = root
            while True:
                side = 1 if v < cur[0] else 2
                if cur[side] is None:
                    cur[side] = [v, None, None]
                    break
                cur = cur[side]
        out, queue = [], deque([root])
        while queue:
            node = queue.popleft()
            out.append(None if node is None else node[0])
            if node is not None:
                queue.extend(node[1:])
        while out and out[-1] is None:
            out.pop()
        return out

    trees = [random_tree(d) for d in (1, 2, 2, 3, 3, 4, 4, 5, 5, 6)]
    c_pre_in = ["a", "+ab", "*+ab-cd"] + [prefix_of(t) for t in trees]
    c_in_pre = ["a", "a+b", "(a+b)*c", "a^b^c", "a-b-c", "a+b*(c^d-e)", "((a))"] + [minimal_infix(t) for t in trees]
    c_add = [("123", 6), ("232", 8), ("105", 5), ("00", 0), ("3456237490", 9191)]
    c_add = c_add[:4] + [("12", 3), ("999", 81), ("1000", 1)] + [(word(n, "0123456789"), rng.randint(-20, 60)) for n in (4, 5, 6, 7, 8)]
    c_nge = [([3, 4, 2, 7, 5, 8, 10, 6], [0, 5]), ([1, 2, 3], [0, 1, 2]), ([5], [0])]
    for n in (4, 8, 15, 30, 60, 120):
        nums = arr(n, 1, 20)
        c_nge.append((nums, rng.sample(range(n), min(n, 5))))
    heapish = lambda n: sorted(arr(n, 0, 100))
    c_heap = [[1, 2, 3], [3, 2, 1], [5], [1, 3, 2, 4, 5], [2, 2, 2]] + [heapish(n) for n in (7, 20, 50)] + [arr(n, 0, 9) for n in (4, 10, 30)] + [heapish(15)[:-1] + [-1]]
    c_stream = [(3, [4, 5, 8, 2], [3, 5, 10, 9, 4]), (1, [0], [-1, 1, -2, -4, 3]), (2, [5, 5], [5, 6, 6])]
    c_stream += [(k, arr(n, -50, 50), arr(m, -50, 50)) for k, n, m in ((1, 3, 6), (3, 5, 8), (5, 10, 20), (10, 30, 50))]
    c_sjf = [[4, 3, 7, 1, 2], [1, 2, 3, 4], [7], [5, 5, 5]] + [arr(n, 1, 100) for n in (2, 6, 20, 60, 200)]
    c_lru = [([1, 2, 1, 4, 2, 3, 5], 3), ([5, 0, 1, 3, 2, 4, 1, 0, 5], 4), ([1, 1, 1], 1), ([1, 2, 3, 1, 2, 3], 2)]
    c_lru += [(arr(n, 0, v), cap) for n, v, cap in ((10, 4, 2), (30, 6, 3), (60, 10, 5), (120, 8, 8), (200, 20, 7))]
    c_alien = [["baa", "abcd", "abca", "cab", "cad"], ["caa", "aaa", "aab"], ["z", "x", "z"], ["abc", "ab"], ["a"], ["wrt", "wrf", "er", "ett", "rftt"]]
    for size, count in ((3, 5), (4, 8), (5, 10), (6, 14), (7, 20)):
        letters = "abcdefg"[:size]
        order = rng.sample(letters, size)
        words = sorted({word(rng.randint(1, 4), letters) for _ in range(count)}, key=lambda w: [order.index(c) for c in w])
        c_alien.append(words)
    c_dag = [(4, [[0, 1, 2], [0, 2, 1], [2, 1, 3]]), (6, [[0, 1, 2], [0, 4, 1], [4, 5, 4], [4, 2, 2], [1, 2, 3], [2, 3, 6], [5, 3, 1]]), (3, [[1, 2, 5]])]
    for n, m in ((5, 7), (8, 14), (12, 25), (20, 50), (30, 90)):
        order = [0] + rng.sample(range(1, n), n - 1)
        pairs = rng.sample(list(itertools.combinations(range(n), 2)), min(m, n * (n - 1) // 2))
        c_dag.append((n, [[order[i], order[j], rng.randint(1, 20)] for i, j in pairs]))
    c_ladder = [("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), ("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), ("a", "c", ["a", "b", "c"]),
                ("red", "tax", ["ted", "tex", "red", "tax", "tad", "den", "rex", "pee"])]
    for n, count in ((2, 6), (3, 12), (3, 20), (4, 40)):
        words = sorted({word(n, "abc") for _ in range(count)})
        c_ladder.append((word(n, "abc"), rng.choice(words), words))
    c_isl = [(3, 3, [[0, 0], [0, 1], [1, 2], [2, 1]]), (1, 1, [[0, 0]]), (3, 3, [[0, 0], [0, 0], [1, 1], [0, 1]])]
    c_isl += [(m, n, [[rng.randrange(m), rng.randrange(n)] for _ in range(k)]) for m, n, k in ((2, 4, 6), (4, 4, 12), (5, 6, 25), (8, 8, 50), (10, 10, 90))]
    c_pal = ["aab", "abcd", "aaaa", "a", "abba"] + [word(n, "ab") for n in (6, 10, 13)] + [word(n, "abcd") for n in (8, 12, 15)]
    c_happy = ["level", "ababab", "a", "aaaaa", "abcab", "abcdef", "leetcodeleet"] + [word(n, "ab") for n in (8, 15, 40, 100)]
    c_rep = [("abcd", "cdabcdab"), ("a", "aa"), ("a", "a"), ("abc", "wxyz"), ("aaaaaaaaac", "aaac"), ("abc", "cabcabca"), ("ab", "ba")]
    for n, extra in ((2, 5), (3, 9), (5, 17), (8, 30)):
        a = word(n, "ab")
        start = rng.randrange(n)
        c_rep.append((a, (a * 20)[start:start + extra]))
        c_rep.append((a, word(extra, "ab")))
    c_rev = ["}{{}}{{{", "{{}{{{}{{}}{{", "{}", "}{", "{{{{", "}}}}}}", "{"] + [word(n, "{}") for n in (4, 6, 10, 21, 40, 100)]
    c_unique = [(a, b) for a in (1, 2, 3) for b in (1, 2, 3)]
    c_stack = [[1, 2, 3, 4], [7], [5, 5, 1]] + [arr(n, -100, 100) for n in (2, 6, 20, 100, 500)]
    c_primes = [12, 2, 97, 100, 1, 360, 1024, 9973, 30030, 99991, 65536, 510510]
    c_bit = [(5, 0), (5, 1), (5, 2), (0, 0), (8, 3), (1, 30), (2147483647, 30), (1073741824, 30), (1024, 9), (1023, 10)]
    c_unset = [10, 7, 0, 1, 2, 8, 12, 511, 512, 1000000, 6, 21]
    c_range = [[[1, 10], [11, 20]], [[2, 2]], [[1, 1]], [[0, 100], [90, 97], [100, 200]]]
    c_range += [[sorted(arr(2, 1, top)) for _ in range(k)] for top, k in ((50, 3), (500, 5), (3000, 8), (10000, 5))]

    def sorted_distinct(n, hi):
        return sorted(rng.sample(range(1, hi), n))

    c_pairs = [([1, 2, 4, 5, 6, 8, 9], 7), ([1, 5, 6], 6), ([2, 4], 100), ([1, 2, 3, 4, 5], 6)]
    c_pairs += [(sorted_distinct(n, 3 * n), rng.randint(n, 4 * n)) for n in (3, 8, 15, 30, 60)]
    c_merge = [([2, 1, 4], [1, 0, 3]), ([1, None, 8], [8, 1]), ([5], [3])]
    c_merge += [(bst_level(arr(a, -50, 50)), bst_level(arr(b, -50, 50))) for a, b in ((3, 4), (7, 2), (12, 12), (30, 25), (60, 80))]
    c_gas = [([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 9), ([1, 13, 17, 23], 5), ([0, 10], 1), ([0, 10], 3), ([1, 7], 1)]
    c_gas += [(sorted_distinct(n, 1000), k) for n, k in ((3, 4), (6, 10), (10, 7), (20, 30), (30, 100))]

    I = lambda name: (name, "int")
    A = lambda name: (name, "int[]")
    S = lambda name: (name, "str")

    def p(slug, title, diff, tags, params, ret, ref, cases, summary, inp, outp, cons):
        return mk(slug, title, diff, tags, params, ret, ref, cases, summary, inp, outp, cons)

    return [
        p("fibonacci-number", "Fibonacci Number", "EASY", ["math", "recursion"], [I("n")], "int", fib, [2, 3, 4, 0, 1, 5, 10, 15, 20, 25, 30],
          "`F(0) = 0`, `F(1) = 1` and `F(n) = F(n-1) + F(n-2)`. Return `F(n)`.", "A single integer `n`.", "`F(n)`.", ["`0 <= n <= 30`"]),
        p("sort-characters-by-frequency", "Sort Characters By Frequency", "MEDIUM", ["string", "hash-table", "sorting"], [S("s")], "str", freq_sort,
          ["tree", "cccaaa", "Aabb", "a", "2a554442f544asfas"] + [word(n, "abcAB12") for n in (6, 12, 30, 100, 300)],
          "Reorder `s` so that characters appearing more often come first, with equal characters together. When two characters appear equally often, the one with the smaller character code comes first.",
          "A single line containing `s`.", "The reordered string.", ["`1 <= s.length <= 5 * 10^5`", "Letters and digits"]),
        p("count-good-numbers", "Count Good Numbers", "MEDIUM", ["math", "recursion"], [I("n")], "int", good_numbers,
          [1, 4, 50, 2, 3, 7, 100, 999, 10000, 65537, 99999, 100000],
          "A digit string is *good* if every even index holds an even digit and every odd index holds a prime digit (2, 3, 5 or 7). Return how many good strings of length `n` exist, modulo `1000000007`.",
          "A single integer `n`.", "The count modulo `1000000007`.", ["`1 <= n <= 10^5`"]),
        p("expression-add-operators", "Expression Add Operators", "HARD", ["string", "backtracking", "math"], [S("num"), I("target")], "strs", add_operators, c_add,
          "Insert `+`, `-` or `*` (or nothing) between the digits of `num` so that the expression equals `target`. Numbers may not have a leading zero. Return every such expression.",
          "Line 1: `num`.\nLine 2: `target`.", "One expression per line, in any order.", ["`1 <= num.length <= 10`", "`num` holds digits only"]),
        p("prefix-to-infix", "Prefix to Infix Conversion", "MEDIUM", ["string", "stack"], [S("s")], "str", prefix_to_infix, c_pre_in,
          "Convert a prefix expression to infix, wrapping **every** operation in brackets, so `*+abc` becomes `((a+b)*c)`.",
          "A single line containing the prefix expression.", "The fully bracketed infix expression.", ["Operands are single lowercase letters", "Operators are `+ - * / ^`"]),
        p("infix-to-prefix", "Infix to Prefix Conversion", "MEDIUM", ["string", "stack"], [S("s")], "str", infix_to_prefix, c_in_pre,
          "Convert an infix expression to prefix. `^` binds tightest and is right-associative, then `*` and `/`, then `+` and `-` (left-associative). Brackets override precedence.",
          "A single line containing the infix expression.", "The prefix expression.", ["Operands are single lowercase letters", "The expression is valid"]),
        p("number-of-nges-to-the-right", "Number of Greater Elements to the Right", "MEDIUM", ["array"], [A("nums"), A("indices")], "int[]", nges, c_nge,
          "For each index in `indices`, count the elements to its right that are strictly greater than `nums[index]`.",
          ARR + "\nLine 3: the number of queries.\nLine 4: the indices.", "One count per query, space separated.", ["`1 <= n <= 10^4`", "`1 <= indices.length <= 100`"]),
        p("check-if-array-is-min-heap", "Check if an Array is a Min Heap", "EASY", ["array", "heap"], [A("nums")], "bool", is_min_heap, c_heap,
          "`nums` is a binary tree in level order (children of `i` are `2i+1` and `2i+2`). Return `true` if every parent is less than or equal to its children.",
          ARR, "`true` or `false`.", ["`1 <= n <= 10^5`"]),
        p("kth-largest-element-in-a-stream", "Kth Largest Element in a Stream", "EASY", ["heap", "design"], [I("k"), A("nums"), A("adds")], "int[]", stream_kth, c_stream,
          "Start with `nums`, then add the values of `adds` one at a time. After each addition report the `k`-th largest value seen so far.",
          "Line 1: `k`.\nThen `nums` (count, values) and `adds` (count, values).", "One value per addition, space separated.", ["`1 <= k <= nums.length <= 10^4`", "`1 <= adds.length <= 10^4`"]),
        p("shortest-job-first", "Shortest Job First", "EASY", ["greedy", "sorting"], [A("jobs")], "int", sjf, c_sjf,
          "All jobs arrive at time 0 and run one at a time, shortest first. Return the average waiting time, rounded down.",
          ARR, "The floor of the average waiting time.", ["`1 <= n <= 10^4`", "`1 <= jobs[i] <= 10^4`"]),
        p("page-faults-in-lru", "Page Faults in LRU", "MEDIUM", ["greedy", "hash-table", "design"], [A("pages"), I("capacity")], "int", lru_faults, c_lru,
          "Memory holds `capacity` pages. A request for a page not in memory is a *fault*; if memory is full the least recently used page is evicted. Count the faults.",
          ARR + "\nLine 3: `capacity`.", "The number of page faults.", ["`1 <= n <= 1000`", "`1 <= capacity <= 100`"]),
        p("alien-dictionary", "Alien Dictionary", "HARD", ["graph", "topological-sort", "string"], [("words", "strs")], "str", alien, c_alien,
          "`words` is sorted by the rules of an unknown alphabet. Return the order of the letters that appear. If several orders fit, return the alphabetically smallest; if none fits, return `-1`.",
          "Line 1: `n`.\nNext `n` lines: one word each.", "The letter order, or `-1`.", ["`1 <= n <= 100`", "`1 <= word length <= 100`", "Lowercase letters"]),
        p("shortest-path-in-directed-acyclic-graph", "Shortest Path in a Directed Acyclic Graph", "MEDIUM", ["graph", "topological-sort"], [I("n"), ("edges", "int[][]")], "int[]", dag_paths, c_dag,
          "A directed acyclic graph has vertices `0..n-1` and weighted edges `u v w`. Return the shortest distance from vertex `0` to every vertex, using `-1` for unreachable ones.",
          "Line 1: `n`.\nLine 2: the number of edges.\nNext lines: `u v w`.", "`n` distances, space separated.", ["`2 <= n <= 10^4`", "`1 <= w <= 1000`"]),
        p("word-ladder-ii", "Word Ladder II", "HARD", ["graph", "backtracking", "string"], [S("beginWord"), S("endWord"), ("wordList", "strs")], "strs", ladders, c_ladder,
          "Change `beginWord` into `endWord` one letter at a time, each step being a word in `wordList`. Return **every** shortest sequence.",
          "Line 1: `beginWord`.\nLine 2: `endWord`.\nLine 3: `n`.\nNext `n` lines: one word each.", "One sequence per line (words separated by spaces), in any order.",
          ["`1 <= word length <= 5`", "`1 <= wordList.length <= 500`", "All words have the same length"]),
        p("number-of-islands-ii", "Number of Islands II", "HARD", ["graph", "union-find", "matrix"], [I("m"), I("n"), ("positions", "int[][]")], "int[]", islands2, c_isl,
          "An `m x n` grid starts as water. Cells in `positions` become land one by one (a cell may repeat). After each step report the number of islands.",
          "Line 1: `m`.\nLine 2: `n`.\nLine 3: the number of positions.\nNext lines: `row col`.", "One count per step, space separated.", ["`1 <= m * n <= 10^4`", "`1 <= positions.length <= 10^4`"]),
        p("count-palindromic-subsequences", "Count Palindromic Subsequences", "HARD", ["string", "dynamic-programming"], [S("s")], "int", pal_subseq, c_pal,
          "Count the non-empty palindromic subsequences of `s`. Subsequences taken from different positions count separately. Answer modulo `1000000007`.",
          "A single line containing `s`.", "The count modulo `1000000007`.", ["`1 <= s.length <= 1000`", "Lowercase letters"]),
        p("longest-happy-prefix", "Longest Happy Prefix", "HARD", ["string", "kmp"], [S("s")], "str", happy_prefix, c_happy,
          "A *happy prefix* is a prefix that is also a suffix, but not the whole string. Return the longest one, or an empty line if there is none.",
          "A single line containing `s`.", "The longest happy prefix.", ["`1 <= s.length <= 10^5`", "Lowercase letters"]),
        p("repeated-string-match", "Repeated String Match", "MEDIUM", ["string"], [S("a"), S("b")], "int", repeated_match, c_rep,
          "Return the fewest times `a` must be repeated so that `b` is a substring of the result, or `-1` if that never happens.",
          "Line 1: `a`.\nLine 2: `b`.", "The number of repetitions, or `-1`.", ["`1 <= length <= 10^4`", "Lowercase letters"]),
        p("minimum-bracket-reversals", "Minimum Number of Bracket Reversals", "MEDIUM", ["string", "stack", "greedy"], [S("s")], "int", reversals, c_rev,
          "`s` holds only `{` and `}`. Return the fewest brackets to flip so that `s` is balanced, or `-1` if it is impossible.",
          "A single line containing `s`.", "The number of flips, or `-1`.", ["`1 <= s.length <= 10^5`"]),
        p("requirements-to-construct-unique-binary-tree", "Requirements to Construct a Unique Binary Tree", "EASY", ["tree"], [I("a"), I("b")], "bool", unique_tree, c_unique,
          "Traversal types are `1` = preorder, `2` = inorder, `3` = postorder. Given the two types `a` and `b` you have, return `true` if they are always enough to rebuild a unique binary tree with distinct values.",
          "Line 1: `a`.\nLine 2: `b`.", "`true` or `false`.", ["`1 <= a, b <= 3`"]),
        p("reverse-a-stack", "Reverse a Stack using Recursion", "MEDIUM", ["stack", "recursion"], [A("stack")], "int[]", reverse_stack, c_stack,
          "`stack` is listed from bottom to top. Reverse it using recursion and only stack operations, and return it bottom to top.",
          ARR, "The reversed stack, bottom to top.", ["`1 <= n <= 1000`"]),
        p("prime-factors", "Prime Factors of a Number", "EASY", ["math"], [I("n")], "int[]", prime_factors, c_primes,
          "Return the distinct prime factors of `n` in increasing order. For `n = 1` there are none.",
          "A single integer `n`.", "The primes, space separated.", ["`1 <= n <= 10^9`"]),
        p("check-if-ith-bit-is-set", "Check if the i-th Bit is Set", "EASY", ["bit-manipulation"], [I("n"), I("i")], "bool", bit_set, c_bit,
          "Return `true` if bit `i` of `n` (bit `0` is the least significant) is `1`.", "Line 1: `n`.\nLine 2: `i`.", "`true` or `false`.", ["`0 <= n < 2^31`", "`0 <= i <= 30`"]),
        p("set-the-rightmost-unset-bit", "Set the Rightmost Unset Bit", "EASY", ["bit-manipulation"], [I("n")], "int", set_unset, c_unset,
          "Set the lowest `0` bit of `n` to `1` and return the result. If every bit up to the highest `1` is already set, return `n` unchanged. For `n = 0` return `1`.",
          "A single integer `n`.", "The new number.", ["`0 <= n <= 10^9`"]),
        p("count-primes-in-ranges", "Count Primes in Ranges", "MEDIUM", ["math", "sieve"], [("queries", "int[][]")], "int[]", primes_in_ranges, c_range,
          "For each query `lo hi` count the primes in the inclusive range `[lo, hi]`. Precompute once with a sieve.",
          "Line 1: `q`.\nNext `q` lines: `lo hi`.", "One count per query, space separated.", ["`1 <= q <= 10^5`", "`0 <= lo <= hi <= 10^6`"]),
        p("pairs-with-given-sum-in-sorted-list", "Pairs with a Given Sum in a Sorted List", "EASY", ["linked-list", "two-pointers"], [("head", "list"), I("target")], "int[][]", sorted_pairs, c_pairs,
          "The list is sorted with distinct positive values. Return every pair of values that adds up to `target`, ordered by the smaller value.",
          "The list (length, then values), then `target`.", "One pair per line.", ["`1 <= n <= 10^5`", "Values are distinct and increasing"]),
        p("merge-two-bsts", "Merge Two BSTs", "MEDIUM", ["tree", "binary-search-tree"], [("root1", "tree"), ("root2", "tree")], "int[]", merge_bsts, c_merge,
          "Return all the values of two binary search trees in one sorted array.",
          "Each tree as its token count followed by its level-order values (`null` for a missing child).", "The sorted values, space separated.", ["`1 <= nodes in each tree <= 5000`"]),
        p("minimize-max-distance-to-gas-station", "Minimize Maximum Distance to Gas Station", "HARD", ["array", "binary-search", "heap"], [A("stations"), I("k")], "double", gas, c_gas,
          "Gas stations stand at the increasing positions in `stations`. Add exactly `k` more (anywhere) so that the largest gap between neighbouring stations is as small as possible. Return that gap.",
          ARR + "\nLine 3: `k`.", "The gap with 5 decimals.", ["`2 <= n <= 2000`", "`1 <= k <= 10^4`"]),
    ]
