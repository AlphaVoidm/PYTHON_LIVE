# Concat, stack, melt, pivot and explode

Lesson 22 linked tables sideways by a key. This lesson changes a table's *orientation*: stacking frames on top of each other, turning columns into rows (long format) and rows into columns (wide format), and splitting a cell that holds several values into several rows.

The book's framing is modest and accurate:

> "There are a number of basic operations for rearranging tabular data. These are referred to as reshape or pivot operations." (PDA p. 270)

Nine tenths of "this data is the wrong shape" problems are solved by five functions: `concat`, `stack`/`unstack`, `melt`, `pivot`, and `explode`.

## `concat`: stacking, not linking

`concat` glues objects along an axis. The book lists the questions that gluing raises:

> "• If the objects are indexed differently on the other axes, should we combine the distinct elements in these axes or use only the values in common? • Do the concatenated chunks of data need to be identifiable as such in the resulting object? • Does the "concatenation axis" contain data that needs to be preserved?" (PDA p. 264)

Those three questions map to `join=`, `keys=` and `ignore_index=`.

```console
$ python3 -c "
import pandas as pd
s1 = pd.Series([0, 1], index=['a','b'], dtype='Int64')
s2 = pd.Series([2, 3, 4], index=['c','d','e'], dtype='Int64')
print(pd.concat([s1, s2]).to_string())
print(pd.concat([s1, s2], axis='columns').to_string())
print(pd.concat([s1, s2], axis='columns', join='inner').to_string())
"
a    0
b    1
c    2
d    3
e    4
dtype: Int64
      0     1
a     0  <NA>
b     1  <NA>
c  <NA>     2
d  <NA>     3
e  <NA>     4
Empty DataFrame
Columns: [0, 1]
Index: []
```

- **`axis=0` (default)** stacks rows: the indexes are unioned, and since `s1` and `s2` share no labels, the result is simply long.
- **`axis="columns"`** aligns on the index and pads with missing — "In this case there is no overlap on the other axis, which as you can see is the union (the "outer" join) of the indexes. You can instead intersect them by passing join="inner"" (PDA p. 265).
- **`join="inner"`** on disjoint indexes gives an **empty frame**, which is the correct answer to "keep only matching labels" and a spectacular surprise the first time.
- Both Series lost their names (`0` and `1` as column headers) because unnamed Series get numbered columns.

With DataFrames the same rules apply, and the union of columns is what fills with `NaN`:

```console
$ python3 -c "
import pandas as pd, numpy as np
df1 = pd.DataFrame(np.arange(6.0).reshape(3,2), index=['a','b','c'], columns=['one','two'])
df2 = pd.DataFrame(np.arange(4.0).reshape(2,2), index=['a','c'], columns=['three','four'])
print(pd.concat([df1, df2]).to_string())
print(pd.concat([df1, df2], ignore_index=True).shape)
"
   one  two  three  four
a  0.0  1.0    NaN   NaN
b  2.0  3.0    NaN   NaN
c  4.0  5.0    NaN   NaN
a  NaN  NaN    0.0   1.0
c  NaN  NaN    2.0   3.0
(5, 4)
```

> "In this case, you can pass ignore_index=True, which discards the indexes from each DataFrame and concatenates the data in the columns only, assigning a new default index" (PDA p. 268)

`ignore_index=True` changes 5 rows with duplicated index labels (`a`, `c` appear twice) into 5 rows with `0..4`. Without it, a later `.loc["a"]` returns *two* rows, and every `merge` or `join` downstream has to cope with duplicate labels.

### `keys`: keeping provenance

> "Suppose instead you wanted to create a hierarchical index on the concatenation axis. To do this, use the keys argument" (PDA p. 266)

```console
$ python3 -c "
import pandas as pd
s1 = pd.Series([0, 1], index=['a','b'], dtype='Int64')
s2 = pd.Series([2, 3, 4], index=['c','d','e'], dtype='Int64')
print(pd.concat([s1, s1, s2], keys=['one','two','three']).to_string())
"
one    a    0
       b    1
two    a    0
       b    1
three  c    2
       d    3
       e    4
dtype: Int64
```

The keys become the outer level — a MultiIndex (lesson 21) that records *which file each row came from*. "If you pass a dictionary of objects instead of a list, the dictionary's keys will be used for the keys option" (PDA p. 267), which is the same thing with a nicer spelling:

```console
$ python3 -c "
import pandas as pd, numpy as np
df1 = pd.DataFrame(np.arange(6.0).reshape(3,2), index=['a','b','c'], columns=['one','two'])
df2 = pd.DataFrame(np.arange(4.0).reshape(2,2), index=['a','c'], columns=['three','four'])
print(pd.concat({'level1': df1, 'level2': df2}, axis='columns').equals(pd.concat([df1, df2], axis='columns', keys=['level1','level2'])))
"
True
```

Practical `concat` rules:

| Need | Argument |
| --- | --- |
| Rows from many files | `pd.concat([...])` then `ignore_index=True` |
| Track the source of each row | `keys=["2023", "2024"]` |
| Columns side by side, aligned | `axis="columns"` |
| Only rows present everywhere | `join="inner"` |
| Fail if indexes overlap | `verify_integrity=True` |
| Fill `NaN`s afterwards | `.combine_first(other)` |

`verify_integrity=True` is the one nobody knows about:

```console
$ python3 -c "
import pandas as pd
a = pd.DataFrame({'a': [1,2]}, index=[0,1]); b = pd.DataFrame({'a': [3,4]}, index=[0,1])
try:
    pd.concat([a, b], verify_integrity=True)
except ValueError as e:
    print('ValueError:', str(e)[:40])
print('without:', len(pd.concat([a, b])))
"
ValueError: Indexes have overlapping values: Index([0, 1], dtype='int64')
without: 4
```

Concatenating two frames with `RangeIndex` is the most common way to end up with duplicate labels in pandas, and one keyword prevents it.

## Filling gaps: `combine_first`

> "The output of combine_first with DataFrame objects will have the union of all the column names." (PDA p. 270)

```console
$ python3 -c "
import pandas as pd, numpy as np
sa = pd.Series([np.nan, 2.5, 0.0, 3.5, 4.5, np.nan], index=list('fedcba'))
sb = pd.Series([0., np.nan, 2., np.nan, np.nan, 5.], index=list('abcdef'))
print(sa.combine_first(sb).to_dict())
"
{'a': 0.0, 'b': 4.5, 'c': 3.5, 'd': 0.0, 'e': 2.5, 'f': 5.0}
```

`combine_first` aligns on the index and takes `a`'s value where it is not missing, `b`'s otherwise. It is **alignment-aware**, unlike `np.where`:

> "Using numpy.where does not check whether the index labels" (PDA p. 269)

That is the whole difference. `np.where(pd.isna(a), b, a)` works on the *positions* and silently pairs `f` with `a` if the indexes are in different orders — a bug that produces plausible numbers. `combine_first` pairs by label.

## Reshaping: wide and long

> "Using the stack method on this data pivots the columns into the rows, producing a Series" (PDA p. 271)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame(np.arange(6).reshape((2,3)), index=pd.Index(['Ohio','Colorado'], name='state'), columns=pd.Index(['one','two','three'], name='number'))
print(data.stack().to_string())
print(data.stack().unstack().equals(data))
"
state     number
Ohio      one       0
          two       1
          three     2
Colorado  one       3
          two       4
          three     5
dtype: int64
True
```

`stack()` is "wide → long" for the **columns**: each column label becomes an inner index level, and the frame becomes a Series (unless you stack only some levels). `unstack()` is the reverse and returns a DataFrame.

> "Unstacking might introduce missing data if all of the values in the level aren't found in each subgroup" (PDA p. 272)

That sentence is the warning lesson 21 made concrete: a sparse long table, unstacked, becomes a **dense grid**, and the empty cells are `NaN`. The reverse direction is not identity.

> "When you unstack in a DataFrame, the level unstacked becomes the lowest level in the result" (PDA p. 273)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame(np.arange(6).reshape((2,3)), index=pd.Index(['Ohio','Colorado'], name='state'), columns=pd.Index(['one','two','three'], name='number'))
extra = data.stack()
df = pd.DataFrame({'left': extra, 'right': extra + 5}, columns=pd.Index(['left','right'], name='side'))
print(df.unstack(level='state').to_string())
"
side   left          right
state  Ohio Colorado  Ohio Colorado
number
one       0        3     5        8
two       1        4     6        9
three     2        5     7       10
```

Read the column header: `('left','Ohio')`, `('left','Colorado')`, … The level you unstacked went to the *bottom* of the column hierarchy — for a MultiIndex column, "lowest" means innermost, so a subsequent `stack()` must name the level it wants back.

**Divergence:** pandas 3's `stack()` keeps `NaN` rows and rejects `dropna=` (lesson 21). The book's "Stacking filters out missing data by default" (PDA p. 272) no longer holds — check shapes on any stack/unstack round trip.

## `melt`: wide to long by name

`melt` is the explicit, readable version of "columns into rows":

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'key': ['foo','bar','baz'], 'A': [1,2,3], 'B': [4,5,6], 'C': [7,8,9]})
print(pd.melt(df, id_vars='key').to_string())
print(pd.melt(df, id_vars='key', value_vars=['A','B']).shape)
"
   key variable  value
0  foo        A      1
1  bar        A      2
2  baz        A      3
3  foo        B      4
4  bar        B      5
5  baz        B      6
6  foo        C      7
7  bar        C      8
8  baz        C      9
(6, 3)
```

- **`id_vars`** are the columns that identify a row and stay put.
- **`value_vars`** are the columns that get melted; omit it and every non-`id_vars` column is melted ("You can also specify a subset of columns to use as value columns", PDA p. 278).
- The output is always three logical parts: identifier columns, a `variable` column and a `value` column (both renamable with `var_name=` and `value_name=`).

`melt` is the tidy-data workhorse: `pivot_table` output, wide survey exports and Excel "one column per month" sheets all become long via `melt`.

## `pivot`: long to wide by name

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'key': ['foo','bar','baz'], 'A': [1,2,3], 'B': [4,5,6], 'C': [7,8,9]})
m = pd.melt(df, id_vars='key')
print(m.pivot(index='key', columns='variable', values='value').to_string())
"
variable  A  B  C
key
bar       2  5  8
baz       3  6  9
foo       1  4  7
```

> "Since the result of pivot creates an index from the column used as the row labels, we may want to use reset_index to move the data back into a column" (PDA p. 278)

Two things surprise people:

- **`pivot` sorts the index and the columns** (`bar, baz, foo`), so the result is not in the original row order. `reset_index()` then doesn't give you back the frame you started with.
- **`pivot` refuses duplicates**: `df.pivot` with two rows sharing `(index, columns)` raises `ValueError: Index contains duplicate entries, cannot reshape`. That is not a bug; it is the function refusing to guess an aggregation.

```console
$ python3 -c "
import pandas as pd
dup = pd.DataFrame({'k': ['a','a'], 'c': ['x','x'], 'v': [1,2]})
try:
    dup.pivot(index='k', columns='c', values='v')
except ValueError as e:
    print('ValueError:', e)
print(dup.pivot_table(index='k', columns='c', values='v', aggfunc='sum').to_dict('index'))
"
ValueError: Index contains duplicate entries, cannot reshape
{'a': {'x': 3}}
```

Use `pivot_table` when duplicates are legitimate — it aggregates (`aggfunc=` defaults to `mean`). Lesson 26 covers `pivot_table` properly, including the `observed=` and `dropna=` traps; here the point is the division of labour: **`pivot` reshapes, `pivot_table` aggregates.**

### `pivot` is `set_index` + `unstack`

> "Note that pivot is equivalent to creating a hierarchical index using set_index followed by a call to unstack" (PDA p. 277)

```console
$ python3 -c "
import pandas as pd
md = pd.read_csv('macrodata.csv').loc[:, ['year','quarter','realgdp','infl','unemp']]
p = pd.PeriodIndex.from_fields(year=md.year, quarter=md.quarter, freq='Q')
md['date'] = p.to_timestamp(); md = md.set_index('date').drop(columns=['year','quarter'])
long = md.stack().reset_index().rename(columns={0: 'value'}); long.columns = ['date','item','value']
w = long.pivot(index='date', columns='item', values='value')
print('pivot cols:', w.columns.tolist())
print('equals original after reorder:', w[md.columns].equals(md))
u = long.set_index(['date','item']).unstack(level='item')
print('unstack cols:', u.columns.tolist())
"
pivot cols: ['infl', 'realgdp', 'unemp']
equals original after reorder: True
unstack cols: [('value', 'infl'), ('value', 'realgdp'), ('value', 'unemp')]
```

The book's own macrodata example — a quarter-indexed wide table, `stack`ed to long, then pivoted back — round-trips **only after reordering the columns**, and the `unstack` version keeps a `('value', …)` two-level column header. So "equivalent" means the same values in the same shape, not an identical object. Always compare with `.equals()` after sorting/reindexing rather than assuming.

**Divergence:** the book builds the quarter index with `pd.PeriodIndex(year=..., quarter=..., freq="Q")` (PDA p. 274). In pandas 3 that constructor raises `TypeError: PeriodIndex.__new__() got an unexpected keyword argument 'year'`; the replacement is `pd.PeriodIndex.from_fields(...)`.

## `wide_to_long`

For columns named `stub + suffix` (`A_x`, `A_y`, `A1`, `A2`), `wide_to_long` does the melt without listing columns:

```console
$ python3 -c "
import pandas as pd
d = pd.DataFrame({'id': [1, 2], 'A_x': [1, 3], 'A_y': [2, 4]})
print(pd.wide_to_long(d, stubnames='A', i='id', j='tag', sep='_', suffix=r'\w+').to_string())
print(pd.wide_to_long(pd.DataFrame({'id': [1,2], 'A1': [1,3], 'A2': [2,4]}), stubnames='A', i='id', j='n').to_string())
"
        A
id tag
1  x    1
2  x    3
1  y    2
2  y    4

      A
id n
1  1  1
2  1  3
1  2  2
2  2  4
```

The trap is `suffix`: it defaults to `\d+`, so `A1`/`A2` work out of the box and `A_x`/`A_y` return an **empty frame** unless you pass `suffix=r"\w+"`. Silent emptiness, not an error — always check the row count.

## `explode`: one cell, several values

Lesson 16 left JSON list-columns as lists; `explode` is how they become rows:

```console
$ python3 -c "
import pandas as pd
print(pd.DataFrame({'k': ['a','b'], 'tags': [['x','y'], ['z']]}).explode('tags').to_string())
"
   k tags
0  a    x
0  a    y
1  b    z
```

Three properties to know:

- **The index is duplicated** (`0` appears twice) because one row became two. `ignore_index=True` renumbers.
- **An empty list gives `NaN`**, not a dropped row — the row survives with a missing value.
- **It is the inverse of `str.get_dummies`'s input, not of its output**: from `"x|y"` you split first (lesson 20) and then explode.

The Cookbook builds the same case from a REST API for an HR system, where `direct_reports` arrives as a list per employee:

> "With pd.DataFrame.explode, you can unpack those direct_reports into separate" (PCB p. 256)

Its data has both a filled list (`[2, 3]`) and two empty ones (`[]`), which is exactly the case that decides whether your pipeline survives contact with real JSON.

## `T`: transpose

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'key': ['foo','bar','baz'], 'A': [1,2,3], 'B': [4,5,6], 'C': [7,8,9]})
print(df.set_index('key').T.to_string())
"
key  foo  bar  baz
A      1    2    3
B      4    5    6
C      7    8    9
```

`T` swaps rows and columns. The Cookbook notes the consequence: after transposition all columns share one dtype, so an int-and-string frame becomes all strings. Use `T` for presentation and for feeding row-oriented APIs, not as a step in a numeric pipeline.

## Choosing the right tool

| You want | Call | Watch out for |
| --- | --- | --- |
| more rows from more files | `pd.concat(..., ignore_index=True)` | duplicate labels without it |
| provenance per file | `pd.concat(..., keys=[...])` | creates a MultiIndex |
| columns side by side | `pd.concat(..., axis="columns")` | union padding with `NaN` |
| wide → long, explicit | `melt(id_vars=..., value_vars=...)` | column order of output |
| wide → long, by pattern | `wide_to_long(stubnames=..., suffix=...)` | `suffix` defaults to digits |
| long → wide, unique keys | `pivot(index=, columns=, values=)` | raises on duplicates |
| long → wide, aggregated | `pivot_table(...)` | lesson 26 |
| columns → inner level | `stack()` | keeps `NaN` rows in pandas 3 |
| inner level → columns | `unstack()` | densifies, introduces `NaN` |
| list cell → rows | `explode(col)` | duplicates the index |
| fill a frame's gaps from another | `combine_first(other)` | aligns on labels, not positions |

## Limits and failure modes

- **`concat` unions indexes by default**, so `axis="columns"` on disjoint data gives an all-`NaN` block; `join="inner"` on disjoint data gives an empty frame.
- **`ignore_index=True` is almost always right when stacking files** with `RangeIndex`.
- **`pivot` raises on duplicate entries** and sorts its output; `pivot_table` aggregates instead.
- **`unstack` densifies**: sparse long data becomes a grid full of `NaN`.
- **`stack` keeps `NaN` in pandas 3** and rejects `dropna=`.
- **Round trips are not identity**: column order, column level names and index order change.
- **`wide_to_long` needs `suffix=r"\w+"`** for non-numeric suffixes, and returns an empty frame silently otherwise.
- **`PeriodIndex(year=..., quarter=...)` is gone**; use `from_fields`.
- **`explode` keeps the row for an empty list** as `NaN`, and duplicates the index.
- **`T` unifies dtypes**, turning numbers into strings when any column is text.
- **`combine_first` aligns by label**; `np.where` aligns by position — the wrong one silently produces plausible numbers.

## Connections

- **Lesson 9**'s alignment is the mechanism behind `concat(axis="columns")` and `combine_first`.
- **Lesson 12**'s missing values are what every reshape introduces.
- **Lesson 16**'s list-valued JSON columns need `explode`.
- **Lesson 20**'s `str.split` produces the lists that `explode` consumes.
- **Lesson 21**'s MultiIndex is the intermediate state of every stack/unstack/pivot.
- **Lesson 22**'s `merge` is the sideways counterpart to `concat`.
- **Lesson 24**'s `groupby` is the usual producer of long output.
- **Lesson 26**'s `pivot_table` is the aggregating version of `pivot`.
- **Lesson 27**'s resampling uses `stack`/`unstack` for multi-series panels.

## Check yourself

1. What does `concat` do with indexes by default, and how do you change it?
2. What happens when you `concat(axis="columns")` two Series with no shared index?
3. What does `keys=` add, and where does it come from in the dictionary form?
4. What does `verify_integrity=True` protect against?
5. What does `combine_first` do that `np.where` cannot?
6. When does `unstack` introduce `NaN`s?
7. What raises `Index contains duplicate entries, cannot reshape`, and what is the alternative?
8. Why does `pivot` not give you back the frame you melted?
9. What is the default `suffix` in `wide_to_long`, and why does it matter?
10. What happens to an empty list in `explode`?

### Answers

1. It unions them; `join="inner"` intersects, and `ignore_index=True` discards them.
2. You get the union of the axes padded with missing values — every cell is `NaN` where the other frame has no label.
3. An outer index level recording which object each row came from; the dictionary's keys become those labels.
4. Duplicate index labels in the concatenation axis — it raises instead of silently duplicating.
5. It aligns by index label; `np.where` pairs values by position, which misaligns reordered indexes.
6. When the long data does not contain every combination of the two levels, so the dense grid needs empty cells.
7. `pivot` with duplicate (index, columns) pairs; use `pivot_table` with an `aggfunc`.
8. `pivot` sorts the index and columns, so the row order and column order differ from the source.
9. `\d+`; with `A_x`/`A_y` style names nothing matches and you get an empty frame unless you pass `suffix=r"\w+"`.
10. The row survives with a missing value, rather than being dropped.

## Exercises

1. Concatenate two Series along rows and along columns; compare the indexes and the missing values.
2. Repeat with `join="inner"` and explain the empty result.
3. Concatenate two DataFrames with `keys=` and with the dictionary form; show they match.
4. Use `ignore_index=True` and show what it fixed.
5. Trigger the `verify_integrity` error and explain what would have gone wrong silently.
6. `combine_first` two Series with shuffled indexes, then compare with `np.where`.
7. `stack` the Ohio/Colorado frame and `unstack` it back; verify equality.
8. `melt` a wide frame and `pivot` it back; list every difference from the original.
9. Use `wide_to_long` with a numeric suffix and with an underscore suffix, including the `suffix=` fix.
10. Explode a column of lists, including one empty list, and count the rows.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Reshape operations | PDA p. 270 | "There are a number of basic operations for rearranging tabular data. These are referred to as reshape or pivot operations." |
| concat questions | PDA p. 264 | "• If the objects are indexed differently on the other axes, should we combine the distinct elements in these axes or use only the values in common?" |
| union of indexes | PDA p. 265 | "In this case there is no overlap on the other axis, which as you can see is the union (the "outer" join) of the indexes. You can instead intersect them by passing join="inner"" |
| keys | PDA p. 266 | "Suppose instead you wanted to create a hierarchical index on the concatenation axis. To do this, use the keys argument" |
| dict keys | PDA p. 267 | "If you pass a dictionary of objects instead of a list, the dictionary’s keys will be used for the keys option" |
| ignore_index | PDA p. 268 | "In this case, you can pass ignore_index=True, which discards the indexes from each DataFrame and concatenates the data in the columns only, assigning a new default index" |
| where does not align | PDA p. 269 | "Using numpy.where does not check whether the index labels" |
| combine_first union | PDA p. 270 | "The output of combine_first with DataFrame objects will have the union of all the column names." |
| stack pivots columns | PDA p. 271 | "Using the stack method on this data pivots the columns into the rows, producing a Series" |
| unstack introduces missing | PDA p. 272 | "Unstacking might introduce missing data if all of the values in the level aren’t found in each subgroup" |
| stacking filters missing | PDA p. 272 | "Stacking filters out missing data by default, so the operation is more easily invertible" |
| unstacked level goes last | PDA p. 273 | "When you unstack in a DataFrame, the level unstacked becomes the lowest level in the result" |
| period index build | PDA p. 274 | "I use pandas.PeriodIndex (which represents time intervals rather than points in time)" |
| pivot equals set_index+unstack | PDA p. 277 | "Note that pivot is equivalent to creating a hierarchical index using set_index followed by a call to unstack" |
| pivot creates an index | PDA p. 278 | "Since the result of pivot creates an index from the column used as the row labels, we may want to use reset_index to move the data back into a column" |
| melt subsets | PDA p. 278 | "You can also specify a subset of columns to use as value columns" |
| Table 8-3 | PDA p. 268 | "Table 8-3 describes the" |
| explode on real JSON | PCB p. 256 | "With pd.DataFrame.explode, you can unpack those direct_reports into separate" |
