"""Trees: two ways to compute height, and two ways to store a binary tree."""

import sys
import time
import tracemalloc


def timed(fn, repeat=1):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class Node:
    __slots__ = ("element", "parent", "children")

    def __init__(self, element, parent=None):
        self.element = element
        self.parent = parent
        self.children = []

    def add_child(self, element):
        node = Node(element, self)
        self.children.append(node)
        return node


def chain(n):
    root = Node(0)
    walk = root
    for k in range(1, n):
        walk = walk.add_child(k)
    return root


def caterpillar(spine):
    """a spine with a leaf hanging off every spine node: many leaves, all deep."""
    root = Node(0)
    walk = root
    for k in range(1, spine):
        leaf = walk.add_child(-k)
        walk = walk.add_child(k)
    return root


def balanced(n):
    """a complete binary tree of n nodes, built level by level."""
    root = Node(0)
    frontier = [root]
    made = 1
    while made < n:
        nxt = []
        for node in frontier:
            for _ in range(2):
                if made >= n:
                    break
                nxt.append(node.add_child(made))
                made += 1
        frontier = nxt
    return root


def walk_all(root):
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        stack.extend(node.children)


print("== the book's two height algorithms (GTG Code Fragments 8.4 and 8.5)")
def depth_recursive(p):
    """the book's depth, Code Fragment 8.3"""
    if p.parent is None:
        return 0
    return 1 + depth_recursive(p.parent)


def depth(p):
    """the same walk as a loop, so that the stack limit does not decide the timing"""
    d = 0
    while p.parent is not None:
        p = p.parent
        d += 1
    return d


def height1(root):
    """max depth over the leaves: the book's O(n^2) version."""
    return max(depth(p) for p in walk_all(root) if not p.children)


def height2(p):
    """one top-down recursion: the book's O(n) version."""
    if not p.children:
        return 0
    return 1 + max(height2(c) for c in p.children)


def height2_iter(root):
    """the same one-pass algorithm with an explicit stack, so it survives deep trees."""
    best = 0
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        if not node.children and d > best:
            best = d
        for c in node.children:
            stack.append((c, d + 1))
    return best


print(f"{'shape':>10} {'n':>6} {'height1: max depth of leaves':>30} {'height2: one pass':>19} {'ratio':>7}")
for shape, build in (("chain", chain), ("balanced", balanced), ("caterpillar", lambda n: caterpillar(n // 2))):
    for n in (1_000, 2_000, 4_000):
        root = build(n)
        t1 = timed(lambda: height1(root), repeat=1)
        t2 = timed(lambda: height2_iter(root), repeat=1)
        h1 = height1(root)
        h2 = height2_iter(root)
        print(f"{shape:>10} {n:6} {t1*1e3:22.2f} ms (h={h1:5}) {t2*1e3:13.3f} ms (h={h2:5}) {t1/t2:6.0f}x")

print("\n== the book's recursive depth() meets L04's ceiling")
for n in (900, 1_100):
    root = chain(n)
    deepest = next(p for p in walk_all(root) if not p.children)
    try:
        print(f"   chain of {n:5} nodes: depth_recursive(deepest) = {depth_recursive(deepest)}")
    except RecursionError:
        print(f"   chain of {n:5} nodes: depth_recursive(deepest) raised RecursionError")

print("\n== the recursive height2 runs out of stack before it runs out of tree")
def height2_works(n):
    root = chain(n)
    try:
        height2(root)
        return True
    except RecursionError:
        return False


lo, hi = 1, 1_200
while lo < hi:
    mid = (lo + hi + 1) // 2
    if height2_works(mid):
        lo = mid
    else:
        hi = mid - 1
print(f"   longest chain height2 survives: {lo} nodes (recursion limit {sys.getrecursionlimit()})")
print(f"   plain depth_recursive survived {899} in the same process, and L04 measured 995 for a")
print(f"   one-frame-per-level recursion, so height2's generator expression costs ~3 frames per level")

print("\n== height by iteration has no such limit")
def height_iter(root):
    best = 0
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        if d > best:
            best = d
        for c in node.children:
            stack.append((c, d + 1))
    return best


root = chain(20_000)
t = timed(lambda: height_iter(root), repeat=1)
print(f"   chain of 20,000 nodes: iterative height {height_iter(root)} in {t*1e3:.1f} ms")

print("\n== binary-tree properties, checked rather than assumed")
import random

def random_proper(leaves, rng):
    """grow a proper binary tree by splitting leaves until we have the count."""
    root = Node("leaf")
    leaves_now = [root]
    made = 1
    while made < leaves:
        pick = rng.randrange(len(leaves_now))
        leaf = leaves_now.pop(pick)
        leaf.children = [Node("leaf", leaf), Node("leaf", leaf)]
        leaves_now.extend(leaf.children)
        made += 1
    return root


rng = random.Random(5)
print(f"{'leaves':>7} {'internal':>9} {'external':>9} {'external == internal + 1':>26}")
for leaves in (7, 63, 255):
    root = random_proper(leaves, rng)
    nodes = list(walk_all(root))
    internal = sum(1 for p in nodes if p.children)
    external = sum(1 for p in nodes if not p.children)
    print(f"{leaves:7} {internal:9} {external:9} {'True' if external == internal + 1 else 'False':>26}")

print("\n== level d holds at most 2^d nodes")
root = balanced(4_095)
by_level = {}
stack = [(root, 0)]
while stack:
    node, d = stack.pop()
    by_level[d] = by_level.get(d, 0) + 1
    for c in node.children:
        stack.append((c, d + 1))
for d in sorted(by_level):
    print(f"   level {d}: {by_level[d]:5} nodes, 2^{d} = {2**d:5}")

print("\n== array-based level numbering: fine when balanced, absurd when not")
def array_slots(root):
    """size of the array the level numbering would need."""
    highest = 0
    stack = [(root, 0)]
    while stack:
        node, index = stack.pop()
        highest = max(highest, index)
        for i, c in enumerate(node.children):
            stack.append((c, 2 * index + 1 + i))
    return highest + 1


for name, root in (("balanced, 1,023 nodes", balanced(1_023)), ("chain, 21 nodes", chain(21))):
    slots = array_slots(root)
    print(f"   {name:22} needs level numbering up to {slots - 1:>9,} -> {slots:>10,} array slots")

tracemalloc.start()
big = [None] * array_slots(chain(21))
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"   allocating that array: {peak/1e6:.2f} MB to store 21 elements")

print("\n== what 21 nodes cost as objects instead")
tracemalloc.start()
keep = chain(21)
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"   21 linked nodes: {peak/1e3:.1f} KB")
