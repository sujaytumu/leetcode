"""Striver sheets batch 17: the last classics that fit the existing judge kinds.

Group Anagrams and Accounts Merge return lists of lines (the judge sorts them, so any order is fine); Disjoint Set Union and
BST Iterator are design problems expressed as a stream of commands, like LRU Cache.
Each expected output comes from a plain reference implementation; the optimal C++ answers are checked against it.
"""


class _Node:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    word = lambda n, alpha: "".join(rng.choice(alpha) for _ in range(n))

    # ------------------------------------------------------------------ references
    def group_anagrams(words):
        groups = {}
        for w in words:
            groups.setdefault("".join(sorted(w)), []).append(w)
        return [" ".join(sorted(g)) for g in groups.values()]

    def accounts_merge(accounts):
        parent = {}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        owner = {}
        for line in accounts:
            name, *emails = line.split()
            for e in emails:
                parent.setdefault(e, e)
                owner[e] = name
            for e in emails[1:]:
                parent[find(e)] = find(emails[0])
        merged = {}
        for e in parent:
            merged.setdefault(find(e), []).append(e)
        return [owner[es[0]] + " " + " ".join(sorted(es)) for es in merged.values()]

    def dsu(n, ops):
        comp, out = list(range(n)), []          # comp[i] = component label; relabel on union (deliberately naive)
        for line in ops:
            parts = line.split()
            if parts[0] == "union":
                a, b = comp[int(parts[1])], comp[int(parts[2])]
                if a != b:
                    comp = [a if c == b else c for c in comp]
            elif parts[0] == "connected":
                out.append(1 if comp[int(parts[1])] == comp[int(parts[2])] else 0)
            else:
                out.append(comp.count(comp[int(parts[1])]))
        return out

    def inorder(tokens):
        nodes, i, queue = [], 1, []
        if not tokens or tokens[0] is None:
            return []
        root = _Node(tokens[0])
        queue = [root]
        qi = 0
        while qi < len(queue) and i < len(tokens):
            node = queue[qi]; qi += 1
            if i < len(tokens) and tokens[i] is not None:
                node.left = _Node(tokens[i]); queue.append(node.left)
            i += 1
            if i < len(tokens) and tokens[i] is not None:
                node.right = _Node(tokens[i]); queue.append(node.right)
            i += 1
        out = []

        def go(x):
            if x:
                go(x.left); out.append(x.val); go(x.right)
        go(root)
        return out

    def bst_iterator(tokens, ops):
        vals, pos, out = inorder(tokens), 0, []
        for op in ops:
            if op == "next":
                out.append(vals[pos]); pos += 1
            else:
                out.append(1 if pos < len(vals) else 0)
        return out

    def longest_pal(s):
        best = ""
        for i in range(len(s)):
            for j in range(i + len(best) + 1, len(s) + 1):    # only strictly longer candidates, leftmost wins ties
                t = s[i:j]
                if t == t[::-1]:
                    best = t
        return best

    # ------------------------------------------------------------------ cases
    def bst_tokens(m, lo=1, hi=99):
        vals = rng.sample(range(lo, hi + 1), m)
        root = _Node(vals[0])
        for v in vals[1:]:
            cur = root
            while True:
                side = "left" if v < cur.val else "right"
                nxt = getattr(cur, side)
                if nxt is None:
                    setattr(cur, side, _Node(v)); break
                cur = nxt
        out, queue, qi = [], [root], 0
        while qi < len(queue):
            node = queue[qi]; qi += 1
            if node is None:
                out.append(None)
            else:
                out.append(node.val); queue.append(node.left); queue.append(node.right)
        while out and out[-1] is None:
            out.pop()
        return out

    def c_group():
        cases = [["eat", "tea", "tan", "ate", "nat", "bat"], ["a"], ["ab", "ba", "ab"], ["abc", "def", "cab", "fed", "bca"], ["aa", "a", "aaa", "aa"],
                 ["listen", "silent", "enlist", "google", "gogole"], ["x", "y", "z"]]
        for n, ln, alpha in ((8, 3, "abc"), (15, 4, "abcd"), (30, 4, "abc"), (60, 5, "abcd"), (100, 6, "abcde"), (150, 5, "ab")):
            cases.append([word(rng.randint(1, ln), alpha) for _ in range(n)])
        return cases

    def c_accounts():
        cases = [["John a@x.com b@x.com", "John c@x.com", "Mary d@x.com", "John b@x.com c@x.com"],
                 ["A a@m.com", "A b@m.com", "A a@m.com"], ["Bob z@m.com"], ["X p@m.com q@m.com", "Y q@m.com r@m.com", "Z s@m.com"],
                 ["Ann e1@m.com", "Ann e2@m.com", "Ann e3@m.com", "Ann e1@m.com e2@m.com e3@m.com"]]
        names = ["Ann", "Bob", "Cy", "Di", "Ed", "Flo"]
        for n, pool in ((6, 12), (10, 18), (20, 24), (40, 48), (80, 90), (150, 150)):
            lines = []
            for _ in range(n):
                idx = rng.randrange(len(names))
                mine = [e for e in range(pool) if e % len(names) == idx]      # an email only ever belongs to one name
                emails = rng.sample(mine, rng.randint(1, min(4, len(mine))))
                lines.append(names[idx] + " " + " ".join(f"e{e}@m.com" for e in emails))
            cases.append(lines)
        return cases

    def c_dsu():
        cases = [(5, ["union 0 1", "union 1 2", "connected 0 2", "connected 0 3", "size 0", "union 3 4", "size 4", "connected 2 4"]),
                 (1, ["size 0", "connected 0 0"]), (3, ["connected 0 1", "union 0 1", "connected 0 1", "size 1"]),
                 (4, ["union 0 1", "union 2 3", "union 1 2", "size 3", "connected 0 3"])]
        for n, m in ((6, 12), (10, 25), (20, 60), (40, 120), (80, 250), (100, 300)):
            ops = []
            for _ in range(m):
                kind = rng.choice(["union", "union", "connected", "size"])
                if kind == "size":
                    ops.append(f"size {rng.randrange(n)}")
                else:
                    ops.append(f"{kind} {rng.randrange(n)} {rng.randrange(n)}")
            ops.append(f"size {rng.randrange(n)}")
            cases.append((n, ops))
        return cases

    def c_bst_iter():
        cases = [([7, 3, 15, None, None, 9, 20], ["next", "next", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext"]),
                 ([5], ["hasNext", "next", "hasNext"]), ([2, 1, 3], ["next", "next", "next", "hasNext"]), ([3, 2, None, 1], ["hasNext", "next", "next", "next", "hasNext"])]
        for m, hi in ((6, 20), (10, 30), (20, 60), (40, 99), (70, 150), (100, 200)):
            tokens = bst_tokens(m, 1, hi)
            remaining, ops = m, []
            while remaining > 0:
                if rng.random() < 0.3:
                    ops.append("hasNext")
                else:
                    ops.append("next"); remaining -= 1
            ops.append("hasNext")
            cases.append((tokens, ops))
        return cases

    def c_pal():
        cases = ["babad", "cbbd", "a", "ab", "aaaa", "racecar", "forgeeksskeegfor", "abacdfgdcaba", "abcde", "bb", "abba", "aabbaa"]
        for n, alpha in ((12, "ab"), (30, "abc"), (80, "abcd"), (200, "ab"), (400, "abc"), (700, "ab"), (1000, "abcde")):
            cases.append(word(n, alpha))
        mid = word(300, "ab")
        cases.append(mid + mid[::-1])
        return cases

    return [
        mk("group-anagrams", "Group Anagrams", "MEDIUM", ["string", "hash-table"], [("words", "strs")], "strs", group_anagrams, c_group(),
           "Group the words that are anagrams of each other (the same letters in a different order). Write each group as one line with its words in "
           "ascending order separated by single spaces. Equal words belong to the same group.",
           "Line 1: `n`, then `n` lines, one word each.", "One group per line. The starter code sorts the lines for you.",
           ["`1 <= n <= 150`", "`1 <= length <= 6`", "Lowercase English letters"]),
        mk("accounts-merge", "Accounts Merge", "MEDIUM", ["graph", "string"], [("accounts", "strs")], "strs", accounts_merge, c_accounts(),
           "Each account line is a name followed by its emails. Two accounts belong to the same person if they share at least one email (names alone "
           "prove nothing). Merge the accounts of each person and write one line per person: the name, then all their emails in ascending order, separated by single spaces.",
           "Line 1: `n`, the number of accounts.\nThen `n` lines, each `name email1 email2 ...`.", "One merged account per line. The starter code sorts the lines for you.",
           ["`1 <= n <= 150`", "Every account has at least one email", "An email always belongs to people with the same name"]),
        mk("disjoint-set-union", "Disjoint Set Union", "MEDIUM", ["graph", "design"], [("n", "int"), ("ops", "strs")], "int[]", dsu, c_dsu(),
           "Start with `n` separate nodes `0` to `n - 1`. Run the commands in order: `union a b` joins the groups of `a` and `b`; `connected a b` reports `1` if they "
           "are in the same group, else `0`; `size a` reports how many nodes are in the group of `a`. Aim for almost constant time per command "
           "(union by size and path compression). Return the results of all `connected` and `size` commands.",
           "Line 1: `n`.\nLine 2: `m`, the number of commands.\nThen `m` lines, each one command.", "The results as space-separated integers.",
           ["`1 <= n <= 100`", "`1 <= m <= 300`", "At least one `connected` or `size` command"]),
        mk("bst-iterator", "BST Iterator", "MEDIUM", ["tree", "bst", "design"], [("root", "tree"), ("ops", "strs")], "int[]", bst_iterator, c_bst_iter(),
           "Build an iterator over a binary search tree that walks the values in ascending (in-order) order. `next` returns the next smallest value; `hasNext` "
           "returns `1` if there is one more value, else `0`. `next` is only called when a value remains. Try to use only `O(h)` extra memory, where `h` is the tree height. "
           "Return the results of all commands in order.",
           "Line 1: `n`, the number of tokens.\nLine 2: the BST in level order (`null` for a missing child).\nLine 3: `m`, the number of commands.\nThen `m` lines: `next` or `hasNext`.",
           "The results as space-separated integers.", ["`1 <= nodes <= 100`", "`1 <= val <= 200`, all distinct, a valid BST", "`1 <= m <= 300`"]),
        mk("longest-palindromic-substring", "Longest Palindromic Substring", "MEDIUM", ["string", "two-pointers"], [("s", "str")], "str", longest_pal, c_pal(),
           "Return the longest substring of `s` that reads the same forwards and backwards. If several have the longest length, return the one that starts first.",
           "A line with the string `s`.", "The longest palindromic substring.", ["`1 <= s.length <= 1000`", "Lowercase English letters"]),
    ]
