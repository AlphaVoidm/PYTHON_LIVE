"""Doubly linked lists, sentinels, positions, and the cost of O(1) deletion."""

import time
import tracemalloc


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class SNode:
    __slots__ = ("e", "n")

    def __init__(self, e, n=None):
        self.e = e
        self.n = n


class DNode:
    __slots__ = ("e", "p", "n")

    def __init__(self, e, p=None, n=None):
        self.e = e
        self.p = p
        self.n = n


print("== what the second pointer costs")
n = 100_000

def build_singly():
    head = None
    for k in range(n):
        head = SNode(k, head)
    return head


def build_doubly():
    head = None
    tail = None
    for k in range(n):
        node = DNode(k, None, head)
        if head is not None:
            head.p = node
        else:
            tail = node
        head = node
    return head


for name, fn in (("singly linked", build_singly), ("doubly linked", build_doubly)):
    tracemalloc.start()
    keep = fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"   {name:15} {n:,} nodes: {peak/1e6:6.2f} MB ({peak/n:5.1f} B per node)")
    del keep
print(f"   SNode object {SNode(0).__sizeof__()} B, DNode object {DNode(0).__sizeof__()} B")

print("\n== deleting from the tail: the singly linked list has to walk")
class SinglyQueue:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, e):
        node = SNode(e)
        if self.head is None:
            self.head = node
        else:
            self.tail.n = node
        self.tail = node
        self.size += 1

    def remove_last(self):
        if self.size == 1:
            e = self.head.e
            self.head = self.tail = None
            self.size = 0
            return e
        walk = self.head
        while walk.n is not self.tail:
            walk = walk.n
        e = self.tail.e
        walk.n = None
        self.tail = walk
        self.size -= 1
        return e


class DoublySentinels:
    """header and trailer sentinels; the book's DoublyLinkedBase."""

    def __init__(self):
        self.header = DNode(None)
        self.trailer = DNode(None)
        self.header.n = self.trailer
        self.trailer.p = self.header
        self.size = 0

    def insert_between(self, e, pred, succ):
        node = DNode(e, pred, succ)
        pred.n = node
        succ.p = node
        self.size += 1
        return node

    def add_last(self, e):
        return self.insert_between(e, self.trailer.p, self.trailer)

    def delete_node(self, node):
        node.p.n = node.n
        node.n.p = node.p
        self.size -= 1
        return node.e

    def remove_last(self):
        return self.delete_node(self.trailer.p)


def drain_singly(k):
    sq = SinglyQueue()
    for v in range(k):
        sq.append(v)
    for _ in range(k):
        sq.remove_last()


def drain_doubly(k):
    dq = DoublySentinels()
    for v in range(k):
        dq.add_last(v)
    for _ in range(k):
        dq.remove_last()


print(f"{'n':>8} {'singly: build + drain':>23} {'doubly: build + drain':>23} {'ratio':>7} {'singly doubling':>16}")
previous = None
for k in (4_000, 8_000, 16_000):
    t_singly = timed(lambda: drain_singly(k), repeat=3)
    t_doubly = timed(lambda: drain_doubly(k), repeat=3)
    grow = "" if previous is None else f"{t_singly/previous:5.1f}x"
    print(f"{k:8} {t_singly*1e3:20.2f} ms {t_doubly*1e3:21.2f} ms {t_singly/t_doubly:6.0f}x {grow:>12} for 2x n")
    previous = t_singly

print("\n== no special case for the empty list: sentinels make it uniform")
empty = DoublySentinels()
empty.add_last("first into an empty list")
print("   into an empty sentinel list:", empty.remove_last())
print("   the conditionals the book's LinkedQueue needed are gone (GTG p. 271)")

print("\n== a position is a token the list cannot invalidate")
class Position:
    __slots__ = ("_node", "_container")

    def __init__(self, node, container):
        self._node = node
        self._container = container

    def element(self):
        return self._node.e


class PositionalList(DoublySentinels):
    def __init__(self):
        super().__init__()
        self._kept = []

    def add_last(self, e):
        node = super().add_last(e)
        pos = Position(node, self)
        self._kept.append(pos)
        return pos

    def delete_position(self, pos):
        return self.delete_node(pos._node)


k = 20_000
lst = list(range(k))
# deleting every other element while holding its position: O(1) each
pl2 = PositionalList()
pos2 = [pl2.add_last(v) for v in range(k)]
t_pos_all = timed(lambda: [pl2.delete_position(p) for p in pos2[::2]], repeat=1)
t_list_all = timed(lambda: [lst.pop(len(lst) // 2) for _ in range(k // 2)], repeat=1)
print(f"   delete 10,000 held positions:  {t_pos_all*1e3:7.2f} ms")
print(f"   delete 10,000 middle indices:  {t_list_all*1e3:7.2f} ms  ({t_list_all/t_pos_all:.0f}x slower)")

print("\n== insertion sort on a positional list: the book's Section 7.5")
def insertion_sort_positional(values):
    """runs on a python list to isolate the algorithm from the container"""
    data = list(values)
    for i in range(1, len(data)):
        pivot = data[i]
        j = i - 1
        while j >= 0 and data[j] > pivot:
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = pivot
    return data


import random
random.seed(7)
print(f"{'n':>7} {'insertion sort':>16} {'list.sort()':>13} {'ratio':>8} {'sort doubling':>14}")
previous = None
for size in (1_000, 2_000, 4_000, 8_000):
    data = [random.randrange(10 * size) for _ in range(size)]
    t_ins = timed(lambda: insertion_sort_positional(data), repeat=3)
    t_builtin = timed(lambda: sorted(data), repeat=3)
    grow = "" if previous is None else f"{t_ins/previous:5.1f}x"
    print(f"{size:7} {t_ins*1e3:13.2f} ms {t_builtin*1e3:10.2f} ms {t_ins/t_builtin:7.0f}x {grow:>10} for 2x n")
    previous = t_ins

print("\n== the same deque, built by hand")
class DoublyDeque(DoublySentinels):
    def add_first(self, e):
        return self.insert_between(e, self.header, self.header.n)

    def remove_first(self):
        return self.delete_node(self.header.n)

    def remove_last(self):
        return self.delete_node(self.trailer.p)


from collections import deque

def run_handmade(k):
    d = DoublyDeque()
    for v in range(k):
        d.add_last(v)
    for _ in range(k // 2):
        d.remove_first()
        d.remove_last()


def run_collections(k):
    d = deque()
    for v in range(k):
        d.append(v)
    for _ in range(k // 2):
        d.popleft()
        d.pop()


for size in (50_000, 100_000):
    a = timed(lambda: run_handmade(size), repeat=3)
    b = timed(lambda: run_collections(size), repeat=3)
    print(f"   n={size:7}: hand-built deque {a*1e3:7.2f} ms | collections.deque {b*1e3:6.2f} ms | {a/b:.1f}x")
