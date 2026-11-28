"""Striver sheets batch 11: BST operations, linked-list extras, expression conversions (stack), heap, graph and DP problems.

Every expected output is produced by a deliberately different method than the optimal C++ answer (recursion instead of
a stack, a scan instead of a heap, memoised recursion instead of tables), so the answers are checked independently.
Tree arguments/results are level-order token lists (None = missing child); list arguments are plain value lists.
"""
from collections import Counter, deque
from functools import lru_cache


class TN:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def tok2tree(tokens):
    if not tokens or tokens[0] is None:
        return None
    root = TN(tokens[0])
    queue, i = deque([root]), 1
    while queue and i < len(tokens):
        node = queue.popleft()
        if i < len(tokens) and tokens[i] is not None:
            node.left = TN(tokens[i])
            queue.append(node.left)
        i += 1
        if i < len(tokens) and tokens[i] is not None:
            node.right = TN(tokens[i])
            queue.append(node.right)
        i += 1
    return root


def tree2tok(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node.val)
            queue.append(node.left)
            queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


TREE_IN = ("Line 1: `n`, the number of tokens.\nLine 2: the tree in level order, space separated. A missing child is written "
           "`null` and trailing `null`s are omitted (blank when `n = 0`, the empty tree).")
TREE_OUT = "The resulting tree in the same level-order format (a blank line for the empty tree)."
LIST_IN = "Line 1: `n`, the number of nodes.\nLine 2: the `n` node values, space separated (blank when `n = 0`)."
LIST_OUT = "The resulting list's values, space separated (a blank line for an empty list)."
GRAPH_EDGES = "Line 1: `n`.\nLine 2: `m`, the number of rows that follow.\nNext `m` lines: the row's integers separated by spaces."


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]

    def rand_bst(m, lo=1, hi=99):
        if m == 0:
            return []
        vals = rng.sample(range(lo, hi + 1), m)
        root = TN(vals[0])
        for v in vals[1:]:
            cur = root
            while True:
                side = "left" if v < cur.val else "right"
                nxt = getattr(cur, side)
                if nxt is None:
                    setattr(cur, side, TN(v))
                    break
                cur = nxt
        return tree2tok(root)

    def values(tok):
        return [v for v in tok if v is not None]

    # ============================================================ BST references
    def search_bst(tok, val):
        node = tok2tree(tok)
        while node is not None and node.val != val:
            node = node.left if val < node.val else node.right
        return tree2tok(node) if node else []

    def insert_bst(tok, val):
        root = tok2tree(tok)
        if root is None:
            return [val]
        cur = root
        while True:
            side = "left" if val < cur.val else "right"
            if getattr(cur, side) is None:
                setattr(cur, side, TN(val))
                break
            cur = getattr(cur, side)
        return tree2tok(root)

    def delete_bst(tok, val):
        def rm(n, v):
            if n is None:
                return None
            if v < n.val:
                n.left = rm(n.left, v)
            elif v > n.val:
                n.right = rm(n.right, v)
            else:
                if n.left is None:
                    return n.right
                if n.right is None:
                    return n.left
                s = n.right
                while s.left:
                    s = s.left
                n.val = s.val
                n.right = rm(n.right, s.val)
            return n
        return tree2tok(rm(tok2tree(tok), val))

    def sorted_to_bst(nums):
        def build(lo, hi):
            if lo > hi:
                return None
            mid = (lo + hi) // 2
            return TN(nums[mid], build(lo, mid - 1), build(mid + 1, hi))
        return tree2tok(build(0, len(nums) - 1))

    def range_sum(tok, low, high):
        return sum(v for v in values(tok) if low <= v <= high)

    def min_abs_diff(tok):
        vs = sorted(values(tok))
        return min(b - a for a, b in zip(vs, vs[1:]))

    # ---- cases
    def bst_val_cases(sizes, present=True, extra=()):
        out = list(extra)
        for m in sizes:
            t = rand_bst(m)
            vs = values(t)
            if present and rng.random() < 0.75:
                out.append((t, rng.choice(vs)))
            else:
                free = [v for v in range(0, 101) if v not in vs]
                out.append((t, rng.choice(free)))
        return out

    def c_search():
        return bst_val_cases([1, 3, 6, 12, 30, 60, 99], extra=[([4, 2, 7, 1, 3], 2), ([4, 2, 7, 1, 3], 5), ([5], 5)])

    def c_insert():
        out = [([4, 2, 7, 1, 3], 5), ([], 8), ([40, 20, 60, 10, 30, 50, 70], 25)]
        for m in [1, 4, 9, 20, 45, 80]:
            t = rand_bst(m)
            free = [v for v in range(0, 101) if v not in values(t)]
            out.append((t, rng.choice(free)))
        return out

    def c_delete():
        out = [([5, 3, 6, 2, 4, None, 7], 3), ([5, 3, 6, 2, 4, None, 7], 0), ([5, 3, 6, 2, 4, None, 7], 5), ([1], 1), ([2, 1], 2)]
        for m in [4, 9, 20, 45, 80, 99]:
            t = rand_bst(m)
            out.append((t, rng.choice(values(t))))
        out.append((rand_bst(30), 100))
        return out

    def c_sorted_bst():
        out = [[-10, -3, 0, 5, 9], [1, 3], [7]]
        for n in [4, 8, 15, 33, 70, 100]:
            out.append(sorted(rng.sample(range(-200, 201), n)))
        return out

    def c_range():
        out = [([10, 5, 15, 3, 7, None, 18], 7, 15), ([10, 5, 15, 3, 7, 13, 18, 1, None, 6], 6, 10)]
        for m in [1, 5, 12, 30, 70, 99]:
            a, b = sorted(rng.sample(range(1, 100), 2))
            out.append((rand_bst(m), a, b))
        return out

    def c_min_diff():
        out = [[4, 2, 6, 1, 3], [1, 0, 48, None, None, 12, 49], [2, 1]]
        for m in [3, 8, 20, 50, 99]:
            out.append(rand_bst(m))
        return out

    # ============================================================ linked list
    def plus_one(vals):
        return [int(c) for c in str(int("".join(map(str, vals))) + 1)]

    def delete_middle(vals):
        return vals[:len(vals) // 2] + vals[len(vals) // 2 + 1:]

    def sort_012(vals):
        return sorted(vals)

    def c_plus_one():
        out = [[1, 2, 3], [9, 9, 9], [0], [9], [1, 9, 9], [4, 3, 2, 9]]
        for n in [5, 12, 40, 100]:
            out.append([rng.randint(1, 9)] + arr(n - 1, 0, 9))
        return out

    def c_delete_mid():
        out = [[1, 3, 4, 7, 1, 2, 6], [1, 2, 3, 4], [2, 1], [5]]
        for n in [3, 8, 15, 40, 100]:
            out.append(arr(n, -50, 50))
        return out

    def c_012():
        out = [[1, 0, 2, 1, 0, 2], [0, 0, 0], [2, 1], [1]]
        for n in [4, 9, 20, 50, 100]:
            out.append(arr(n, 0, 2))
        return out

    # ============================================================ expressions (stack)
    PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}

    def rand_expr(leaves):
        """Random expression tree: a letter, or (op, left, right)."""
        if leaves == 1:
            return rng.choice("abcdefghijklmnopqrstuvwxyz")
        left = rng.randint(1, leaves - 1)
        return (rng.choice("+-*/^"), rand_expr(left), rand_expr(leaves - left))

    def to_infix(t):
        if isinstance(t, str):
            return t
        op, l, r = t

        def wrap(child, is_right):
            s = to_infix(child)
            if isinstance(child, str):
                return s
            cp, p = PREC[child[0]], PREC[op]
            if cp < p or (cp == p and ((op != "^" and is_right) or (op == "^" and not is_right))):
                return "(" + s + ")"
            return s
        return wrap(l, False) + op + wrap(r, True)

    def to_postfix(t):
        return t if isinstance(t, str) else to_postfix(t[1]) + to_postfix(t[2]) + t[0]

    def to_prefix(t):
        return t if isinstance(t, str) else t[0] + to_prefix(t[1]) + to_prefix(t[2])

    def infix_to_postfix(s):  # recursive descent, a different method from the operator stack
        pos = 0

        def atom():
            nonlocal pos
            if s[pos] == "(":
                pos += 1
                e = expr()
                pos += 1
                return e
            c = s[pos]
            pos += 1
            return c

        def power():
            nonlocal pos
            base = atom()
            if pos < len(s) and s[pos] == "^":
                pos += 1
                return ("^", base, power())
            return base

        def term():
            nonlocal pos
            left = power()
            while pos < len(s) and s[pos] in "*/":
                op = s[pos]
                pos += 1
                left = (op, left, power())
            return left

        def expr():
            nonlocal pos
            left = term()
            while pos < len(s) and s[pos] in "+-":
                op = s[pos]
                pos += 1
                left = (op, left, term())
            return left
        return to_postfix(expr())

    def postfix_to_infix(s):
        pos = len(s) - 1

        def parse():
            nonlocal pos
            c = s[pos]
            pos -= 1
            if c.isalpha():
                return c
            r = parse()
            l = parse()
            return "(" + l + c + r + ")"
        return parse()

    def prefix_to_postfix(s):
        pos = 0

        def parse():
            nonlocal pos
            c = s[pos]
            pos += 1
            if c.isalpha():
                return c
            l = parse()
            r = parse()
            return l + r + c
        return parse()

    def postfix_to_prefix(s):
        pos = len(s) - 1

        def parse():
            nonlocal pos
            c = s[pos]
            pos -= 1
            if c.isalpha():
                return c
            r = parse()
            l = parse()
            return c + l + r
        return parse()

    def expr_trees():
        return [rand_expr(n) for n in [1, 2, 3, 3, 4, 5, 6, 8, 10, 14, 18]]

    def c_infix():
        return [to_infix(t) for t in expr_trees()] + ["a+b*c", "(a+b)*c", "a^b^c", "a-b-c", "a/(b-c)*d", "a+b*(c^d-e)^(f+g*h)-i"]

    def c_postfix_src():
        return [to_postfix(t) for t in expr_trees()] + ["ab+", "abc*+", "ab+c*", "abcd^*+"]

    def c_prefix_src():
        return [to_prefix(t) for t in expr_trees()] + ["+ab", "+a*bc", "*+abc", "-+a*bc/de"]

    # ============================================================ heap
    def rope_cost(ropes):
        pool, total = sorted(ropes), 0
        while len(pool) > 1:
            pool.sort()
            a, b = pool.pop(0), pool.pop(0)
            total += a + b
            pool.append(a + b)
        return total

    def straights(hand, g):
        if len(hand) % g:
            return False
        c = Counter(hand)
        for x in sorted(c):
            k = c[x]
            if k > 0:
                for i in range(x, x + g):
                    if c[i] < k:
                        return False
                    c[i] -= k
        return True

    def c_ropes():
        out = [[4, 3, 2, 6], [1, 2, 3, 4, 5], [7], [5, 5]]
        for n in [3, 8, 20, 60, 150]:
            out.append(arr(n, 1, 100))
        return out

    def c_straights():
        out = [([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), ([1, 2, 3, 4, 5], 4), ([5], 1), ([1, 1, 2, 2, 3, 3], 3)]
        for groups, g in [(2, 2), (3, 3), (5, 3), (8, 4), (12, 5), (20, 3)]:
            hand = []
            for _ in range(groups):
                s = rng.randint(0, 25)
                hand += list(range(s, s + g))
            rng.shuffle(hand)
            out.append((hand, g))
            bad = list(hand)
            bad[rng.randrange(len(bad))] += rng.choice([-1, 2, 7])
            out.append((bad, g))
        return out

    # ============================================================ graph
    def course_order(n, pre):
        indeg, adj = [0] * n, [[] for _ in range(n)]
        for a, b in pre:
            adj[b].append(a)
            indeg[a] += 1
        done, order = [False] * n, []
        for _ in range(n):
            pick = next((v for v in range(n) if not done[v] and indeg[v] == 0), -1)
            if pick < 0:
                return [-1]
            done[pick] = True
            order.append(pick)
            for w in adj[pick]:
                indeg[w] -= 1
        return order

    def enclaves(grid):
        rows, cols = len(grid), len(grid[0])
        seen = [[False] * cols for _ in range(rows)]
        queue = deque((r, c) for r in range(rows) for c in range(cols)
                      if (r in (0, rows - 1) or c in (0, cols - 1)) and grid[r][c] == 1)
        for r, c in queue:
            seen[r][c] = True
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and not seen[nr][nc]:
                    seen[nr][nc] = True
                    queue.append((nr, nc))
        return sum(grid[r][c] == 1 and not seen[r][c] for r in range(rows) for c in range(cols))

    def smallest_neighbours_city(n, edges, threshold):
        INF = 10 ** 9
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        for u, v, w in edges:
            d[u][v] = min(d[u][v], w)
            d[v][u] = min(d[v][u], w)
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        best, city = INF, -1
        for i in range(n):
            reach = sum(1 for j in range(n) if j != i and d[i][j] <= threshold)
            if reach <= best:
                best, city = reach, i
        return city

    def ladder(begin, end, words):
        ws = set(words)
        if end not in ws:
            return 0
        dist, queue = {begin: 1}, deque([begin])
        while queue:
            w = queue.popleft()
            if w == end:
                return dist[w]
            for x in ws:
                if x not in dist and sum(a != b for a, b in zip(w, x)) == 1:
                    dist[x] = dist[w] + 1
                    queue.append(x)
        return 0

    def c_course_order():
        out = [(2, [[1, 0]]), (4, [[1, 0], [2, 0], [3, 1], [3, 2]]), (2, [[1, 0], [0, 1]]), (1, [])]
        for n in [3, 6, 10, 18, 30]:
            perm = rng.sample(range(n), n)
            pairs = set()
            for _ in range(rng.randint(n // 2, n + 3)):
                i, j = sorted(rng.sample(range(n), 2))
                pairs.add((perm[j], perm[i]))  # perm[j] needs perm[i] first: edges only go forward, so no cycle
            pre = [list(p) for p in sorted(pairs)]
            out.append((n, pre))
            if len(pre) > 1:
                cyc = [list(p) for p in pre]
                a, b = cyc[0]
                cyc.append([b, a])
                out.append((n, cyc))
        return out

    def c_enclaves():
        out = [[[0, 0, 0, 0], [1, 0, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]], [[0, 1, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]], [[1]], [[0, 0], [0, 0]]]
        for r, c, p in [(3, 3, .5), (5, 6, .6), (8, 8, .5), (12, 10, .55), (20, 20, .6), (30, 25, .5)]:
            out.append([[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)])
        return out

    def c_city():
        out = [(4, [[0, 1, 3], [1, 2, 1], [1, 3, 4], [2, 3, 1]], 4), (5, [[0, 1, 2], [0, 4, 8], [1, 2, 3], [1, 4, 2], [2, 3, 1], [3, 4, 1]], 2)]
        for n in [2, 4, 7, 12, 20, 30]:
            pairs = set()
            for _ in range(rng.randint(n - 1, min(n * (n - 1) // 2, 3 * n))):
                a, b = sorted(rng.sample(range(n), 2))
                pairs.add((a, b))
            edges = [[a, b, rng.randint(1, 20)] for a, b in sorted(pairs)]
            out.append((n, edges, rng.randint(1, 40)))
        return out

    def c_ladder():
        out = [("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), ("hit", "cog", ["hot", "dot", "dog", "lot", "log"]),
               ("aaa", "ccc", ["aab", "abb", "bbb", "bbc", "bcc", "ccc"])]
        words_all = [a + b + c for a in "abc" for b in "abc" for c in "abc"]
        for k in [4, 8, 14, 20, 26]:
            pool = rng.sample(words_all, k)
            begin, end = rng.sample(words_all, 2)
            out.append((begin, end, pool))
        for k in [6, 12]:
            pool = rng.sample(words_all, k)
            begin = rng.choice(words_all)
            end = rng.choice([w for w in pool if w != begin] or pool)
            out.append((begin, end, pool))
        return [c for c in out if c[0] != c[1]]

    # ============================================================ dynamic programming
    def ninja(points):
        @lru_cache(maxsize=None)
        def go(day, last):
            if day == len(points):
                return 0
            return max(points[day][a] + go(day + 1, a) for a in range(3) if a != last)
        return go(0, -1)

    def frog(heights):
        @lru_cache(maxsize=None)
        def go(i):
            if i == 0:
                return 0
            best = go(i - 1) + abs(heights[i] - heights[i - 1])
            if i > 1:
                best = min(best, go(i - 2) + abs(heights[i] - heights[i - 2]))
            return best
        return go(len(heights) - 1)

    def stock_iv(k, prices):
        @lru_cache(maxsize=None)
        def go(i, left, holding):
            if i == len(prices) or left == 0:
                return 0
            if holding:
                return max(go(i + 1, left, 1), prices[i] + go(i + 1, left - 1, 0))
            return max(go(i + 1, left, 0), -prices[i] + go(i + 1, left, 1))
        return go(0, k, 0)

    def stock_fee(prices, fee):
        @lru_cache(maxsize=None)
        def go(i, holding):
            if i == len(prices):
                return 0
            if holding:
                return max(go(i + 1, 1), prices[i] - fee + go(i + 1, 0))
            return max(go(i + 1, 0), -prices[i] + go(i + 1, 1))
        return go(0, 0)

    def cut_stick(n, cuts):
        marks = [0] + sorted(cuts) + [n]

        @lru_cache(maxsize=None)
        def go(i, j):
            if j - i < 2:
                return 0
            return marks[j] - marks[i] + min(go(i, k) + go(k, j) for k in range(i + 1, j))
        return go(0, len(marks) - 1)

    def c_ninja():
        out = [[[10, 40, 70], [20, 50, 80], [30, 60, 90]], [[18, 11, 19], [4, 13, 7], [1, 8, 13]], [[1, 2, 5]]]
        for n in [2, 5, 12, 40, 100]:
            out.append([arr(3, 1, 100) for _ in range(n)])
        return out

    def c_frog():
        return [[10, 20, 30, 10], [7, 5, 1, 2, 6], [4], [3, 9]] + [arr(n, 1, 100) for n in [3, 7, 15, 50, 150]]

    def c_stock_iv():
        out = [(2, [2, 4, 1]), (2, [3, 2, 6, 5, 0, 3]), (1, [7, 6, 4, 3, 1]), (5, [1, 2, 3, 4, 5])]
        for n, k in [(3, 1), (8, 2), (15, 3), (30, 4), (60, 10)]:
            out.append((k, arr(n, 1, 100)))
        return out

    def c_stock_fee():
        out = [([1, 3, 2, 8, 4, 9], 2), ([1, 3, 7, 5, 10, 3], 3), ([5], 1)]
        for n in [4, 9, 20, 60, 150]:
            out.append((arr(n, 1, 100), rng.randint(0, 10)))
        return out

    def c_cuts():
        out = [(7, [1, 3, 4, 5]), (9, [5, 6, 1, 4, 2]), (2, [1])]
        for n, m in [(10, 3), (30, 6), (100, 12), (300, 20), (1000, 30)]:
            out.append((n, rng.sample(range(1, n), m)))
        return out

    STR_IN = "Line 1: the expression, with no spaces."
    EXPR = ["Operands are single lowercase letters.", "Operators are `+ - * / ^`."]

    return [
        # ---------------------------------------------------------------- BST
        mk("search-in-a-binary-search-tree", "Search in a Binary Search Tree", "EASY", ["tree", "bst"], [("root", "tree"), ("val", "int")], "tree",
           search_bst, c_search(), "Find the node of the BST whose value equals `val` and return the subtree rooted at it, or the empty tree if there is none.",
           TREE_IN + "\nLine 3: `val`.", TREE_OUT, ["`0 <= n <= 100` nodes", "All values are distinct", "`0 <= val <= 100`"]),
        mk("insert-into-a-binary-search-tree", "Insert into a Binary Search Tree", "MEDIUM", ["tree", "bst"], [("root", "tree"), ("val", "int")], "tree",
           insert_bst, c_insert(), "Insert `val` into the BST (it is not already there). Walk down from the root and attach it as a **new leaf**, so the result is unique. Return the root.",
           TREE_IN + "\nLine 3: `val`.", TREE_OUT, ["`0 <= n <= 100` nodes", "All values are distinct", "`0 <= val <= 100`"]),
        mk("delete-node-in-a-bst", "Delete Node in a BST", "MEDIUM", ["tree", "bst"], [("root", "tree"), ("key", "int")], "tree",
           delete_bst, c_delete(),
           "Delete the node with value `key` from the BST, if it exists, and return the root. A node with two children takes the value of its "
           "**inorder successor** (the smallest value in its right subtree), and that successor node is then removed. Nothing changes if `key` is absent.",
           TREE_IN + "\nLine 3: `key`.", TREE_OUT, ["`0 <= n <= 100` nodes", "All values are distinct", "`0 <= key <= 100`"]),
        mk("convert-sorted-array-to-binary-search-tree", "Convert Sorted Array to Binary Search Tree", "EASY", ["tree", "bst", "divide-and-conquer"],
           [("nums", "int[]")], "tree", sorted_to_bst, c_sorted_bst(),
           "Turn a strictly increasing array into a height-balanced BST. Always make the **left middle** element, index `(lo + hi) / 2` rounded down, the root of its range.",
           "Line 1: `n`.\nLine 2: `n` increasing integers.", TREE_OUT, ["`1 <= n <= 100`", "`-10^4 <= nums[i] <= 10^4`, strictly increasing"]),
        mk("range-sum-of-bst", "Range Sum of BST", "EASY", ["tree", "bst", "dfs"], [("root", "tree"), ("low", "int"), ("high", "int")], "int",
           range_sum, c_range(), "Return the sum of all node values that lie in the inclusive range `[low, high]`.",
           TREE_IN + "\nLine 3: `low`.\nLine 4: `high`.", "The sum.", ["`1 <= n <= 100` nodes", "All values are distinct", "`1 <= low <= high <= 100`"]),
        mk("minimum-absolute-difference-in-bst", "Minimum Absolute Difference in BST", "EASY", ["tree", "bst", "dfs"], [("root", "tree")], "int",
           min_abs_diff, c_min_diff(), "Return the smallest absolute difference between the values of any two different nodes of the BST.",
           TREE_IN, "The minimum difference.", ["`2 <= n <= 100` nodes", "All values are distinct"]),
        # ---------------------------------------------------------------- linked list
        mk("plus-one-linked-list", "Plus One Linked List", "MEDIUM", ["linked-list", "math"], [("head", "list")], "list", plus_one, c_plus_one(),
           "A non-negative number is stored as a list of digits, most significant digit first. Add one to it and return the new list.",
           LIST_IN, LIST_OUT, ["`1 <= n <= 100` nodes", "Each value is a digit `0..9`", "No leading zeros except the number `0` itself"]),
        mk("delete-the-middle-node-of-a-linked-list", "Delete the Middle Node of a Linked List", "MEDIUM", ["linked-list", "two-pointers"], [("head", "list")], "list",
           delete_middle, c_delete_mid(), "Delete the middle node (index `n / 2`, rounded down, counting from 0) and return the list.",
           LIST_IN, LIST_OUT, ["`1 <= n <= 100` nodes", "`-100 <= val <= 100`"]),
        mk("sort-linked-list-of-0s-1s-and-2s", "Sort a Linked List of 0s, 1s and 2s", "MEDIUM", ["linked-list", "sorting"], [("head", "list")], "list",
           sort_012, c_012(), "The list holds only `0`, `1` and `2`. Sort it in ascending order, ideally in one pass by relinking nodes.",
           LIST_IN, LIST_OUT, ["`1 <= n <= 100` nodes", "Every value is `0`, `1` or `2`"]),
        # ---------------------------------------------------------------- stack: expression conversion
        mk("infix-to-postfix", "Infix to Postfix", "MEDIUM", ["stack", "string"], [("s", "str")], "str", infix_to_postfix, c_infix(),
           "Convert an infix expression to postfix. `^` binds tightest and is right-associative, then `*` and `/`, then `+` and `-` (all left-associative). Brackets override precedence.",
           STR_IN, "The postfix expression.", EXPR + ["`1 <= length <= 60`", "The expression is valid"]),
        mk("postfix-to-infix", "Postfix to Infix", "MEDIUM", ["stack", "string"], [("s", "str")], "str", postfix_to_infix, c_postfix_src(),
           "Convert a postfix expression to infix. Wrap **every** operation in brackets, so `ab+c*` becomes `((a+b)*c)`. A lone operand stays as it is.",
           "Line 1: the postfix expression.", "The fully bracketed infix expression.", EXPR + ["`1 <= length <= 40`", "The expression is valid"]),
        mk("prefix-to-postfix", "Prefix to Postfix", "MEDIUM", ["stack", "string"], [("s", "str")], "str", prefix_to_postfix, c_prefix_src(),
           "Convert a prefix expression to postfix.", "Line 1: the prefix expression.", "The postfix expression.", EXPR + ["`1 <= length <= 40`", "The expression is valid"]),
        mk("postfix-to-prefix", "Postfix to Prefix", "MEDIUM", ["stack", "string"], [("s", "str")], "str", postfix_to_prefix, c_postfix_src(),
           "Convert a postfix expression to prefix.", "Line 1: the postfix expression.", "The prefix expression.", EXPR + ["`1 <= length <= 40`", "The expression is valid"]),
        # ---------------------------------------------------------------- heap
        mk("minimum-cost-of-ropes", "Minimum Cost of Ropes", "MEDIUM", ["heap", "greedy"], [("ropes", "int[]")], "int", rope_cost, c_ropes(),
           "Joining two ropes costs the sum of their lengths. Return the minimum total cost of joining all the ropes into one.",
           "Line 1: `n`.\nLine 2: `n` rope lengths.", "The minimum total cost.", ["`1 <= n <= 1000`", "`1 <= length <= 1000`"]),
        mk("hand-of-straights", "Hand of Straights", "MEDIUM", ["heap", "greedy", "hash-table"], [("hand", "int[]"), ("groupSize", "int")], "bool", straights, c_straights(),
           "Can the cards in `hand` be split into groups of exactly `groupSize` cards whose values are consecutive numbers?",
           "Line 1: `n`.\nLine 2: `n` card values.\nLine 3: `groupSize`.", "`true` or `false`.", ["`1 <= n <= 1000`", "`0 <= hand[i] <= 1000`", "`1 <= groupSize <= n`"]),
        # ---------------------------------------------------------------- graph
        mk("course-schedule-ii", "Course Schedule II", "MEDIUM", ["graph", "topological-sort"], [("numCourses", "int"), ("prerequisites", "int[][]")], "int[]",
           course_order, c_course_order(),
           "There are `numCourses` courses labelled from `0`. A row `[a, b]` means you must take course `b` before course `a`. Return an order to take all the courses. "
           "Many orders can work, so return the **lexicographically smallest** one (take the smallest available course each time), or just `-1` if the courses cannot all be taken.",
           "Line 1: `numCourses`.\nLine 2: `m`, the number of prerequisites.\nNext `m` lines: `a b`.", "The order, space separated, or `-1`.",
           ["`1 <= numCourses <= 40`", "No repeated pairs", "`a != b`"]),
        mk("number-of-enclaves", "Number of Enclaves", "MEDIUM", ["graph", "matrix", "bfs", "dfs"], [("grid", "int[][]")], "int", enclaves, c_enclaves(),
           "In a grid, `1` is land and `0` is sea. A move goes up, down, left or right between land cells. Return how many land cells cannot walk off the edge of the grid.",
           "Line 1: `rows`.\nNext `rows` lines: that row's cells separated by spaces.", "The number of enclosed land cells.", ["`1 <= rows, cols <= 30`", "Cells are `0` or `1`"]),
        mk("find-the-city-with-the-smallest-number-of-neighbours-at-a-threshold-distance", "City With the Smallest Number of Neighbours at a Threshold Distance", "MEDIUM",
           ["graph", "shortest-path"], [("n", "int"), ("edges", "int[][]"), ("distanceThreshold", "int")], "int", smallest_neighbours_city, c_city(),
           "There are `n` cities and weighted two-way roads `u v w`. Return the city that can reach the fewest other cities within `distanceThreshold` (shortest-path distance). "
           "If several cities tie, return the one with the **greatest** number.",
           "Line 1: `n`.\nLine 2: `m`.\nNext `m` lines: `u v w`.\nLast line: `distanceThreshold`.", "The city number.",
           ["`2 <= n <= 30`", "`1 <= w <= 20`", "No repeated roads"]),
        mk("word-ladder", "Word Ladder", "HARD", ["graph", "bfs", "string"], [("beginWord", "str"), ("endWord", "str"), ("wordList", "strs")], "int", ladder, c_ladder(),
           "Change `beginWord` into `endWord` one letter at a time. Each step must produce a word from `wordList` (`beginWord` itself need not be in it). "
           "Return the number of words in the shortest sequence, counting both ends, or `0` if there is none.",
           "Line 1: `beginWord`.\nLine 2: `endWord`.\nLine 3: `k`, the number of words.\nNext `k` lines: one word each.", "The length of the shortest sequence, or `0`.",
           ["All words have 3 lowercase letters", "`beginWord != endWord`", "`1 <= k <= 27`"]),
        # ---------------------------------------------------------------- dp
        mk("ninja-training", "Ninja's Training", "MEDIUM", ["dynamic-programming"], [("points", "int[][]")], "int", ninja, c_ninja(),
           "Each day the ninja does one of three activities and earns `points[day][activity]`. The same activity cannot be done on two days in a row. Return the maximum total points.",
           "Line 1: `n`, the number of days.\nNext `n` lines: three integers, the points for that day.", "The maximum points.", ["`1 <= n <= 100`", "`1 <= points <= 100`"]),
        mk("frog-jump", "Frog Jump", "EASY", ["dynamic-programming"], [("heights", "int[]")], "int", frog, c_frog(),
           "A frog starts on stone `0` and wants to reach the last stone. From stone `i` it may jump to `i + 1` or `i + 2`, spending `|heights[i] - heights[j]|` energy. Return the minimum total energy.",
           "Line 1: `n`.\nLine 2: `n` heights.", "The minimum energy.", ["`1 <= n <= 1000`", "`1 <= heights[i] <= 100`"]),
        mk("best-time-to-buy-and-sell-stock-iv", "Best Time to Buy and Sell Stock IV", "HARD", ["dynamic-programming"], [("k", "int"), ("prices", "int[]")], "int", stock_iv, c_stock_iv(),
           "You may complete at most `k` transactions (a buy followed by a sell) and hold one share at a time. Return the maximum profit.",
           "Line 1: `k`.\nLine 2: `n`.\nLine 3: `n` prices.", "The maximum profit.", ["`1 <= k <= 100`", "`1 <= n <= 1000`", "`1 <= prices[i] <= 1000`"]),
        mk("best-time-to-buy-and-sell-stock-with-transaction-fee", "Best Time to Buy and Sell Stock with Transaction Fee", "MEDIUM", ["dynamic-programming", "greedy"], [("prices", "int[]"), ("fee", "int")], "int",
           stock_fee, c_stock_fee(), "You may trade as often as you like, holding one share at a time, and pay `fee` for each completed transaction. Return the maximum profit.",
           "Line 1: `n`.\nLine 2: `n` prices.\nLine 3: `fee`.", "The maximum profit.", ["`1 <= n <= 1000`", "`1 <= prices[i] <= 1000`", "`0 <= fee <= 100`"]),
        mk("minimum-cost-to-cut-a-stick", "Minimum Cost to Cut a Stick", "HARD", ["dynamic-programming"], [("n", "int"), ("cuts", "int[]")], "int", cut_stick, c_cuts(),
           "A stick of length `n` must be cut at every position in `cuts`, in any order. One cut costs the current length of the piece being cut. Return the minimum total cost.",
           "Line 1: `n`.\nLine 2: `m`.\nLine 3: the `m` cut positions.", "The minimum cost.", ["`2 <= n <= 1000`", "`1 <= m <= 30`", "`1 <= cuts[i] < n`, all different"]),
    ]
