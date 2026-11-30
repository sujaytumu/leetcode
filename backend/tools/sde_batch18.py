"""Striver sheets batch 18: the last pointer-heavy classics.

  randlist  - a list whose nodes also have a `random` pointer; the judge checks the copy is a real deep copy
              (it prints INVALID when the copy reuses an original node or a random pointer leaves the copy)
  flatlist  - a multi-level list: `next` links the head of each sorted chain, each chain is linked through `bottom`
Morris traversals return the same values as the ordinary traversals; the point is the O(1) extra space technique.
"""


class _Node:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]

    # ------------------------------------------------------------------ references
    def clone_random(arg):
        vals, rands = arg
        return list(zip(vals, rands))

    def flatten(rows):
        return sorted(v for row in rows for v in row)

    def build(tokens):
        root = _Node(tokens[0])
        queue, i, qi = [root], 1, 0
        while qi < len(queue) and i < len(tokens):
            node = queue[qi]; qi += 1
            if i < len(tokens) and tokens[i] is not None:
                node.left = _Node(tokens[i]); queue.append(node.left)
            i += 1
            if i < len(tokens) and tokens[i] is not None:
                node.right = _Node(tokens[i]); queue.append(node.right)
            i += 1
        return root

    def inorder(tokens):
        out = []

        def go(x):
            if x:
                go(x.left); out.append(x.val); go(x.right)
        go(build(tokens))
        return out

    def preorder(tokens):
        out = []

        def go(x):
            if x:
                out.append(x.val); go(x.left); go(x.right)
        go(build(tokens))
        return out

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

    def c_tree():
        cases = [[1, None, 2, 3], [1], [1, 2, 3, 4, 5, None, 8, None, None, 6, 7, 9], [5, 3, 8, 1, 4, 7, 9], [2, 1], [2, None, 3], [4, 2, None, 1, 3]]
        for m in (6, 12, 25, 50, 80, 100):
            cases.append(tree_tokens(m))
        return cases

    def c_random():
        cases = [(([7, 13, 11, 10, 1], [-1, 0, 4, 2, 0]),), (([1, 2], [1, 1]),), (([3, 3, 3], [-1, -1, -1]),), (([5], [0]),), (([9], [-1]),), (([], []),),
                 (([1, 2, 3, 4], [3, 2, 1, 0]),)]
        for n, hi in ((6, 20), (12, 50), (25, 100), (60, 100), (120, 1000), (200, 1000)):
            cases.append(((arr(n, 0, hi), [rng.randint(-1, n - 1) for _ in range(n)]),))
        return cases

    def c_flatten():
        cases = [[[5, 7, 8, 30], [10, 20], [19, 22, 50], [28, 35, 40, 45]], [[1]], [[1, 2, 3]], [[1], [2], [3]], [[3, 4], [1, 2]], [[1, 1], [1, 1]], [[2, 4, 6, 8], [1, 3, 5, 7]]]
        for m, ln, hi in ((3, 4, 20), (5, 5, 50), (8, 6, 100), (15, 8, 200), (30, 10, 1000), (50, 12, 1000)):
            cases.append([sorted(arr(rng.randint(1, ln), 0, hi)) for _ in range(m)])
        return cases

    return [
        mk("clone-linked-list-with-random-pointer", "Clone a Linked List with Random Pointer", "MEDIUM", ["linked-list", "hash-table"], [("head", "randlist")], "randlist",
           clone_random, c_random(),
           "Every node has a `next` pointer and a `random` pointer that points to any node of the list or to `null`. Build a **deep copy**: brand-new nodes with the same "
           "values, where `next` and `random` of the copy point to nodes of the copy (never to the original). The copy is printed one node per line as `value randomIndex`, "
           "where `randomIndex` is the position of the node's random target in the copy (`-1` for `null`). If the copy reuses an original node, `INVALID` is printed instead. "
           "Try `O(1)` extra space by weaving the copies between the originals.",
           "Line 1: `n`, the number of nodes (`0` means an empty list).\nLine 2: the `n` node values.\nLine 3: for each node, the index of its random target, or `-1`.",
           "One line per node of the copy: `value randomIndex`.", ["`0 <= n <= 200`", "`0 <= value <= 1000`", "`-1 <= random index < n`"]),
        mk("flatten-a-linked-list", "Flatten a Linked List", "MEDIUM", ["linked-list", "divide-and-conquer"], [("head", "flatlist")], "flatlist", flatten, c_flatten(),
           "A multi-level list: the `next` pointers connect the head nodes of several chains, and every node also has a `bottom` pointer that continues its own chain. "
           "Every chain is sorted in ascending order. Flatten everything into one sorted list linked **only through `bottom`** and return its head (set `next` to `null`).",
           "Line 1: `m`, the number of chains.\nThen `m` lines: the values of one chain from top to bottom, in ascending order.",
           "The flattened values in order, space separated.", ["`1 <= m <= 50`", "`1 <= chain length <= 12`", "`0 <= value <= 1000`, each chain ascending"]),
        mk("morris-inorder-traversal", "Morris Inorder Traversal", "MEDIUM", ["tree"], [("root", "tree")], "int[]", inorder, c_tree(),
           "Return the in-order traversal (left, node, right) of a binary tree using **Morris traversal**: temporarily link each node's in-order predecessor back to the node "
           "so no stack or recursion is needed (`O(1)` extra space). The tree must be left unchanged when you finish.",
           "Line 1: `n`, the number of tokens.\nLine 2: the tree in level order (`null` for a missing child).", "The in-order values, space separated.",
           ["`1 <= nodes <= 100`", "`0 <= val <= 99`"]),
        mk("morris-preorder-traversal", "Morris Preorder Traversal", "MEDIUM", ["tree"], [("root", "tree")], "int[]", preorder, c_tree(),
           "Return the pre-order traversal (node, left, right) of a binary tree using **Morris traversal** in `O(1)` extra space: record a node when you first arrive at it "
           "(the moment you create its thread). The tree must be left unchanged when you finish.",
           "Line 1: `n`, the number of tokens.\nLine 2: the tree in level order (`null` for a missing child).", "The pre-order values, space separated.",
           ["`1 <= nodes <= 100`", "`0 <= val <= 99`"]),
    ]
