"""Striver sheets batch 22: the classic sorting basics (selection, bubble, insertion, quick sort), Previous Smaller Element
and Print the Subarray with the Maximum Sum.

The sorting problems expect the named algorithm in spirit (the judge only checks the sorted output), so the statement says
which one to write. Expected outputs come from plain reference implementations; the C++ answers are checked against them.
"""


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]

    # ------------------------------------------------------------------ references
    def ref_sort(nums):
        return sorted(nums)

    def prev_smaller(nums):
        out = []
        for i, x in enumerate(nums):
            j = i - 1
            while j >= 0 and nums[j] >= x:
                j -= 1
            out.append(nums[j] if j >= 0 else -1)
        return out

    def max_sum_subarray(nums):
        # brute force: best sum; ties go to the earliest start, then the shortest length
        best, best_i, best_j = None, 0, 0
        for i in range(len(nums)):
            total = 0
            for j in range(i, len(nums)):
                total += nums[j]
                if best is None or total > best:
                    best, best_i, best_j = total, i, j
        return nums[best_i:best_j + 1]

    # ------------------------------------------------------------------ cases
    def sort_cases():
        cases = [[5, 2, 3, 1], [5, 1, 1, 2, 0, 0], [1], [2, 1], [3, 3, 3], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [-1, -2, 0, 7, -7]]
        for n, lo, hi in ((7, -20, 20), (30, -100, 100), (100, -1000, 1000), (300, -10000, 10000), (1000, -10000, 10000), (1000, -5, 5), (1000, 1, 2)):
            cases.append(arr(n, lo, hi))
        cases.append(sorted(arr(500, -10000, 10000)))
        cases.append(sorted(arr(500, -10000, 10000), reverse=True))
        return cases

    def c_prev_smaller():
        cases = [[4, 5, 2, 10, 8], [3, 2, 1], [1, 2, 3], [5], [2, 2, 2], [1, 3, 2, 4, 3], [7, 1, 7, 1, 7], [-3, 4, -5, 6, -7]]
        for n, lo, hi in ((10, 1, 20), (30, -50, 50), (100, 1, 100), (500, -1000, 1000), (1000, 1, 1000), (1000, 1, 3), (1000, -10000, 10000)):
            cases.append(arr(n, lo, hi))
        cases.append(list(range(1, 501)))
        cases.append(list(range(500, 0, -1)))
        return cases

    def c_max_sub():
        cases = [[-2, 1, -3, 4, -1, 2, 1, -5, 4], [1], [-1], [5, 4, -1, 7, 8], [-3, -1, -2], [0, 0, 0], [1, -1, 1], [2, -2, 3], [-1, 0, -2], [3, -4, 3], [4, -1, -1, 4, -9, 6]]
        for n, lo, hi in ((10, -10, 10), (30, -50, 50), (100, -100, 100), (300, -1000, 1000), (1000, -1000, 1000), (1000, -5, 5), (1000, -3, 4)):
            cases.append(arr(n, lo, hi))
        cases.append(arr(500, 0, 3))
        return cases

    sort_in = "Line 1: `n`.\nLine 2: `n` space-separated integers."
    sort_out = "The sorted array, space separated."
    sort_cons = ["`1 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`"]
    return [
        mk("selection-sort", "Selection Sort", "EASY", ["array", "sorting"], [("nums", "int[]")], "int[]", ref_sort, sort_cases(),
           "Sort `nums` in ascending order with **selection sort**: repeatedly find the smallest element of the unsorted part and swap it to the front of that part.",
           sort_in, sort_out, sort_cons),
        mk("bubble-sort", "Bubble Sort", "EASY", ["array", "sorting"], [("nums", "int[]")], "int[]", ref_sort, sort_cases(),
           "Sort `nums` in ascending order with **bubble sort**: repeatedly swap adjacent elements that are out of order, so the largest element of the unsorted part bubbles to its end. "
           "Stop early when a full pass makes no swap.",
           sort_in, sort_out, sort_cons),
        mk("insertion-sort", "Insertion Sort", "EASY", ["array", "sorting"], [("nums", "int[]")], "int[]", ref_sort, sort_cases(),
           "Sort `nums` in ascending order with **insertion sort**: take each element in turn and shift it left into its place inside the already sorted prefix.",
           sort_in, sort_out, sort_cons),
        mk("quick-sort", "Quick Sort", "MEDIUM", ["array", "sorting", "divide-and-conquer"], [("nums", "int[]")], "int[]", ref_sort, sort_cases(),
           "Sort `nums` in ascending order with **quick sort**: pick a pivot, partition the array around it, and sort the two sides recursively. "
           "Many equal values must not slow it down, so handle duplicates well.",
           sort_in, sort_out, sort_cons),
        mk("previous-smaller-element", "Previous Smaller Element", "MEDIUM", ["array", "stack", "monotonic-stack"], [("nums", "int[]")], "int[]", prev_smaller, c_prev_smaller(),
           "For every index `i`, find the nearest element to its **left** that is strictly smaller than `nums[i]`. Return that value for each index, or `-1` when there is none.",
           "Line 1: `n`.\nLine 2: `n` space-separated integers.", "`n` space-separated integers, the answer for each index.",
           ["`1 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`"]),
        mk("print-subarray-with-maximum-sum", "Print the Subarray with the Maximum Sum", "MEDIUM", ["array", "dynamic-programming"], [("nums", "int[]")], "int[]", max_sum_subarray, c_max_sub(),
           "Return the contiguous non-empty subarray of `nums` with the largest sum (not just the sum). Several can tie, so return the one that **starts earliest**; "
           "if that still leaves a tie, the **shortest** of them.",
           "Line 1: `n`.\nLine 2: `n` space-separated integers.", "The subarray, space separated.", ["`1 <= n <= 1000`", "`-1000 <= nums[i] <= 1000`"]),
    ]
