"""Recursion as a data structure: calls counted, depth measured, frames paid for."""

import sys
import time
import tracemalloc
from functools import lru_cache

print("== default recursion limit and the real depth it allows")
print("sys.getrecursionlimit():", sys.getrecursionlimit())


def depth(n):
    if n == 0:
        raise RuntimeError("bottom")
    return depth(n - 1)


def max_depth():
    """Largest n for which depth(n) completes before RecursionError."""
    def works(n):
        try:
            depth(n)
        except RecursionError:
            return False
        except RuntimeError:
            return True
        return True

    lo, hi = 1, 64
    while works(hi):
        lo, hi = hi, hi * 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if works(mid):
            lo = mid
        else:
            hi = mid
    return lo


print("deepest successful call chain:", max_depth())

print("\n== every call is a frame, and frames are not free")
def sum_recursive(data):
    if not data:
        return 0
    return data[0] + sum_recursive(data[1:])


def sum_loop(data):
    total = 0
    for value in data:
        total += value
    return total


data = list(range(900))
tracemalloc.start()
t0 = time.perf_counter()
sum_recursive(data)
rec_time = time.perf_counter() - t0
rec_peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()

data = list(range(900))
tracemalloc.start()
t0 = time.perf_counter()
sum_loop(data)
loop_time = time.perf_counter() - t0
loop_peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()

print(f"900 elements, recursive: {rec_time*1e6:8.0f} us, peak {rec_peak/1024:6.1f} KB")
print(f"900 elements, loop:      {loop_time*1e6:8.0f} us, peak {loop_peak/1024:6.1f} KB")
print(f"recursion cost {rec_time/loop_time:.0f}x time and {rec_peak/loop_peak:.0f}x memory")

print("\n== counting calls: the exponential trap")
calls = 0


def fib(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


for n in (10, 15, 20, 25):
    calls = 0
    t0 = time.perf_counter()
    value = fib(n)
    elapsed = time.perf_counter() - t0
    print(f"fib({n:2}) = {value:6} with {calls:7} calls, {elapsed*1e3:8.3f} ms, calls/answer = {calls/value:1.1f}")

print("\n== memoisation: same recursion, linear calls")
@lru_cache(maxsize=None)
def fib_memo(n):
    if n < 2:
        return n
    return fib_memo(n - 1) + fib_memo(n - 2)


fib_memo.cache_clear()
t0 = time.perf_counter()
value = fib_memo(200)
elapsed = time.perf_counter() - t0
info = fib_memo.cache_info()
print(f"fib_memo(200) = {value}")
print(f"time {elapsed*1e3:.3f} ms | cache_info: hits={info.hits} misses={info.misses}")

print("\n== recursive duplicate check: the book's unique3 blow-up")
def unique3(S, start, stop):
    global calls
    calls += 1
    if stop - start <= 1:
        return True
    elif not unique3(S, start, stop - 1):
        return False
    elif not unique3(S, start + 1, stop):
        return False
    else:
        return S[start] != S[stop - 1]


for n in (5, 10, 15, 20):
    calls = 0
    t0 = time.perf_counter()
    unique3(list(range(n)), 0, n)
    elapsed = time.perf_counter() - t0
    print(f"n={n:2}: {calls:8} calls, {elapsed*1e3:9.3f} ms (2^n = {2**n})")

print("\n== binary search: depth is the log, not the size")
search_calls = 0


def binary_search(data, target, lo, hi):
    global search_calls
    search_calls += 1
    if lo > hi:
        return False
    mid = (lo + hi) // 2
    if data[mid] == target:
        return True
    if data[mid] < target:
        return binary_search(data, target, mid + 1, hi)
    return binary_search(data, target, lo, mid - 1)


for n in (16, 1024, 65536, 1048576):
    search_calls = 0
    binary_search(list(range(n)), n - 1, 0, n - 1)
    print(f"n={n:8}: {search_calls:3} frames for the worst case (log2 n = {n.bit_length()-1})")

print("\n== tail recursion is not free in Python")
def fact_recursive(n, acc=1):
    if n <= 1:
        return acc
    return fact_recursive(n - 1, acc * n)


def fact_loop(n):
    acc = 1
    for k in range(2, n + 1):
        acc *= k
    return acc


def fact_trampoline(n):
    while True:
        if n <= 1:
            return 1 if n == 1 else 1
        total = 1
        for k in range(2, n + 1):
            total *= k
        return total


print("fact_recursive(20):", fact_recursive(20), "| fact_loop(20):", fact_loop(20))
try:
    fact_recursive(sys.getrecursionlimit() + 10)
except RecursionError as e:
    print("deep tail call ->", type(e).__name__, "|", e)

print("\n== raising the limit moves the wall, it does not remove it")
old = sys.getrecursionlimit()
sys.setrecursionlimit(5000)
def chain(n):
    return 0 if n == 0 else 1 + chain(n - 1)

try:
    print("chain(4000) with limit 5000:", chain(4000))
except RecursionError:
    print("still a RecursionError at 4000")
finally:
    sys.setrecursionlimit(old)
print("limit restored to", sys.getrecursionlimit())
