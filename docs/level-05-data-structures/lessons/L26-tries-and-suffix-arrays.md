# Tries, suffix arrays and inverted indexes: preprocessing the text

Every structure in the last four lessons indexes *keys that compare*. A trie indexes the characters of a key instead, and that changes which questions are cheap. GTG frames the trade directly:

> "In this section, we take a complementary approach, namely, we present string searching algorithms that preprocess the text." (GTG p. 604)

Preprocess the text once, pay less on every later query. This lesson measures when that pays and when it emphatically does not.

## The standard trie

A trie stores the common prefixes of its strings once:

> "In this way, a trie concisely stores the common prefixes that exist among a set of strings." (GTG p. 605)

and search is a walk down the characters of the key:

> "we perform a search in T for a string X by tracing down from the root the path indicated by the characters in X" (GTG p. 606)

Building 200,000 words as a trie and as a Python `set`:

```console
== vocabulary: 200,000 words, 2,041,296 characters

== building the same 200,000 words as a trie and as a dict
   trie: 837,423 nodes, build  2246.1 ms,  130.0 MB allocated
   set:  200,000 keys,  build   117.9 ms,   12.6 MB allocated
   trie nodes per word: 4.19 (words average 10.2 characters)
   shared-prefix saving: 1,203,873 characters' worth of nodes (59% fewer nodes than characters)
```

The prefix sharing is real and large: 2.04 M characters become 837 k nodes, a **59% reduction**, because these words are built from a small syllable inventory and share beginnings heavily. The cost is that each node is a Python object holding a dict, so the trie allocates **130.0 MB against the set's 12.6 MB — 10.3×** — and takes **19×** as long to build. The sharing saves characters, not memory.

Exact search shows the same thing from the other side:

```console
== exact search: 200,000 lookups, half present
   trie   182.5 ms (  913 ns)  hits 100,000
   set     24.2 ms (  121 ns)  hits 100,000  (7.5x faster)
```

**7.5× slower** for a lookup that both structures answer correctly. If exact key search is the only operation, a hash set wins decisively — which is exactly why L18 ended where it did. A trie is worth its overhead only if you need prefix questions.

## The prefix query

```console
== the query a comparison structure cannot do: every word with a given prefix
   200 prefixes returning 186,945 words in total (934 per prefix)
   trie descent + subtree walk:   157.62 ms (   788 us per prefix)
   scan every word with startswith:  6279.42 ms ( 31397 us per prefix)
   ratio: 40x
```

The trie descends `|prefix|` edges and then walks only the matching subtree, so its cost is proportional to the *answers*; the scan costs 200,000 `startswith` calls no matter how few words match. **40×** here, and the gap widens as the prefix lengthens and the result set shrinks — the trie's cost falls with the answer, the scan's never does. This is O(|prefix| + s) against O(n · |prefix|), and it is the operation a sorted array (L23) answers well only by luck of binary search plus a linear output walk.

## Compressed tries

GTG defines the nodes worth removing:

> "We say that an internal node v of T is redundant if v has one child and is not the root." (GTG p. 608)

> "A compressed trie is similar to a standard trie but it ensures that each internal node in the trie has at least two children." (GTG p. 608)

```console
== compression: removing the single-child chains
   standard trie nodes:  837,423
   redundant nodes:      416,105
   compressed trie nodes: 421,318 (49.7% of nodes removed)
   a compressed trie stores the same words with 50.3% of the nodes,
   at the cost of edge labels that are slices of a reference string rather than single characters
```

**49.7% of the nodes are redundant** — almost exactly half, which follows from these words sharing long prefixes: every shared run of characters is a chain of single-child nodes. Compression halves the node count, and GTG's caveat is the price:

> "a compressed trie is truly advantageous only when it is used as an auxiliary index structure over a collection of strings already stored in a primary structure" (GTG p. 609)

An edge label becomes a slice `S[i][j:k]` of a string you already hold, not a new string.

## Suffix arrays instead of suffix trees

A suffix trie is the trie of all suffixes of one text:

> "In its simplest instantiation, a suffix tree is simply a trie of the n suffixes of an n-character string S." (TADM p. 448)

and it works because "any substring of S is the prefix of some suffix" (TADM p. 449) — so a substring query becomes a prefix query, which the previous section showed a trie answers well.

The catch is TADM's, and it is fatal at scale:

> "The catch is that constructing a full suffix tree in this manner can require O(n2) time and, even worse, O(n2) space, since the average length of the n suffixes is n/2." (TADM p. 449)

For a 100,000-character text that is measurable without any code:

```console
== TADM's O(n^2) catch, as a number
   storing every suffix as its own string: 5,000,050,000 characters (5.0 GB)
   the suffix array: 100,000 integers (0.8 MB) plus the original text (0.10 MB)
   ratio: the suffix strings are 6,250x the size of the integer array
```

**5.0 GB of characters against a 0.8 MB array** — 6,250×. The suffix *array* avoids it by storing only starting positions, sorted:

> "A suffix array is in principle just an array that contains all the n suffixes of S in sorted order." (TADM p. 450)

> "permitting an efficient substring search in O(lg n) string comparisons" (TADM p. 450)

TADM also gives the practical advice that the probe follows: "Since linear-time suffix tree construction algorithms are non-trivial, I recommend using an existing implementation." (TADM p. 450) No such library is available here, so the probe builds the array by prefix doubling — O(n log² n), not the O(n) of Ukkonen or SA-IS, and honest about it.

```console
== suffix array on a 100,000-character text
   suffix array of 100,000 characters built in 353 ms (100,000 suffixes sorted)
   every sampled adjacent pair of suffixes in sorted order: True (first suffix 'aaaaaaaa', last 'tttttttt')
   5,000 patterns (2,563 of them occur)
   suffix array binary search:     44.1 ms (   8.8 us per pattern)
   str.find per pattern:         1025.9 ms ( 205.2 us per pattern)
   ratio: the suffix array is 23x faster at 5,000 patterns, after paying 353 ms to build it
```

This is the lesson's most interesting number, because it goes against the usual Python expectation. `str.find` is C code with a linear-time algorithm; the suffix array is a Python binary search. Yet the array wins **23× at 5,000 patterns**, because each `find` rescans 100,000 characters (205 µs) while each binary search performs about 17 string comparisons (8.8 µs). The 353 ms build pays for itself after roughly **1,800 patterns** — below that, `find` wins.

That break-even is the whole "preprocess the text" argument in one number: the structure is a bet that you will ask more than 1,800 questions.

## Inverted indexes

The word-level version of the same idea:

> "The core information stored by a search engine is a dictionary, called an inverted index or inverted file" (GTG p. 612)

```console
== inverted index: word -> documents
   2,000 documents x 100 words: index built in 29 ms, 5,000 distinct terms
   500 term queries: index lookup      18 us, scan all documents   1208.2 ms (66,964x)
   average posting list length: 40.0 documents
```

**67,000×** — the largest ratio in this lesson, because the scan's work is 2,000 document membership tests per query while the index returns a 40-element posting list. Note that this is not a Python artifact: it is the same asymptotic gap as the trie's prefix query, at the document level instead of the character level.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Trie ADT with explicit `TrieNode`/`Trie` classes and a `_subtree` walk | Dict-of-dicts nodes, same descent, with explicit counting of nodes and redundant nodes |
| Compressed trie implemented with `(i, j:k)` edge labels | Counted, not built — the 49.7% figure comes from counting redundant nodes in the standard trie |
| Suffix trie over `X + '$'` with compact `(j,k)` labels | Suffix *array* built by prefix doubling, because a real suffix-tree construction is outside what this lesson can honestly implement |
| GTG's `LCS`/pattern matching via trie descent | Substring search by binary search over the array, with occurrence counts |
| Inverted index built from crawled web pages | Synthetic documents from a generated vocabulary |

## Limits of this lesson

- **The compressed trie is measured, not implemented** — the node reduction is real, but no compressed structure was built or searched.
- **The suffix array construction is O(n log² n)**, not the linear-time algorithms TADM cites; the build time (353 ms for 100 k) would drop by an order of magnitude with SA-IS.
- **No suffix *tree*.** Building one correctly is the thing TADM tells you not to do by hand, and this lesson takes the advice.
- **The text is random over a 4-letter alphabet**, which maximises repeated short patterns; natural language would shift the break-even.
- **No trie-based word matching over running text** (GTG's Figure 13.11 application), which would test the trie on overlapping queries rather than clean prefixes.
- **Memory is measured as `tracemalloc` peak allocation**, which is not the same as resident set size.

## Connections

- **L18–L20** are the hash structures a trie competes with on exact search — and beats on prefix queries.
- **L23** answers prefix queries by binary search over a sorted array, which is the direct analogue of the suffix array here.
- **L25**'s (2,4) trees generalise to B-trees, the other structure used for on-disk text indexes.
- **L27** turns to graphs, where TADM's next specialised structure lives.
- **L29** is where the memory cost of a trie becomes a design decision rather than a footnote.

## Questions this lesson should let you answer

1. What does a trie store once per prefix, and what does that save?
2. Why is trie search O(|key|) regardless of the number of keys?
3. Why does prefix sharing reduce characters but not memory?
4. Which node is "redundant", and why is half the trie redundant here?
5. What does a compressed trie store in place of a chain?
6. Why is a suffix tree a trie of suffixes, and why is that O(n²) space?
7. What does a suffix array store instead, and what does a query cost?
8. When does preprocessing the text pay for itself, in queries?
9. Why can a Python suffix array beat C's `str.find`?
10. What does an inverted index store, and why is it the same idea one level up?

## Exercises

1. Build a trie and a set from the same words and compare build time and memory.
2. Compare exact-search cost between them.
3. Answer 200 prefix queries with each and compare.
4. Count redundant nodes in the trie and compute the compression ratio.
5. Compute the total characters in all suffixes of a 100,000-character text.
6. Build a suffix array and verify it is sorted.
7. Time 5,000 pattern searches against `str.find`.
8. Compute the break-even number of queries.
9. Build an inverted index over 2,000 documents and time 500 term queries.
10. Explain when you would choose a trie over a hash table, using these numbers.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Preprocess the text, not the pattern | GTG p. 604 | "In this section, we take a complementary approach, namely, we present string searching algorithms that preprocess the text." |
| Tries store shared prefixes | GTG p. 605 | "In this way, a trie concisely stores the common prefixes that exist among a set of strings." |
| Search traces characters | GTG p. 606 | "we perform a search in T for a string X by tracing down from the root the path indicated by the characters in X" |
| What compression enforces | GTG p. 608 | "A compressed trie is similar to a standard trie but it ensures that each internal node in the trie has at least two children." |
| What a redundant node is | GTG p. 608 | "We say that an internal node v of T is redundant if v has one child and is not the root." |
| When compression pays | GTG p. 609 | "a compressed trie is truly advantageous only when it is used as an auxiliary index structure over a collection of strings already stored in a primary structure" |
| Suffix trie definition | GTG p. 610 | "Such a trie is called the suffix trie (also known as a suffix tree or position tree) of string X." |
| Substring = traceable path | GTG p. 611 | "we can determine whether a pattern P is a substring of X by trying to trace a path associated with P in T" |
| Inverted index | GTG p. 612 | "The core information stored by a search engine is a dictionary, called an inverted index or inverted file" |
| A suffix tree is a trie of suffixes | TADM p. 448 | "In its simplest instantiation, a suffix tree is simply a trie of the n suffixes of an n-character string S." |
| Why suffix structures matter | TADM p. 448 | "The proper use of suffix trees often speeds up string processing algorithms from O(n2) to linear time." |
| The O(n²) catch | TADM p. 449 | "The catch is that constructing a full suffix tree in this manner can require O(n2) time and, even worse, O(n2) space, since the average length of the n suffixes is n/2." |
| Substrings are suffix prefixes | TADM p. 449 | "any substring of S is the prefix of some suffix" |
| What a suffix array is | TADM p. 450 | "A suffix array is in principle just an array that contains all the n suffixes of S in sorted order." |
| What a query costs | TADM p. 450 | "permitting an efficient substring search in O(lg n) string comparisons" |
| Build it with a library | TADM p. 450 | "Since linear-time suffix tree construction algorithms are non-trivial, I recommend using an existing implementation." |

All sixteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L26-tries-suffix.py`.
