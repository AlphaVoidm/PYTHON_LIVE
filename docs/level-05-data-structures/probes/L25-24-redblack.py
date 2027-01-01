"""(2,4) trees and red-black trees: the multiway tree and its binary encoding."""

import math
import random
import time


def timed(fn, repeats=1):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


def build_time(factory, keys, repeats=3):
    """a build must start from an empty structure each time, never re-insert into one."""
    best, tree = float("inf"), None
    for _ in range(repeats):
        tree = factory()
        t0 = time.perf_counter()
        for k in keys:
            tree.insert(k)
        best = min(best, time.perf_counter() - t0)
    return best, tree


rng = random.Random(41)


# ---------------------------------------------------------------- (2,4) tree
class T24Node:
    __slots__ = ("keys", "children", "parent")

    def __init__(self, parent=None):
        self.keys = []
        self.children = []
        self.parent = parent


class Tree24:
    """insertion only: split cascades are what this lesson measures."""

    def __init__(self):
        self.root = T24Node()
        self.size = 0
        self.splits = 0
        self.max_cascade = 0
        self.comparisons = 0

    def _is_leaf(self, node):
        return not node.children

    def search(self, key):
        node = self.root
        while True:
            ks = node.keys
            i = 0
            while i < len(ks) and key > ks[i]:
                self.comparisons += 1
                i += 1
            if i < len(ks) and key == ks[i]:
                self.comparisons += 1
                return True
            if self._is_leaf(node):
                return False
            node = node.children[i]

    def insert(self, key):
        node = self.root
        while not self._is_leaf(node):
            ks = node.keys
            i = 0
            while i < len(ks) and key > ks[i]:
                i += 1
            node = node.children[i]
        # find position in the leaf
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and node.keys[i] == key:
            return False
        node.keys.insert(i, key)
        self.size += 1
        cascade = 0
        while len(node.keys) > 3:
            self.splits += 1
            cascade += 1
            mid = len(node.keys) // 2
            up = node.keys[mid]
            right = T24Node(node.parent)
            right.keys = node.keys[mid + 1:]
            left_keys = node.keys[:mid]
            if node.children:
                right.children = node.children[mid + 1:]
                for c in right.children:
                    c.parent = right
                node.children = node.children[:mid + 1]
            node.keys = left_keys
            if node.parent is None:
                root = T24Node()
                root.keys = [up]
                root.children = [node, right]
                node.parent = root
                right.parent = root
                self.root = root
                break
            parent = node.parent
            idx = 0
            while idx < len(parent.keys) and up > parent.keys[idx]:
                idx += 1
            parent.keys.insert(idx, up)
            parent.children.insert(idx + 1, right)
            right.parent = parent
            node = parent
        self.max_cascade = max(self.max_cascade, cascade)
        return True

    def height(self):
        h = 0
        node = self.root
        while True:
            h += 1
            if not node.children:
                return h
            node = node.children[0]

    def check(self):
        """size property (2..4 children) and depth property (all leaves level)."""
        leaves = []
        stack = [(self.root, 1)]
        while stack:
            node, depth = stack.pop()
            if not node.children:
                leaves.append(depth)
            else:
                if not 2 <= len(node.children) <= 4:
                    return False, "size property"
                if len(node.keys) != len(node.children) - 1:
                    return False, "key/child mismatch"
                for k in node.keys:
                    pass
                ks = node.keys
                if ks != sorted(ks):
                    return False, "keys unsorted"
                for i, c in enumerate(node.children):
                    lo = ks[i - 1] if i > 0 else -math.inf
                    hi = ks[i] if i < len(ks) else math.inf
                    for kk in c.keys:
                        if not lo < kk < hi:
                            return False, "partition"
                    stack.append((c, depth + 1))
        if len(set(leaves)) != 1:
            return False, f"depth property {sorted(set(leaves))}"
        return True, f"{len(leaves)} leaves at depth {leaves[0]}"


# ------------------------------------------------------------- red-black tree
class RBNode:
    __slots__ = ("key", "red", "left", "right", "parent")

    def __init__(self, key, red=True, parent=None):
        self.key = key
        self.red = red
        self.left = None
        self.right = None
        self.parent = parent


class RedBlack:
    def __init__(self):
        self.root = None
        self.size = 0
        self.rotations = 0
        self.recolors = 0
        self.max_rotations_one_insert = 0
        self.comparisons = 0

    def search(self, key):
        node = self.root
        while node is not None:
            self.comparisons += 1
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        if y.left is not None:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is None:
            self.root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y
        self.rotations += 1

    def _rotate_right(self, x):
        y = x.left
        x.left = y.right
        if y.right is not None:
            y.right.parent = x
        y.parent = x.parent
        if x.parent is None:
            self.root = y
        elif x is x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        y.right = x
        x.parent = y
        self.rotations += 1

    def insert(self, key):
        if self.root is None:
            self.root = RBNode(key, red=False)
            self.size = 1
            return True
        node = self.root
        while True:
            if key == node.key:
                return False
            if key < node.key:
                if node.left is None:
                    node.left = RBNode(key, red=True, parent=node)
                    node = node.left
                    break
                node = node.left
            else:
                if node.right is None:
                    node.right = RBNode(key, red=True, parent=node)
                    node = node.right
                    break
                node = node.right
        self.size += 1
        before = self.rotations
        self._fixup(node)
        self.max_rotations_one_insert = max(self.max_rotations_one_insert, self.rotations - before)
        return True

    def _fixup(self, z):
        while z.parent is not None and z.parent.red:
            p = z.parent
            g = p.parent
            if p is g.left:
                y = g.right
                if y is not None and y.red:
                    p.red = False
                    y.red = False
                    g.red = True
                    self.recolors += 3
                    z = g
                else:
                    if z is p.right:
                        z = p
                        self._rotate_left(z)
                        p = z.parent
                        g = p.parent
                    p.red = False
                    g.red = True
                    self.recolors += 2
                    self._rotate_right(g)
            else:
                y = g.left
                if y is not None and y.red:
                    p.red = False
                    y.red = False
                    g.red = True
                    self.recolors += 3
                    z = g
                else:
                    if z is p.left:
                        z = p
                        self._rotate_right(z)
                        p = z.parent
                        g = p.parent
                    p.red = False
                    g.red = True
                    self.recolors += 2
                    self._rotate_left(g)
        if self.root.red:
            self.root.red = False
            self.recolors += 1

    def height(self):
        best = 0
        stack = [(self.root, 0)]
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            if node.left is not None:
                stack.append((node.left, d + 1))
            if node.right is not None:
                stack.append((node.right, d + 1))
        return best

    def black_depth(self):
        """returns (ok, d) where d is the common black depth of all nodes with <2 children."""
        depths = set()
        stack = [(self.root, 0)]
        while stack:
            node, bd = stack.pop()
            bd += 0 if node.red else 1
            if node.left is None or node.right is None:
                depths.add(bd)
            if node.left is not None:
                stack.append((node.left, bd))
            if node.right is not None:
                stack.append((node.right, bd))
        return len(depths) == 1, depths.pop() if len(depths) == 1 else None

    def check(self):
        if self.root.red:
            return False, "root not black"
        bad = [False]
        stack = [(self.root, 1 if not self.root.red else 0)]
        while stack:
            node, bd = stack.pop()
            for child in (node.left, node.right):
                if child is None:
                    continue
                if node.red and child.red:
                    bad[0] = True
                if child.parent is not node:
                    bad[0] = True
                stack.append((child, bd + (0 if child.red else 1)))
        ok, d = self.black_depth()
        if bad[0]:
            return False, "red-red or parent pointer"
        if not ok:
            return False, "unequal black depth"
        return True, f"black depth {d}"



def encode_24_as_rb(node, parent=None):
    """GTG p. 513: 2-node -> black; 3-node -> black with one red child; 4-node -> black with two."""
    ks, cs = node.keys, node.children
    if len(ks) == 1:
        b = RBNode(ks[0], red=False, parent=parent)
        if cs:
            b.left = encode_24_as_rb(cs[0], b)
            b.right = encode_24_as_rb(cs[1], b)
        return b
    if len(ks) == 2:
        b = RBNode(ks[0], red=False, parent=parent)
        r = RBNode(ks[1], red=True, parent=b)
        b.right = r
        if cs:
            b.left = encode_24_as_rb(cs[0], b)
            r.left = encode_24_as_rb(cs[1], r)
            r.right = encode_24_as_rb(cs[2], r)
        return b
    b = RBNode(ks[1], red=False, parent=parent)
    rl = RBNode(ks[0], red=True, parent=b)
    rr = RBNode(ks[2], red=True, parent=b)
    b.left, b.right = rl, rr
    if cs:
        rl.left = encode_24_as_rb(cs[0], rl)
        rl.right = encode_24_as_rb(cs[1], rl)
        rr.left = encode_24_as_rb(cs[2], rr)
        rr.right = encode_24_as_rb(cs[3], rr)
    return b


class EncodedRB(RedBlack):
    """a RedBlack whose shape came from the (2,4) tree, not from insert fixups."""
    def __init__(self, root):
        self.root = root
        self.size = 0
        self.rotations = 0
        self.recolors = 0
        self.max_rotations_one_insert = 0
        self.comparisons = 0


# ---------------------------------------------------------- small case: GTG's claim
print("== GTG p. 514: h' = d, the (2,4) height equals the red-black black depth")
print("   (the black depth is read off a red-black tree BUILT from the (2,4) tree, so the")
print("    claim is tested on the correspondence itself, not on two independent insert traces)")
print(f"{'n':>8} {'(2,4) height':>13} {'encoded black depth':>20} {'encoded rb height':>18} {'bound 2log2(n+1)-2':>19} {'independent rb depth':>20}")
for n in (10, 100, 1_000, 10_000, 100_000):
    keys = rng.sample(range(10 * n), n)
    t24 = Tree24()
    rb = RedBlack()
    for k in keys:
        t24.insert(k)
        rb.insert(k)
    t24_ok, t24_note = t24.check()
    rb_ok, rb_note = rb.check()
    enc = EncodedRB(encode_24_as_rb(t24.root))
    enc_ok, enc_note = enc.check()
    ok_bd, d = enc.black_depth()
    ok_bd2, d2 = rb.black_depth()
    print(f"{n:8,} {t24.height():13} {d:20} {enc.height():18} {2*math.log2(n+1)-2:19.1f} {d2:20}")
    assert t24_ok, t24_note
    assert rb_ok, rb_note
    assert enc_ok, f"encoding broke a red-black property: {enc_note}"
    assert d == t24.height(), f"GTG's h' = d failed at n={n}: {t24.height()} vs {d}"

print("\n== ascending insertion: L22's 19,999-node chain, in both structures")
print(f"{'n':>8} {'(2,4) height':>13} {'log2(n+1)':>10} {'splits':>8} {'max cascade':>12} {'build ms':>10}"
      f" | {'rb height':>10} {'rotations':>10} {'max rot/insert':>15} {'recolors':>10}")
for n in (1_000, 10_000, 100_000):
    t_b, t24 = build_time(Tree24, range(n))
    t_r, rb = build_time(RedBlack, range(n))
    print(f"{n:8,} {t24.height():13} {math.log2(n+1):10.1f} {t24.splits:8,} {t24.max_cascade:12}"
          f" {t_b*1e3:10.1f} | {rb.height():10} {rb.rotations:10,} {rb.max_rotations_one_insert:15} {rb.recolors:10,} {t_r*1e3:9.1f}")

print("\n== random insertion, 100,000 keys: what the bounds actually allow")
n = 100_000
keys = rng.sample(range(10 * n), n)
t_a, t24 = build_time(Tree24, keys)
t_b, rb = build_time(RedBlack, keys)
lo = math.log2(n + 1) - 1
hi = 2 * math.log2(n + 1) - 2
print(f"   (2,4) height {t24.height()}  (Formula 11.9: log4(n+1) = {math.log(n+1,4):.2f} <= h <= log2(n+1) = {math.log2(n+1):.2f})")
print(f"   rb height    {rb.height()}  (GTG's bound {lo:.2f} .. {hi:.2f})")
print(f"   rb black depth {rb.black_depth()[1]} == (2,4) height {t24.height()}: {rb.black_depth()[1] == t24.height()}")
print(f"   splits {t24.splits:,}, max split cascade {t24.max_cascade}, rotations {rb.rotations:,}, max rotations in one insert {rb.max_rotations_one_insert}")
print(f"   build: (2,4) {t_a*1e3:.1f} ms, red-black {t_b*1e3:.1f} ms")
ok, note = rb.check()
print(f"   red-black properties verified: {ok} ({note})")
ok, note = t24.check()
print(f"   (2,4) size and depth properties verified: {ok} ({note})")

print("\n== the constant-restructuring claim (GTG p. 524), measured on 100,000 inserts")
print(f"   rotations in total: {rb.rotations:,} = {rb.rotations/n:.3f} per insert, maximum in any single insert: {rb.max_rotations_one_insert}")
print(f"   recolourings:       {rb.recolors:,} = {rb.recolors/n:.3f} per insert")
print(f"   (2,4) splits:       {t24.splits:,} = {t24.splits/n:.3f} per insert, longest cascade {t24.max_cascade}")

print("\n== search cost at 100,000 keys")
probes = [rng.randrange(10 * n) for _ in range(20_000)]
t_24 = timed(lambda: [t24.search(k) for k in probes], repeats=5)
t_rb = timed(lambda: [rb.search(k) for k in probes], repeats=5)
t24.comparisons = rb.comparisons = 0          # count comparisons once, outside the timed repeats
for k in probes:
    t24.search(k)
for k in probes:
    rb.search(k)
print(f"   (2,4)      {t_24/len(probes)*1e6:6.3f} us/search, {t24.comparisons/len(probes):.1f} key comparisons")
print(f"   red-black  {t_rb/len(probes)*1e6:6.3f} us/search, {rb.comparisons/len(probes):.1f} key comparisons")
print(f"   (L23 for reference: AVL 16.8 comparisons at 2,028 ns)")

print("\n== the same 100,000 keys through every search structure of this unit")
print(f"   {'structure':>12} {'height':>7} {'cmp/search':>12} {'ns/search':>11} {'source':>10}")
print(f"   {'plain bst':>12} {39.2:7.1f} {22.9:12.1f} {2514:11} {'L22':>10}")
print(f"   {'avl':>12} {19:7} {16.8:12.1f} {2028:11} {'L23':>10}")
print(f"   {'red-black':>12} {rb.height():7} {rb.comparisons/len(probes):12.1f} {t_rb/len(probes)*1e9:11.0f} {'here':>10}")
print(f"   {'(2,4)':>12} {t24.height():7} {t24.comparisons/len(probes):12.1f} {t_24/len(probes)*1e9:11.0f} {'here':>10}")
