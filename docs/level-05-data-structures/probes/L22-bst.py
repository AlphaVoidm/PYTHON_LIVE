"""Binary search trees: O(h) everything, and what h turns out to be."""

import math
import random
import sys
import time

sys.setrecursionlimit(100_000)


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(29)


class Node:
    __slots__ = ("key", "value", "left", "right")

    def __init__(self, key, value=None):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.size = 0
        self.comparisons = 0

    def insert(self, key, value=None):
        if self.root is None:
            self.root = Node(key, value)
            self.size += 1
            return True
        node = self.root
        while True:
            self.comparisons += 1
            if key == node.key:
                node.value = value
                return False
            if key < node.key:
                if node.left is None:
                    node.left = Node(key, value)
                    self.size += 1
                    return True
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key, value)
                    self.size += 1
                    return True
                node = node.right

    def search(self, key):
        node = self.root
        while node is not None:
            self.comparisons += 1
            if key == node.key:
                return node
            node = node.left if key < node.key else node.right
        return None

    def delete(self, key):
        """three cases: leaf, one child, two children (replace with successor)."""
        parent = None
        node = self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            return False
        if node.left is not None and node.right is not None:
            succ_parent = node
            succ = node.right
            while succ.left is not None:
                succ_parent = succ
                succ = succ.left
            node.key, node.value = succ.key, succ.value
            parent, node = succ_parent, succ
        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        self.size -= 1
        return True

    def height(self, node=None, first=True):
        if first:
            node = self.root
        if node is None:
            return -1
        guess = 0
        stack = [(node, 0)]
        while stack:
            n, d = stack.pop()
            if d > guess:
                guess = d
            if n.left is not None:
                stack.append((n.left, d + 1))
            if n.right is not None:
                stack.append((n.right, d + 1))
        return guess

    def inorder(self):
        stack = []
        node = self.root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            yield node.key
            node = node.right

    def find_min(self):
        node = self.root
        while node.left is not None:
            node = node.left
        return node.key

    def find_range(self, lo, hi):
        out = []
        stack = [self.root]
        while stack:
            node = stack.pop()
            if node is None:
                continue
            if lo <= node.key < hi:
                out.append(node.key)
            if node.key >= lo and node.left is not None:
                stack.append(node.left)
            if node.key < hi and node.right is not None:
                stack.append(node.right)
        return sorted(out)


print("== height after random insertion: the number that decides every cost")
print(f"{'n':>8} {'mean height (5 trees)':>22} {'log2 n':>8} {'height/log2 n':>14} {'cmp/search':>12} {'1.39 log2 n':>12}")
for n in (1_000, 10_000, 100_000):
    heights = []
    for _ in range(5):
        keys = rng.sample(range(10 * n), n)
        tree = BST()
        for k in keys:
            tree.insert(k)
        heights.append(tree.height())
    h = sum(heights) / len(heights)
    probes = [rng.randrange(10 * n) for _ in range(5_000)]
    tree.comparisons = 0
    for k in probes:
        tree.search(k)
    per = tree.comparisons / len(probes)
    print(f"{n:8,} {h:22.1f} {math.log2(n):8.1f} {h/math.log2(n):14.2f} {per:12.1f} {1.39*math.log2(n):12.1f}")

print("\n== the same keys inserted in sorted order")
print(f"{'n':>8} {'height':>8} {'cmp/search':>12} {'build ms':>10} {'search us':>11}")
for n in (1_000, 4_000, 16_000):
    keys = sorted(rng.sample(range(10 * n), n))
    tree = BST()
    t_build = timed(lambda: [tree.insert(k) for k in keys], repeat=1)
    probes = [rng.randrange(10 * n) for _ in range(500)]
    tree.comparisons = 0
    t_search = timed(lambda: [tree.search(k) for k in probes], repeat=1)
    per = tree.comparisons / len(probes)
    print(f"{n:8,} {tree.height():8} {per:12.1f} {t_build*1e3:10.1f} {t_search/len(probes)*1e6:11.1f}")

print("\n== a degenerate tree turns search into a list scan, and a recursive search into a crash")
def recursive_search(node, key, depth=0):
    if node is None:
        return None
    if key == node.key:
        return node
    return recursive_search(node.left if key < node.key else node.right, key, depth + 1)


tree = BST()
for k in range(2_000):
    tree.insert(k)
saved_limit = sys.getrecursionlimit()
sys.setrecursionlimit(1_000)          # CPython's default, restored below
try:
    recursive_search(tree.root, 1_999)
    print("   recursive search of a 2,000-deep chain: succeeded")
except RecursionError:
    print("   recursive search of a 2,000-deep chain at the default limit: RecursionError")
finally:
    sys.setrecursionlimit(saved_limit)
print("   iterative search of the same tree: found" if tree.search(1_999) else "   not found")

print("\n== the three deletion cases, and the invariant that must survive them")
tree = BST()
for k in (50, 30, 70, 20, 40, 60, 80):
    tree.insert(k)
print("   before:", list(tree.inorder()))
tree.delete(20)   # leaf
print("   after deleting leaf 20:      ", list(tree.inorder()))
tree.delete(30)   # one child (40)
print("   after deleting one-child 30: ", list(tree.inorder()))
tree.delete(50)   # two children: replaced by successor 60
print("   after deleting two-child 50: ", list(tree.inorder()))

print("\n== randomised property test: 5,000 operations, invariant checked every 100")
tree = BST()
reference = set()
errors = 0
for step in range(5_000):
    op = rng.random()
    key = rng.randrange(1_000)
    if op < 0.6:
        tree.insert(key)
        reference.add(key)
    else:
        tree.delete(key)
        reference.discard(key)
    if step % 100 == 0:
        if list(tree.inorder()) != sorted(reference) or tree.size != len(reference):
            errors += 1
print(f"   final size {tree.size}, reference {len(reference)}, inorder sorted: {list(tree.inorder()) == sorted(reference)}")
print(f"   invariant violations at checkpoints: {errors}")

print("\n== ordered operations a hash map cannot do, timed on a 100,000-node tree")
n = 100_000
keys = rng.sample(range(10 * n), n)
tree = BST()
for k in keys:
    tree.insert(k)
hashmap = {k: True for k in keys}
lo, hi = 500_000, 505_000


def range_tree():
    return tree.find_range(lo, hi)


def range_dict():
    return sorted(k for k in hashmap if lo <= k < hi)


assert range_tree() == range_dict()
t_tree = timed(range_tree, repeat=3)
t_dict = timed(range_dict, repeat=3)
print(f"   {len(range_tree())} keys in [{lo:,}, {hi:,}): tree {t_tree*1e6:8.1f} us | dict scan {t_dict*1e6:8.1f} us | {t_dict/t_tree:.0f}x")
print(f"   find_min: {tree.find_min()} (tree walks h nodes, dict needs min(d) = O(n))")

print("\n== search on the same data, five ways")
probes = [rng.randrange(10 * n) for _ in range(20_000)]
import bisect
ordered = sorted(keys)
t_bst = timed(lambda: [tree.search(k) for k in probes], repeat=3) / len(probes) * 1e9
t_dict = timed(lambda: [hashmap.get(k) for k in probes], repeat=3) / len(probes) * 1e9
t_bis = timed(lambda: [bisect.bisect_left(ordered, k) for k in probes], repeat=3) / len(probes) * 1e9
print(f"   bst {t_bst:6.0f} ns | dict {t_dict:4.0f} ns | bisect {t_bis:5.0f} ns | tree height {tree.height()}")

print("\n== insertion order decides the shape, so measure both ends")
for label, order in (("random", "random"), ("ascending", "asc")):
    n = 20_000
    keys = rng.sample(range(10 * n), n)
    if order == "asc":
        keys.sort()
    tree = BST()
    t = timed(lambda: [tree.insert(k) for k in keys], repeat=1)
    print(f"   {label:>10} insertion: height {tree.height():6}, build {t*1e3:7.1f} ms")
