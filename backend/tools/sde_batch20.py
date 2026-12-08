"""Striver sheets batch 20: Clone Graph and Populating Next Right Pointers (two new judge kinds).

  gnode - an undirected graph given as an adjacency list (row i = neighbours of node i + 1, 1-based). The judge prints the returned
          copy as "value: sorted neighbours" lines, or INVALID when the copy reuses an original node.
  ntree - a binary tree whose nodes also have a `next` pointer. The judge walks every level through the `next` pointers and prints
          the values with a `#` after each level, so a wrong or missing link changes the output.
"""


class _Node:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]

    # ------------------------------------------------------------------ references
    def clone_graph(adj):
        return [sorted(row) for row in adj]

    def levels(tokens):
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
        out, frontier = [], [root]
        while frontier:
            out.append([n.val for n in frontier])
            frontier = [c for n in frontier for c in (n.left, n.right) if c]
        return out

    # ------------------------------------------------------------------ cases
    def graph(n, extra):
        edges = set()
        for v in range(2, n + 1):                       # a random spanning tree keeps the graph connected
            u = rng.randint(1, v - 1)
            edges.add((u, v))
        for _ in range(extra):
            a, b = rng.randint(1, n), rng.randint(1, n)
            if a != b:
                edges.add((min(a, b), max(a, b)))
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a - 1].append(b)
            adj[b - 1].append(a)
        rows = [sorted(r) for r in adj]
        for r in rows:                                   # shuffle so a solution cannot rely on sorted input
            rng.shuffle(r)
        return rows

    def c_graph():
        cases = [[[2, 4], [1, 3], [2, 4], [1, 3]], [[]], [], [[2], [1]], [[2, 3], [1, 3], [1, 2]], [[2, 3, 4], [1], [1], [1]], [[2], [1, 3], [2, 4], [3]]]
        for n, extra in ((5, 2), (8, 6), (15, 12), (30, 30), (60, 80), (100, 150), (100, 0)):
            cases.append(graph(n, extra))
        return cases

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

    def perfect(depth):
        return [rng.randint(0, 99) for _ in range(2 ** depth - 1)]

    def c_tree():
        cases = [[1, 2, 3, 4, 5, 6, 7], [1], [1, 2], [1, None, 2], [1, 2, 3, 4, 5, None, 7], [2, 1, 3, 0, 7, 9, 1, 2, None, 1, 0, None, None, 8, 8, None, None, None, None, 7]]
        for d in (2, 3, 4, 5):
            cases.append(perfect(d))
        for m in (8, 20, 50, 100):
            cases.append(tree_tokens(m))
        return cases

    return [
        mk("clone-graph", "Clone Graph", "MEDIUM", ["graph", "hash-table"], [("node", "gnode")], "gnode", clone_graph, c_graph(),
           "Given a node of a connected undirected graph, return a **deep copy** of the whole graph: brand-new nodes with the same values and the same connections. "
           "Node values are `1` to `n`. The graph is given as an adjacency list (row `i` lists the neighbours of node `i`). The copy is printed one node per line as "
           "`value: neighbours` with the neighbours in ascending order; if the copy reuses an original node, `INVALID` is printed instead.",
           "Line 1: `n`, the number of nodes (`0` means an empty graph).\nThen `n` lines: line `i` holds the neighbours of node `i`, separated by spaces (empty when there are none).",
           "One line per node of the copy: `value: neighbours`.", ["`0 <= n <= 100`", "Node values are `1` to `n`", "No self loops or repeated edges; the graph is connected"]),
        mk("populating-next-right-pointers-in-each-node", "Populating Next Right Pointers in Each Node", "MEDIUM", ["tree"], [("root", "ntree")], "ntree", levels, c_tree(),
           "Every node of a binary tree has `left`, `right` and `next` pointers, and all `next` pointers start as `null`. Set each `next` pointer to the node immediately to its right "
           "on the same level (the last node of a level keeps `null`). Return the root. The tree is printed level by level following the `next` pointers, with a `#` after every level. "
           "Try `O(1)` extra space (you may use the `next` pointers you have already set).",
           "Line 1: `n`, the number of tokens.\nLine 2: the tree in level order (`null` for a missing child).", "The values of each level, each level followed by `#`.",
           ["`1 <= nodes <= 100`", "`0 <= val <= 99`"]),
    ]
