# Graph representations: the same graph four ways

A graph is not one data structure but a family of them, and the choice between the members is decided by two numbers — how many vertices and how many edges. GTG's survey names the candidates:

> "In an adjacency list, we maintain, for each vertex, a separate list containing those edges that are incident to the vertex." (GTG p. 627)

> "the adjacency list structure groups the edges of a graph by storing them in smaller, secondary containers that are associated with each individual vertex" (GTG p. 630)

This lesson builds the same graph four ways and measures the differences that GTG's Table 14.1 states as asymptotics.

## Four representations of one sparse graph

n = 2,000 vertices, m = 4,000 edges — 0.2% of the 1,999,000 possible pairs:

```console
== the same sparse graph in four representations (n = 2,000, m = 4,000)
        structure      bytes  relative  build ms
        edge list    257,248       1.0x      0.22
   adjacency list    218,504       0.8x      0.38
    adjacency map    514,760       2.0x      0.59
   adjacency matrix 32,128,568     124.9x     32.78

   the matrix allocates 62x the memory of the adjacency map for a graph
   that uses 0.20% of the possible edges (n*(n-1)/2 = 1,999,000)
```

Two results worth pausing on. First, the **edge list is not the smallest**: 257 kB of tuples versus the adjacency list's 218 kB of integers, because a Python tuple costs 56 bytes and an integer in a list costs 8. Second, the matrix costs **32.1 MB against the adjacency map's 0.5 MB — 62×** — for a graph that uses a fifth of one percent of the possible edges. GTG names that as the matrix's structural weakness:

> "the O(n²) space usage of an adjacency matrix is typically far worse than the O(n + m) space required of the other representations" (GTG p. 633)

## One edge lookup

```console
== finding one edge, 2,000 random pairs
   edge list          98.87 us/query   (O(m): scans until found or exhausted)
   adjacency list     0.099 us/query   (O(min(deg)): a list membership test)
   adjacency map      0.081 us/query   (O(1) expected: a dict membership test)
   adjacency matrix   0.063 us/query   (O(1) worst case: an index)
```

The edge list is **1,200× slower** than any of the others — it has no index at all, and answering "is (u,v) an edge" means scanning the whole edge set. GTG's analysis of the adjacency list's weakness is the interesting one:

> "the best implementation of `get_edge(u,v)` requires O(min(deg(u),deg(v))) time, because we must search through either I(u) or I(v)" (GTG p. 632)

measured at 0.099 µs, barely behind the map's 0.081 µs — because in a graph with average degree 4, `min(deg)` is about 2. The asymptotics matter when degrees are large; here they are noise. The matrix is fastest at 0.063 µs, which is the advantage GTG states:

> "The most significant advantage of an adjacency matrix is that any edge (u,v) can be accessed in worst-case O(1) time" (GTG p. 633)

## Traversal: where the matrix's cost model breaks

Breadth-first search visits every incidence of every reached vertex; a matrix has no incidences, only rows, so it must scan all n cells per vertex:

> "to find the edges incident to vertex v, we must presumably examine all n entries in the row associated with v" (GTG p. 633)

```console
== breadth-first search, sparse graph: adjacency map against matrix
   both reach 1,964 and 1,964 vertices
   adjacency map:     0.45 ms (visits 8,000 incidences)
   matrix:           73.88 ms (scans 4,000,000 cells = 500x the incidences)
   ratio: 165x
```

Both searches find exactly the same 1,964 vertices — the representations answer identically — but one touches 8,000 things and the other 4,000,000. **165×** in wall clock, on a graph where the matrix's O(1) edge lookup is irrelevant because BFS never looks up a specific edge.

This is the lesson's central point in one measurement: **the right representation depends on the operations, not on the graph.** The matrix wins the micro-benchmark above and loses the traversal by two orders of magnitude.

## The dense case, and TADM's advice

TADM's decision rules start with the general case:

> "The two basic data structures for representing graphs are adjacency matrices and adjacency lists." (TADM p. 452)
> "In general, for most things, adjacency lists are the way to go." (TADM p. 452)

and then immediately carve out the exception:

> "If your graph is very dense, meaning that a large fraction of the vertex pairs define edges, there is probably no compelling reason to use adjacency lists. You are doomed to use Θ(n²) space anyway." (TADM p. 452)
> "Indeed, for complete graphs, matrices will be more concise due to the elimination of pointers." (TADM p. 452)

Measured on the complete graph with n = 1,000 (m = 499,500):

```console
== the dense case TADM describes: a complete graph (n = 1,000, m = 499,500)
   adjacency map:    37.0 MB  (499,500 edges, 999,000 dict entries)
   matrix:            8.1 MB  (1,000,000 cells)
   the matrix is 4.6x smaller here, which is TADM's point about dense graphs
   BFS on the complete graph: adjacency map 24.3 ms, matrix 30.9 ms (1.27x)
```

**The matrix is 4.6× smaller**, exactly as TADM predicts, because 999,000 dict entries cost far more than 1,000,000 boolean cells. And the traversal penalty disappears: BFS takes 24.3 ms against 30.9 ms, a factor of 1.27 instead of 165. When the graph is dense, scanning a row of length n is not waste — almost every cell is an edge.

The crossover is measurable directly, at a fixed 1,000 vertices:

```console
== the crossover: memory at a fixed 1,000 vertices, growing density
           m   density   adjacency map       matrix     winner
       2,000      0.4%         257,456    8,065,240    adj map
      20,000      4.0%       1,542,976    8,065,240    adj map
      50,000     10.0%       4,560,936    8,065,240    adj map
     100,000     20.0%       9,275,984    8,065,240     matrix
     200,000     40.0%      18,530,144    8,065,240     matrix
     499,500    100.0%      36,979,352    8,065,240     matrix
```

The matrix's cost is flat at 8.07 MB; the adjacency map grows with m and passes it between 10% and 20% density — near 90,000 edges, or about **18%**. That is the number behind "use lists unless the graph is dense": for n = 1,000, dense means more than roughly one edge in six.

## Conversion is cheap

> "Note that it costs only time linear in the size of the larger data structure to convert between adjacency matrices and adjacency lists." (TADM p. 453)

```console
== converting between the two (TADM p. 453: linear in the larger structure)
   matrix -> adjacency list over 1,000,000 cells: 31.5 ms
   adjacency list -> matrix over 499,500 edges: 28.8 ms
```

Both directions take about 30 ms for a 1,000-vertex complete graph, so the choice is not permanent — you can build one and derive the other, which is why TADM adds "This conversion is unlikely to be the bottleneck in any application".

## GTG's implementation choice

GTG's own `Graph` class does not implement the textbook matrix; it uses an adjacency map so that vertices can be arbitrary objects rather than integers 0…n−1, and it accepts a weaker guarantee in exchange:

> "a consequence of our design is that some of the worst-case running time bounds for the graph ADT operations, given in Table 14.1, become expected bounds" (GTG p. 634)

Expected, not worst-case, because a hash lookup can collide (L19 measured that at length). The probe takes the same route: integer vertex labels with dict-of-dict incidence maps.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Edge list stored as a `PositionalList` of edge objects referring to vertex objects | A Python list of `(u, v)` tuples — smaller and faster than the book's structure, and the comparison is therefore generous to the edge list |
| Vertices are `Vertex` objects with `_element` and incidence collections | Integer vertex ids, so memory figures measure the *containers*, not object overhead |
| Adjacency matrix of `None`/edge references with resizing on vertex insertion | A list of lists of booleans, fixed at n |
| GTG's `Graph` class supports directed graphs, edge labels, and modification | Undirected, unlabelled, built once |
| TADM's advice is qualitative | The 18% density crossover is measured for n = 1,000 specifically |

## Limits of this lesson

- **No directed graphs and no edge weights**, so the data structures that shine for weighted graphs (adjacency maps with edge objects) are only partly exercised.
- **No vertex or edge deletion**, which is where the matrix's "adding or removing vertices is problematic, as the matrix must be resized" bites.
- **Memory is `tracemalloc` peak allocation**, not resident set size, and Python's small-integer sharing flatters both list-based structures.
- **The density sweep fixes n = 1,000**; the crossover density is not independent of n (it falls as n grows, since the matrix grows as n² and the list as m).
- **No traversal comparison for dense graphs at larger n**, because building an n = 10,000 complete graph is not feasible in this harness.

## Connections

- **L05–L09** built the dynamic arrays the adjacency list's secondary containers rest on.
- **L18–L20** explain why the adjacency *map* gets O(1) expected lookups and why GTG's bounds become expected.
- **L26**'s tries are the other "specialised structure" in this unit — different question, same trade-off between space and query speed.
- **L28** uses these representations for BFS and DFS proper, where the traversal costs measured here become the inner loop.
- **L29**'s memory-hierarchy discussion is the other reason the matrix can win: a flat array has better locality than a dict of dicts.

## Questions this lesson should let you answer

1. What does each of the four representations store, and what does each make cheap?
2. Why is an edge list slower than an adjacency list at finding one edge?
3. Why is `get_edge` O(min(deg u, deg v)) in an adjacency list?
4. Why does BFS on a sparse graph punish a matrix so heavily?
5. At what density does a matrix start to win on memory, and why is that number not universal?
6. Why can a matrix be *smaller* than a list representation for a complete graph?
7. What does GTG's implementation give up by using a dict of dicts instead of a matrix?
8. Why is conversion between representations not a serious cost?
9. Which representation would you use for a road network, and which for a dense similarity graph?
10. How would vertex deletion change the matrix's appeal?

## Exercises

1. Build all four representations of a 2,000-vertex, 4,000-edge graph and measure their memory.
2. Time 2,000 edge lookups in each.
3. Run BFS in the adjacency map and the matrix and compare.
4. Repeat on a complete graph of 1,000 vertices.
5. Sweep density at fixed n and find the memory crossover.
6. Convert a matrix to adjacency lists and time it.
7. Explain why the edge list is not the smallest structure in Python.
8. Break the matrix BFS by adding an isolated vertex and see what changes.
9. Predict the crossover density for n = 10,000 and justify it.
10. Choose a representation for a 5-million-vertex social graph and defend it.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What an adjacency list is | GTG p. 627 | "In an adjacency list, we maintain, for each vertex, a separate list containing those edges that are incident to the vertex." |
| Why it is called that | GTG p. 630 | "the adjacency list structure groups the edges of a graph by storing them in smaller, secondary containers that are associated with each individual vertex" |
| Its weakness | GTG p. 632 | "the best implementation of `get_edge(u,v)` requires O(min(deg(u),deg(v))) time, because we must search through either I(u) or I(v)" |
| The matrix's advantage | GTG p. 633 | "The most significant advantage of an adjacency matrix is that any edge (u,v) can be accessed in worst-case O(1) time" |
| The matrix's traversal cost | GTG p. 633 | "to find the edges incident to vertex v, we must presumably examine all n entries in the row associated with v" |
| The matrix's space cost | GTG p. 633 | "the O(n²) space usage of an adjacency matrix is typically far worse than the O(n + m) space required of the other representations" |
| GTG's design weakens guarantees | GTG p. 634 | "a consequence of our design is that some of the worst-case running time bounds for the graph ADT operations, given in Table 14.1, become expected bounds" |
| The two candidates | TADM p. 452 | "The two basic data structures for representing graphs are adjacency matrices and adjacency lists." |
| The default choice | TADM p. 452 | "In general, for most things, adjacency lists are the way to go." |
| The dense exception | TADM p. 452 | "If your graph is very dense, meaning that a large fraction of the vertex pairs define edges, there is probably no compelling reason to use adjacency lists. You are doomed to use Θ(n²) space anyway." |
| Why matrices win when dense | TADM p. 452 | "Indeed, for complete graphs, matrices will be more concise due to the elimination of pointers." |
| Conversion is cheap | TADM p. 453 | "Note that it costs only time linear in the size of the larger data structure to convert between adjacency matrices and adjacency lists." |

All twelve quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L27-graph-representations.py`.
