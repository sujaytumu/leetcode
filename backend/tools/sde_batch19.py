"""Striver sheets batch 19: the remaining classics that fit the existing judge kinds.

Trie II, the array-based stack and queue are command streams (every problem reads stdin and prints stdout);
Serialize / Deserialize Binary Tree use a fixed text format so the answer can be checked.
Each expected output comes from a plain reference implementation; the optimal C++ answers are checked against it.
"""


class _Node:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    word = lambda n, alpha: "".join(rng.choice(alpha) for _ in range(n))

    # ------------------------------------------------------------------ references
    def trie_ii(ops):
        words, out = [], []                      # a plain list of the stored words: easy to trust
        for line in ops:
            kind, w = line.split()
            if kind == "insert":
                words.append(w)
            elif kind == "erase":
                words.remove(w)
            elif kind == "countWordsEqualTo":
                out.append(words.count(w))
            else:
                out.append(sum(1 for x in words if x.startswith(w)))
        return out

    def stack_array(capacity, ops):
        st, out = [], []
        for line in ops:
            parts = line.split()
            if parts[0] == "push":
                if len(st) < capacity:
                    st.append(int(parts[1])); out.append(1)
                else:
                    out.append(0)
            elif parts[0] == "pop":
                out.append(st.pop() if st else -1)
            elif parts[0] == "top":
                out.append(st[-1] if st else -1)
            elif parts[0] == "size":
                out.append(len(st))
            else:
                out.append(0 if st else 1)
        return out

    def queue_array(capacity, ops):
        q, out = [], []
        for line in ops:
            parts = line.split()
            if parts[0] == "push":
                if len(q) < capacity:
                    q.append(int(parts[1])); out.append(1)
                else:
                    out.append(0)
            elif parts[0] == "pop":
                out.append(q.pop(0) if q else -1)
            elif parts[0] == "front":
                out.append(q[0] if q else -1)
            elif parts[0] == "size":
                out.append(len(q))
            else:
                out.append(0 if q else 1)
        return out

    def serialize(tokens):
        return ",".join("null" if v is None else str(v) for v in tokens)

    def deserialize(data):
        return [None if t == "null" else int(t) for t in data.split(",")]

    def rabin_karp(text, pattern):
        return [i for i in range(len(text) - len(pattern) + 1) if text[i:i + len(pattern)] == pattern]

    # ------------------------------------------------------------------ cases
    def tree_tokens(m, lo=0, hi=99):
        root = _Node(rng.randint(lo, hi))
        slots = [(root, "left"), (root, "right")]
        for _ in range(m - 1):
            node, side = slots.pop(rng.randrange(len(slots)))
            child = _Node(rng.randint(lo, hi))
            setattr(node, side, child)
            slots += [(child, "left"), (child, "right")]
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

    def c_trie_ii():
        cases = [["insert apple", "insert apple", "countWordsEqualTo apple", "countWordsStartingWith app", "erase apple", "countWordsEqualTo apple", "countWordsStartingWith apple"],
                 ["insert a", "countWordsStartingWith b", "countWordsEqualTo a"], ["insert ab", "insert abc", "insert abd", "countWordsStartingWith ab", "erase abc", "countWordsStartingWith ab", "countWordsEqualTo abc"]]
        for m, wl, alpha in ((12, 3, "ab"), (30, 4, "abc"), (60, 5, "ab"), (120, 6, "abc"), (200, 6, "abcd"), (300, 8, "ab")):
            stored, ops = [], []
            for _ in range(m):
                roll = rng.random()
                if roll < 0.4 or not stored:
                    w = word(rng.randint(1, wl), alpha); stored.append(w); ops.append(f"insert {w}")
                elif roll < 0.55:
                    w = rng.choice(stored); stored.remove(w); ops.append(f"erase {w}")
                elif roll < 0.8:
                    ops.append(f"countWordsEqualTo {rng.choice(stored) if rng.random() < 0.6 else word(rng.randint(1, wl), alpha)}")
                else:
                    w = rng.choice(stored)
                    ops.append(f"countWordsStartingWith {w[:rng.randint(1, len(w))] if rng.random() < 0.7 else word(rng.randint(1, wl), alpha)}")
            ops.append(f"countWordsStartingWith {word(1, alpha)}")
            cases.append(ops)
        return cases

    def c_stack():
        cases = [(2, ["push 1", "push 2", "push 3", "top", "size", "pop", "pop", "pop", "isEmpty", "top"]), (1, ["isEmpty", "push 5", "isEmpty", "push 6", "pop", "pop"]),
                 (3, ["push 1", "push 2", "size", "top"])]
        for cap, n in ((2, 15), (3, 25), (5, 50), (8, 100), (20, 200), (50, 300)):
            ops = []
            for _ in range(n):
                kind = rng.choice(["push", "push", "pop", "top", "size", "isEmpty"])
                ops.append(f"push {rng.randint(-1000, 1000)}" if kind == "push" else kind)
            cases.append((cap, ops))
        return cases

    def c_queue():
        cases = [(2, ["push 1", "push 2", "push 3", "front", "size", "pop", "push 4", "pop", "pop", "pop", "isEmpty", "front"]), (1, ["isEmpty", "push 5", "push 6", "front", "pop", "pop"]),
                 (3, ["push 1", "push 2", "size", "front"])]
        for cap, n in ((2, 15), (3, 25), (5, 50), (8, 100), (20, 200), (50, 300)):
            ops = []
            for _ in range(n):
                kind = rng.choice(["push", "push", "pop", "front", "size", "isEmpty"])
                ops.append(f"push {rng.randint(-1000, 1000)}" if kind == "push" else kind)
            cases.append((cap, ops))
        return cases

    def c_serialize():
        cases = [[1, 2, 3, None, None, 4, 5], [1], [1, 2], [1, None, 2], [1, None, 2, None, 3], [5, 3, 8, 1, 4, 7, 9], [1, 2, 3, 4, None, None, 5]]
        for m in (6, 12, 25, 50, 80, 100):
            cases.append(tree_tokens(m))
        return cases

    def c_deserialize():
        return [serialize(t) for t in c_serialize()]

    def c_rabin():
        cases = [("abracadabra", "abra"), ("aaaaa", "aa"), ("hello", "xyz"), ("abc", "abc"), ("abc", "abcd"), ("ababab", "ab"), ("mississippi", "issi"), ("a", "a")]
        for n, m, alpha in ((15, 2, "ab"), (40, 3, "abc"), (100, 3, "ab"), (300, 4, "abc"), (600, 5, "ab"), (1000, 6, "abc")):
            text = word(n, alpha)
            pat = text[rng.randint(0, n - m):][:m] if rng.random() < 0.8 else word(m, alpha)
            cases.append((text, pat))
        return cases

    return [
        mk("implement-trie-ii", "Implement Trie II", "MEDIUM", ["string", "trie", "design"], [("ops", "strs")], "int[]", trie_ii, c_trie_ii(),
           "A trie that supports duplicates. Run the commands: `insert w` adds one copy of the word; `erase w` removes one copy (the word is guaranteed to be stored); "
           "`countWordsEqualTo w` reports how many copies of exactly `w` are stored; `countWordsStartingWith p` reports how many stored words start with `p`. "
           "Return the results of all count commands, in order.",
           "Line 1: `m`, the number of commands.\nThen `m` lines, each `command word`.", "The results as space-separated integers.",
           ["`1 <= m <= 300`", "`1 <= length <= 8`", "Lowercase English letters", "At least one count command"]),
        mk("implement-stack-using-array", "Implement Stack using Array", "EASY", ["stack", "design"], [("capacity", "int"), ("ops", "strs")], "int[]", stack_array, c_stack(),
           "Build a stack on a fixed-size array of the given `capacity`. Every command prints one number: `push x` prints `1` if stored or `0` if the stack is full; "
           "`pop` prints the removed value, or `-1` if empty; `top` prints the top value, or `-1` if empty; `size` prints the number of values; `isEmpty` prints `1` or `0`.",
           "Line 1: `capacity`.\nLine 2: `m`, the number of commands.\nThen `m` lines, each one command.", "One number per command, space separated.",
           ["`1 <= capacity <= 50`", "`1 <= m <= 300`", "`-1000 <= x <= 1000`"]),
        mk("implement-queue-using-array", "Implement Queue using Array", "EASY", ["stack", "design"], [("capacity", "int"), ("ops", "strs")], "int[]", queue_array, c_queue(),
           "Build a queue on a fixed-size array of the given `capacity` (reuse freed slots: a circular buffer). Every command prints one number: `push x` prints `1` if stored or `0` "
           "if the queue is full; `pop` prints the removed front value, or `-1` if empty; `front` prints the front value, or `-1` if empty; `size` prints the number of values; "
           "`isEmpty` prints `1` or `0`.",
           "Line 1: `capacity`.\nLine 2: `m`, the number of commands.\nThen `m` lines, each one command.", "One number per command, space separated.",
           ["`1 <= capacity <= 50`", "`1 <= m <= 300`", "`-1000 <= x <= 1000`"]),
        mk("serialize-binary-tree", "Serialize a Binary Tree", "HARD", ["tree", "design"], [("root", "tree")], "str", serialize, c_serialize(),
           "Turn a binary tree into a string: its nodes in level order separated by commas, writing `null` for a missing child, with the trailing `null`s removed. "
           "For example the tree with root 1, children 2 and 3, where 3 has a left child 4, becomes `1,2,3,null,null,4`.",
           "Line 1: `n`, the number of tokens.\nLine 2: the tree in level order (`null` for a missing child).", "The serialized string.", ["`1 <= nodes <= 100`", "`0 <= val <= 99`"]),
        mk("deserialize-binary-tree", "Deserialize a Binary Tree", "HARD", ["tree", "design"], [("data", "str")], "tree", deserialize, c_deserialize(),
           "Rebuild a binary tree from its serialized form: node values in level order separated by commas, `null` for a missing child, trailing `null`s removed. "
           "Return the root of the tree.",
           "A line with the serialized string.", "The tree in level order (`null` for a missing child).", ["`1 <= nodes <= 100`", "`0 <= val <= 99`"]),
        mk("rabin-karp-pattern-search", "Rabin-Karp Pattern Search", "MEDIUM", ["string", "hash-table"], [("text", "str"), ("pattern", "str")], "int[]", rabin_karp, c_rabin(),
           "Find every position where `pattern` occurs in `text` (occurrences may overlap) using a rolling hash, the Rabin-Karp idea: hash the pattern, slide a window over "
           "the text updating its hash in `O(1)`, and compare the characters only when the hashes match. Return the 0-based starting positions in increasing order.",
           "Line 1: `text`.\nLine 2: `pattern`.", "The starting positions, space separated (an empty line if there is none).",
           ["`1 <= pattern.length <= text.length <= 1000`", "Lowercase English letters"]),
    ]
