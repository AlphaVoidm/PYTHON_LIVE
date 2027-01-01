"""Splay trees: no height invariant, amortised cost, and move-to-front in a tree."""

import bisect
import random
import statistics
import time


def timed(fn):
    t0 = time.perf_counter()
    fn()
    return time.perf_counter() - t0


rng = random.Random(37)


class Node:
    __slots__ = ("key", "left", "right", "parent", "height")

    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.parent = None


class SplayTree:
    def __init__(self):
        self.root = None
        self.size = 0
        self.zigs = self.zigzigs = self.zigzags = 0
        self.depth_sum = 0
        self.accesses = 0

    def _rotate(self, x):
        p, g = x.parent, x.parent.parent
        if x is p.left:
            p.left = x.right
            if x.right is not None:
                x.right.parent = p
            x.right = p
        else:
            p.right = x.left
            if x.left is not None:
                x.left.parent = p
            x.left = p
        p.parent = x
        x.parent = g
        if g is None:
            self.root = x
        elif g.left is p:
            g.left = x
        else:
            g.right = x

    def _splay(self, x):
        while x.parent is not None:
            y, z = x.parent, x.parent.parent
            if z is None:
                self.zigs += 1
                self._rotate(x)
            elif (x is y.left) == (y is z.left):
                self.zigzigs += 1
                self._rotate(y)
                self._rotate(x)
            else:
                self.zigzags += 1
                self._rotate(x)
                self._rotate(x)

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
            self.size = 1
            return
        node = self.root
        while True:
            if key == node.key:
                self._splay(node)
                return
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    node.left.parent = node
                    self.size += 1
                    self._splay(node.left)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key)
                    node.right.parent = node
                    self.size += 1
                    self._splay(node.right)
                    return
                node = node.right

    def search(self, key):
        depth = 0
        node = self.root
        while node is not None and node.key != key:
            depth += 1
            node = node.left if key < node.key else node.right
        if node is not None:
            self._splay(node)
        self.depth_sum += depth + 1
        self.accesses += 1
        return node is not None

    def access_depth(self, key):
        """depth without splaying, for reporting where a key has migrated to."""
        depth, node = 0, self.root
        while node is not None and node.key != key:
            depth += 1
            node = node.left if key < node.key else node.right
        return depth if node is not None else -1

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
        count = 0
        root_seen = False
        stack = [(self.root, None, -1e18, 1e18)]
        while stack:
            n, parent, lo, hi = stack.pop()
            if n is None:
                continue
            if not root_seen:
                assert n is self.root, "root pointer wrong"
                root_seen = True
            if not (lo < n.key < hi):
                return False, count
            if n.parent is not parent:
                return False, count
            count += 1
            stack.append((n.left, n, lo, n.key))
            stack.append((n.right, n, n.key, hi))
        return True, count


class AVL:
    """the L23 tree, height-balanced, same interface."""
    __slots__ = ("root", "size", "visits")

    def __init__(self):
        self.root = None
        self.size = 0
        self.visits = 0

    @staticmethod
    def _h(n):
        return n.height if n is not None else -1

    def _update(self, n):
        n.height = 1 + max(self._h(n.left), self._h(n.right))

    def _rot_r(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        self._update(y)
        self._update(x)
        return x

    def _rot_l(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        self._update(x)
        self._update(y)
        return y

    def _rebalance(self, n):
        b = self._h(n.left) - self._h(n.right)
        if b > 1:
            if self._h(n.left.left) < self._h(n.left.right):
                n.left = self._rot_l(n.left)
            return self._rot_r(n)
        if b < -1:
            if self._h(n.right.right) < self._h(n.right.left):
                n.right = self._rot_r(n.right)
            return self._rot_l(n)
        return n

    def insert(self, key):
        self.root, added = self._insert(self.root, key)
        self.size += added

    def _insert(self, n, key):
        if n is None:
            node = Node(key)
            node.height = 0
            return node, 1
        if key == n.key:
            return n, 0
        if key < n.key:
            n.left, added = self._insert(n.left, key)
        else:
            n.right, added = self._insert(n.right, key)
        if added:
            self._update(n)
            return self._rebalance(n), 1
        return n, 0

    def search(self, key):
        depth = 0
        node = self.root
        while node is not None and node.key != key:
            depth += 1
            node = node.left if key < node.key else node.right
        self.visits += depth + 1
        return node is not None


print("== insertion: the tree has no height rule at all")
n = 20_000
keys = rng.sample(range(10 * n), n)
tree = SplayTree()
t = timed(lambda: [tree.insert(k) for k in keys])
print(f"   {n:,} random insertions: {t*1e3:7.1f} ms, zigs {tree.zigs:,}, zig-zigs {tree.zigzigs:,}, zig-zags {tree.zigzags:,}")
ok, cnt = tree.check()
print(f"   structure valid (ordering + parent pointers + root): {ok} ({cnt} nodes)")

tree2 = SplayTree()
for k in range(2_000):
    tree2.insert(k)
ok, cnt = tree2.check()
print(f"   2,000 ascending insertions: valid {ok}, root is {tree2.root.key} (the last key inserted, not the middle)")
print(f"   first access to key 0 in that tree costs {tree2.access_depth(0)+1:,} visits")

skeys = rng.sample(range(10 * 20_000), 20_000)
# insertion order must be independent of the access weights, or the first-inserted
# keys (which sit near the root of any tree built by insertion) get the hot weights
insert_order = skeys[:]
rng.shuffle(insert_order)
weights = [1.0 / (i + 1) ** 1.2 for i in range(len(skeys))]
N_ACCESS = 200_000
order_zipf = rng.choices(range(len(skeys)), weights=weights, k=N_ACCESS)
order_uniform = [rng.randrange(len(skeys)) for _ in range(N_ACCESS)]
by_key = sorted(range(len(skeys)), key=lambda i: skeys[i])
order_seq = [by_key[i % len(by_key)] for i in range(N_ACCESS)]
share = sum(weights[:100]) / sum(weights)
print(f"\n== access patterns: {N_ACCESS:,} accesses over {len(skeys):,} keys")
print(f"   the 100 hottest keys carry {share*100:.1f}% of the zipf weight")

print(f"{'pattern':>12} {'splay ms':>10} {'avl ms':>9} {'splay/avl time':>15} {'splay visits':>13} {'avl visits':>11} {'zig':>8} {'zig-zig':>9} {'zig-zag':>9}")
results = {}
for label, order in (("zipf", order_zipf), ("uniform", order_uniform), ("sequential", order_seq)):
    st = SplayTree()
    for k in insert_order:
        st.insert(k)
    av = AVL()
    for k in insert_order:
        av.insert(k)
    st.depth_sum = st.accesses = 0
    st.zigs = st.zigzigs = st.zigzags = 0
    av.visits = 0
    t_s = timed(lambda: [st.search(skeys[i]) for i in order])
    t_a = timed(lambda: [av.search(skeys[i]) for i in order])
    results[label] = (t_s, t_a, st.depth_sum / st.accesses, av.visits / len(order))
    print(f"{label:>12} {t_s*1e3:10.1f} {t_a*1e3:9.1f} {t_s/t_a:15.1f} {st.depth_sum/st.accesses:13.1f} "
          f"{av.visits/len(order):11.1f} {st.zigs:8,} {st.zigzigs:9,} {st.zigzags:9,}")

print("\n== GTG's intuition, measured: after a skewed run, hot keys sit near the root")
st = SplayTree()
for k in insert_order:
    st.insert(k)
for i in order_zipf:
    st.search(skeys[i])
# re-rank keys by their zipf weight, not by index, and report depth bands
ranking = sorted(range(len(skeys)), key=lambda i: weights[i], reverse=True)
hot = [st.access_depth(skeys[i]) for i in ranking[:100]]
warm = [st.access_depth(skeys[i]) for i in ranking[len(ranking)//2: len(ranking)//2 + 100]]
cold = [st.access_depth(skeys[i]) for i in ranking[-100:]]
print(f"   100 hottest keys:  mean depth {statistics.mean(hot):6.2f}, max {max(hot)}")
print(f"   middle 100 keys:   mean depth {statistics.mean(warm):6.2f}")
print(f"   100 coldest keys:  mean depth {statistics.mean(cold):6.2f}")
print(f"   coldest / hottest: {statistics.mean(cold)/max(statistics.mean(hot), 0.01):.1f}x")

print("\n== the amortised claim: one access can be linear, the sequence cannot")
st = SplayTree()
for k in insert_order:
    st.insert(k)
visits = []
for i in order_zipf[:100_000]:
    before = st.depth_sum
    st.search(skeys[i])
    visits.append(st.depth_sum - before)
ordered_visits = sorted(visits)
print(f"   100,000 zipf accesses: mean {statistics.mean(visits):.1f}, median {statistics.median(visits):.0f}, "
      f"p99 {ordered_visits[int(0.99*len(visits))]}, max {max(visits)}")
print(f"   visits/access against log2 n = {__import__('math').log2(len(skeys)):.1f}")

print("\n== sequential access: Tarjan's sequential theorem, one pass at a time")
st = SplayTree()
for k in insert_order:
    st.insert(k)
sorted_keys = sorted(skeys)
per_pass = []
for _ in range(6):
    before = st.depth_sum
    for k in sorted_keys:
        st.search(k)
    per_pass.append((st.depth_sum - before) / len(sorted_keys))
print("   visits per access, six consecutive ascending passes over all 20,000 keys:")
print("   " + "  ".join(f"pass {i+1}: {v:5.1f}" for i, v in enumerate(per_pass)))
print(f"   first pass {per_pass[0]:.1f} -> last pass {per_pass[-1]:.1f} visits per access")

print("\n== and the wall-clock verdict, which is not the one the asymmetry suggests")
zs, za, zv, _ = results["zipf"]
us, ua, uv, _ = results["uniform"]
print(f"   zipf:    splay {zs*1e3:8.1f} ms vs avl {za*1e3:6.1f} ms — splay is {zs/za:.1f}x slower in time, "
      f"but {uv/zv:.1f}x cheaper per access in visits ({zv:.1f} vs {uv:.1f}) than under uniform access")
print(f"   uniform: splay {us*1e3:8.1f} ms vs avl {ua*1e3:6.1f} ms — splay is {us/ua:.1f}x slower")
print("   splay wins on visits under skew and loses on time to the rotations it performs.")
