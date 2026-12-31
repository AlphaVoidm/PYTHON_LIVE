"""Four traversal orders, recursive and iterative, on the same trees."""

import sys
import time
from collections import deque


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class Node:
    __slots__ = ("element", "left", "right", "children")

    def __init__(self, element):
        self.element = element
        self.left = None
        self.right = None
        self.children = []


def tree_from_levels(count):
    """a complete tree of `count` nodes, children stored in the general-tree list."""
    root = Node(0)
    frontier = [root]
    made = 1
    while made < count:
        nxt = []
        for node in frontier:
            for _ in range(2):
                if made >= count:
                    break
                child = Node(made)
                node.children.append(child)
                nxt.append(child)
                made += 1
        frontier = nxt
    return root


def binary_from_levels(count):
    root = Node(0)
    frontier = [root]
    made = 1
    while made < count:
        nxt = []
        for node in frontier:
            for side in ("left", "right"):
                if made >= count:
                    break
                child = Node(made)
                setattr(node, side, child)
                nxt.append(child)
                made += 1
        frontier = nxt
    return root


def preorder(p):
    yield p
    for c in p.children:
        yield from preorder(c)


def postorder(p):
    for c in p.children:
        yield from postorder(c)
    yield p


def preorder_iter(root):
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        stack.extend(reversed(node.children))


def preorder_binary(p):
    yield p
    if p.left is not None:
        yield from preorder_binary(p.left)
    if p.right is not None:
        yield from preorder_binary(p.right)


def inorder(p):
    if p.left is not None:
        yield from inorder(p.left)
    yield p
    if p.right is not None:
        yield from inorder(p.right)


def inorder_iter(root):
    stack = []
    node = root
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        yield node
        node = node.right


def bfs(root):
    q = deque([root])
    while q:
        node = q.popleft()
        yield node
        for c in node.children:
            q.append(c)


print("== the same nine-node tree, four orders")
demo = tree_from_levels(9)
print("   preorder :", [p.element for p in preorder(demo)])
print("   postorder:", [p.element for p in postorder(demo)])
print("   breadth  :", [p.element for p in bfs(demo)])
demo2 = binary_from_levels(9)
print("   inorder  :", [p.element for p in inorder(demo2)])
print("   preorder of the same binary tree:", [p.element for p in preorder_binary(demo2)])

print("\n== each order visits every position exactly once")
for size in (1_023, 65_535):
    root = tree_from_levels(size)
    counts = {
        "preorder": sum(1 for _ in preorder(root)),
        "postorder": sum(1 for _ in postorder(root)),
        "preorder_iter": sum(1 for _ in preorder_iter(root)),
        "breadth": sum(1 for _ in bfs(root)),
    }
    print(f"   n={size:6}: {counts}")

print("\n== inorder of a binary search tree is sorted")
import random

rng = random.Random(19)
keys = rng.sample(range(1_000_000), 1_000)
bst = Node(keys[0])
for key in keys[1:]:
    node = bst
    while True:
        side = "left" if key < node.element else "right"
        nxt = getattr(node, side)
        if nxt is None:
            setattr(node, side, Node(key))
            break
        node = nxt
ordered = [p.element for p in inorder(bst)]
print(f"   visited {len(ordered)} of {len(keys)} keys; sorted: {ordered == sorted(ordered)}")
print(f"   first five: {ordered[:5]}")

print("\n== recursive generators versus explicit stacks")
for size in (10_000, 100_000):
    root = tree_from_levels(size)
    t_rec = timed(lambda: sum(1 for _ in preorder(root)), repeat=3)
    t_iter = timed(lambda: sum(1 for _ in preorder_iter(root)), repeat=3)
    t_bfs = timed(lambda: sum(1 for _ in bfs(root)), repeat=3)
    print(f"   n={size:7}: recursive {t_rec*1e3:7.2f} ms | stack {t_iter*1e3:7.2f} ms | breadth-first {t_bfs*1e3:7.2f} ms")

print("\n== depth, not size, decides whether recursion survives")
def chain(count):
    root = Node(0)
    walk = root
    for k in range(1, count):
        child = Node(k)
        walk.children.append(child)
        walk = child
    return root


for depth in (900, 1_100):
    root = chain(depth)
    try:
        n = sum(1 for _ in preorder(root))
        print(f"   chain of {depth:5} nodes: recursive preorder visited {n}")
    except RecursionError:
        print(f"   chain of {depth:5} nodes: RecursionError (limit {sys.getrecursionlimit()})")
    n_iter = sum(1 for _ in preorder_iter(root))
    print(f"                          iterative preorder visited {n_iter}")

print("\n== breadth-first needs a queue, and the queue choice shows")
root = tree_from_levels(200_000)


def bfs_with_list(root):
    q = [root]
    count = 0
    while q:
        node = q.pop(0)
        count += 1
        for c in node.children:
            q.append(c)
    return count


t_deque = timed(lambda: sum(1 for _ in bfs(root)), repeat=1)
t_list = timed(lambda: bfs_with_list(root), repeat=1)
print(f"   200,000 nodes: deque {t_deque*1e3:7.1f} ms | list.pop(0) {t_list*1e3:8.1f} ms | {t_list/t_deque:.0f}x")

print("\n== an Euler tour visits each edge twice and each node 2n-1 times")
def euler(p):
    yield ("down", p)
    for c in p.children:
        yield from euler(c)
        yield ("up", p)


for size in (9, 1_023, 65_535):
    root = tree_from_levels(size)
    steps = sum(1 for _ in euler(root))
    print(f"   n={size:6}: {steps:7,} tour steps, 2n-1 = {2*size-1:7,}, equal: {steps == 2*size-1}")
