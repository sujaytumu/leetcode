"""Striver sheets batch 21: Steps by Knight (graph BFS on a board) and Printing the Longest Increasing Subsequence.

The printed LIS must be unique, so the statement asks for the lexicographically smallest one.
Each expected output comes from a plain reference implementation; the optimal C++ answers are checked against it.
"""
from collections import deque


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]

    # ------------------------------------------------------------------ references
    def knight(n, kx, ky, tx, ty):
        dist = {(kx, ky): 0}
        queue = deque([(kx, ky)])
        while queue:
            x, y = queue.popleft()
            if (x, y) == (tx, ty):
                return dist[(x, y)]
            for dx, dy in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
                nx, ny = x + dx, y + dy
                if 1 <= nx <= n and 1 <= ny <= n and (nx, ny) not in dist:
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    queue.append((nx, ny))
        return -1

    def smallest_lis(nums):
        n = len(nums)
        starts = [1] * n                                   # longest increasing subsequence starting at i
        for i in range(n - 1, -1, -1):
            for j in range(i + 1, n):
                if nums[j] > nums[i]:
                    starts[i] = max(starts[i], starts[j] + 1)
        best = max(starts)
        out, last_value, last_index = [], None, -1
        for need in range(best, 0, -1):                    # pick the smallest value that still allows `need` more elements
            choice = None
            for j in range(last_index + 1, n):
                if starts[j] == need and (last_value is None or nums[j] > last_value):
                    if choice is None or nums[j] < nums[choice]:
                        choice = j
            out.append(nums[choice]); last_value, last_index = nums[choice], choice
        return out

    # ------------------------------------------------------------------ cases
    def c_knight():
        cases = [(6, 4, 5, 1, 1), (8, 1, 1, 8, 8), (1, 1, 1, 1, 1), (2, 1, 1, 2, 2), (3, 2, 2, 1, 1), (3, 1, 1, 3, 3), (4, 1, 1, 4, 4), (5, 3, 3, 3, 3), (8, 4, 4, 5, 6), (5, 1, 1, 2, 3)]
        for n in (6, 10, 15, 25, 40, 50, 50, 30):
            cases.append((n, rng.randint(1, n), rng.randint(1, n), rng.randint(1, n), rng.randint(1, n)))
        return cases

    def c_lis():
        cases = [[10, 9, 2, 5, 3, 7, 101, 18], [0, 1, 0, 3, 2, 3], [7, 7, 7, 7], [1], [5, 4, 3, 2, 1], [1, 2, 3, 4, 5], [3, 1, 2], [2, 1, 3, 2, 4, 3, 5], [4, 10, 4, 3, 8, 9]]
        for n, hi in ((10, 20), (20, 30), (40, 50), (80, 100), (200, 300), (500, 1000), (1000, 1000), (1000, 40)):
            cases.append(arr(n, 1, hi))
        return cases

    return [
        mk("steps-by-knight", "Steps by Knight", "MEDIUM", ["graph", "matrix"], [("n", "int"), ("kx", "int"), ("ky", "int"), ("tx", "int"), ("ty", "int")], "int", knight, c_knight(),
           "A knight stands on square `(kx, ky)` of an `n x n` chessboard (rows and columns are numbered from 1). A knight moves two squares in one direction and one square sideways "
           "(eight possible moves) and must stay on the board. Return the minimum number of moves to reach `(tx, ty)`, or `-1` if it cannot.",
           "Line 1: `n`.\nLine 2: `kx`.\nLine 3: `ky`.\nLine 4: `tx`.\nLine 5: `ty`.", "The minimum number of moves, or `-1`.",
           ["`1 <= n <= 50`", "`1 <= kx, ky, tx, ty <= n`"]),
        mk("print-longest-increasing-subsequence", "Print the Longest Increasing Subsequence", "MEDIUM", ["array", "dynamic-programming"], [("nums", "int[]")], "int[]", smallest_lis, c_lis(),
           "Return an actual longest strictly increasing subsequence of `nums` (not just its length). Several can exist, so return the **lexicographically smallest** one: "
           "compare them value by value, and the first difference decides.",
           "Line 1: `n`.\nLine 2: `n` space-separated integers.", "The subsequence, space separated.", ["`1 <= n <= 1000`", "`1 <= nums[i] <= 1000`"]),
    ]
