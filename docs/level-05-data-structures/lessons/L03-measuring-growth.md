# Algorithm analysis: measuring growth before claiming it

Every remaining lesson in this level makes a complexity claim, and every one of them is checked. This lesson builds the rig that does the checking, and it starts from a tension the two books state differently.

Goodrich opens the chapter with experiments and then warns against them: "there are three major limitations to their use for algorithm analysis" (GTG p. 112), the worst being that "An algorithm must be fully implemented in order to execute it to study its running time experimentally." (GTG p. 112) Skiena opens with the opposite instinct — algorithms should be comparable "without implementing them" (TADM p. 31) — and supplies the counting model that makes that possible.

Both are right, and the resolution is the rule this level follows: **theory predicts, measurement falsifies.** A big-O claim is a prediction about how a curve bends; a timing rig can confirm or break it, and nothing else here pretends to be more than that.

> "Our two most important tools are (1) the RAM model of computation and (2) the asymptotic analysis of computational complexity." (TADM p. 31)

## The RAM model, and the lie it tells

Skiena's model is deliberately crude: "Each simple operation (+, *, –, =, if, call) takes exactly one time step." (TADM p. 31) Under it, `find_max` over n elements costs about n comparisons, a nested duplicate scan costs about n², and the counting is language-independent and needs no computer.

The lie is in "exactly one time step". In CPython a loop iteration costs hundreds of nanoseconds while the same work inside a C-implemented builtin costs a fraction of it, so the model gets **ratios** right and **absolute costs** badly wrong. This lesson measures both: the ratios, which is what asymptotics is for, and the constants, which is what the model throws away.

## What a big-O claim actually asserts

> "we focus on the growth rate of the running time as a function of the input size n" (GTG p. 123)

and the notation "disregards constant factors" (GTG p. 123): `f(n)` is *O(g(n))* when some constant `c` and threshold `n₀` make `f(n) ≤ c·g(n)` for every larger `n`. The book's worked example is `8n + 5 = O(n)` with `c = 9, n₀ = 5` (GTG p. 124), and it makes the point that the constants are not unique — `c = 13, n₀ = 1` works too.

Which is why the notation is a relation, not an equation: "it is not fully correct to say" `f(n) = O(g(n))`, because the symmetry would be nonsense (GTG p. 124). In this level, "is O(n)" always means "grows no faster than a constant times n, past some point".

Skiena adds the reason the notation has to be loose at all: exact time-complexity functions are complicated enough to have "too many bumps" — binary search runs a little faster when `n = 2^k − 1` because the partitions divide evenly (TADM p. 34). The bumps are real; the curve is still the thing you plan with.

## The rig: minimum of five, and how noisy that still is

```console
$ python3 docs/level-05-data-structures/probes/L03-growth.py
== one fixed operation, five runs: how noisy is a clock?
runs (ms): 2.40 2.04 1.92 1.97 2.01
spread: 1.25x between slowest and fastest

== clock resolution
a single addition measured as 753 ns; perf_counter resolution is about 1 ns
```

Three facts to build on. `perf_counter` reports nanoseconds, but a **measured** addition costs 753 ns — the call and loop overhead is three orders of magnitude above the clock's resolution, so any timing below a microsecond is measuring the interpreter's bookkeeping. Repeated runs of the same work vary by 25% here, which is why the rig takes the **minimum** of five: the smallest value is the least contaminated by other processes, not the average of noise.

Note what the rig does *not* do: there is no warm-up run. The first of the five is included and simply loses. That is a deliberate simplification, stated so it is not mistaken for care.

## Fitting the exponent

If `t(n) ≈ a·n^b` then `log t = log a + b·log n`, so a least-squares slope of log time against log n estimates the exponent. Five sizes are enough to see it:

```console
== measured exponents (log-log slope of time against n)
find_max            O(n)      measured 0.99
has_duplicates_set  O(n)      measured 1.06
has_duplicates_naive O(n^2)   measured 2.00
sorted()            O(n log n) measured 0.99
```

The two linear workloads came out at 0.99 and 1.06, and the nested scan at exactly 2.00 — the curve bends the way the counting model says. That is a genuine confirmation, and it is the check every later lesson repeats.

The fourth line is the honest failure. `sorted()` is O(n log n), and over this range n log n is *almost* linear, so the fit reports 0.99 and cannot distinguish the two. A fitted exponent is a coarse instrument: it separates n from n² easily, and n from n log n not at all.

## Doubling ratios, which do separate them

If `t(2n)/t(n) ≈ 2 + 2/log₂n` for an n log n workload and exactly 2 for a linear one, the ratio is a sharper question than the slope:

```console
== doubling ratios separate n from n log n where a slope cannot
n=2^13: find_max   0.135 ms (x) | sorted   0.948 ms (x) | n log n predicts x
n=2^14: find_max   0.285 ms (x 2.11) | sorted   2.245 ms (x 2.37) | n log n predicts x 2.14
n=2^15: find_max   0.608 ms (x 2.14) | sorted   4.572 ms (x 2.04) | n log n predicts x 2.13
n=2^16: find_max   1.114 ms (x 1.83) | sorted   9.782 ms (x 2.14) | n log n predicts x 2.12
```

`sorted()` doubled by 2.37, 2.04 and 2.14 against a prediction of 2.12–2.14, which is the n log n signature. But look at the linear baseline: 2.11, 2.14, then **1.83**. A truly linear workload should double twice-over; measurement noise pushed one ratio 8% below its prediction. Two lessons in one table — the ratio sees structure that the slope missed, and a single ratio is not evidence.

## Where the asymptotically better choice loses

The first decision of the level's decision map: scan a list, or build a set and look up?

```console
== the crossover: building a set costs more than it saves, until it does
n=    5: list scan      0.4 us | set looked-up      0.5 us
n=   20: list scan      1.8 us | set looked-up      1.4 us
n=  100: list scan     26.4 us | set looked-up      5.8 us
n=  500: list scan    572.8 us | set looked-up     27.3 us
n= 2000: list scan   9238.0 us | set looked-up    114.0 us
n= 5000: list scan  57917.3 us | set looked-up    362.6 us
```

Asymptotically the set is O(n) and the scan is O(n²), so the set is "better" — except at n = 5, where constructing a hash table costs more than four comparisons. The crossover is between 5 and 20 and it is not a constant of nature: it moves with the cost of hashing, the cost of allocation, and the machine.

Figure 3.5 (GTG p. 124) is this exact situation drawn: `f(n)` and `c·g(n)` cross at `n₀`, and below that point the slower-growing function is not yet winning. The book draws the crossing to define big-O; read it as a picture of the crossover below.

This is the moment to be precise about the claim. "Set lookup is O(1)" is true per operation and tells you nothing about whether to build one. What you need is the cost of the whole job, which is why every structure in this level is measured on a workload, not on an operation.

## Same big-O, different constant

```console
== same big-O, different constant
n= 100000: python loop    2.09 ms | builtin sum    0.27 ms | ratio 8x
n= 400000: python loop    9.32 ms | builtin sum    1.57 ms | ratio 7x
```

Both are O(n). One is a Python-level loop, the other is a C loop, and they differ by roughly 8× at both sizes — a constant factor that big-O deliberately discards and that a real decision cannot. The RAM model would call both "n additions"; the machine charges 8:1.

## Summations and logarithms, checked rather than believed

The chapter's seven functions reappear throughout the level — every heap operation is a log, every tree traversal a sum — so they are worth one arithmetic check:

```console
== summations and logarithms, checked numerically
H_100000 = 12.090146 | ln n + gamma = 12.090141
sum of 1..100000 = 5000050000 | loop agrees: True
log2(1024) = 10.0 | ln(1024)/ln(2) = 10.0
levels in a binary tree of 100000 leaves: 17
```

The harmonic sum tracks `ln n + γ` to five decimal places, the closed form for 1…n matches the loop, and the log base conversion is exact — all three appear later as complexity arguments (amortised analysis in L06 and L24 uses the harmonic number; tree height in L13 and L23 uses the last line).

## The book's three limitations, held against this rig

| Limitation (GTG p. 112) | What this lesson does about it |
| --- | --- |
| Times are only comparable in the same environment | Only ratios and crossovers are reported as findings; absolute microseconds are labelled as this machine's |
| Experiments cover a limited set of inputs | The slope and doubling-ratio methods extrapolate a **shape**, and the extrapolation is stated as a prediction, not a measurement |
| An algorithm must be implemented first | The counting model is used *before* implementing — the O(n²) verdict on the naive duplicate scan was known before it was run |

That is the working agreement for the rest of level 05: count first to predict, measure second to check, and never let a single timing decide anything.

## Divergences from the books

| The books | This lesson |
| --- | --- |
| `time.time()` for elapsed time (GTG p. 111), which the book itself calls wall-clock and which falters under CPU sharing | `time.perf_counter`, monotonic and nanosecond-resolution |
| Exact complexity curves discussed as functions | Exact curves are not fitted; slopes and doubling ratios are, and their blind spot (n versus n log n) is demonstrated |
| RAM model: every simple operation is one step | Measured: a Python-level addition costs ~750 ns against the clock's 1 ns, so constants are reported separately |

## Limits of this lesson

- **One machine, one interpreter.** Python 3.11.2, 64-bit, this sandbox. Every absolute number here would change on other hardware; the shapes would not.
- **No statistical treatment.** Minimum-of-five is a robust habit, not an estimator with an error bar; there are no confidence intervals and no repeated-measures analysis.
- **Small sizes by design.** The fits use n from 200 to 3,200 and doubling up to 65,536 so the lesson stays quick; those ranges cannot separate n from n log n, which is stated rather than hidden.
- **The clock is trusted at the microsecond scale**, not below it; sub-microsecond claims are not made anywhere in this level.
- **Space complexity is not measured here.** The rig times; memory is counted in L01's way (`sys.getsizeof`, `tracemalloc`) and revisited in L28.

## Connections

- **L01** measured memory with `tracemalloc`; this lesson measures time, and both use the same "minimum of repeats, reported honestly" discipline.
- **L06** uses the harmonic number to prove that `append` is amortised O(1), and then counts resize events to check it.
- **L07** applies this rig to every `list` operation.
- **L19** is where the set-versus-list crossover becomes a load-factor argument.
- **L30** turns these measurements into the decision map.

## Questions this lesson should let you answer

1. What does the RAM model get right, and what does it throw away?
2. State the big-O definition and use it to show that `8n + 5` is O(n).
3. Why is "f(n) = O(g(n))" the wrong notation, and what should be said instead?
4. Why does the rig take the minimum of five rather than the mean?
5. Why can a fitted log-log slope of 0.99 be compatible with an n log n algorithm?
6. What does a doubling ratio of 2.14 tell you that a slope of 1.0 does not?
7. When is building a set slower than scanning a list, and why is the crossover not a constant?
8. Give two algorithms that are both O(n) and differ by 8×, and explain why big-O is still useful.

## Exercises

1. Reproduce the five-run spread for your own machine and compute the ratio between slowest and fastest.
2. Measure `find_max` at five sizes and fit the exponent; then repeat with sizes 10× larger and compare.
3. Fit `sorted()` at n from 2¹⁰ to 2¹⁶ and report the slope; explain why it is closer to 1 than to 1.1.
4. Compute the doubling ratios for `has_duplicates_naive` and compare with the prediction of 4 for an O(n²) workload.
5. Find the exact crossover for list-scan versus set-lookup on your machine by bisecting between n = 5 and n = 50.
6. Time a Python loop against `sum()` at three sizes and report the constant factor.
7. Verify the harmonic approximation to five decimal places for n = 10³, 10⁴, 10⁵.
8. Show that `sum(range(1, n+1)) == n*(n+1)//2` for any n you like, and explain why the closed form is O(1).
9. Measure a workload whose exact complexity has "bumps" (for example, binary search at n = 2^k − 1 versus 2^k) and describe what you see.
10. Write down one claim you could only make with measurement and one you could only make with counting.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Experiments can study running time | GTG p. 111 | "we can study its running time by executing it on various test inputs and recording the time spent during each execution" |
| Wall-clock caveat | GTG p. 111 | "The time function measures relative to what is known as the wall clock." |
| Three limitations | GTG p. 112 | "there are three major limitations to their use for algorithm analysis" |
| Implementation requirement | GTG p. 112 | "An algorithm must be fully implemented in order to execute it to study its running time experimentally." |
| Growth rate is the subject | GTG p. 123 | "we focus on the growth rate of the running time as a function of the input size n" |
| Worked big-Oh example | GTG p. 124 | "The function 8n+5 is O(n)." |
| Notation is a relation | GTG p. 124 | "it is not fully correct to say" |
| RAM step cost | TADM p. 31 | "Each simple operation (+, *, –, =, if, call) takes exactly one time step." |
| The two tools | TADM p. 31 | "Our two most important tools are (1) the RAM model of computation and (2) the asymptotic analysis of computational complexity." |
| Exact curves are bumpy | TADM p. 34 | "Have too many bumps" |
| Complexity as a function | TADM p. 34 | "Each of these time complexities defines a numerical function for any given algorithm" |

All eleven quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L03-growth.py`, committed with this lesson; every timing in it is from this machine and will differ on yours, and the lesson says so wherever it matters.
