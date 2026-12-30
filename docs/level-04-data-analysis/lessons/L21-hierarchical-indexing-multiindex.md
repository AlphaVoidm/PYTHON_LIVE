# Hierarchical indexing: MultiIndex

Every dataset so far has had a flat index — a RangeIndex, or one column promoted to be the labels. That is a two-dimensional object pretending that rows have no internal structure. A MultiIndex says the truth: this row belongs to a group, and within that group it has its own key.

The book introduces it as a compression of dimensions:

> "Hierarchical indexing is an important feature of pandas that enables you to have multiple (two or more) index levels on an axis. Another way of thinking about it is that it provides a way for you to work with higher dimensional data in a lower dimensional form." (PDA p. 247)

That second sentence is the one to keep. A MultiIndex is not decoration; it is how 3-D data fits in a 2-D frame, and it is the structure that groupby, pivot and stack all produce.

## Building one by accident

The simplest construction is a Series with a list of lists as the index:

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.Series(np.arange(9.0), index=[['a','a','a','b','b','c','c','d','d'], [1,2,3,1,3,1,2,2,3]])
print(data.to_string())
print('levels:', data.index.levels[0].tolist(), data.index.levels[1].tolist())
"
a  1    0.0
   2    1.0
   3    2.0
b  1    3.0
   3    4.0
c  1    5.0
   2    6.0
d  2    7.0
   3    8.0
dtype: float64
levels: ['a', 'b', 'c', 'd'] [1, 2, 3]
```

> "What you're seeing is a prettified view of a Series with a MultiIndex as its index. The "gaps" in the index display mean "use the label directly above"" (PDA p. 248)

Three facts are hidden in that printout:

- **The levels are deduplicated.** `levels[0]` is `['a','b','c','d']`, not the nine values; each row stores a *code* pointing into the level (lesson 13's categorical encoding, exactly).
- **The index is not necessarily sorted**, and above it is not sorted by level 1 (`b` has 1 and 3; `d` has 2 and 3).
- **`data.index` prints as tuples**, which is what you get if you call `.tolist()`.

The explicit constructors are better when you build an index yourself:

```console
$ python3 -c "
import pandas as pd
print(pd.MultiIndex.from_arrays([['a','b'], [1,2]], names=['letter','number']).tolist())
print(pd.MultiIndex.from_tuples([('a',1),('b',2)], names=['l','n']).tolist())
print(pd.MultiIndex.from_product([['a','b'], [1,2]], names=['l','n']).tolist())
print(pd.MultiIndex.from_frame(pd.DataFrame({'l': ['a'], 'n': [1]})).tolist())
"
[('a', 1), ('b', 2)]
[('a', 1), ('b', 2)]
[('a', 1), ('a', 2), ('b', 1), ('b', 2)]
[('a', 1)]
```

| Constructor | Use when |
| --- | --- |
| `from_arrays([l1, l2])` | you have parallel columns of labels |
| `from_tuples([(a,1), (b,2)])` | you have the tuples already |
| `from_product([l1, l2])` | you want the full cartesian product (a grid) |
| `from_frame(df)` | the labels are already in a DataFrame |
| `df.set_index(["a", "b"])` | the labels are already columns — the common case |

`from_product` is the one that trips people up: it produces **every combination**, including ones with no data. That is a feature (it gives you a complete grid to join against) and a hazard (it can multiply your row count).

## Partial indexing

The reason to use a MultiIndex is that you can address the outer level alone:

> "With a hierarchically indexed object, so-called partial indexing is possible, enabling you to concisely select subsets of the data" (PDA p. 248)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.Series(np.arange(9.0), index=[['a','a','a','b','b','c','c','d','d'], [1,2,3,1,3,1,2,2,3]])
print('data[\"b\"]:', data['b'].tolist())
print('slice b:c len:', len(data['b':'c']))
print('loc[[b,d]] len:', len(data.loc[['b','d']]))
"
data["b"]: [3.0, 4.0]
slice b:c len: 4
loc[[b,d]] len: 4
```

Three selection forms, three meanings:

- **`data["b"]`** returns a Series indexed by the *inner* level only — the outer level disappears because it is constant.
- **`data["b":"c"]`** is a slice on the outer level (both ends inclusive, lesson 9's label slicing).
- **`data.loc[["b", "d"]]`** is fancy indexing: an explicit, possibly non-contiguous list of outer labels.

On a DataFrame the same thing happens one level up:

```console
$ python3 -c "
import pandas as pd, numpy as np
mi = pd.MultiIndex.from_product([['a','b'], [1,2]], names=['letter','number'])
df = pd.DataFrame(np.arange(8.0).reshape(4,2), index=mi, columns=['A','B'])
print(df.loc['a'].to_string())
print('scalar:', df.loc[('a', 1)].to_dict())
print(df.xs(1, level='number').to_string())
"
     A    B
1  0.0  1.0
2  2.0  3.0
scalar: {'A': 0.0, 'B': 1.0}
     A    B
letter
a  0.0  1.0
b  4.0  5.0
```

- **`df.loc["a"]`** → DataFrame with the inner level as its index.
- **`df.loc[("a", 1)]`** → Series, because you addressed a complete key.
- **`df.xs(1, level="number")`** → cross-section: pick a value from *any* level, keeping the others. This is the only clean way to select on an inner level without reordering.

### Selecting on an inner level

Fancy indexing on the inner level needs `IndexSlice`:

```console
$ python3 -c "
import pandas as pd, numpy as np
mi = pd.MultiIndex.from_product([['a','b'], [1,2]], names=['letter','number'])
df = pd.DataFrame(np.arange(8.0).reshape(4,2), index=mi, columns=['A','B'])
idx = pd.IndexSlice
print(df.loc[idx[:, 1], :].to_string())
"
                A    B
letter number
a      1      0.0  1.0
b      1      4.0  5.0
```

`pd.IndexSlice` is to MultiIndex what `:` is to a normal index: it says "all of this level, this value of that level" without Python's slice syntax swallowing your tuple. Without it, `df.loc[:, 1]` means "all rows, column 1" — the ambiguity that `IndexSlice` exists to resolve.

## Level order is not decoration

> "frame.swaplevel("key1", "key2")" (PDA p. 251)

```console
$ python3 -c "
import pandas as pd, numpy as np
mi = pd.MultiIndex.from_product([['a','b'], [1,2]], names=['letter','number'])
df = pd.DataFrame(np.arange(8.0).reshape(4,2), index=mi, columns=['A','B'])
print('swapped:', df.swaplevel('letter','number').sort_index(level=0).index.tolist())
print('droplevel:', df.droplevel('number').index.tolist())
print(df.groupby(level='number').sum().to_string())
"
swapped: [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]
droplevel: ['a', 'a', 'b', 'b']
       A     B
number
1    4.0   6.0
2    8.0  10.0
```

> "sort_index by default sorts the data lexicographically using all the index levels, but you can choose to use only a single level or a subset of levels to sort by passing the level argument." (PDA p. 251)

And the performance note that makes sorting worth doing:

> "Data selection performance is much better on hierarchically indexed objects if the index is lexicographically sorted" (PDA p. 251)

A sorted MultiIndex lets pandas binary-search the outer level instead of scanning. On a ten-million-row frame that is the difference between milliseconds and seconds, which is why every `sort_index()` after a groupby or a concat is not just cosmetic.

`droplevel` discards a level entirely (which duplicates labels — the index above is `['a','a','b','b']`, no longer unique), and `groupby(level=...)` groups by a level without touching the columns. Both are ways of treating the index as data.

## Columns can be hierarchical too

> "The names supersede the name attribute, which is used only with single-level indexes. Be careful to note that the index names "state" and "color" are not part of the row labels (the frame.index values)." (PDA p. 250)

```console
$ python3 -c "
import pandas as pd, numpy as np
cols = pd.MultiIndex.from_product([['Ohio','Colorado'], ['Green','Red']], names=['state','color'])
mi = pd.MultiIndex.from_tuples([('a',1),('a',2)], names=['key1','key2'])
f2 = pd.DataFrame(np.arange(8).reshape(2,4), index=mi, columns=cols)
print(f2.to_string())
print(f2['Ohio'].to_string())
"
state      Ohio     Colorado
color     Green Red    Green Red
key1 key2
a    1        0   1        2   3
     2        4   5        6   7
color      Green  Red
key1 key2
a    1         0    1
     2         4    5
```

Partial indexing works on the *columns* the same way: `f2["Ohio"]` gives a frame whose columns are the inner level. That is exactly the shape `pivot_table` produces (lesson 26) and what `stack` consumes (lesson 23).

Two cautions from the quote above:

- **`names` are not labels.** `f2.columns.names` is `['state','color']`, but the columns are `('Ohio','Green')` etc. Setting a name does not create a level.
- **`.name` (singular) is for single-level axes only.** On a MultiIndex, use `.names`, a list.

## The round trip that no longer closes

The book uses `unstack`/`stack` to show that a MultiIndex is a lower-dimensional view of a higher-dimensional table:

> "Hierarchical indexing plays an important role in reshaping data and in group-based operations like forming a pivot table. For example, you can rearrange this data into a DataFrame using its unstack method" (PDA p. 249)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.Series(np.arange(9.0), index=[['a','a','a','b','b','c','c','d','d'], [1,2,3,1,3,1,2,2,3]])
print(data.unstack().to_string())
print('rows after stack():', len(data.unstack().stack()))
"
         1    2    3
a  0.0  1.0  2.0
b  3.0  NaN  4.0
c  5.0  6.0  NaN
d  NaN  7.0  8.0
rows after stack(): 12
```

> "The inverse operation of unstack is stack" (PDA p. 249)

**Divergence:** that inverse no longer closes by default. `unstack` fills the missing combinations with `NaN` (the grid is `4 × 3 = 12` cells, and only 9 existed), and pandas 3's `stack` **keeps those `NaN` rows** instead of dropping them. The book's round trip returned 9 rows; this one returns 12.

The old escape hatch is gone too — `stack(dropna=True)` raises:

```
ValueError: dropna must be unspecified as the new implementation does not introduce rows of NA values.
```

So the explicit form is `.stack().dropna()`, and even then the result is only equal to the original *after* sorting, because the ordering of a MultiIndex is not preserved by the round trip. Check with `sort_index().equals(...)`, not `.equals(...)`.

This is lesson 23's subject in full. Here the point is narrower: **`unstack` is not lossless** — it materialises a dense grid, so a sparse MultiIndex grows and gains `NaN`s when you widen it.

## When to use a MultiIndex, and when not to

A MultiIndex is genuinely useful when:

- **You group by two or more keys** and want the result indexed rather than reset.
- **You have a panel**: `(entity, time)` is the canonical example, and it is what makes time-series operations per entity possible.
- **You want to keep one dimension as an axis** so that `unstack`, `xs` or per-level `groupby` are one call away.

It is a liability when:

- **You need to merge on it.** `reset_index()` first, because `merge` on index levels is verbose and error-prone (lesson 22).
- **You need unique labels for `.loc`.** Duplicated tuples make `df.loc[('a', 1)]` return a *frame* instead of a Series, which breaks code silently.
- **You are exporting.** Most file formats cannot store a hierarchical index; `to_csv` writes tuples as strings and the structure is lost on read (lesson 17's metadata argument).
- **Your team does not use it.** A MultiIndex that nobody understands is a flat table with extra steps.

The rule that survives contact with real work: **build the MultiIndex at the moment of aggregation, keep it while you select and reshape, and `reset_index()` before you hand the data to anything else.**

## Limits and failure modes

- **Partial indexing on an unsorted index is not guaranteed** to give sorted results or fast lookups; `sort_index()` first.
- **`from_product` creates empty combinations**, which become `NaN` on `unstack`.
- **Duplicate index tuples turn `.loc[(a, 1)]` into a DataFrame**, not a Series.
- **`unstack` densifies**: 9 rows can become 12 cells with `NaN`s.
- **`stack` no longer drops `NaN` rows by default** in pandas 3, and `dropna=` is rejected — use `.stack().dropna()`.
- **The round trip does not preserve order**, so `.equals()` fails even when the data is identical.
- **`names` are not labels**, and `.name` does not work on a MultiIndex axis.
- **`loc[:, 1]` does not mean what it looks like**; use `pd.IndexSlice`.
- **`to_csv`/`to_parquet` do not round-trip a MultiIndex** without `reset_index()`.
- **Not every operation keeps the index**: `groupby`, `sort_values`, `merge` and `concat` all have their own rules (lessons 22–24).

## Connections

- **Lesson 9**'s label slicing and `.loc` are the primitives partial indexing is built from.
- **Lesson 13**'s categorical codes are literally how MultiIndex levels store rows.
- **Lesson 17**'s argument about formats carrying metadata is why a MultiIndex rarely survives export.
- **Lesson 22** covers `merge` and `join`, where index levels get in the way.
- **Lesson 23** covers `stack`/`unstack`/`pivot` in full.
- **Lesson 24** covers `groupby`, which is the main producer of MultiIndexes.
- **Lesson 25** covers `transform` and `apply` on grouped-by-multiple-keys frames.
- **Lesson 26** covers `pivot_table`, whose output is a MultiIndex by construction.

## Check yourself

1. What does a MultiIndex store instead of a full label per row?
2. What does `data["b"]` return for a two-level Series, and why?
3. How do you select on an inner level without reordering?
4. What is `pd.IndexSlice` for?
5. What does `swaplevel` change — data or labels?
6. Why is a lexicographically sorted MultiIndex faster to select from?
7. Are `names` part of the labels?
8. Why did `unstack().stack()` grow from 9 rows to 12?
9. How do you drop the `NaN` rows that `stack` now keeps?
10. When should you `reset_index()`?

### Answers

1. Levels (deduplicated label arrays) plus one integer code per row per level.
2. A Series indexed by the inner level only, because the outer level is constant across the selection.
3. `df.xs(value, level=...)` (or `IndexSlice` with `.loc`).
4. It lets you write tuple-slices in `.loc` that mean "all of level 0, this value of level 1".
5. Labels only — the levels are interchanged, the values stay with their rows.
6. Because pandas can binary-search a sorted outer level instead of scanning all rows.
7. No — names are metadata on the axis; the labels are the tuples.
8. `unstack` materialised the full 4×3 grid, and the three empty combinations became `NaN` rows that `stack` keeps.
9. `.stack().dropna()`, because `dropna=True` is now rejected as an argument.
10. Before exporting, merging, or handing the frame to code that expects flat labels.

## Exercises

1. Build a two-level Series from a list of lists and print `.index`, `.levels` and `.codes`.
2. Construct the same index with `from_arrays`, `from_tuples`, `from_product` and `from_frame`.
3. Select the outer level by label, by slice, and with `.loc[[...]]`; compare the results.
4. Use `xs` to select on the inner level and explain which level survives.
5. Select with `pd.IndexSlice` and with a naive `df.loc[:, 1]`; explain the difference.
6. Swap the levels, sort, and describe what changed in the printout.
7. Build a frame with a MultiIndex on the columns and select one outer label.
8. Unstack a sparse MultiIndex Series and count the `NaN`s introduced.
9. Stack it back, count the rows, and restore the original with `.dropna().sort_index()`.
10. `reset_index()` and confirm the result is a flat frame you could export.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What hierarchical indexing is | PDA p. 247 | "Hierarchical indexing is an important feature of pandas that enables you to have multiple (two or more) index levels on an axis. Another way of thinking about it is that it provides a way for you to work with higher dimensional data in a lower dimensional form." |
| Building from a list of lists | PDA p. 247 | "Let’s start with a simple example: create a Series with a list of lists (or arrays) as the index" |
| Prettified view | PDA p. 248 | "What you’re seeing is a prettified view of a Series with a MultiIndex as its index. The “gaps” in the index display mean “use the label directly above”" |
| Partial indexing | PDA p. 248 | "With a hierarchically indexed object, so-called partial indexing is possible, enabling you to concisely select subsets of the data" |
| Role in reshaping | PDA p. 249 | "Hierarchical indexing plays an important role in reshaping data and in group-based operations like forming a pivot table." |
| unstack | PDA p. 249 | "For example, you can rearrange this data into a DataFrame using its unstack method" |
| stack is the inverse | PDA p. 249 | "The inverse operation of unstack is stack" |
| Names are not labels | PDA p. 250 | "Be careful to note that the index names "state" and "color" are not part of the row labels (the frame.index values)." |
| nlevels | PDA p. 250 | "You can see how many levels an index has by accessing its nlevels attribute" |
| Partial column indexing | PDA p. 250 | "With partial column indexing you can similarly select groups of columns" |
| swaplevel | PDA p. 251 | "frame.swaplevel("key1", "key2")" |
| sort_index by level | PDA p. 251 | "sort_index by default sorts the data lexicographically using all the index levels, but you can choose to use only a single level or a subset of levels to sort by passing the level argument." |
| Sorted is faster | PDA p. 251 | "Data selection performance is much better on hierarchically indexed objects if the index is lexicographically sorted" |
