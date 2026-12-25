"""Striver A2Z batch 23: the remaining basics (sum of first N, factorials, reverse array, LCM, perfect number,
second smallest, sieve). Expected outputs come from plain reference implementations."""
from math import gcd


def make_batch(mk, rng):
    arr = lambda n, lo, hi: [rng.randint(lo, hi) for _ in range(n)]
    n_in = "Line 1: `n`."
    arr_in = "Line 1: `n`.\nLine 2: `n` space-separated integers."

    def sum_first(n):
        return sum(range(1, n + 1))

    def factorials_upto(n):
        out, f, i = [], 1, 1
        while f <= n:
            out.append(f)
            i += 1
            f *= i
        return out

    def reverse_arr(nums):
        return nums[::-1]

    def lcm_of(a, b):
        return a // gcd(a, b) * b

    def is_perfect(n):
        return n > 1 and sum(d for d in range(1, n) if n % d == 0) == n

    def second_smallest(nums):
        vals = sorted(set(nums))
        return vals[1] if len(vals) > 1 else -1

    def sieve(n):
        return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]

    return [
        mk("sum-of-first-n-numbers", "Sum of First N Numbers", "EASY", ["math", "recursion"], [("n", "int")], "int", sum_first,
           [1, 2, 3, 5, 10, 100, 999, 5000, 10000, 7, 64],
           "Return `1 + 2 + ... + n`. Try both a recursive solution and the closed form `n * (n + 1) / 2`.",
           n_in, "The sum.", ["`1 <= n <= 10^4`"]),
        mk("factorial-numbers-not-greater-than-n", "Factorial Numbers Not Greater Than N", "EASY", ["math", "recursion"], [("n", "int")], "int[]", factorials_upto,
           [1, 2, 3, 6, 7, 24, 100, 120, 719, 720, 5040, 100000, 1000000000, 999999999, 479001600, 479001599],
           "Return every factorial (`1!, 2!, 3!, ...`) that is less than or equal to `n`, in increasing order. `1` counts once.",
           n_in, "The factorials, space separated.", ["`1 <= n <= 10^9`"]),
        mk("reverse-an-array", "Reverse an Array", "EASY", ["array", "two-pointers"], [("nums", "int[]")], "int[]", reverse_arr,
           [[1], [1, 2], [1, 2, 3], [5, -4, 3, 0, 9], [7, 7, 7]] + [arr(n, -1000, 1000) for n in (10, 100, 1000, 999)],
           "Return `nums` in reverse order. Do it with two pointers that swap the ends and move inward.",
           arr_in, "The reversed array, space separated.", ["`1 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`"]),
        mk("lcm-of-two-numbers", "LCM of Two Numbers", "EASY", ["math"], [("a", "int"), ("b", "int")], "int", lcm_of,
           [(4, 6), (1, 1), (7, 13), (12, 18), (100, 75), (10000, 9999), (9973, 9967), (5040, 720), (2, 10000), (36, 48), (21, 6)],
           "Return the least common multiple of `a` and `b`. Use `lcm = a / gcd(a, b) * b`.",
           "Line 1: `a`.\nLine 2: `b`.", "The LCM.", ["`1 <= a, b <= 10^4`"]),
        mk("perfect-number", "Perfect Number", "EASY", ["math"], [("n", "int")], "bool", is_perfect,
           [1, 2, 6, 28, 12, 496, 8128, 33550336, 100, 27, 9999, 1000, 33550335, 8191, 500000],
           "A perfect number equals the sum of its proper divisors (all positive divisors except itself). Return `true` if `n` is perfect, in `O(sqrt(n))` time.",
           n_in, "`true` or `false`.", ["`1 <= n <= 10^8`"]),
        mk("second-smallest-element", "Second Smallest Element", "EASY", ["array"], [("nums", "int[]")], "int", second_smallest,
           [[1], [2, 2], [3, 1, 2], [5, 5, 4], [1, 2, 3, 4, 5], [-1, -1, -2, 0], [9, 9, 9, 8]] + [arr(n, -50, 50) for n in (5, 20, 100, 500)] + [arr(300, 0, 2)],
           "Return the second smallest **distinct** value in `nums`, or `-1` if there are fewer than two distinct values. Solve it in one pass.",
           arr_in, "The value, or `-1`.", ["`1 <= n <= 1000`", "`-10^4 <= nums[i] <= 10^4`"]),
        mk("sieve-of-eratosthenes", "Sieve of Eratosthenes", "MEDIUM", ["math", "number-theory"], [("n", "int")], "int[]", sieve,
           [2, 3, 4, 10, 30, 97, 100, 1000, 9973, 10000, 20, 50000, 100000],
           "Return all prime numbers less than or equal to `n` in increasing order, using the Sieve of Eratosthenes in `O(n log log n)`.",
           n_in, "The primes, space separated.", ["`2 <= n <= 10^5`"]),
    ]
