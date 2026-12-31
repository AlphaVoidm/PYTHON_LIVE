"""Linked lists: what the array gives up and what it buys."""

import gc
import sys
import time
import tracemalloc

from collections import deque


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class Node:
    """The book's lightweight node, with a __dict__ like an ordinary class."""

    def __init__(self, element, next_node=None):
        self._element = element
        self._next = next_node


class SlottedNode:
    __slots__ = ("_element", "_next")

    def __init__(self, element, next_node=None):
        self._element = element
        self._next = next_node


class SinglyLinked:
    """head-only list, as in GTG 7.1."""

    def __init__(self):
        self._head = None
        self._size = 0

    def add_first(self, e):
        self._head = SlottedNode(e, self._head)
        self._size += 1

    def __len__(self):
        return self._size

    def __iter__(self):
        walk = self._head
        while walk is not None:
            yield walk._element
            walk = walk._next

    def get(self, k):
        walk = self._head
        for _ in range(k):
            walk = walk._next
        return walk._element


class LinkedQueue:
    """singly linked queue with head and tail, as in GTG 7.1.2."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, e):
        newest = SlottedNode(e)
        if self._size == 0:
            self._head = newest
        else:
            self._tail._next = newest
        self._tail = newest
        self._size += 1

    def dequeue(self):
        answer = self._head._element
        self._head = self._head._next
        self._size -= 1
        if self._size == 0:
            self._tail = None
        return answer

    def __len__(self):
        return self._size


print("== what a node costs")
n = 100_000

def build_plain():
    head = None
    for k in range(n):
        head = Node(k, head)
    return head


def build_slotted():
    head = None
    for k in range(n):
        head = SlottedNode(k, head)
    return head


for name, fn in (("plain class node", build_plain), ("__slots__ node", build_slotted)):
    tracemalloc.start()
    before = tracemalloc.get_traced_memory()[0]
    keep = fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"   {name:18} {n:,} nodes: {peak/1e6:6.2f} MB  ({peak/n:5.1f} B per node)")
    del keep

tracemalloc.start()
keep_list = list(range(n))
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"   {'list of ints':18} {n:,} items: {peak/1e6:6.2f} MB  ({peak/n:5.1f} B per item)")
del keep_list
print(f"   Node object itself: {sys.getsizeof(Node(0))} B, slotted: {sys.getsizeof(SlottedNode(0))} B")

print("\n== inserting at the front: the linked list's one clear win")
print(f"{'n':>7} {'list insert(0)':>17} {'linked add_first':>18} {'ratio':>7}")
for k in (10_000, 20_000, 40_000):
    lst = list(range(k))
    linked = SinglyLinked()
    for v in range(k):
        linked.add_first(v)
    t_list = timed(lambda: [lst.insert(0, 0) for _ in range(1_000)], repeat=5)
    t_link = timed(lambda: [linked.add_first(0) for _ in range(1_000)], repeat=5)
    print(f"{k:7} {t_list/1_000*1e9:11.0f} ns/op {t_link/1_000*1e9:13.0f} ns/op {t_list/t_link:6.0f}x")
    del lst, linked

print("\n== reaching the middle: the linked list's one clear loss")
def read_middle_list(lst, k):
    return [lst[k] for _ in range(10_000)]


def read_middle_linked(linked, k):
    return [linked.get(k) for _ in range(1_000)]


for k in (100_000, 200_000, 400_000):
    lst = list(range(k))
    linked = SinglyLinked()
    for v in range(k):
        linked.add_first(v)
    t_list = timed(lambda: read_middle_list(lst, k // 2), repeat=1)
    t_link = timed(lambda: read_middle_linked(linked, k // 2), repeat=1)
    per_list = t_list / 10_000 * 1e9
    per_link = t_link / 1_000 * 1e9
    print(f"   n={k:7} list[{k//2:6}] {per_list:7.0f} ns | walk to middle {per_link:10.0f} ns | {per_link/per_list:9.0f}x")
    del lst, linked

print("\n== scanning: same big-O, different constant")
for k in (100_000, 1_000_000):
    lst = list(range(k))
    linked = SinglyLinked()
    for v in range(k):
        linked.add_first(v)

    def sum_linked(linked=linked):
        s = 0
        for v in linked:
            s += v
        return s

    t_list = timed(lambda: sum(lst), repeat=3)
    t_link = timed(sum_linked, repeat=3)
    print(f"   n={k:8}: list sum {t_list*1e3:8.2f} ms | linked walk {t_link*1e3:8.2f} ms | {t_link/t_list:.1f}x slower")
    del lst, linked

print("\n== a queue built from nodes: constant time, no shifting")
def queue_linked(n):
    q = LinkedQueue()
    for k in range(n):
        q.enqueue(k)
    for _ in range(n):
        q.dequeue()


def queue_deque(n):
    q = deque()
    for k in range(n):
        q.append(k)
    for _ in range(n):
        q.popleft()


print(f"{'n':>8} {'linked queue':>14} {'deque':>9} {'doubling':>10}")
previous = None
for k in (20_000, 40_000, 80_000, 160_000):
    a = timed(lambda: queue_linked(k), repeat=3)
    b = timed(lambda: queue_deque(k), repeat=3)
    grow = "" if previous is None else f"{a/previous:5.1f}x"
    print(f"{k:8} {a*1e3:11.2f} ms {b*1e3:6.2f} ms {grow:>10}   deque {a/b:5.1f}x faster")
    previous = a

print("\n== the same queue inside a heap full of live nodes")
# one million live nodes, each visible to the cyclic collector
hoard = SinglyLinked()
for v in range(1_000_000):
    hoard.add_first(v)
print(f"   live nodes: {len(hoard):,}")
a = timed(lambda: queue_linked(40_000), repeat=3)
print(f"   linked queue, n=40,000, with 1M live nodes: {a*1e3:8.2f} ms")
del hoard
b = timed(lambda: queue_linked(40_000), repeat=3)
print(f"   linked queue, n=40,000, heap cleaned:       {b*1e3:8.2f} ms  ({a/b:.1f}x faster)")

gc_was_enabled = gc.isenabled()
gc.disable()
try:
    hoard = SinglyLinked()
    for v in range(1_000_000):
        hoard.add_first(v)
    c = timed(lambda: queue_linked(40_000), repeat=3)
    print(f"   linked queue, n=40,000, 1M live nodes, gc off: {c*1e3:6.2f} ms")
finally:
    if gc_was_enabled:
        gc.enable()
    del hoard

print("\n== the tail is not free: removing the last node")
linked = SinglyLinked()
for v in (1, 2, 3):
    linked.add_first(v)
print("   after add_first 1,2,3 the head-first order is:", list(linked))
print("   removing the last node needs a walk from the head to the node before it")
