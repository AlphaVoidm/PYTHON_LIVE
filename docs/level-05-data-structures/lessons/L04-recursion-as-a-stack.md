# Recursion: the call frame as a data structure

> "Recursion is a technique by which a function makes one or more calls to itself during execution" (GTG p. 149)

A data-structure level cares about recursion for a reason the book states only in passing: a recursive function is **using a stack it never declared**. Every call allocates an activation record, the records nest, and the nesting is unwound in last-in-first-out order. That is a stack — the structure L09 builds by hand — and the day you replace recursion with an explicit stack is the day the connection stops being a metaphor.

So this lesson reads chapter 4 for cost rather than for elegance. Recursion is the right shape for the problems that follow (trees in L13, traversals in L14, search trees in L22–L25, graph walks in L27), and it is the wrong shape whenever the depth is proportional to the data. Those are two different statements and this lesson measures both.

## Base cases, recursive cases, and the analysis rule

Every recursive definition has two parts: "it contains one or more base cases" (GTG p. 150), which are "defined nonrecursively in terms of fixed quantities" (GTG p. 150), and recursive cases that reduce to smaller instances. Factorial makes the shape obvious — `n! = n·(n−1)!` with `0! = 1` — and the book's point is that the definition is not the implementation: a recursive `factorial` in Python builds `n` frames to compute a number a loop reaches in one pass.

The analysis rule follows from the same picture:

> "we only account for the number of operations that are performed within the body of that activation" (GTG p. 161)

and then sum over activations. That is all a "recursion trace" is: a count of activations, which is why the probes below count calls rather than instrument time.

## Frames are not free, and the bill is visible

```console
$ python3 docs/level-05-data-structures/probes/L04-recursion.py
== default recursion limit and the real depth it allows
sys.getrecursionlimit(): 1000
deepest successful call chain: 995

== every call is a frame, and frames are not free
900 elements, recursive:    12682 us, peak 3209.3 KB
900 elements, loop:           247 us, peak    0.8 KB
recursion cost 51x time and 4279x memory
```

The limit is 1000 and the deepest chain that completes is 995, because the interpreter, the probe and the exception handling each occupy frames before your function starts. That is a hard ceiling on recursion depth, not a performance hint.

The second block is the cost of the mechanism. Summing 900 integers recursively took **51× the time and 4,279× the memory** of the loop, because each of those 900 activations retained its own frame while the chain was open — 3.2 MB of peak allocation against 0.8 KB. A recursive tree walk over a million nodes does not fit in that budget, which is why L14's traversals are written both recursively and with an explicit stack.

## Counting activations: where recursion goes exponential

```console
== counting calls: the exponential trap
fib(10) =     55 with     177 calls,    0.016 ms, calls/answer = 3.2
fib(15) =    610 with    1973 calls,    0.166 ms, calls/answer = 3.2
fib(20) =   6765 with   21891 calls,    1.510 ms, calls/answer = 3.2
fib(25) =  75025 with  242785 calls,   24.343 ms, calls/answer = 3.2
```

Each answer costs about 3.2 calls — `fib(n)` needs ~φⁿ activations for an answer of size φⁿ, so the call count grows by 1.618 per step while the answer does too. Time grew 1,500× from n = 10 to n = 25, which is the exponential the textbook draws.

The book's own example is worse, and it is worth seeing the exact doubling:

```console
== recursive duplicate check: the book's unique3 blow-up
n= 5:       31 calls,     0.017 ms (2^n = 32)
n=10:     1023 calls,     0.162 ms (2^n = 1024)
n=15:    32767 calls,     5.448 ms (2^n = 32768)
n=20:  1048575 calls,   102.173 ms (2^n = 1048576)
```

Every call count is exactly `2ⁿ − 1`. The algorithm is correct and unusable: at n = 20 it has already spent 100 ms, and each further element doubles the work. The book's verdict on this whole family is blunt — "we examine several problems in which a poorly implemented recursion causes drastic inefficiency" (GTG p. 165).

The fix is to stop recomputing, which is dynamic programming's territory (L06) and is worth one measurement here to show that the recursion itself was never the problem:

```console
== memoisation: same recursion, linear calls
fib_memo(200) = 280571172992510140037611932413038677189525
time 0.164 ms | cache_info: hits=198 misses=201
```

Same recursive definition, 201 misses for n = 200 instead of 10⁴¹ activations, and an answer a naive loop would need big integers for anyway.

## Depth is the logarithm when the recursion halves

```console
== binary search: depth is the log, not the size
n=      16:   5 frames for the worst case (log2 n = 4)
n=    1024:  11 frames for the worst case (log2 n = 10)
n=   65536:  17 frames for the worst case (log2 n = 16)
n= 1048576:  21 frames for the worst case (log2 n = 20)
```

One frame per halving, plus one for the `lo > hi` termination. A million-element search uses **21 frames**, so the 995-frame ceiling is irrelevant for divide-and-conquer recursion and decisive for linear recursion. That asymmetry is the practical rule for the rest of the level: depth must be logarithmic in the data, never proportional to it.

## Infinite recursion, and what raising the limit does

> "each successive call creates an activation record requiring additional memory" (GTG p. 168)

so a recursion that fails to shrink never terminates politely — it exhausts the stack. Python converts that into `RecursionError`, and the temptation is to raise the limit:

```console
== tail recursion is not free in Python
fact_recursive(20): 2432902008176640000 | fact_loop(20): 2432902008176640000
deep tail call -> RecursionError | maximum recursion depth exceeded

== raising the limit moves the wall, it does not remove it
chain(4000) with limit 5000: 4000
limit restored to 1000
```

`sys.setrecursionlimit(5000)` did allow a 4,000-deep chain. It did not make the recursion safe: the limit is a Python-level counter, while the actual frames live on the C stack, so a limit raised far enough converts a catchable `RecursionError` into a crash that takes the interpreter with it. The probe raises it, uses it, and restores it — and the lesson does **not** recommend the practice.

## Tail recursion is not eliminated in Python

> "the Python interpreter must maintain activation records that keep track of the state of each nested call" (GTG p. 178)

Scheme and some functional languages reuse the frame when the recursive call is the last operation (tail-call elimination). CPython does not, and the probe shows the consequence: `fact_recursive(20)` is exact but `fact_recursive(1010)` raises. A tail-recursive function can always be rewritten as a loop, and the book says exactly what that buys:

> "Although this only shifts the memory usage from the interpreter to our stack" (GTG p. 178)

— the frames still exist, but now you control how many, and you can keep only the fields each level needs. That sentence is the bridge from this lesson to L09: an explicit stack is cheaper not because it is magic, but because it stores less than a full interpreter frame.

## Divergences from the 2013 text

| The book | Python 3.11.2 here |
| --- | --- |
| A recursive `factorial` and `binary_search` at the chapter's sizes | Same code, but the 995-frame ceiling is measured rather than assumed |
| Fibonacci used to motivate exponential blow-up | Call counts measured exactly (`3.2` calls per answer, `2ⁿ − 1` for `unique3`) |
| `sys.setrecursionlimit` mentioned among risks | Raised and restored in the probe, with the C-stack caveat stated |
| Memoisation is chapter 12's subject (dynamic programming) | Used here only as the measured fix for exponential activations; the technique itself is L06's |

## Limits of this lesson

- **The C stack is not instrumented.** Frame sizes are inferred from `tracemalloc` peaks; no `frame.f_locals` introspection and no `sys._getframe` walking is done.
- **No micro-benchmark of frame creation.** The 51× and 4,279× figures are whole-workload comparisons, not per-frame costs; per-frame cost is not claimed anywhere.
- **Generators and coroutines are not covered.** They are another form of suspended frame, and they belong to L09's deque-and-producer discussion rather than here.
- **Tail-call elimination is described as absent, not emulated.** Trampolining is named and dismissed in one line; it is not implemented.
- **TADM contributes nothing to this lesson.** Its treatment of recursion is chapter 1.4 (induction) and chapter 10 (dynamic programming), both deferred to level 06; the second-book check is therefore an absence, recorded rather than filled.

## Connections

- **L03** established how to count operations; this lesson counts activations.
- **L09** builds the explicit stack that replaces the interpreter's, using the book's own framing on p. 178.
- **L13–L14** recurse over trees, where depth is logarithmic only if the tree is balanced — L23 makes it so.
- **L22** uses recursion in search trees, with the same depth caveat.
- **L06** turns the exponential call counts measured here into dynamic programming.

## Questions this lesson should let you answer

1. Which data structure does a recursive function use without declaring it?
2. Why does a chain of 1,000 calls fail when the limit is exactly 1,000?
3. Why did a recursive sum of 900 integers use 3.2 MB against 0.8 KB for the loop?
4. What is the call count of `unique3` at n = 20, and what is its shape?
5. Why does memoisation not change the recursion, only the calls?
6. Why is a million-element binary search only 21 frames deep?
7. What does raising `sys.setrecursionlimit` actually change, and what does it not?
8. What does converting a tail-recursive function to a loop buy, given that the frames still exist?

## Exercises

1. Measure the deepest successful chain on your machine with the default limit, then with the limit at 2,000.
2. Time a recursive and an iterative sum at 100, 300 and 900 elements and plot the ratio.
3. Count activations for `fib(n)` at n = 5…15 and check the ratio against φ.
4. Confirm the `2ⁿ − 1` call count of `unique3` at three sizes.
5. Add `lru_cache` to `unique3`'s helper and measure the reduction.
6. Instrument `binary_search` to print the range at each call and count frames for n = 1,000,000.
7. Show a function that is tail-recursive and rewrite it as a loop; compare memory at depth 900.
8. Trigger a `RecursionError`, capture the message, and then make the failure impossible by rewriting the algorithm iteratively.
9. Replace a recursive tree walk with an explicit list used as a stack, and count the maximum stack size.
10. Explain, in two sentences, when recursion is the right design and when it is a memory bug.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Recursion defined | GTG p. 149 | "Recursion is a technique by which a function makes one or more calls to itself during execution" |
| Base cases exist | GTG p. 150 | "it contains one or more base cases" |
| Base cases are fixed | GTG p. 150 | "which are defined nonrecursively in terms of fixed quantities" |
| Analysis per activation | GTG p. 161 | "we only account for the number of operations that are performed within the body of that activation" |
| Misused recursion is slow | GTG p. 165 | "we examine several problems in which a poorly implemented recursion causes drastic inefficiency" |
| Activations cost memory | GTG p. 168 | "each successive call creates an activation record requiring additional memory" |
| The interpreter keeps records | GTG p. 178 | "the Python interpreter must maintain activation records that keep track of the state of each nested call" |
| An own stack only moves the cost | GTG p. 178 | "Although this only shifts the memory usage from the interpreter to our stack" |

All eight quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L04-recursion.py`; its timings change between runs (the 51× and 4,279× ratios were 54× and 4,279× on the previous run), and only the call counts and frame depths are stable enough to quote as facts.
