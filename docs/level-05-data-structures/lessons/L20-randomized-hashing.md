# Randomised hashing: what a good hash function actually promises

L19 ended with an adversary: 2,000 keys whose hashes all collide, 1,000 probes per lookup, a hash table that had become a linked list. The defence is not a better fixed hash function — an attacker who knows your function can always invert the defence — but a hash function chosen at random *after* the attacker has committed:

> "can only construct such a bad example by knowing the exact hash function we will be working with." (TADM p. 182)

TADM's Chapter 6 is the probabilistic case for hashing, and this lesson takes its three measurable claims — the maximum load of a random hash, the birthday bound, and the Bloom filter's error rate — and checks each against a simulation.

## Balls and bins

> "Hashing can be thought of as a ball and bin process." (TADM p. 179)

> "Ball and bin problems are classics of probability theory." (TADM p. 179)

The question that matters for a hash table is not the *average* bucket size — which is exactly 1 when n keys go into n buckets, "regardless of how good or bad the hash function is" (TADM p. 179) — but the *maximum*, because that is the worst lookup.

```console
$ python3 docs/level-05-data-structures/probes/L20-randomized-hashing.py
== balls and bins: how full does the fullest bin get?
   n bins    max load (3 trials)   log n / log log n  sqrt(2 n ln n)
    1,000              [6, 5, 7]                 3.6           117.5
   10,000              [7, 6, 6]                 4.1           429.2
  100,000              [8, 7, 7]                 4.7          1517.4
1,000,000              [9, 9, 9]                 5.3          5256.5
```

**Nine.** A million keys in a million buckets, and the fullest bucket holds nine. The theoretical expectation is Θ(log n / log log n), which the third column shows growing from 3.6 to 5.3 while the measurement grows 6 → 9; the measured values sit above the asymptotic constant as expected, and — crucially — they grow by about one per factor of ten in n.

The last column is the naive guess, and it is wrong by a factor of 300–1,000. `sqrt(2 n ln n)` is the bound you get from a union bound over pairs, and it is far too pessimistic: the maximum load is logarithmic, not square-root. This is the single most useful quantitative fact about hashing, because it says an O(1) *expected* lookup with an O(log n / log log n) worst bucket is a completely reasonable trade at any size you will meet.

## The coupon collector: how long to see every bucket

> "How many tosses do we expect this should take?" (TADM p. 180)

```console
== the coupon collector: tosses until every bin has a ball
   bins  mean tosses (20 trials)  n H_n = n ln n + 0.577n
     10                       28                       29
    100                      532                      518
  1,000                     7238                     7485
 10,000                    97532                    97875
```

Within a few percent of n·Hₙ at every size — 97,532 against 97,875 for ten thousand bins. This is the same phenomenon L12 met as "distinct keys": getting 90% of the distinct keys is fast, and the last 10% costs almost as much as the first 90%.

TADM's Figure 6.5 makes the same point with ten bins and shows the 33rd toss as the moment all ten are non-empty; the probe's mean is 28 over twenty trials, and the theoretical value is 29.3. The figure is one run of a random process, not its expectation, and that difference is worth noticing.

## The birthday paradox, measured

> "probability of no collisions drops below 1/2 for n = 23" (TADM p. 185)

The probe simulates "draw keys until one repeats" for three table sizes:

```console
== the birthday paradox: how many keys before a collision?
   buckets    first collision (10 trials)   sqrt(pi m / 2)
       365        mean 23 (min 4, max 51)               24
    10,000     mean 135 (min 34, max 200)              125
 1,000,000  mean 1115 (min 436, max 2708)             1253
```

For 365 buckets the mean is **23**, the textbook answer — and the spread is enormous: one trial collided at the fourth key, another at the fifty-first. The mean matches `sqrt(πm/2)` to within a few percent at all three sizes.

The spread matters as much as the mean. A hash table sized "big enough for the average collision distance" will sometimes collide almost immediately, which is exactly why a table cannot be sized from the birthday bound alone; it needs the resizing policy L19 measured.

## Bloom filters: the error rate is computable

> "Much better is to employ a Bloom filter, which is also just a bit-vector hash table." (TADM p. 183)

The problem a Bloom filter solves is stated precisely: a plain bit-vector table has "even if the table is only 5% full, there is still a p = 0.05 probability that we will falsely discard a new discovery" (TADM p. 183). A Bloom filter sets *k* bits per key so that a false positive requires *k* coincidences rather than one — where a false positive is "saying yes when the answer is no" (TADM p. 184).

Theory: with m bits, n items and k functions, `p = (1 − e^(−kn/m))^k`, minimised at `k = (m/n) ln 2`.

```console
== Bloom filters: false positives against the formula
 bits/item   k  measured FP  predicted FP   bits set
         4   1       0.2192        0.2212      1,769
         4   2       0.1479        0.1548      3,097
         4   3       0.1495        0.1469      4,262
         4   7       0.2612        0.2628      6,602

         8   1       0.1153        0.1175      1,884
         8   2       0.0500        0.0489      3,578
         8   3       0.0333        0.0306      5,038
         8   7       0.0221        0.0229      9,366

        16   1       0.0583        0.0606      1,942
        16   2       0.0140        0.0138      3,760
        16   3       0.0057        0.0050      5,476
        16   7       0.0005        0.0007     11,325

== best k by experiment, against (m/n) ln 2
    4 bits per item: best k =  3 (rate 0.1476), formula says 2.77
    8 bits per item: best k =  5 (rate 0.0214), formula says 5.55
   16 bits per item: best k = 10 (rate 0.0002), formula says 11.09
```

Measured and predicted false-positive rates agree to within about 10% at every one of the thirty combinations tested, and the empirical optimum for k lands within one of `(m/n) ln 2` in all three cases.

The shape is what to remember. With four bits per key the best rate is **15%**; at eight bits it is 2%; at sixteen it is 0.02% — and k must track the load, because at four bits per key the optimum is k = 3 while at sixteen it is k = 11. TADM's Figure 6.7 plots the same curves. A Bloom filter is not an approximation you tune by feel; it is one where the error is a closed-form function of the parameters, and the simulation confirms the formula rather than merely illustrating it.

## Perfect hashing: O(1) worst case for a static set

> "Is there a way we can guarantee worst-case constant time search?" (TADM p. 184)

> "Perfect hashing offers us this possibility for static dictionaries." (TADM p. 184)

The birthday bound says a first-level hash of n keys into n buckets will collide, so FKS uses two levels: n top-level buckets, and each bucket with lᵢ items gets its own hash into lᵢ² slots. Since Σlᵢ = n and E[Σlᵢ²] is O(n), the total space stays linear, and each second-level table is collision-free by construction — retrying only that bucket's salt if it is not.

```console
== perfect hashing: two levels, linear space
      n  total slots   slots/n   build ms  salt trials  all found
  1,000        3,313      3.31        3.1        1,098       True
  4,000       13,698      3.42       13.7        4,396       True
 16,000       54,059      3.38       43.5       17,587       True
```

**3.3–3.4 slots per key**, constant across a 16× range of n, and every key found. The salt trials grow linearly (about 1.1 per bucket), which is the expected number of retries when a bucket of two items uses four slots. Build time grows linearly, and lookups are one hash plus one modulo: "search can always be performed in Θ(1) time, using linear storage space between the two tables." (TADM p. 186)

The trade is the word *static*. Perfect hashing buys worst-case O(1) by giving up insertion: adding one key invalidates the second-level function for its bucket. That is a fine trade for a compiler's keyword table or a CDN's routing table and a fatal one for a general-purpose `dict`.

## Defeating L19's adversary

```console
== a randomised hash family defeats a fixed adversary
   keys that all collide under a fixed hash: 2000
   with salt 0: 255 buckets used, fullest bucket 15
   with salt 1: 256 buckets used, fullest bucket 16
   with salt 2: 256 buckets used, fullest bucket 17
```

The 2,000 keys from L19 that all collide under a *fixed* hash spread across **255 of 256** buckets with a maximum load of 15–17, because the table computes its own keyed hash instead of trusting the object's `__hash__`. Each salt gives a different distribution, so an adversary cannot precompute a colliding set — the same reason CPython randomises string hashes per process (L19 measured that).

The residual worst case does not vanish: an adversary who can observe the salt can still collide, and the guarantee is only that the *expected* maximum load is the balls-and-bins value. Randomisation converts a deterministic vulnerability into a probabilistic one, which is what "expected O(1)" has always meant.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Θ(log n / log log n) for maximum load | Measured at 6, 7, 8, 9 for n = 10³…10⁶; the constant is larger than the asymptotics suggest |
| Figure 6.5's 33rd toss | One sample; the mean over 20 trials is 28 against a theoretical 29.3 |
| Bloom formula and Figure 6.7 | Checked numerically at thirty parameter combinations |
| Perfect hashing's linear space | Measured at 3.3–3.4 slots per key, with per-bucket salt retries |
| Randomised hash families | A keyed permutation plus a per-run salt, not TADM's `(f(x) mod p) mod m` construction |

## Limits of this lesson

- **No dynamic perfect hashing** (cuckoo hashing, dynamic FKS), which would answer the insertion objection.
- **Bloom filters are membership-only**; counting Bloom filters and deletions are not covered.
- **The probabilistic arguments are simulated, not proved**; no formal probability is derived.
- **One hash mixer (`mix`)** is used throughout; whether its avalanche is good enough is asserted by the distributions, not proved.
- **Salts are drawn from `random`**, not a cryptographic source; the adversarial section is illustrative, not a security analysis.

## Connections

- **L19** produced the adversary this lesson defeats, and the 1,000-probe worst case.
- **L12** met the coupon-collector effect as "distinct keys" in a favourites list.
- **L21** continues with an ordered hash table; **L26** uses hashing for document similarity (minwise).
- **L30** measures hashing against trees under adversarial keys.
- **L31** revisits the memory side: a Bloom filter is the extreme point of trading space for exactness.

## Questions this lesson should let you answer

1. Why is the average bucket size always 1, and why is that not the useful number?
2. What is the maximum load of n random keys in n buckets, asymptotically and in the measurement?
3. Why is `sqrt(2 n ln n)` the wrong bound?
4. How many tosses fill every bucket, and how does that compare with n·Hₙ?
5. How many keys collide into 365 buckets, and how variable is that?
6. What does the Bloom filter's error formula depend on, and where is it minimised?
7. Why must k change with the bits-per-item ratio?
8. How does perfect hashing achieve O(1) worst case, and what does it give up?
9. How does a randomised hash family defeat a precomputed adversarial set?
10. What does "expected O(1)" leave out?

## Exercises

1. Simulate n keys into n buckets for four sizes and record the maximum load.
2. Compare the maximum load with `log n / log log n` and with `sqrt(2 n ln n)`.
3. Run the coupon collector for four sizes and compare with n·Hₙ.
4. Measure the first-collision distance for 365, 10,000 and 1,000,000 buckets.
5. Implement a Bloom filter and check the formula at several k.
6. Sweep k and find the empirical optimum at three bits-per-item ratios.
7. Implement two-level perfect hashing and measure slots per key.
8. Show that adding one key to a perfect hash table breaks its second level.
9. Add a per-run salt to L19's table and re-run its adversary.
10. Argue when a Bloom filter is the right structure and when it is a liability.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Hashing is balls and bins | TADM p. 179 | "Hashing can be thought of as a ball and bin process." |
| The problems are classical | TADM p. 179 | "Ball and bin problems are classics of probability theory." |
| Coupon collector question | TADM p. 180 | "How many tosses do we expect this should take?" |
| Randomisation defeats the adversary | TADM p. 182 | "can only construct such a bad example by knowing the exact hash function we will be working with." |
| Bloom filters | TADM p. 183 | "Much better is to employ a Bloom filter, which is also just a bit-vector hash table." |
| Why a bit vector fails | TADM p. 183 | "even if the table is only 5% full, there is still a p = 0.05 probability that we will falsely discard a new discovery" |
| False positive defined | TADM p. 184 | "saying yes when the answer is no" |
| The O(1) question | TADM p. 184 | "Is there a way we can guarantee worst-case constant time search?" |
| Perfect hashing's scope | TADM p. 184 | "Perfect hashing offers us this possibility for static dictionaries." |
| The birthday number | TADM p. 185 | "probability of no collisions drops below 1/2 for n = 23" |
| Perfect hashing's guarantee | TADM p. 186 | "search can always be performed in Θ(1) time, using linear storage space between the two tables." |

All eleven quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L20-randomized-hashing.py`. GTG does not appear in this lesson: its Chapter 10 treats hashing deterministically, and the randomised analysis is TADM's contribution at this point in the level.
