"""Stacks, queues and deques: the same ADT, three implementations, measured."""

import time
from collections import deque


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


print("== a list is already a stack")
stack = []
t_push = timed(lambda: [stack.append(k) for k in range(200_000)], repeat=1)
t_pop = timed(lambda: [stack.pop() for _ in range(200_000)], repeat=1)
print(f"200,000 pushes: {t_push*1e3:7.2f} ms ({t_push/200_000*1e9:5.1f} ns each)")
print(f"200,000 pops:   {t_pop*1e3:7.2f} ms ({t_pop/200_000*1e9:5.1f} ns each)")

print("\n== and a list is a bad queue")
def queue_with_list(n):
    q = []
    for k in range(n):
        q.append(k)
    for _ in range(n):
        q.pop(0)


def queue_with_deque(n):
    q = deque()
    for k in range(n):
        q.append(k)
    for _ in range(n):
        q.popleft()


print(f"{'n':>7} {'list pop(0)':>14} {'deque popleft':>15} {'ratio':>7}   expected")
previous = None
for n in (2_000, 4_000, 8_000, 16_000):
    a = timed(lambda: queue_with_list(n), repeat=1)
    b = timed(lambda: queue_with_deque(n), repeat=1)
    ratio = "" if previous is None else f"{a/previous:5.1f}x"
    print(f"{n:7} {a*1e3:11.2f} ms {b*1e3:12.2f} ms {a/b:6.0f}x  {ratio} for 2x n")
    previous = a

print("\n== deque is fast at both ends and slow in the middle")
d = deque(range(1_000_000))
lst = list(range(1_000_000))
t = timed(lambda: [d.appendleft(0) for _ in range(100_000)], repeat=1)
print(f"100,000 appendleft:  {t*1e3:7.2f} ms ({t/100_000*1e9:5.1f} ns each)")
t = timed(lambda: [d.popleft() for _ in range(100_000)], repeat=1)
print(f"100,000 popleft:     {t*1e3:7.2f} ms ({t/100_000*1e9:5.1f} ns each)")
t_deque = timed(lambda: [d[500_000] for _ in range(10_000)], repeat=1)
t_list = timed(lambda: [lst[500_000] for _ in range(10_000)], repeat=1)
print(f"10,000 middle reads: deque {t_deque*1e3:6.1f} ms | list {t_list*1e3:6.1f} ms | deque is {t_deque/t_list:.0f}x slower")

print("\n== a bounded deque drops from the far end")
window = deque(maxlen=3)
for k in range(6):
    window.append(k)
    print(f"   append {k} -> {list(window)}")
print("appendleft with maxlen drops the rightmost:")
window = deque(maxlen=3)
for k in range(6):
    window.appendleft(k)
    print(f"   appendleft {k} -> {list(window)}")

print("\n== bracket matching, the book's stack example")
def balanced(text):
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack


for sample in ("( )(( )){([( )])}", "((( )))", ")(()){([()])}", "(", "( ))(( ){}"):
    print(f"   {sample!r:22} balanced: {balanced(sample)}")

print("\n== the same workload, two implementations")
def bfs_like_with_deque(n):
    q = deque([0])
    seen = 0
    while q:
        value = q.popleft()
        seen += 1
        if value < n:
            q.append(2 * value + 1)
            q.append(2 * value + 2)
    return seen


def bfs_like_with_list(n):
    q = [0]
    seen = 0
    while q:
        value = q.pop(0)
        seen += 1
        if value < n:
            q.append(2 * value + 1)
            q.append(2 * value + 2)
    return seen


print("deque traversal visits:", bfs_like_with_deque(100_000), "nodes")
print("list traversal visits: ", bfs_like_with_list(100_000), "nodes")
t_deque = timed(lambda: bfs_like_with_deque(100_000), repeat=1)
t_list = timed(lambda: bfs_like_with_list(100_000), repeat=1)
print(f"deque: {t_deque*1e3:7.2f} ms | list: {t_list*1e3:7.2f} ms | {t_list/t_deque:.0f}x")
