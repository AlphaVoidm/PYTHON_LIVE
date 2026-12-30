# Selection and assignment: `loc`, `iloc`, masks and `filter`

Almost every pandas bug report reduces to one of two sentences: *I selected the wrong thing* or *I assigned to the wrong thing*. This lesson is the complete grammar for both, which is why it is the longest in the pandas-core unit.

The rule that eliminates most of the confusion, stated by the book itself:

> "As a result of these pitfalls, it is best to always prefer indexing with loc and iloc to avoid ambiguity." (PDA p. 151)

`loc` means **labels**. `iloc` means **integer positions**. Everything else — `df[...]`, `df.col`, chained `df[a][b]` — is a special case that pandas keeps for compatibility and that you should use only where it is unambiguous.

## Reindexing

> "An important method on pandas objects is reindex, which means to create a new object with the values rearranged to align with the new index." (PDA p. 138)

```console
$ python3 -c "
import pandas as pd
obj = pd.Series([4.5, 7.2, -5.3, 3.6], index=['d', 'b', 'a', 'c'])
print(obj.reindex(['a', 'b', 'c', 'd', 'e']).to_string())
print('fill_value=0:', obj.reindex(['a', 'b', 'c', 'd', 'e'], fill_value=0).tolist())
"
a   -5.3
b    7.2
c    3.6
d    4.5
e    NaN
fill_value=0: [-5.3, 7.2, 3.6, 4.5, 0.0]
```

`reindex` is not a sort and not a filter: it is "give me exactly these labels, in this order". Labels that exist are reordered; labels that do not exist are introduced with `NaN` (or `fill_value`); labels not asked for are dropped.

`method="ffill"` carries the last valid value forward — and it **requires a monotonic index**:

```console
$ python3 -c "
import pandas as pd
obj = pd.Series([4.5, 7.2, -5.3, 3.6], index=['d', 'b', 'a', 'c'])
try:
    obj.reindex(['a', 'b', 'c', 'd', 'e'], method='ffill')
except ValueError as e:
    print('unsorted index:', e)
s = pd.Series([1.0, 2.0, 3.0], index=[0, 2, 5])
print('monotonic ffill:', s.reindex(range(7), method='ffill').tolist())
"
unsorted index: index must be monotonic increasing or decreasing
monotonic ffill: [1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 3.0]
```

The error is a gift: filling forward only *means* something if "forward" is well defined. `obj3.reindex(np.arange(6), method="ffill")` in the book (PDA p. 139) works because its index is already sorted.

On a DataFrame, `reindex` can move rows, columns or both:

```console
$ python3 -c "
import pandas as pd
f = pd.DataFrame({'one': [0, 4, 8], 'two': [1, 5, 9]}, index=['Ohio', 'Colorado', 'Utah'])
print('rows:', f.reindex(['Texas', 'Utah', 'California']).index.tolist())
print('cols:', f.reindex(columns=['two', 'one', 'three']).columns.tolist())
print('axis=columns:', f.reindex(['two', 'one'], axis='columns').columns.tolist())
"
rows: ['Texas', 'Utah', 'California']
cols: ['two', 'one', 'three']
axis=columns: ['two', 'one']
```

"When passed only a sequence, it reindexes the rows" (PDA p. 139); use `columns=` (or `axis="columns"`) for the other direction. Note the column result includes `three`, which did not exist: reindexing a column axis is how you *impose* a schema on a frame, and it is the mechanism behind `read_csv(..., usecols=...)` in lesson 15.

## Dropping

"The drop method will return a new object with the indicated value or values deleted from an axis" (PDA p. 141):

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'one': [0, 4, 8, 12], 'two': [1, 5, 9, 13]}, index=['Ohio', 'Colorado', 'Utah', 'New York'])
print('rows dropped:', data.drop(index=['Colorado', 'Ohio']).index.tolist())
print('columns dropped:', data.drop(columns=['two']).columns.tolist())
print('axis=1:', data.drop('two', axis=1).columns.tolist())
print('original intact:', data.columns.tolist())
"
rows dropped: ['Utah', 'New York']
columns dropped: ['one']
axis=1: ['one']
original intact: ['one', 'two']
```

"Calling drop with a sequence of labels will drop values from the row labels (axis 0)" (PDA p. 142) and "To drop labels from the columns, instead use the columns keyword" (PDA p. 142). `drop` returns a new object — nothing is deleted in place unless you pass `inplace=True`, which this level avoids because it makes the data flow harder to follow.

## The three indexers, and the ambiguity between them

### `df[...]` — the historical form

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'one': [0, 4, 8, 12], 'three': [2, 6, 10, 14]}, index=['Ohio', 'Colorado', 'Utah', 'New York'])
print('label -> column:', data['three'].tolist())
print('slice -> rows:', data[:2].index.tolist())
print('mask -> rows:', data[data['three'] > 5].index.tolist())
print('list of labels -> columns:', data[['three', 'one']].columns.tolist())
"
label -> column: [2, 6, 10, 14]
slice -> rows: ['Ohio', 'Colorado']
mask -> rows: ['Colorado', 'Utah', 'New York']
list of labels -> columns: ['three', 'one']
```

Four different meanings for one pair of brackets. The book's summary: "The row selection syntax data[:2] is provided as a convenience. Passing a single element or a list to the [] operator selects columns." (PDA p. 146). And its own table says it plainly: `df[column]` "Select single column or sequence of columns from the DataFrame; special case conveniences: Boolean array (filter rows), slice (slice rows), or Boolean DataFrame (set values based on some criterion)" (PDA p. 149, Table 5-4).

That "special case conveniences" line is the whole problem. You cannot tell by looking at `data[x]` whether `x` is a column name, a slice, or a mask — you have to know.

### `loc` — labels, inclusive slices

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'one': [0, 4, 8, 12], 'two': [1, 5, 9, 13], 'three': [2, 6, 10, 14]},
                    index=['Ohio', 'Colorado', 'Utah', 'New York'])
print('single row:', data.loc['Colorado'].tolist())
print('cell:', data.loc['Utah', 'three'])
print('slice includes the endpoint:', data.loc['Colorado':'Utah'].index.tolist())
print('row list + column:', data.loc[['New York', 'Ohio'], 'two'].to_dict())
"
single row: [4, 5, 6]
cell: 10
slice includes the endpoint: ['Colorado', 'Utah']
row list + column: {'New York': 13, 'Ohio': 1}
```

> "You can also slice with labels, but it works differently from normal Python slicing in that the endpoint is inclusive" (PDA p. 145).

`loc["Colorado":"Utah"]` gives **two** rows. Python's `list[1:3]` gives two *elements* too, but it stops one short of index 3 — the difference is that `loc` has no "one past the end" because labels are not contiguous. Include the label you want, and you get it.

### `iloc` — positions, exclusive slices

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'one': [0, 4, 8, 12], 'two': [1, 5, 9, 13], 'three': [2, 6, 10, 14]},
                    index=['Ohio', 'Colorado', 'Utah', 'New York'])
print('slice excludes the endpoint:', data.iloc[1:2].index.tolist())
print('row and columns:', data.iloc[2, [2, 0, 1]].tolist())
print('block:', data.iloc[[1, 2], [2, 0]].to_dict())
"
slice excludes the endpoint: ['Colorado']
row and columns: [10, 8, 9]
block: {'three': {'Colorado': 6, 'Utah': 10}, 'one': {'Colorado': 4, 'Utah': 8}}
```

"Like Series, DataFrame has special attributes loc and iloc for label-based and integer-based indexing, respectively." (PDA p. 147). `iloc` takes the NumPy rules from lesson 5: the stop position is excluded, negative positions count from the end, and the comma form `[rows, cols]` does one indexing operation instead of two.

### The integer ambiguity, and how pandas 3 changed it

The book spends a page on this, because in pandas 1.4 the bare `[]` fell back to positional interpretation for integer keys in some cases:

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1.0, 2.0, 3.0], index=['a', 'b', 'c'])
print(s.iloc[[0, 1]].to_dict())
"
{'a': 1.0, 'b': 2.0}
```

> "When using loc, the expression obj.loc[[0, 1, 2]] will fail when the index does not contain integers" (PDA p. 144)

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1.0, 2.0, 3.0], index=['a', 'b', 'c'])
try:
    s[[0, 1]]
except KeyError as e:
    print('KeyError:', str(e).split(':')[-1].strip()[:60])
r = pd.Series([10, 20, 30])
print('r[1]:', r[1], '| r[1:3]:', r[1:3].tolist())
try:
    r[-1]
except KeyError as e:
    print('r[-1] KeyError:', str(e).split(':')[-1].strip())
"
KeyError: "None of [Index([0, 1], dtype='int64')] are in the [index]"
r[1]: 20 | r[1:3]: [20, 30]
r[-1] KeyError: -1
```

This is a **real divergence from the book**. The book's `obj[[1, 3]]` returned the elements at *positions* 1 and 3, even though the index was strings; pandas 3 raises `KeyError` instead. The positional fallback was deprecated through pandas 2.x and has been removed. So:

- `s[[0, 1]]` now means "labels 0 and 1" and fails on a string index — use `s.iloc[[0, 1]]`.
- `r[1]` still works on a `RangeIndex`, because label 1 *is* 1. That is exactly the coincidence that hides bugs; on any other index it is a label lookup.
- `r[-1]` raises `KeyError: -1`: negative *labels* are not a thing, so bare `[]` cannot give you the last row. `r.iloc[-1]` can.

The lesson the book draws is "prefer loc and iloc" (PDA p. 151). pandas spent a decade removing the ambiguity instead, which is why the same advice is now enforced rather than recommended.

### Masks with `loc`

> "Boolean arrays can be used with loc but not iloc" (PDA p. 148)

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'three': [2, 6, 10, 14]}, index=['Ohio', 'Colorado', 'Utah', 'New York'])
print(data.loc[data['three'] >= 6].index.tolist())
print(data.loc[data['three'] >= 6, 'three'].tolist())
"
['Colorado', 'Utah', 'New York']
[6, 10, 14]
```

A mask goes in the *row position* of `loc`, and the comma form lets you add a column selector: `loc[mask, "col"]`. That single expression is the correct spelling of almost every "select these rows, that column" operation you will write — and, as the next section shows, the correct spelling of every filtered assignment too.

## Assignment, and chained indexing

`loc` and `iloc` also assign:

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'one': [1, 3, 5, 3], 'two': [1, 3, 5, 3], 'three': [1, 3, 5, 3]}, index=['Ohio', 'Colorado', 'Utah', 'New York'])
data.loc[:, 'one'] = 1
data.iloc[2] = 5
print(data.to_string())
"
          one  two  three
Ohio        1    1      1
Colorado    1    3      3
Utah        5    5      5
New York    1    3      3
```

`data.loc[:, "one"] = 1` sets a whole column; `data.iloc[2] = 5` sets a whole row. Both are single operations on the frame, so both are unambiguous.

Now the failure mode the book devotes a section to:

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'three': [1, 3, 5, 3], 'two': [1, 3, 5, 3]}, index=['Ohio', 'Colorado', 'Utah', 'New York'])
subset = data[data['three'] == 5]
subset['three'] = 6
print('original:', data['three'].tolist())
data.loc[data['three'] == 5, 'three'] = 6
print('after single loc:', data['three'].tolist())
"
original: [1, 3, 5, 3]
after single loc: [1, 3, 6, 3]
```

"In these scenarios, the fix is to rewrite the chained assignment to use a single loc operation" (PDA p. 152), and "A good rule of thumb is to avoid chained indexing when doing assignments." (PDA p. 152).

The book's version of this bug emitted `SettingWithCopyWarning` — a warning that made you *suspect* the assignment had gone nowhere. **In pandas 3 that warning no longer exists**, because copy-on-write guarantees the behaviour: `subset` is a new object, and writing to it cannot touch `data`. The result is safer and quieter, which is its own hazard: a `subset[...] = ...` that does nothing now fails silently with no warning at all. The discipline the book recommends is now mandatory rather than advised.

There is one more thing the book warns about that is easy to misread:

> "It can be a common newbie error to try to call loc or iloc like functions rather than "indexing into" them with square brackets." (PDA p. 145)

`df.loc("a")` is a `TypeError`; `df.loc["a"]` is the operation. `loc` is an indexer object, not a method.

## Arithmetic alignment, again

Lesson 8 showed alignment on Series. The same rule applies to `+` between frames, on **both** axes:

```console
$ python3 -c "
import pandas as pd, numpy as np
s1 = pd.Series([1.2, 2.1, 3.0, 4.0], index=['a', 'c', 'e', 'f'])
s2 = pd.Series([4.0, 1.1, 0.0, 3.1], index=['a', 'c', 'd', 'e'])
print((s1 + s2).to_string())
print('with fill_value=0:', s1.add(s2, fill_value=0).to_dict())
"
a    5.2
c    3.2
d    NaN
e    6.1
f    NaN
with fill_value=0: {'a': 5.2, 'c': 3.2, 'd': 0.0, 'e': 6.1, 'f': 4.0}
```

> "The internal data alignment introduces missing values in the label locations that don't overlap. Missing values will then propagate in further arithmetic computations." (PDA p. 153)

Two frames behave the same way, on rows *and* columns:

```console
$ python3 -c "
import pandas as pd, numpy as np
df1 = pd.DataFrame(np.arange(9.).reshape((3, 3)), columns=list('bcd'), index=['Ohio', 'Texas', 'Colorado'])
df2 = pd.DataFrame(np.arange(12.).reshape((4, 3)), columns=list('bde'), index=['Utah', 'Ohio', 'Texas', 'Oregon'])
print(df1.add(df2, fill_value=0).to_string())
"
            b    c     d     e
Colorado  6.0  7.0   8.0   NaN
Ohio      3.0  1.0   6.0   5.0
Oregon    9.0  NaN  10.0  11.0
Texas     9.0  4.0  12.0   8.0
Utah      0.0  NaN   1.0   2.0
```

Compare with the unfilled result above, and the rule becomes visible:

- **`Ohio` filled in completely.** Ohio exists in both frames; `c` exists only in `df1` (value 1, plus 0) and `e` only in `df2` (value 5, plus 0). Both were `NaN` before.
- **`Colorado` and `Utah` gained values** because their rows exist on one side only, so the missing side counts as 0 for every column the other frame has.
- **`Colorado`'s `e` and `Utah`'s `c` are still `NaN`.** Filling needs *one* side to hold a value: for Colorado/`e`, the row is absent from `df2` and the column is absent from `df1`, so there is no number to add to anything.
- **`Oregon`'s `c` is `NaN`** for the same reason: row present, column absent from both.

So `fill_value` means "treat a missing operand as 0", not "treat missing data as 0". It does not create a row–column cell out of nothing, and it will cheerfully turn "this label does not exist" into a plausible-looking number — which is exactly the kind of quiet arithmetic error that survives to a slide deck.

## `filter`, and what it is not

`DataFrame.filter` does **not** filter rows by a predicate. It selects labels:

```console
$ python3 -c "
import pandas as pd
f = pd.DataFrame({'pop_2000': [1, 2], 'pop_2010': [3, 4], 'area': [5, 6]}, index=['Ohio', 'Nevada'])
print(f.filter(like='pop').columns.tolist())
print(f.filter(regex='20\\\\d\\\\d').columns.tolist())
print(f.filter(items=['area']).columns.tolist())
"
['pop_2000', 'pop_2010']
['pop_2000', 'pop_2010']
['area']
```

`filter(like=...)`, `filter(regex=...)` and `filter(items=...)` keep **labels** matching a pattern — rows or columns depending on `axis`. For rows matching a condition you use a Boolean mask (`df[mask]`, `df.loc[mask]`), and for a query-like syntax there is `df.query(...)`, covered in lesson 12.

That naming collision is worth memorising, because "filter" in every other tool means "rows matching a predicate".

## Limits and failure modes

- **`df[...]` is four operations in one syntax.** Never use it when a slice, a mask and a column name could be confused.
- **`loc` slices are inclusive; `iloc` slices are not.** The commonest off-by-one in pandas.
- **Bare `[]` no longer falls back to positions** in pandas 3: `s[[0, 1]]` raises `KeyError` on a string index, unlike the book's `obj[[1, 3]]`.
- **`loc[[0, 1]]` needs actual integer labels.** On a string index it raises.
- **`r[-1]` is a `KeyError`.** Use `.iloc[-1]`.
- **Chained assignment silently does nothing** now that copy-on-write is unconditional, and there is no longer a `SettingWithCopyWarning` to tell you.
- **`data[...][...] = ...` is always wrong**, even when it appears to work.
- **`fill_value` treats a missing operand as 0, not missing data as 0.** If a cell has no value on *either* side (row absent from one frame, column absent from the other), it stays `NaN`.
- **`filter` is label selection, not row filtering.**
- **`drop` returns a new object**; `inplace=True` is avoided throughout this level.
- **`reindex(method=...)` needs a sorted index** and raises `ValueError` otherwise.
- **Row access produces `object`-typed Series** for mixed frames; the column path is the fast one (lesson 34).

## Connections

- **Lesson 8** built these objects; this lesson is how to address their parts.
- **Lesson 5**'s Boolean masks are the same objects, now carrying an index.
- **Lesson 10** runs `describe`/`value_counts` on the slices produced here.
- **Lesson 12** turns masks into decisions about missing data, and `query` into readable predicates.
- **Lesson 13**'s outlier handling is `loc[mask, col] = value` in a loop over columns.
- **Lesson 22** generalises "select some rows and columns" to joins and concat.
- **Lesson 34** shows why `.loc` on a column is fast and row iteration is not.

## Check yourself

1. What does `reindex` do that `.loc[...]` cannot?
2. Why does `reindex(method="ffill")` fail on an unsorted index?
3. Give the four meanings of `df[...]`.
4. Which indexer includes the endpoint of a slice, and which excludes it?
5. Why does `s[[0, 1]]` raise on a string index in pandas 3 but work in the book?
6. What is wrong with `df[mask]["col"] = value`, and what replaces it?
7. Why is there no `SettingWithCopyWarning` in pandas 3, and why is that not entirely good news?
8. What does `fill_value=0` fix and what does it not fix?
9. What does `df.filter(like="pop")` return — rows or columns?

### Answers

1. `reindex` can *invent* labels that do not exist (as `NaN` or a `fill_value`) and drop the ones you leave out; `.loc` can only ask for labels that exist (or raise `KeyError`).
2. Filling "forward" requires a defined order; on a shuffled label set pandas cannot know which value is "the last one before", so it raises instead of guessing.
3. Column selection by name, column selection by list, row slicing, and row masking — all with the same brackets.
4. `loc` includes the final label; `iloc` follows Python/NumPy and excludes the final position.
5. The positional fallback for list-likes was deprecated through pandas 2.x and removed; integer lists are now treated as labels, so use `.iloc`.
6. It is a chained assignment: the first `[]` returns a new object and the assignment lands on that copy, leaving `df` untouched. Replace it with `df.loc[mask, "col"] = value`.
7. Copy-on-write is unconditional, so the "did my write reach the frame?" ambiguity no longer exists. But the silent no-op is now warning-free.
8. It treats a missing operand as 0, so a cell that exists on one side gets a value. It cannot fill a cell where *both* the row (from one frame) and the column (from the other) are absent, because there is nothing to add.
9. Columns (or rows, with `axis=0`) whose *labels* match the pattern — never rows filtered by a condition.

## Exercises

1. Reindex a Series to a longer label list with and without `fill_value`, then with `method="ffill"` on a sorted index.
2. Drop two rows and one column from a frame, then show the original is unchanged.
3. Take one frame and select its third row four ways: `df[2:3]`, `df.loc[label]`, `df.iloc[2]`, `df.iloc[2:3]`. Compare shapes and indexes.
4. Build a mask and use it in three forms: `df[mask]`, `df.loc[mask]`, `df.loc[mask, "col"]`.
5. Reproduce the chained-assignment no-op and then fix it with a single `.loc`.
6. Add two frames with entirely disjoint columns and describe the result; then use `fill_value=0` and describe what remains `NaN` and why.
7. Use `filter(like=...)`, `filter(regex=...)` and `filter(items=...)` on a frame and contrast with `df[df['x'] > 0]`.
8. Show that `s[[0, 1]]` raises on a string index and that `s.iloc[[0, 1]]` does not.
9. Take a frame with a non-default index and demonstrate that `r[-1]` raises while `r.iloc[-1]` works.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Prefer loc and iloc | PDA p. 151 | "As a result of these pitfalls, it is best to always prefer indexing with loc and iloc to avoid ambiguity." |
| What reindex means | PDA p. 138 | "An important method on pandas objects is reindex, which means to create a new object with the values rearranged to align with the new index." |
| reindex on a DataFrame axis | PDA p. 139 | "With DataFrame, reindex can alter the (row) index, columns, or both. When passed only a sequence, it reindexes the rows in the result" |
| ffill example | PDA p. 139 | "obj3.reindex(np.arange(6), method="ffill")" |
| What drop returns | PDA p. 141 | "the drop method will return a new object with the indicated value or values deleted from an axis" |
| drop defaults to rows | PDA p. 142 | "Calling drop with a sequence of labels will drop values from the row labels (axis 0)" |
| drop columns | PDA p. 142 | "To drop labels from the columns, instead use the columns keyword" |
| loc is preferred | PDA p. 143 | "While you can select data by label this way, the preferred way to select index values is with the special loc operator" |
| loc with integer labels | PDA p. 144 | "When using loc, the expression obj.loc[[0, 1, 2]] will fail when the index does not contain integers" |
| Inclusive slices | PDA p. 145 | "You can also slice with labels, but it works differently from normal Python slicing in that the endpoint is inclusive" |
| Not a method | PDA p. 145 | "It can be a common newbie error to try to call loc or iloc like functions rather than “indexing into” them with square brackets." |
| `[]` conveniences | PDA p. 146 | "The row selection syntax data[:2] is provided as a convenience. Passing a single element or a list to the [] operator selects columns." |
| loc and iloc defined | PDA p. 147 | "Like Series, DataFrame has special attributes loc and iloc for label-based and integer-based indexing, respectively." |
| Masks with loc | PDA p. 148 | "Boolean arrays can be used with loc but not iloc" |
| Table 5-4 | PDA p. 149 | "special case conveniences: Boolean array (filter rows), slice (slice rows), or Boolean DataFrame (set values based on some criterion)" |
| Chained assignment fix | PDA p. 152 | "In these scenarios, the fix is to rewrite the chained assignment to use a single loc operation" |
| Avoid chaining | PDA p. 152 | "A good rule of thumb is to avoid chained indexing when doing assignments." |
| Alignment introduces NaN | PDA p. 153 | "The internal data alignment introduces missing values in the label locations that don’t overlap. Missing values will then propagate in further arithmetic computations." |
| Non-overlapping columns | PDA p. 154 | "Since the “c” and “e” columns are not found in both DataFrame objects, they appear as missing in the result." |
| Nothing in common | PDA p. 154 | "If you add DataFrame objects with no column or row labels in common, the result will contain all nulls" |
| fill_value | PDA p. 154 | "In arithmetic operations between differently indexed objects, you might want to fill with a special value, like 0, when an axis label is found in one object but not the other." |
