"""Striver A2Z batch 13: XOR of numbers in a range (the one sheet problem still missing).

Expected outputs come from XOR-ing every value in the range, independently of the O(1) answer.
"""


def make_batch(mk, rng):
    def xor_range(lo, hi):
        res = 0
        for v in range(lo, hi + 1):
            res ^= v
        return res

    cases = [(1, 4), (3, 5), (0, 0), (5, 5), (0, 7), (4, 4), (1, 1000)]
    cases += [(lo, lo + rng.randint(0, 3000)) for lo in (2, 17, 255, 1000, 65535, 999999, 100000000)]
    return [
        mk("xor-of-numbers-in-a-range", "XOR of Numbers in a Given Range", "EASY", ["math", "bit-manipulation"],
           [("l", "int"), ("r", "int")], "int", xor_range, cases,
           "Return `l XOR (l+1) XOR ... XOR r`. Aim for `O(1)` time.", "Line 1: `l`.\nLine 2: `r`.", "The XOR of the whole range.",
           ["`0 <= l <= r <= 10^9`"]),
    ]
