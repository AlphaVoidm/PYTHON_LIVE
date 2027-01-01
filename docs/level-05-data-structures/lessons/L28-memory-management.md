# Reference counts, cycles and fragmentation

Every lesson so far measured *time*. This one measures the other resource, and it starts with the admission that the earlier asymptotic space bounds were the easy part:

> "In practice, the performance of a computer system is also greatly impacted by the management of the computer's memory systems." (GTG p. 698)

Three mechanisms decide what a Python program actually costs in memory: reference counting, the cyclic collector that picks up what counting misses, and the allocator that decides whether freed memory ever comes back. All three are measurable from inside the interpreter.

## Reference counts

> "Within the state of every Python object is an integer known as its reference count." (GTG p. 701)

and GTG points at the tool: "Within the sys module there is a function named getrefcount that returns an integer equal to the reference count for the object sent as a parameter." (GTG p. 701)

```console
== reference counts: an O(1) field on every object (GTG 15.1.2)
   after `x = []`:                 getrefcount = 2
   after `y = x`:                  getrefcount = 3
   after two slots in a list hold it: getrefcount = 5
   after `del y`:                  getrefcount = 4
   after clearing the list:        getrefcount = 2
```

Each new name adds one, each `del` removes one. The count starts at 2 rather than 1 because the argument to `getrefcount` is itself a reference — the detail GTG warns about, confirmed by the first line.

The last line of that block is a wrinkle GTG's 2013 text could not have described:

```console
   small integers are shared: getrefcount(5) = 1,000,000,037 in this build — a
   sentinel for an immortal object, not a count that can reach zero
```

Cached small integers and interned strings in this build report counts near 10⁹. They are *immortal* — the interpreter never frees them, and the count is a flag in disguise. The O(1) space and O(1) time GTG describes are real:

> "The maintenance of a reference count for each object adds O(1) space per object, and the increments and decrements to the count add O(1) additional computation time per such operations." (GTG p. 701)

but the count is not always a number you can reason about.

## The case reference counting cannot handle

> "it is important to recognize that an object with a nonzero reference count need not qualify as live." (GTG p. 701)

> "There may exist a group of objects that have references to each other, even though none of those objects are reachable from a root object." (GTG p. 701)

Two nodes pointing at each other hold each other's count at 1 forever:

```console
== cycles: reference counting alone cannot free these (GTG p. 701)
   two nodes referencing each other: refcounts 2 and 2
   after `del a, b` plus gc.collect(): weakrefs alive? False
   20,000 two-node cycles, GC switched off and the list dropped:
     cycles still alive before collect: 20,000
     gc.collect() returned 40,000 unreachable objects in 5.7 ms
     cycles still alive after collect:  0
```

With the collector disabled, **all 20,000 cycles survive** dropping every outside reference — 40,000 objects holding memory that reference counting will never release. One `gc.collect()` costs **5.7 ms** and frees all 40,000. That is 0.14 µs per object, and it is the price of the mark phase:

> "In the mark-sweep garbage collection algorithm, we associate a mark bit with each object that identifies whether that object is live." (GTG p. 702)

GTG's warning about the sweep is the part that matters for fragmentation: "we can also optionally coalesce all the allocated space in the memory heap into a single block, thereby eliminating external fragmentation for the time being." (GTG p. 702) — *for the time being*, because allocations immediately re-fragment it.

## What the collector costs when there is nothing to collect

```console
== what the cyclic collector costs when you allocate a lot
   allocating 400,000 small dicts:   110.1 ms with the collector enabled
   the same with gc.disable():          109.2 ms  (1.01x)
   generation 0: 1,568 collections,        0 objects collected
   generation 1:   142 collections,        0 objects collected
   generation 2:     0 collections,        0 objects collected
   thresholds: (700, 10, 10), so gen0 fills every 700 net allocations
```

Two numbers to keep. The collector ran **1,568 times and collected nothing** — every one of those dicts was freed by reference counting the moment it went out of scope, so the cyclic collector had no cycles to find. And the total cost is **1%**, because generations 0 and 1 are cheap scans.

That 1% is not a constant. L21 met the same machinery from the other side: timing *tiny* object allocations with the collector enabled produced 134.9 ms one run and 741.6 ms the next (**5.5×**) for identical work. When individual allocations are a few nanoseconds, garbage collection is no longer a 1% line item — it is the noise floor, and `gc.disable()` around a build is the standard fix.

## What an object costs before it holds anything

> "With Python, all objects are stored in a pool of memory, known as the memory heap or Python heap" (GTG p. 699)

and that heap is organised in blocks. The per-object price of the block header is visible through `sys.getsizeof`:

```console
               object   sys.getsizeof
                int 0              28
            int 2**70              36
                float              24
                 bool              28
         empty str ''              49
             str 'abcd'              53
        empty tuple ()              40
        tuple (1,2,3)              64
        empty list []              56
         list [1,2,3]              88
        empty dict {}              64
           dict {1:1}             224
          empty set()             216
            bytes b''              33
           array('i')              80
```

**28 bytes for an integer, 49 for an empty string, 216 for an empty set.** This is why L02's "a list element costs 8 bytes" was only ever half the story: the element is 8 bytes of pointer, and the object behind it is 28 more. `dict {1:1}` at 224 bytes shows the other extreme — a hash table pays for its table before storing its first entry.

Per element, once the structure is large enough for the header to amortise:

```console
== growth per element, which is what actually dominates
   n =       1: list         64 bytes (  64.0/elem) | dict        224 bytes ( 224.0/entry)
   n =     100: list        856 bytes (   8.6/elem) | dict      4,688 bytes (  46.9/entry)
   n =   1,000: list      8,056 bytes (   8.1/elem) | dict     36,952 bytes (  37.0/entry)
   n = 100,000: list    800,056 bytes (   8.0/elem) | dict  5,242,960 bytes (  52.4/entry)
```

The list converges to **8.0 bytes per element** — exactly the pointer width, matching L02's doubling analysis. The dict settles around **37–52 bytes per entry**, five times more, because a hash table stores the hash, the key pointer, the value pointer and its own load-factor slack. L18 measured the *speed* justification for that overhead; this is the bill.

## The call stack is memory too

> "A running Python program has a private stack, known as the call stack or Python interpreter stack, that is used to keep track of the nested sequence of currently active (that is, nonterminated) invocations of functions." (GTG p. 703)

> "Each entry of the stack is a structure known as an activation record or frame" (GTG p. 703)

```console
   a 500-deep recursion added 7,864 bytes at its peak (16 bytes per frame, as tracemalloc sees it)
   that figure is a floor, not the cost: CPython 3.11 runs Python calls on the interpreter's
   own stack, which tracemalloc does not track. The ceiling is: recursion limit 1000,
   and a 900-deep recursion succeeded
```

This is the lesson's most instructive negative result. `tracemalloc` reports **16 bytes per frame**, which is obviously not what a frame costs — it is what the *tracing tool can see*, and frames live on a stack the tool does not instrument. The honest conclusion is a warning: a memory profiler that reports nothing for recursion is not telling you recursion is free. L04 measured where it actually bites — the **995-frame ceiling**, after which the interpreter raises rather than corrupting its stack.

## Leaks, and the tool that prevents them

A cache that stores values strongly is a leak by construction; a cache that stores *weak* references is not:

```console
== a cache with strong references is a leak; weak references are not
   20,000 entries: strong cache holds 20,000 objects, weak cache holds 0 (the objects were dropped on creation)
   after dropping the strong cache: 0 still alive
```

The strong dict holds all 20,000 entries alive. The weak dict holds zero: each `Entry` was created, weakly referenced, and immediately reference-counted away because nothing else pointed at it. Dropping the strong cache frees all 20,000 at once — no `gc.collect()` needed, because there were no cycles. `weakref` is the direct application of reference counting as a *feature* rather than a limitation: it lets a cache observe objects without owning them.

## Does freed memory go back to the operating system?

```console
== does freeing return memory to the operating system?
   baseline RSS   34.5 MB; one 50 MB bytearray ->   82.3 MB; freed ->   34.9 MB
   a single large allocation is returned: 47.5 MB came back
   200,000 x 1 kB objects: RSS   34.9 ->  233.1 ->  228.3 MB
   returned to the OS: 4.8 MB of 198.3 MB (2%)
   allocating the same 200,000 objects again took RSS to  233.2 MB (+4.9 MB), so the memory
   was reused rather than re-requested
```

**One 50 MB allocation returns 47.5 MB when freed. Two hundred megabytes in 1 kB pieces returns 4.8 MB — 2%.** The process's resident size stays at 228.3 MB while holding nothing, because the allocator keeps what it has: CPython's arenas for small objects, glibc's free lists for the rest. Re-allocating the same 200,000 objects then costs only 4.9 MB of new RSS, which proves the retention is *reuse*, not a leak.

This is the fragmentation GTG describes when comparing allocation strategies:

> "the best-fit algorithm tends to produce the worst external fragmentation, since the leftover parts of the chosen holes tend to be small." (GTG p. 700)

The measured consequence is the one that surprises people reading a memory graph: a long-running Python process that peaks at 200 MB and then drops its data will keep showing 200 MB, and that is normal.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Free-list allocator with first-fit / best-fit / next-fit / worst-fit | CPython's actual allocator, observed through `tracemalloc` and `/proc/self/status` |
| Mark-sweep described with an explicit mark bit and an in-place DFS | The real generational collector, measured through `gc.get_stats()` |
| Reference counts presented as a clean integer | Cached ints report an immortal sentinel near 10⁹ in this build, so the count is not always meaningful |
| The call stack described conceptually | `tracemalloc` cannot see frames; only the ceiling (995) is measurable |
| GTG 15.1.3 lists registers, caches and memory hierarchy | Deferred to L29, which covers GTG 15.2 |

## Limits of this lesson

- **No allocator-level experiment.** First-fit versus best-fit is described, not implemented; measuring CPython's internal policy would require instrumenting the C allocator.
- **Peak versus current RSS is easy to confuse**, and `ru_maxrss` only ever rises — this lesson had to read `/proc/self/status` to measure current usage.
- **The cyclic collector's cost is workload-specific.** 1% here and 5.5× in L21 is a range, not a law.
- **No measurement of memory *fragmentation* inside a container** (for example a list that grows and shrinks), only at the process level.
- **`sys.getsizeof` excludes referenced objects**, so the per-entry dict figure understates the true cost when keys and values are themselves objects.

## Connections

- **L02** established the 8-byte pointer and the doubling policy; this lesson adds the object behind the pointer.
- **L03 and L12** measured `__slots__` at 119.9 → 79.9 bytes per node, which is this lesson's per-object overhead being avoided.
- **L18** justified the dict's space with its speed; this lesson prices it.
- **L21** hit the cyclic collector as benchmark noise; here it is the subject.
- **L29** moves outward to caches and external memory, where the same "space is not free" logic operates at a coarser granularity.

## Questions this lesson should let you answer

1. What does a reference count cost in space and time, per object?
2. Why does `getrefcount` report one more than you expect?
3. Why can a cycle never be freed by reference counting?
4. What does the mark-sweep collector do, and what does it cost per object?
5. Why did 1,568 collections in this workload free nothing?
6. What does an empty dict cost, and why?
7. Why does a list converge to 8 bytes per element while a dict does not?
8. Why did 200 MB in small objects return only 4.8 MB to the OS?
9. How does a weak reference prevent a cache from leaking?
10. Why can a memory profiler report 16 bytes for a frame that costs far more?

## Exercises

1. Predict and then measure the refcount of a list held by two names.
2. Build 20,000 two-node cycles, disable the collector, and count survivors.
3. Time one `gc.collect()` over those cycles.
4. Run an allocation workload with the collector on and off.
5. Print `gc.get_stats()` deltas for the same workload.
6. Tabulate `sys.getsizeof` for ten built-in types.
7. Measure list and dict size per element at five sizes.
8. Measure RSS before, during and after freeing 200 MB of small objects.
9. Show that re-allocating the same memory costs almost nothing.
10. Explain, with numbers, why a long-running process keeps a high-water mark.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Memory management affects performance | GTG p. 698 | "In practice, the performance of a computer system is also greatly impacted by the management of the computer's memory systems." |
| Objects live in a heap | GTG p. 699 | "With Python, all objects are stored in a pool of memory, known as the memory heap or Python heap" |
| The heap is block-structured | GTG p. 699 | "The storage available in the memory heap is divided into blocks" |
| Best-fit fragments badly | GTG p. 700 | "the best-fit algorithm tends to produce the worst external fragmentation, since the leftover parts of the chosen holes tend to be small." |
| Every object carries a count | GTG p. 701 | "Within the state of every Python object is an integer known as its reference count." |
| Counting costs O(1) space and time | GTG p. 701 | "The maintenance of a reference count for each object adds O(1) space per object, and the increments and decrements to the count add O(1) additional computation time per such operations." |
| `getrefcount` exists | GTG p. 701 | "Within the sys module there is a function named getrefcount that returns an integer equal to the reference count for the object sent as a parameter." |
| Nonzero is not the same as live | GTG p. 701 | "it is important to recognize that an object with a nonzero reference count need not qualify as live." |
| Cycles can be unreachable | GTG p. 701 | "There may exist a group of objects that have references to each other, even though none of those objects are reachable from a root object." |
| Mark bits | GTG p. 702 | "In the mark-sweep garbage collection algorithm, we associate a mark bit with each object that identifies whether that object is live." |
| Coalescing is temporary | GTG p. 702 | "we can also optionally coalesce all the allocated space in the memory heap into a single block, thereby eliminating external fragmentation for the time being." |
| The interpreter has a call stack | GTG p. 703 | "A running Python program has a private stack, known as the call stack or Python interpreter stack, that is used to keep track of the nested sequence of currently active (that is, nonterminated) invocations of functions." |
| Stack entries are frames | GTG p. 703 | "Each entry of the stack is a structure known as an activation record or frame" |

All thirteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L28-memory.py`.
