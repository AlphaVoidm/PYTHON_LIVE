# How these two books argue: the war story and the theorem

Level 06 is the algorithms level, and it has two source books that teach the same subject in opposite directions.

Skiena opens with a definition of an algorithm, then spends nineteen pages showing two heuristics that look reasonable and are bad:

> "An algorithm is a procedure to accomplish a specific task." (TADM p. 3)

> "This distinction, between a problem and an instance of a problem, is fundamental." (TADM p. 3)

CLRS opens with the same object, defined more formally, and then makes an argument about technology rather than taste:

> "An algorithm is thus a sequence of computational steps that transform the input into the output." (CLRS p. 5)

Both books end up in the same place — an algorithm is judged by what it costs and whether it is correct — but they get there with different machinery. TADM gives you a counterexample and a war story and expects you to generalise. CLRS gives you a definition, a model, a theorem, and expects you to apply it. A level built from both has to keep track of which kind of claim it is reading, because the two kinds are checked differently:

- a claim about **correctness** is checked by a counterexample (to refute) or a proof (to establish);
- a claim about **cost** is checked by analysis against a model, or by measurement against a machine.

This first lesson does both, on the books' own opening examples. It has no theory of its own: it takes TADM 1.1 and 1.2 and CLRS 1.2, rebuilds them in CPython 3.11, and reports what the numbers said.

## TADM 1.1: the robot tour, and what "reasonable" is worth

The problem: a robot arm must visit a set of points and return to the start, in the order that minimises total travel — the travelling salesman problem, introduced as a manufacturing problem before it is ever named. Skiena's nearest-neighbour heuristic, `NearestNeighbor(P)`, is the obvious one: go to the closest unvisited point, repeat.

> "This algorithm has a lot to recommend it. It is simple to understand and implement." (TADM p. 6)

> "Against all these positives there is only one problem" (TADM p. 6)

The one problem is that it can produce a tour far longer than necessary, and the book proves it by construction: a small coordinate set in Figure 1.3 where the nearest-neighbour tour is visibly bad. The second heuristic, closest-pair, joins the globally closest unused pair first; it fails on its own instance in Figure 1.4. Then comes the sentence this level treats as its founding rule:

> "Clearly, both heuristics can end up with very bad tours on innocent-looking input." (TADM p. 8)

An anecdote is not a statistic. Figure 1.3 prints its own coordinates — the page's text contains the sequence `3 −5 11 −1 1 0 −21 −1 0 1 3 11` — so the instance can be typed in exactly and solved by brute force. Six points means 5! = 120 distinct tours once the start is fixed, which is nothing:

```console
== A. TADM 1.1 — the robot tour
   Figure 1.3 (book's coordinates): optimal    78.09  nearest-neighbour    87.99 ( 1.13x)  closest-pair    87.08 ( 1.12x)
      optimal order: [0, 1, 5, 3, 4, 2]
   convex ring (synthetic stand-in for Figure 1.2): optimal    37.86  nearest-neighbour    37.86 ( 1.00x)  closest-pair    44.31 ( 1.17x)
      optimal order: [0, 1, 2, 3, 4, 5]
   60 random instances, n=9 (optimal by brute force, 40,320 tours each):
      nearest-neighbour: optimal 8/60, median ratio 1.088x, worst 1.347x
      closest-pair:      optimal 0/60, median ratio 1.339x, worst 1.731x
```

Three things to notice, and the third is the one that matters.

**The book's instance reproduces.** On Figure 1.3's own points, nearest-neighbour is 13% longer than optimal and closest-pair 12% longer. The direction of the book's claim survives contact with the coordinates.

**The good instance is a shape, not a picture.** Figure 1.2 shows a ring of points where nearest-neighbour happens to be optimal. That figure is an image, not numbers, so the probe uses a synthetic convex ring as a stand-in — clearly labelled as such — and gets the behaviour the figure illustrates: nearest-neighbour finds the optimum (1.00x) while closest-pair does not (1.17x). The claim "nearest-neighbour works perfectly on the easy instance" is about convex position, and convex position is reproducible; the exact points are not.

**The bad instance is not an outlier.** Over 60 random nine-point sets, exact optimum by brute force on 40,320 tours each, nearest-neighbour was optimal 8 times out of 60 — 13% — with a median of 8.8% above optimal and a worst case of 1.35x. Closest-pair was optimal **never**, median 33.9% above optimal. Skiena's constructed instance is not a curiosity to be admired and forgotten; it is roughly the median case for one heuristic and better than the median for the other.

That is what brute force buys here: the ability to price an anecdote. The book's argument needed one counterexample per heuristic; the probe shows the counterexample is the normal state of affairs.

## TADM 1.2: three greedy rules, one of which is right

The same chapter then switches problem: a movie star may accept a set of non-overlapping filming intervals, equal pay each, and wants the largest set. Three plausible rules:

- accept the job that **starts** earliest;
- accept the **shortest** job first, deleting everything it overlaps;
- accept the job that **completes** earliest, deleting everything it overlaps.

The book breaks the first two with figures and proves the third with an exchange argument. Here is the same test run as a measurement — 300 random interval sets of up to eight jobs, optimum by exhaustive subset search:

```console
== B. TADM 1.2 — selecting the right jobs (intervals, equal pay)
   earliest-start       suboptimal on  32/300 instances, worst ratio 0.600 of optimal
   shortest-first       suboptimal on  15/300 instances, worst ratio 0.750 of optimal
   earliest-completion  suboptimal on   0/300 instances, worst ratio 1.000 of optimal
```

Earliest-completion never failed, which is what a proof predicts. The other two failed often enough to be dangerous and rarely enough to survive casual testing: the shortest-job rule picks a suboptimal set in 5% of these instances. A test suite of twenty random cases has a decent chance of missing it.

The numbers are also a lesson in the limits of random sampling. TADM says shortest-first "can still limit us to half the optimal payoff", and its constructed figure does reach that; the probe's worst random case was 0.75. Random instances almost never build the adversarial arrangement — a long job flanked by two slightly overlapping short ones — that makes the rule collapse. Both statements are true, and they answer different questions: the book proves the *bound* is tight, the probe shows how often the bound is approached in practice. Neither substitutes for the other.

The chapter's take-home lesson is the honest summary of both rules:

> "Reasonable-looking algorithms can easily be incorrect." (TADM p. 11)

> "Algorithm correctness is a property that must be carefully demonstrated." (TADM p. 11)

## CLRS 1.2: the same question, argued with arithmetic

CLRS's second section asks why algorithms matter at all, given that hardware keeps improving:

> "would you have any reason to study algorithms?" (CLRS p. 12)

and answers with an experiment: pit a **1000x faster** computer running a quadratic sort against a slow computer running a linearithmic one, on ten million numbers.

> "let us pit a faster computer (computer A) running insertion sort against a slower computer (computer B) running merge sort" (CLRS p. 13)

> "computer A is 1000 times faster than computer B in raw computing power" (CLRS p. 13)

> "They each must sort an array of 10 million numbers." (CLRS p. 13)

The book's arithmetic assumes two instructions per element-insertion for insertion sort and fifty per element per level for merge sort, and concludes that the slow machine wins by about 17x. That conclusion can be re-derived from this machine's constants, and that is a stronger test than re-reading it: if the shape of the claim is right, the direction must survive a completely different set of constants.

```console
== C. CLRS 1.2 — a faster computer running the worse algorithm
   n=  250: insertion     0.80 ms   merge    0.25 ms   ratio   3.25x
   n=  500: insertion     3.02 ms   merge    0.53 ms   ratio   5.74x
   n= 1000: insertion    12.46 ms   merge    1.21 ms   ratio  10.32x
   n= 2000: insertion    53.23 ms   merge    2.55 ms   ratio  20.88x
   fitted constants on this machine: insertion 1.265e-08 s/op^2, merge 1.195e-07 s/(op*log2 op)
   fit check at n=8000: insertion measured 0.875 s, fit predicts 0.810 s (0.93x off)
   extrapolated to n=10,000,000 (CLRS's array size): insertion     351.4 h, merge      0.5 min on this machine
   CLRS's experiment replayed: A (1000x faster) runs insertion sort in   21.09 min, B runs merge sort in    0.46 min -> B wins by  45.5x
   CLRS's own arithmetic: A      5.56 h, B    19.38 min, B faster by  17.20x
```

Read it in three parts.

**The fit is checked, not assumed.** Both constants are fitted on n up to 2,000; at n = 8,000 — outside the fitted range — the insertion-sort prediction is 7% low. That is not a proof of the model, but it is the difference between extrapolating and guessing.

**The extrapolation is stated as an extrapolation.** Insertion sort on ten million integers would take about 351 hours on this machine. Nobody ran it. The probe ran 8,000 and multiplied, and the lesson says so rather than implying a measurement it does not have.

**The conclusion survives; the ratio does not.** With this machine's constants, the slow computer running merge sort beats the fast one by 45.5x — where CLRS gets 17.2x — because the ratio between the two constants in CPython is not the ratio between CLRS's instruction counts. Insertion sort's inner loop is a Python `while` over a list, which is not 25 times cheaper per element than merge sort's, as the book's 2-versus-50 model assumes. The *direction* of the claim is structural and survives any constants: a 1000x hardware advantage cannot buy back a factor that grows with n. The *number* belongs to an implementation.

This is the pattern the level repeats for thirty lessons. A book states a claim; the claim is either proved (then the probe is a test of the proof's assumptions) or asserted (then the probe is the evidence); and when the number differs, the reason is usually a constant factor the analysis deliberately ignored.

By CLRS's own measure of what is worth knowing:

> "The answer is yes, if for no other reason than that you would still like to be certain that your solution method terminates" (CLRS p. 12)

## Why a war story is not just an anecdote

TADM 1.7 explains what the war stories in the book are for, and the sentence is worth keeping in mind as a standard:

> "Every one of the war stories is true." (TADM p. 22)

"True" is not "representative", and this lesson's numbers say exactly that: the robot-tour story is true and its instance is typical, while the scheduling story is true and its instance is adversarial. A war story tells you what *can* happen and what the engineer did; a probe tells you how often. The level uses both, and marks which is which.

TADM's own summary of the psychic-modelling story is the rule for every lesson that follows:

> "The moral of this story is to make sure that you model your problem correctly before trying to solve it." (TADM p. 25)

Model first, then the algorithm, then the measurement.

## The instrument, before the experiments

Everything in this level runs on the same interpreter as level 05 and the same convention: CPython 3.11.2, 64-bit, one machine, `time.perf_counter()` around the work, best of three, and the code in the repository under `docs/level-06-algorithms/probes/`. A number in a lesson is either printed by a probe you can run or quoted from a book with a page; there is no third kind.

The two books are mapped against each other by section:

| | TADM | CLRS |
| --- | --- | --- |
| What it is for | judgement, modelling, the catalog of problems | definitions, correctness, the analyses TADM states without proving |
| How it argues | counterexample, war story, estimation | model, invariant, theorem |
| How it is cited | printed page (TADM p. 3) | printed page (CLRS p. 5) |
| What this level takes from it | which algorithm to reach for, and when the choice is wrong | why the algorithm is correct, and what its bound means |
| Chapters used | 1-2, 4-13, and catalogue entries the lessons actually teach | 1-9, 14-15, 19-25, 34-35, and appendix A |

Every section of both books is assigned to a lesson, deferred to the level that owns it, or excluded with a reason written down — the inventory enforces it, and `docs/level-06-algorithms/AUDIT.md` will report it when the level is built out.

## The eight units

1. **Ground** (L01-L04): how the books argue, the RAM model, summations and growth, and correctness proofs.
2. **Recurrence and divide** (L05-L08): solving recurrences, mergesort and binary search, fast multiplication, and the two-pointer scan.
3. **Sorting** (L09-L13): why sort, quicksort and randomisation, heapsort, linear-time sorts, selection and medians.
4. **Graphs** (L14-L18): traversal, topological order and components, MSTs with union-find, shortest paths, all-pairs and flow.
5. **Dynamic programming** (L19-L22): the table as the idea, edit distance, sequence and subset states, and where the state space explodes.
6. **Greedy** (L23-L25): the exchange argument, Huffman and scheduling, and the problems where greedy provably fails.
7. **Search and heuristics** (L26-L28): backtracking and pruning, best-first search and A*, approximation and local search.
8. **Hardness and measure** (L29-L31): NP-completeness, coping with it, and the level's project.

This leaves out a great deal that both books contain: CLRS's advanced data structures are level 05's, its parallel, online, matrix, linear-programming, number-theory, string and machine-learning chapters belong to later levels, and TADM's catalogue is a reference to be consulted rather than taught. Writing the exclusions down is the point — a level that silently skips half a chapter is indistinguishable from one that could not fit it.

## Exercises

1. Reconstruct Figure 1.3's coordinates from the numbers on the page and confirm the tour length of 78.09.
2. Run the robot-tour comparison at n = 8, 9 and 10 and report how the optimal fraction moves. (10! is not feasible without pruning; say what you changed.)
3. Replace nearest-neighbour's starting point with the leftmost point and see whether the book's rotation argument is measurable.
4. Build the book's Figure 1.6(r) instance by hand and confirm the shortest-first rule reaches half the optimum.
5. Run the scheduling comparison at 8, 12 and 16 jobs and report whether the failure rate of each heuristic grows.
6. Fit the insertion-sort constant on n = 250-500 only, then predict n = 4,000 and compare with measurement.
7. Repeat the CLRS replay using `sorted()` instead of a hand-written merge sort and explain the new ratio.
8. Find the n at which pure-Python insertion sort takes one second on this machine, then check the fitted model.
9. Explain, in one paragraph, why CLRS's 17.2x and the measured 45.5x are not a contradiction.
10. State which claim in this lesson is a proof, which is a measurement, and which is an extrapolation.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What an algorithm is | TADM p. 3 | "An algorithm is a procedure to accomplish a specific task." |
| Problem versus instance | TADM p. 3 | "This distinction, between a problem and an instance of a problem, is fundamental." |
| The nearest-neighbour heuristic looks good | TADM p. 6 | "This algorithm has a lot to recommend it. It is simple to understand and implement." |
| But it fails | TADM p. 6 | "Against all these positives there is only one problem" |
| Both heuristics fail on ordinary input | TADM p. 8 | "Clearly, both heuristics can end up with very bad tours on innocent-looking input." |
| The chapter's take-home lesson | TADM p. 11 | "Reasonable-looking algorithms can easily be incorrect." |
| Correctness must be shown | TADM p. 11 | "Algorithm correctness is a property that must be carefully demonstrated." |
| War stories are evidence of possibility | TADM p. 22 | "Every one of the war stories is true." |
| Model the problem first | TADM p. 25 | "The moral of this story is to make sure that you model your problem correctly before trying to solve it." |
| CLRS's definition | CLRS p. 5 | "An algorithm is thus a sequence of computational steps that transform the input into the output." |
| Why study algorithms at all | CLRS p. 12 | "would you have any reason to study algorithms?" |
| The experiment | CLRS p. 13 | "let us pit a faster computer (computer A) running insertion sort against a slower computer (computer B) running merge sort" |
| The hardware gap | CLRS p. 13 | "computer A is 1000 times faster than computer B in raw computing power" |
| The input size | CLRS p. 13 | "They each must sort an array of 10 million numbers." |

All fourteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-06-algorithms`. The transcript is `docs/level-06-algorithms/probes/L06-L01-two-arguments.py`.
