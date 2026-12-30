# Merging and joining datasets

Everything before this lesson worked on one table. Real analysis is an act of assembly: the sales in one file, the regions in another, the calendar in a third, and the job is to link them by a key without silently multiplying, dropping or mistyping anything.

The book's definition is the relational one:

> "Merge or join operations combine datasets by linking rows using one or more keys. These operations are particularly important in relational databases (e.g., SQL-based). The pandas.merge function in pandas is the main entry point for using these algorithms on your data." (PDA p. 254)

And the Cookbook frames the difference from `concat` in one clause:

> "Where concatenation "stacks" objects on top of or next to one another, a merge works by finding a common key (or set of keys) between two entities and using that to blend other columns from the entities together" (PCB p. 229)

A merge is a lookup, not a stacking. That is why it can change your row count in both directions, and why the `how` argument is the most consequential word in the whole chapter.

## The default merge, and what it guessed

```console
$ python3 -c "
import pandas as pd
df1 = pd.DataFrame({'key': ['b','b','a','c','a','a','b'], 'data1': pd.Series(range(7), dtype='Int64')})
df2 = pd.DataFrame({'key': ['a','b','d'], 'data2': pd.Series(range(3), dtype='Int64')})
print(pd.merge(df1, df2).to_string())
"
  key  data1  data2
0   b      0      1
1   b      1      1
2   a      2      0
3   a      4      0
4   a      5      0
5   b      6      1
```

> "Note that I didn't specify which column to join on. If that information is not specified, pandas.merge uses the overlapping column names as the keys. It's a good practice to specify explicitly, though" (PDA p. 255)

That is the first of the four things that go wrong in a merge. The other three follow from the same call:

- **The key is guessed** from the intersection of column names. Add a second shared column called `date` and the merge silently becomes a two-key merge with almost no matches.
- **Row count changed**: 7 rows in, 6 rows out, because `c` in the left had no partner and `d` on the right was never used. That is an *inner* join, the default.
- **`data2` repeats** wherever the key repeats — the `b` rows each get `1`. That is the many-to-one direction, working as intended.
- The index was thrown away and renumbered; "When you're joining columns on columns, the indexes on the passed DataFrame objects are discarded." (PDA p. 258)

## The four `how` values

> "In an outer join, rows from the left or right DataFrame objects that do not match on keys in the other DataFrame will appear with NA values in the other DataFrame's columns for the nonmatching rows." (PDA p. 256)

| `how=` | Keys kept | Rows from `df1` | Rows from `df2` |
| --- | --- | --- | --- |
| `"inner"` (default) | in both | only matching | only matching |
| `"left"` | all from left | all | matching only |
| `"right"` | all from right | matching only | all |
| `"outer"` | union | all | all |

Table 8-1 in the book lists exactly this, and the row counts from the same example are:

```console
$ python3 -c "
import pandas as pd
df1 = pd.DataFrame({'key': ['b','b','a','c','a','a','b'], 'data1': pd.Series(range(7), dtype='Int64')})
df2 = pd.DataFrame({'key': ['a','b','d'], 'data2': pd.Series(range(3), dtype='Int64')})
for how in ('inner', 'left', 'right', 'outer'):
    print(how, len(pd.merge(df1, df2, on='key', how=how)))
"
inner 6
left 7
right 7
outer 8
```

With seven rows on the left and three on the right, a **left join is the one that preserves the analysis unit**: "for every row of my sales table, attach what you know". Use it by default when the left frame is your main table. `inner` is for "only the data where both sides exist", which sounds safe and is where samples quietly shrink.

Different key names work the same way:

```console
$ python3 -c "
import pandas as pd
df3 = pd.DataFrame({'lkey': ['b','b','a','c','a','a','b'], 'data1': pd.Series(range(7), dtype='Int64')})
df4 = pd.DataFrame({'rkey': ['a','b','d'], 'data2': pd.Series(range(3), dtype='Int64')})
print(pd.merge(df3, df4, left_on='lkey', right_on='rkey', how='outer').to_string())
"
   lkey  data1 rkey  data2
0     a      2    a      0
1     a      4    a      0
2     a      5    a      0
3     b      0    b      1
4     b      1    b      1
5     b      6    b      1
6     c      3  NaN   <NA>
7   NaN   <NA>    d      2
```

Older pandas examples set those keys to the same name first; you do not have to. `left_on`/`right_on` keep both key columns in the output, which is useful for the unmatched rows (you can see `d` exists only on the right) and annoying afterwards, because the frame now has two columns of the same data — drop one explicitly.

**Divergence:** the row *order* differs from the book's printout. The book's examples show the merged frame sorted by key (`b` rows first, then `a`), because its pandas sorted by default in some situations; pandas 3 preserves the left frame's order for inner joins unless you pass `sort=True`. "In general, the order of column output in pandas.merge operations is unspecified" (PDA p. 255) — and the same warning applies to row order. Never rely on it; sort explicitly if it matters.

## Many-to-many: the row explosion

The book gives the example that should be taped to every analyst's monitor:

> "Since there were three "b" rows in the left DataFrame and two in the right one, there are six "b" rows in the result. The join method passed to the how keyword argument affects only the distinct key values appearing in the result" (PDA p. 257)

```console
$ python3 -c "
import pandas as pd
left = pd.DataFrame({'key': ['a','a','b'], 'v': [1,2,3]})
right = pd.DataFrame({'key': ['a','a','a','b'], 'w': [10,11,12,13]})
print(len(left), 'left x', len(right), 'right ->', len(pd.merge(left, right, on='key')), 'rows')
"
3 left x 4 right -> 6 rows
```

Two `a` rows times three `a` rows = six. This is correct behaviour and catastrophic in practice: a merge that was supposed to add a column instead turned a 100-row table into a 300-row table, and every downstream count is now wrong.

The three defences, in increasing order of strictness:

1. **Count before and after.** `len(before) == len(after)` for a supposed enrichment join.
2. **Check uniqueness**: `right["key"].is_unique`, or `right["key"].duplicated().sum()`.
3. **`validate=`** — the argument that makes an unexpected cardinality an error:

```console
$ python3 -c "
import pandas as pd
left = pd.DataFrame({'key1': ['foo','foo','bar'], 'key2': ['one','two','one'], 'lval': [1,2,3]})
right = pd.DataFrame({'key1': ['foo','foo','bar','bar'], 'key2': ['one','one','one','two'], 'rval': [4,5,6,7]})
try:
    pd.merge(left, right, on=['key1','key2'], validate='one_to_one')
except Exception as e:
    print(type(e).__name__ + ':', str(e).splitlines()[0])
"
MergeError: Merge keys are not unique in right dataset; not a one-to-one merge
```

| `validate=` | Asserts | Use for |
| --- | --- | --- |
| `"one_to_one"` | both keys unique | joining two dimension tables |
| `"one_to_many"` | left unique | left is a lookup |
| `"many_to_one"` | right unique | **the usual enrichment join** |
| `"many_to_many"` | nothing | the default, and the dangerous one |

The Cookbook makes the same argument from the other side:

> "Yet that same validation would have thrown an error when John Newhire made his way into our merge" (PCB p. 238)

with the error text `MergeError: Merge keys are not unique in right dataset; not a many-to-one merge`. A duplicate appearing in a lookup table is a data-governance failure, and `validate` is how the merge finds out instead of your report.

## Overlapping column names

```console
$ python3 -c "
import pandas as pd
left = pd.DataFrame({'key1': ['foo','foo','bar'], 'key2': ['one','two','one'], 'lval': [1,2,3]})
right = pd.DataFrame({'key1': ['foo','foo','bar','bar'], 'key2': ['one','one','one','two'], 'rval': [4,5,6,7]})
print(pd.merge(left, right, on='key1').to_string())
print(pd.merge(left, right, on='key1', suffixes=('_L','_R')).columns.tolist())
"
  key1 key2_x  lval key2_y  rval
0  foo    one     1    one     4
1  foo    one     1    one     5
2  foo    two     2    one     4
3  foo    two     2    one     5
4  bar    one     3    one     6
5  bar    one     3    two     7
['key1', 'key2_L', 'lval', 'key2_R', 'rval']
```

When both frames have a column that is *not* the key, pandas appends `_x` and `_y`. That is the sound of a merge happening on fewer keys than you thought: `key2` was supposed to be part of the join and instead came out twice. Read `_x`/`_y` in a result as a warning, not a naming convention.

`suffixes=(left, right)` renames them deterministically. The Cookbook's own example shows the same pattern with `shares_x`, `low_x`, `low_y` (PCB p. 231) — and yes, that search was a many-to-many join between quarter sheets, which is exactly why the duplicate columns appeared.

## Merging on the index

> "DataFrame has a join instance method to simplify merging by index. It can also be used to combine many DataFrame objects having the same or similar indexes but nonoverlapping columns." (PDA p. 262)

```console
$ python3 -c "
import pandas as pd
l2 = pd.DataFrame({'Ohio': [1,3,5], 'Nevada': [2,4,6]}, index=list('ace'))
r2 = pd.DataFrame({'Missouri': [7,9,11,13], 'Alabama': [8,10,12,14]}, index=list('bcde'))
print(l2.join(r2, how='outer').to_string())
"
   Ohio  Nevada  Missouri  Alabama
a   1.0     2.0       NaN      NaN
b   NaN     NaN       7.0      8.0
c   3.0     4.0       9.0     10.0
d   NaN     NaN      11.0     12.0
e   5.0     6.0      13.0     14.0
```

`DataFrame.join` is `merge` with `left_index=True, right_index=True` implied, and it accepts a list of frames — "for simple index-on-index merges, you can pass a list of DataFrames to join as an alternative to using the more general pandas.concat function" (PDA p. 263).

Practical notes:

- **`join` keeps the left index**, which makes it the natural choice for time series and for stacking columns of aligned data (lesson 27).
- **Integer indexes of floats appear** (`1.0` above) because `NaN` forced the upcast — lesson 11 again.
- **`join(..., how="outer")`** is how you assemble a panel from per-source frames with different coverage.
- **`merge(..., left_index=True, right_index=True)`** is the explicit form; use it when you also need `validate=`, `suffixes=` or `indicator=`, which `join` passes through but which read more clearly on `merge`.

## Diagnosing a merge: `indicator`

```console
$ python3 -c "
import pandas as pd
left = pd.DataFrame({'key1': ['foo','foo','bar'], 'key2': ['one','two','one'], 'lval': [1,2,3]})
right = pd.DataFrame({'key1': ['foo','foo','bar','bar'], 'key2': ['one','one','one','two'], 'rval': [4,5,6,7]})
m = pd.merge(left, right, on=['key1','key2'], how='outer', indicator=True)
print(m['_merge'].value_counts().to_dict())
"
{'both': 3, 'left_only': 1, 'right_only': 1}
```

`indicator=True` adds a `_merge` column with `both`, `left_only` or `right_only`. On an outer join that is the fastest way to answer "what did not match?", and on a left join the `left_only` rows are exactly the enrichment failures — the ones that will show up as `NaN` three steps later.

```python
m = sales.merge(regions, on="region", how="left", indicator=True, validate="many_to_one")
missing = m[m["_merge"] == "left_only"]
```

Four arguments, one line, and the join is now falsifiable. This is the merge equivalent of lesson 15's "check the dtypes": cheap, and it catches the expensive errors.

## Dtype mismatches: the error you want

```console
$ python3 -c "
import pandas as pd
a = pd.DataFrame({'k': [1, 2], 'x': ['p','q']})
b = pd.DataFrame({'k': ['1', '3'], 'y': ['r','s']})
try:
    pd.merge(a, b, on='k')
except ValueError as e:
    print('ValueError:', str(e)[:75])
"
ValueError: You are trying to merge on int64 and str columns for key 'k'. If you wish
```

pandas refuses an int-versus-string key rather than coercing. That is good — the alternative is a join where `1` matches `"1"` and nothing matches `"01"`, which is how lesson 15's leading-zero bug becomes a silent empty result. The fix is explicit:

```console
$ python3 -c "
import pandas as pd
a = pd.DataFrame({'k': [1, 2], 'x': ['p','q']})
b = pd.DataFrame({'k': ['1', '3'], 'y': ['r','s']})
print(pd.merge(a, b, left_on='k', right_on=b['k'].astype(int), how='outer').to_string())
"
   k  k_x    x  k_y    y
0  1  1.0    p    1    r
1  2  2.0    q  NaN  NaN
2  3  NaN  NaN    3    s
```

Note the cost: casting on the fly creates a third key column and a `_x`/`_y` pair. In practice, cast once — `b["k"] = b["k"].astype("int64")` — and merge on the name.

**Timezone and unit mismatches** (lesson 14) behave the same way: `datetime64[us]` versus `datetime64[ns, UTC]` will not merge, and the error is much less friendly than the int/str one.

## Time-aware joins

Neither book covers `merge_asof`, which is a shame because it is the one join that analysts reach for constantly: "attach the most recent price before each trade".

```console
$ python3 -c "
import pandas as pd
a = pd.DataFrame({'t': pd.to_datetime(['2020-01-01 10:00','2020-01-01 10:05']), 'px': [1.0, 2.0]})
b = pd.DataFrame({'t': pd.to_datetime(['2020-01-01 10:02','2020-01-01 10:06']), 'q': [10, 20]})
print(pd.merge_asof(b, a, on='t').to_string())
print(pd.merge_asof(b, a, on='t', direction='forward', allow_exact_matches=False).to_string())
"
                    t   q   px
0 2020-01-01 10:02:00  10  1.0
1 2020-01-01 10:06:00  20  2.0
                    t   q   px
0 2020-01-01 10:02:00  10  2.0
1 2020-01-01 10:06:00  20  NaN
```

It matches on the **nearest key at or before** (default `direction="backward"`), both frames must be sorted on the key, and `direction=` controls which way it looks. Forward-looking joins are how leakage gets into a backtest: `direction="forward"` uses information that did not exist yet at row `t`.

## Limits and failure modes

- **The default `how` is `inner`**, so an unconsidered merge drops rows silently.
- **Keys are guessed** from overlapping column names when you omit `on=`; always pass `on`, `left_on`/`right_on` or the index flags.
- **Many-to-many merges multiply rows**; check uniqueness or pass `validate=`.
- **`_x`/`_y` suffixes mean you merged on fewer keys than you intended.**
- **Row and column order are unspecified** — sort explicitly.
- **Indexes are discarded** on column-key merges.
- **Integer keys with `NaN` become floats**, so `join` output can lose its integer dtype.
- **int-versus-string keys raise**, and datetime unit/timezone mismatches raise with a worse message.
- **`merge_asof` needs sorted keys** and silently changes meaning with `direction=`.
- **`merge` cannot merge on a column and an index in one call** without `left_on`/`right_index` gymnastics.
- **A `NaN` key never matches a `NaN` key**, not even itself (lesson 12's three-valued logic) — an outer join will show both sides as unmatched.
- **`combine_first` is not a merge**: it aligns on the index and fills the left frame's gaps from the right.

## Connections

- **Lesson 9**'s alignment is what `join` does implicitly on the index.
- **Lesson 11**'s dtypes decide whether two keys can match at all.
- **Lesson 12**'s `NaN` semantics explain why missing keys never match.
- **Lesson 14**'s time zones and units must agree for datetime joins.
- **Lesson 15**'s leading-zero bug is the canonical string-key failure.
- **Lesson 19**'s `map` is the cheap alternative when you only need one column from a unique lookup.
- **Lesson 21**'s MultiIndex is what `left_on=[...], right_index=True` consumes.
- **Lesson 23** covers `concat`, which stacks rather than links.
- **Lesson 24**'s `groupby` is usually the step after the merge that fixes the exploded counts.

## Check yourself

1. Which column does `pd.merge(df1, df2)` join on if you pass no key?
2. What is the default `how`, and what does it do to unmatched rows?
3. When does a merge increase the row count?
4. What does `validate="many_to_one"` assert, and why is it the usual choice?
5. What do `_x` and `_y` tell you?
6. What does `indicator=True` add, and what are its values?
7. Why does `join` produce float columns here?
8. What happens when you merge an `int64` key with a `str` key?
9. How does `merge_asof` differ from `merge`, and what does `direction=` control?
10. Why does a `NaN` key never match another `NaN`?

### Answers

1. The intersection of the two frames' column names — a guess you should replace with `on=`.
2. `"inner"`: only keys present in both sides survive, so unmatched rows disappear.
3. When both sides have duplicate keys (many-to-many), every combination becomes a row.
4. That the right frame's keys are unique; it is the "enrich the left table" join, and a duplicate on the right is a data error.
5. That a non-key column existed on both sides, so the merge used fewer columns as keys than you probably meant.
6. A `_merge` column with `both`, `left_only` or `right_only`.
7. Because `NaN` entered the integer columns, forcing the upcast.
8. It raises `ValueError` rather than coercing.
9. `merge_asof` matches the nearest key rather than an equal one; `direction=` chooses whether it looks backward, forward or both.
10. Because `NaN != NaN` under three-valued logic, so no equality match can succeed.

## Exercises

1. Merge the two `key` frames with no `on=` argument, then with `on="key"`, and compare.
2. Run all four `how` values and print the row counts.
3. Build a many-to-many merge and show the row count before and after.
4. Add `validate="many_to_one"` and paste the `MergeError`.
5. Merge on a shared non-key column and explain the `_x`/`_y` suffixes.
6. Use `left_on`/`right_on` with different key names and outer join; identify the unmatched rows.
7. Join two frames on their indexes with `how="outer"` and explain the floats.
8. Add `indicator=True` and count `left_only`, `right_only` and `both`.
9. Try to merge an `int64` key with a string key, then fix it by casting.
10. Use `merge_asof` to attach the prior price to each trade, then show what `direction="forward"` changes.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What a merge is | PDA p. 254 | "Merge or join operations combine datasets by linking rows using one or more keys. These operations are particularly important in relational databases (e.g., SQL-based). The pandas.merge function in pandas is the main entry point for using these algorithms on your data." |
| Merge versus concat | PCB p. 229 | "Where concatenation “stacks” objects on top of or next to one another, a merge works by finding a common key (or set of keys) between two entities and using that to blend other columns from the entities together" |
| Implicit keys | PDA p. 255 | "Note that I didn’t specify which column to join on. If that information is not specified, pandas.merge uses the overlapping column names as the keys. It’s a good practice to specify explicitly, though" |
| Column order unspecified | PDA p. 255 | "In general, the order of column output in pandas.merge operations is unspecified." |
| Outer join semantics | PDA p. 256 | "In an outer join, rows from the left or right DataFrame objects that do not match on keys in the other DataFrame will appear with NA values in the other DataFrame’s columns for the nonmatching rows." |
| Table 8-1 | PDA p. 256 | "Table 8-1. Different join types with the how argument" |
| Row explosion | PDA p. 257 | "Since there were three "b" rows in the left DataFrame and two in the right one, there are six "b" rows in the result." |
| what affects | PDA p. 257 | "The join method passed to the how keyword argument affects only the distinct key values appearing in the result" |
| Indexes discarded | PDA p. 258 | "When you’re joining columns on columns, the indexes on the passed DataFrame objects are discarded." |
| Table 8-2 reference | PDA p. 258 | "See Table 8-2 for an argument reference on pandas.merge." |
| join method | PDA p. 262 | "DataFrame has a join instance method to simplify merging by index. It can also be used to combine many DataFrame objects having the same or similar indexes but nonoverlapping columns." |
| join a list | PDA p. 263 | "Lastly, for simple index-on-index merges, you can pass a list of DataFrames to join as an alternative to using the more general pandas.concat function described in the next section" |
| Inner by default | PCB p. 231 | "By default, pd.merge performs an inner merge" |
| validate catches it | PCB p. 238 | "Yet that same validation would have thrown an error when John Newhire made his way into our merge" |
| many-to-one error | PCB p. 238 | "MergeError: Merge keys are not unique in right dataset; not a many-to-one merge" |
| Suffixes in practice | PCB p. 231 | "pd.merge(df_q1, df_q2, on=["ticker"], how="outer")" |
