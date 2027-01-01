"""AVL trees: the rotation that turns L22's 360x into a guarantee."""

import bisect
import math
import random
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(31)


class Node:
    __slots__ = ("key", "value", "left", "right", "height")

    def __init__(self, key, value=None):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 0


def h(node):
    return node.height if node is not None else -1


def bf(node):
    return h(node.left) - h(node.right)


class AVL:
    def __init__(self):
        self.root = None
        self.size = 0
        self.singles = 0
        self.doubles = 0
        self.comparisons = 0

    def _update(self, node):
        node.height = 1 + max(h(node.left), h(node.right))

    def _rotate_right(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        self._update(x)
        self._update(y)
        return y

    def _rebalance(self, node):
        b = bf(node)
        if b > 1:
            if bf(node.left) < 0:
                node.left = self._rotate_left(node.left)
                self.doubles += 1
            else:
                self.singles += 1
            return self._rotate_right(node)
        if b < -1:
            if bf(node.right) > 0:
                node.right = self._rotate_right(node.right)
                self.doubles += 1
            else:
                self.singles += 1
            return self._rotate_left(node)
        return node

    def insert(self, key, value=None):
        self.root, added = self._insert(self.root, key, value)
        if added:
            self.size += 1
        return added

    def _insert(self, node, key, value):
        if node is None:
            return Node(key, value), True
        self.comparisons += 1
        if key == node.key:
            node.value = value
            return node, False
        if key < node.key:
            node.left, added = self._insert(node.left, key, value)
        else:
            node.right, added = self._insert(node.right, key, value)
        if not added:
            return node, False
        self._update(node)
        return self._rebalance(node), True

    def search(self, key):
        node = self.root
        while node is not None:
            self.comparisons += 1
            if key == node.key:
                return node
            node = node.left if key < node.key else node.right
        return None

    def height(self):
        return h(self.root)

    def delete(self, key):
        """two phases: plain BST removal and height repair, then counting, then fixing."""
        path = []
        node = self.root
        while node is not None and node.key != key:
            path.append(node)
            node = node.left if key < node.key else node.right
        if node is None:
            return 0
        if node.left is not None and node.right is not None:
            path.append(node)
            succ = node.right
            while succ.left is not None:
                path.append(succ)
                succ = succ.left
            node.key, node.value = succ.key, succ.value
            node = succ
        child = node.left if node.left is not None else node.right
        if path:
            parent = path[-1]
            if parent.left is node:
                parent.left = child
            else:
                parent.right = child
        else:
            self.root = child
        self.size -= 1

        # phase 1: true heights, counting unbalanced nodes on the way up, before any rotation
        unbalanced = 0
        for n in reversed(path):
            self._update(n)
            if abs(bf(n)) > 1:
                unbalanced += 1
        # phase 2: fix bottom-up
        for i in range(len(path) - 1, -1, -1):
            n = path[i]
            self._update(n)
            fixed = self._rebalance(n)
            if i == 0:
                self.root = fixed
            else:
                p = path[i - 1]
                if p.left is n:
                    p.left = fixed
                else:
                    p.right = fixed
        return unbalanced

    def inorder(self):
        stack, node = [], self.root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            yield node.key
            node = node.right

    def check(self):
        """returns (ok, node_count) verifying heights, balance factors and ordering."""
        count = 0
        stack = [(self.root, -math.inf, math.inf)]
        while stack:
            n, lo, hi = stack.pop()
            if n is None:
                continue
            if not (lo < n.key < hi):
                return False, count
            count += 1
            if n.height != 1 + max(h(n.left), h(n.right)):
                return False, count
            if abs(bf(n)) > 1:
                return False, count
            stack.append((n.left, lo, n.key))
            stack.append((n.right, n.key, hi))
        return True, count


print("== ascending insertion: L22's worst case, with rotations")
print(f"{'n':>8} {'height':>7} {'log2 n':>7} {'2log2 n+2':>10} {'rotations':>10} {'rot/insert':>11} {'build ms':>10}")
for n in (1_000, 4_000, 16_000, 100_000):
    keys = list(range(n))
    tree = AVL()
    t = timed(lambda: [tree.insert(k) for k in keys], repeat=1)
    rots = tree.singles + tree.doubles
    print(f"{n:8,} {tree.height():7} {math.log2(n):7.1f} {2*math.log2(n)+2:10.1f} {rots:10,} {rots/n:11.2f} {t*1e3:10.1f}")

print("\n== the same table from L22 (unbalanced) for the two sizes it could finish")
for n in (1_000, 4_000, 16_000):
    keys = list(range(n))
    from_l22 = {1_000: (999, 31.1, 494.5), 4_000: (3_999, 445.1, 1_995.8), 16_000: (15_999, 8_271.7, 8_326.9)}[n]
    tree = AVL()
    t = timed(lambda: [tree.insert(k) for k in keys], repeat=1)
    probes = [rng.randrange(n) for _ in range(1_000)]
    tree.comparisons = 0
    for k in probes:
        tree.search(k)
    print(f"   n={n:6,}  unbalanced: height {from_l22[0]:6}, build {from_l22[1]:8.1f} ms, cmp/search {from_l22[2]:7.1f}"
          f"  |  AVL: height {tree.height():2}, build {t*1e3:6.1f} ms, cmp/search {tree.comparisons/len(probes):5.1f}")

print("\n== random insertion: AVL's upper bound is 1.4405 log2(n+2), and reality is flatter")
print(f"{'n':>8} {'mean height':>12} {'1.4405 log2(n+2)':>17} {'mean rotations':>15} {'rot/insert':>11}")
for n in (1_000, 10_000, 100_000):
    heights, rots = [], []
    for _ in range(3):
        keys = rng.sample(range(10 * n), n)
        tree = AVL()
        for k in keys:
            tree.insert(k)
        heights.append(tree.height())
        rots.append((tree.singles + tree.doubles) / n)
    mh = sum(heights) / 3
    mr = sum(rots) / 3
    print(f"{n:8,} {mh:12.1f} {1.4405*math.log2(n+2):17.1f} {mr*n:15,.0f} {mr:11.3f}")

print("\n== deletion: GTG says at most one node on the repaired path is unbalanced")
tree = AVL()
keys = rng.sample(range(100_000), 5_000)
for k in keys:
    tree.insert(k)
order = keys[:]
rng.shuffle(order)
order = order[:2_500]
counts = {}
t0 = time.perf_counter()
for k in order:
    u = tree.delete(k)
    counts[u] = counts.get(u, 0) + 1
t_del = time.perf_counter() - t0
ok, cnt = tree.check()
print(f"   2,500 deletions in {t_del*1e3:.1f} ms, tree now {cnt} nodes, invariants hold: {ok}")
print(f"   unbalanced nodes found on the retrace path: {dict(sorted(counts.items()))}")
print(f"   maximum over all deletions: {max(counts)}  (GTG's bound: 1)")

print("\n== AVL vs the alternatives, on 100,000 keys")
n = 100_000
keys = rng.sample(range(10 * n), n)
tree = AVL()
for k in keys:
    tree.insert(k)
ordered = sorted(keys)
hashmap = {k: True for k in keys}
probes = [rng.randrange(10 * n) for _ in range(20_000)]
t_avl = timed(lambda: [tree.search(k) for k in probes], repeat=3) / len(probes) * 1e9
tree.comparisons = 0
for k in probes:
    tree.search(k)
t_dict = timed(lambda: [hashmap.get(k) for k in probes], repeat=3) / len(probes) * 1e9
t_bis = timed(lambda: [bisect.bisect_left(ordered, k) for k in probes], repeat=3) / len(probes) * 1e9
print(f"   avl {t_avl:6.0f} ns | dict {t_dict:4.0f} ns | bisect {t_bis:5.0f} ns | AVL height {tree.height()} (log2 n = {math.log2(n):.1f})")
print(f"   average comparisons per search: {tree.comparisons/len(probes):.1f}")

print("\n== build cost, ascending, AVL against the unbalanced tree at 20,000")
tree = AVL()
t_avl = timed(lambda: [tree.insert(k) for k in range(20_000)], repeat=1)
print(f"   AVL        ascending build: {t_avl*1e3:8.1f} ms, height {tree.height()}")
print(f"   unbalanced ascending build:  13753.9 ms, height 19999   (L22, same 20,000 keys)")
print(f"   speed-up: {13753.9/(t_avl*1e3):.0f}x")
