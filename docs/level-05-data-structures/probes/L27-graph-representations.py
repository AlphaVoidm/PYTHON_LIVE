"""Graph representations: the same graph four ways, and where each one loses."""

import gc
import random
import time
import tracemalloc
from collections import deque


def timed(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


def mem(fn):
    gc.collect()
    tracemalloc.start()
    obj = fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return obj, peak


rng = random.Random(47)


def sparse_graph(n, m):
    edges = set()
    while len(edges) < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.add((u, v) if u < v else (v, u))
    return sorted(edges)


def complete_graph(n):
    return [(u, v) for u in range(n) for v in range(u + 1, n)]


# ------------------------------------------------------------- representations
def build_edge_list(n, edges):
    return [(u, v) for u, v in edges]


def build_adj_list(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def build_adj_map(n, edges):
    adj = [{} for _ in range(n)]
    for u, v in edges:
        adj[u][v] = True
        adj[v][u] = True
    return adj


def build_matrix(n, edges):
    m = [[False] * n for _ in range(n)]
    for u, v in edges:
        m[u][v] = True
        m[v][u] = True
    return m


def bfs_list(adj, start):
    seen = bytearray(len(adj))
    seen[start] = 1
    q = deque([start])
    order = 0
    while q:
        v = q.popleft()
        order += 1
        for w in adj[v]:
            if not seen[w]:
                seen[w] = 1
                q.append(w)
    return order


def bfs_matrix(mat, start):
    n = len(mat)
    seen = bytearray(n)
    seen[start] = 1
    q = deque([start])
    order = 0
    while q:
        v = q.popleft()
        order += 1
        row = mat[v]
        for w in range(n):
            if row[w] and not seen[w]:
                seen[w] = 1
                q.append(w)
    return order


def bfs_map(adj, start):
    seen = bytearray(len(adj))
    seen[start] = 1
    q = deque([start])
    order = 0
    while q:
        v = q.popleft()
        order += 1
        for w in adj[v]:
            if not seen[w]:
                seen[w] = 1
                q.append(w)
    return order


print("== the same sparse graph in four representations (n = 2,000, m = 4,000)")
n, m = 2_000, 4_000
edges = sparse_graph(n, m)

elist, elist_mem = mem(lambda: build_edge_list(n, edges))
adjl, adjl_mem = mem(lambda: build_adj_list(n, edges))
adjm, adjm_mem = mem(lambda: build_adj_map(n, edges))
mat, mat_mem = mem(lambda: build_matrix(n, edges))

t_elist = timed(lambda: build_edge_list(n, edges))
t_adjl = timed(lambda: build_adj_list(n, edges))
t_adjm = timed(lambda: build_adj_map(n, edges))
t_mat = timed(lambda: build_matrix(n, edges))

print(f"   {'structure':>14} {'bytes':>10} {'relative':>9} {'build ms':>9}")
base = elist_mem
for name, bytes_, t in (("edge list", elist_mem, t_elist), ("adjacency list", adjl_mem, t_adjl),
                        ("adjacency map", adjm_mem, t_adjm), ("adjacency matrix", mat_mem, t_mat)):
    print(f"   {name:>14} {bytes_:10,} {bytes_/base:9.1f}x {t*1e3:9.2f}")

print(f"\n   the matrix allocates {mat_mem/adjm_mem:.0f}x the memory of the adjacency map for a graph")
print(f"   that uses {100*m/(n*(n-1)/2):.2f}% of the possible edges (n*(n-1)/2 = {n*(n-1)//2:,})")

print("\n== finding one edge, 2,000 random pairs")
pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(2_000)]
pairs = [(u, v) for u, v in pairs if u != v]


def get_edge_list(u, v):
    for a, b in elist:
        if (a == u and b == v) or (a == v and b == u):
            return True
    return False


def get_adj_list(u, v):
    return v in adjl[u]


def get_adj_map(u, v):
    return v in adjm[u]


def get_matrix(u, v):
    return mat[u][v]


t_el = timed(lambda: [get_edge_list(u, v) for u, v in pairs[:200]], repeats=1) / 200 * 1e6
t_al = timed(lambda: [get_adj_list(u, v) for u, v in pairs]) / len(pairs) * 1e6
t_am = timed(lambda: [get_adj_map(u, v) for u, v in pairs]) / len(pairs) * 1e6
t_mx = timed(lambda: [get_matrix(u, v) for u, v in pairs]) / len(pairs) * 1e6
print(f"   edge list      {t_el:9.2f} us/query   (O(m): scans until found or exhausted)")
print(f"   adjacency list {t_al:9.3f} us/query   (O(min(deg)): a list membership test)")
print(f"   adjacency map  {t_am:9.3f} us/query   (O(1) expected: a dict membership test)")
print(f"   adjacency matrix {t_mx:7.3f} us/query   (O(1) worst case: an index)")

print("\n== breadth-first search, sparse graph: adjacency map against matrix")
count_l = bfs_map(adjm, 0)
t_l = timed(lambda: bfs_map(adjm, 0))
count_m = bfs_matrix(mat, 0)
t_m = timed(lambda: bfs_matrix(mat, 0))
print(f"   both reach {count_l:,} and {count_m:,} vertices")
print(f"   adjacency map: {t_l*1e3:8.2f} ms (visits {2*m:,} incidences)")
print(f"   matrix:        {t_m*1e3:8.2f} ms (scans {n*n:,} cells = {n*n/(2*m):,.0f}x the incidences)")
print(f"   ratio: {t_m/t_l:.0f}x")
del mat
gc.collect()

print("\n== the dense case TADM describes: a complete graph (n = 1,000, m = 499,500)")
n2 = 1_000
complete = complete_graph(n2)
adjm2, adjm2_mem = mem(lambda: build_adj_map(n2, complete))
mat2, mat2_mem = mem(lambda: build_matrix(n2, complete))
print(f"   adjacency map: {adjm2_mem/1e6:7.1f} MB  ({len(complete):,} edges, {2*len(complete):,} dict entries)")
print(f"   matrix:        {mat2_mem/1e6:7.1f} MB  ({n2*n2:,} cells)")
print(f"   the matrix is {adjm2_mem/mat2_mem:.1f}x smaller here, which is TADM's point about dense graphs")
t_l2 = timed(lambda: bfs_map(adjm2, 0))
t_m2 = timed(lambda: bfs_matrix(mat2, 0))
print(f"   BFS on the complete graph: adjacency map {t_l2*1e3:.1f} ms, matrix {t_m2*1e3:.1f} ms ({t_m2/t_l2:.2f}x)")

print("\n== converting between the two (TADM p. 453: linear in the larger structure)")
t_conv = timed(lambda: build_adj_list(n2, complete))
print(f"   matrix -> adjacency list over {n2*n2:,} cells: {t_conv*1e3:.1f} ms")
t_conv2 = timed(lambda: build_matrix(n2, complete))
print(f"   adjacency list -> matrix over {len(complete):,} edges: {t_conv2*1e3:.1f} ms")
print("   both are O(n^2 + m) at worst, which is what 'linear in the larger structure' means here")

print("\n== the crossover: memory at a fixed 1,000 vertices, growing density")
print(f"   {'m':>9} {'density':>9} {'adjacency map':>15} {'matrix':>12} {'winner':>10}")
n4 = 1_000
for m4 in (2_000, 20_000, 50_000, 100_000, 200_000, 499_500):
    e4 = complete_graph(n4) if m4 == 499_500 else sparse_graph(n4, m4)
    _, am_bytes = mem(lambda: build_adj_map(n4, e4))
    _, mx_bytes = mem(lambda: build_matrix(n4, e4))
    density = 100 * len(e4) / (n4 * (n4 - 1) / 2)
    winner = "matrix" if mx_bytes < am_bytes else "adj map"
    print(f"   {len(e4):9,} {density:8.1f}% {am_bytes:15,} {mx_bytes:12,} {winner:>10}")
    del e4
    gc.collect()
