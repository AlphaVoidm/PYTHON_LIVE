# Series and DataFrame: the three objects

From here to the end of the level, everything is pandas. This lesson introduces the two containers and the one meta-object that holds their labels, and it argues for a single mental model:

> "Another way to think about a Series is as a fixed-length, ordered dictionary, as it is a mapping of index values to data values." (PDA p. 126)

A Series is a dict whose keys are an `Index`, whose values are all one dtype, and whose length cannot change. A DataFrame is a dict of those dicts, sharing one index. An `Index` is the key set — immutable, hashable-ish, and the thing whose alignment rules produce pandas' best feature and its most confusing bugs.

"pandas adopts significant parts of NumPy's idiomatic style of array-based computing" (PDA p. 123), and "Whenever you see pd. in code, it's referring to pandas" (PDA p. 124). This level uses NumPy 2.4.6 and pandas 3.1.2, which is a long way from the book's NumPy 1.21 and pandas 1.4; every place that matters is flagged below.

## Series

```console
$ python3 -c "
import pandas as pd
obj = pd.Series([4, 7, -5, 3])
print(obj.to_string())
print('values:', obj.values, '| dtype:', obj.dtype, '| index:', obj.index.tolist())
"
0    4
1    7
2   -5
3    3
values: [ 4  7 -5  3] | dtype: int64 | index: [0, 1, 2, 3]
```

Three attributes, three layers:

| Layer | Attribute | What it is |
| --- | --- | --- |
| labels | `.index` | an `Index` of length 4, here `RangeIndex(4)` |
| values | `.values` / `.array` / `.to_numpy()` | the data, here an `int64` ndarray |
| type | `.dtype` | the dtype of the values |

Note what the constructor did **not** require: no column name, no schema. Without an explicit index you get `0..n-1`, which is why "the index is not a row number" is the first thing to unlearn. Lesson 9 makes that distinction operational.

### The index is the point

"Often, you'll want to create a Series with an index identifying each data point with a label" (PDA p. 125):

```console
$ python3 -c "
import pandas as pd
obj2 = pd.Series([4, 7, -5, 3], index=['d', 'b', 'a', 'c'])
print(obj2.to_string())
print(obj2['b'], obj2[['a', 'b']].to_dict())
"
d    4
b    7
a   -5
c    3
7 {'a': -5, 'b': 7}

```

"Compared with NumPy arrays, you can use labels in the index when selecting single values or a set of values" (PDA p. 125) — and note the order of `obj2[["a", "b"]]`: the labels you asked for, in the order you asked for them. That is selection by key, not by position.

The dict analogy is testable:

```console
$ python3 -c "
import pandas as pd
obj2 = pd.Series([4, 7, -5, 3], index=['d', 'b', 'a', 'c'])
print('b' in obj2, 'e' in obj2)
print(pd.Series({'Ohio': 35000, 'Texas': 71000}).to_dict())
"
True False
{'Ohio': 35000, 'Texas': 71000}
```

A dict gives you a Series with the dict's keys as the index, in insertion order (lesson 3's dict ordering, now load-bearing for pandas). `in` tests the index, not the values.

### `np.exp` on a Series

```console
$ python3 -c "
import numpy as np, pandas as pd
obj2 = pd.Series([4, 7, -5, 3], index=['d', 'b', 'a', 'c'])
r = np.exp(obj2)
print(type(r).__name__, r.index.tolist())
print(r.round(4).to_dict())
"
Series ['d', 'b', 'a', 'c']
{'d': 54.5982, 'b': 1096.6332, 'a': 0.0067, 'c': 20.0855}
```

The NumPy ufunc from lesson 6 ran on the values and pandas **put the index back**. That is the single most useful thing about pandas and the reason `.values` is usually a mistake: dropping to the array means dropping the labels, and merging them again is manual work.

### Alignment, the feature that needs a warning label

Reindexing one Series to a label list that is missing a key produces a row of `NaN`, not an error:

> "since no value for "California" was found, it appears as NaN (Not a Number), which is considered in pandas to mark missing or NA values. Since "Utah" was not included in states, it is excluded from the resulting object." (PDA p. 127)

```console
$ python3 -c "
import pandas as pd
sdata = {'Ohio': 35000, 'Texas': 71000, 'Oregon': 16000, 'Utah': 5000}
obj3 = pd.Series(sdata)
obj4 = pd.Series(sdata, index=['California', 'Ohio', 'Oregon', 'Texas'])
print(obj4.to_string())
print('isna:', obj4.isna().tolist())
print((obj3 + obj4).to_string())
"
California        NaN
Ohio          35000.0
Oregon        16000.0
Texas         71000.0
isna: [True, False, False, False]
California         NaN
Ohio           70000.0
Oregon         32000.0
Texas         142000.0
Utah               NaN
```

Read the last block carefully — it is the heart of pandas:

- `obj3 + obj4` aligned on **labels**, not on position. Ohio matched Ohio even though the two Series list their keys in different orders.
- The union of the two indexes is the result: `California` (only in `obj4`) and `Utah` (only in `obj3`) both survive.
- Anything that aligns to nothing becomes `NaN`, and `NaN` plus anything is `NaN`.
- `obj4`'s dtype changed from `int64` to `float64` because it now has a missing value — the lesson-11 problem, arriving already at line one.

"If you have experience with databases, you can think about this as being similar to a join operation." (PDA p. 128) It *is* an outer join, and once you see `+` as a join you will stop being surprised by the `NaN`s.

`isna` and `notna` are the detectors — "The isna and notna functions in pandas should be used to detect missing data" (PDA p. 127) — and lesson 12 is entirely about what to do next.

### Names

"Both the Series object itself and its index have a name attribute, which integrates with other areas of pandas functionality" (PDA p. 128). Setting `obj4.name = "population"` and `obj4.index.name = "state"` turns a bare Series into a labelled axis, and that name is what appears as the column heading when the Series is assembled into a DataFrame.

## DataFrame

"A DataFrame represents a rectangular table of data and contains an ordered, named collection of columns, each of which can be a different value type (numeric, string, Boolean, etc.)." (PDA p. 129)

```console
$ python3 -c "
import pandas as pd
data = {'state': ['Ohio', 'Ohio', 'Ohio', 'Nevada', 'Nevada', 'Nevada'],
        'year': [2000, 2001, 2002, 2001, 2002, 2003],
        'pop': [1.5, 1.7, 3.6, 2.4, 2.9, 3.2]}
frame = pd.DataFrame(data)
print(frame.to_string())
print(frame.columns.tolist(), frame.index.tolist())
"
   state  year  pop
0   Ohio  2000  1.5
1   Ohio  2001  1.7
2   Ohio  2002  3.6
3 Nevada  2001  2.4
4 Nevada  2002  2.9
5 Nevada  2003  3.2
['state', 'year', 'pop'] [0, 1, 2, 3, 4, 5]
```

The dict-of-lists input builds columns in insertion order, with a `RangeIndex` for rows. The two axes are now separate objects: `.index` (rows) and `.columns` (columns), each an `Index`.

### Column order and missing columns

"If you specify a sequence of columns, the DataFrame's columns will be arranged in that order" (PDA p. 130) — and "If you pass a column that isn't contained in the dictionary, it will appear with missing values in the result" (PDA p. 131):

```console
$ python3 -c "
import pandas as pd
data = {'state': ['Ohio', 'Nevada'], 'year': [2000, 2001], 'pop': [1.5, 2.4]}
f = pd.DataFrame(data, columns=['year', 'state', 'pop', 'debt'])
print(f.to_string())
print(f.dtypes.to_dict())
"
   year   state  pop debt
0  2000    Ohio  1.5  NaN
1  2001  Nevada  2.4  NaN
{'year': dtype('int64'), 'state': <StringDtype(na_value=nan)>, 'pop': dtype('float64'), 'debt': dtype('O')}
```

Two divergences visible in that dtype line. The book's pandas 1.4 would print `object` for both `state` and `debt`; pandas 3 gives the string column a real `StringDtype` and leaves the all-missing column as `object`. Neither is a bug — but the first one changes what `.str` methods do and the second one is the "everything is object" smell from lesson 11.

### Getting a column out

"A column in a DataFrame can be retrieved as a Series either by dictionary-like notation or by using the dot attribute notation" (PDA p. 131), and "the returned Series have the same index as the DataFrame, and their name attribute has been appropriately set" (PDA p. 132).

```console
$ python3 -c "
import pandas as pd
frame2 = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})
s = frame2['b']
print(type(s).__name__, s.name, s.index.tolist())
print('dot notation identical:', frame2.b.equals(frame2['b']))
"
Series b [0, 1]
True
```

The dot form is a convenience with a sharp edge: it fails for column names that are not valid identifiers (`df.total cost`), that shadow methods (`df.count` returns the *method*, not the column), or that start with a digit. Use brackets. The dot form exists because the book used it in 2012; the brackets always work.

### Rows: `loc` and `iloc`

"Rows can also be retrieved by position or name with the special iloc and loc attributes" (PDA p. 132):

```console
$ python3 -c "
import pandas as pd
f = pd.DataFrame({'year': [2000, 2001, 2002], 'state': ['Ohio', 'Ohio', 'Nevada']})
print(f.loc[1].to_dict())
print(f.iloc[2].to_dict())
"
{'year': 2001, 'state': 'Ohio'}
{'year': 2002, 'state': 'Nevada'}
```

Both returned a Series **of mixed dtype** whose `.name` is the row label. Row access is inherently the awkward direction in pandas: rows share a dtype constraint across columns, so a row of a mixed frame is `object`-typed and slow. Column access is the fast path, which is why the whole library is column-oriented and why lesson 23's reshaping exists.

Lesson 9 covers `loc` and `iloc` properly. The one thing to fix now: on a frame with a `RangeIndex`, `loc[1]` and `iloc[1]` happen to agree, so bugs hide. They diverge the moment the index is anything else.

### Assignment and realignment

"Columns can be modified by assignment. For example, the empty debt column could be assigned a scalar value or an array of values" (PDA p. 132):

```console
$ python3 -c "
import pandas as pd
frame = pd.DataFrame({'a': [1, 2, 3]})
frame['b'] = 5
frame['c'] = [10, 20, 30]
print(frame['b'].tolist(), frame['c'].tolist())
try:
    frame['d'] = [1, 2]
except ValueError as e:
    print('wrong length:', e)
"
[5, 5, 5] [10, 20, 30]
wrong length: Length of values (2) does not match length of index (3)
```

A scalar broadcasts across all rows; a list must match the length exactly. And a Series does neither — it **aligns**:

```console
$ python3 -c "
import pandas as pd
frame = pd.DataFrame({'a': [1, 2, 3]})
val = pd.Series([-1.2, -1.5, -1.7], index=['two', 'four', 'five'])
frame['debt'] = val
print(frame['debt'].tolist())
"
[nan, nan, nan]
```

> "If you assign a Series, its labels will be realigned exactly to the DataFrame's index, inserting missing values in any index values not present" (PDA p. 133)

Three rows, no label matches, so the whole column is `NaN` — and no warning in pandas 3. This is the classic "I assigned a column and got all NaN" bug, and the answer is always: check the index. `frame['debt'] = val.to_numpy()` opts out of alignment; `frame['debt'] = val.values` did the same in the book's era.

`del frame['b']` removes a column, and it is the only dictionary operation that survives into pandas with identical syntax.

### Does a column copy or view?

Here the book's claim no longer holds, and the difference is worth a section:

> "The column returned from indexing a DataFrame is a view on the underlying data, not a copy. Thus, any in-place modifications to the Series will be reflected in the DataFrame. The column can be explicitly copied with the Series's copy method." (PDA p. 134)

```console
$ python3 -c "
import pandas as pd
frame = pd.DataFrame({'pop': [1.5, 1.7, 3.6]})
col = frame['pop']
col.iloc[0] = 99.0
print('frame after mutating the extracted column:', frame['pop'].tolist())
"
frame after mutating the extracted column: [1.5, 1.7, 3.6]
```

In this environment the frame is **unchanged**. pandas 3 enables copy-on-write unconditionally: a column extracted from a frame behaves like a copy, and mutating it cannot reach back into the frame. `SettingWithCopyWarning` is gone entirely, because the ambiguity it warned about no longer exists.

This is a *good* change — the old view semantics were the source of the most infamous class of pandas bug — but it means:

- Code written for pandas 1.x that relied on `col.iloc[0] = ...` propagating now silently does nothing.
- The correct way to modify a frame is to assign to the frame: `frame.loc[0, 'pop'] = 99.0`.
- The advice "call `.copy()` to be safe" is now the default behaviour, so the book's `.copy()` recommendation reads as redundant.

Lesson 9 is where mutation is treated systematically.

## The `Index` object

> "pandas's Index objects are responsible for holding the axis labels (including a DataFrame's column names) and other metadata (like the axis name or names)." (PDA p. 136)

```console
$ python3 -c "
import pandas as pd
labels = pd.Index(['a', 'b', 'c'])
obj = pd.Series([1, 2, 3], index=labels)
print('same object kept:', obj.index is labels)
try:
    labels[1] = 'z'
except TypeError as e:
    print('immutable:', e)
print('append returns new:', labels.append(pd.Index(['d'])).tolist(), labels.tolist())
print('in:', 'b' in labels, '| is_unique:', pd.Index(['a', 'a']).is_unique)
"
same object kept: True
immutable: Index does not support mutable operations
append returns new: ['a', 'b', 'c', 'd'] ['a', 'b', 'c']
True | is_unique: False
```

"Any array or other sequence of labels you use when constructing a Series or DataFrame is internally converted to an Index" (PDA p. 136), and "an Index also behaves like a fixed-size set" (PDA p. 137). Immutability is what makes sharing safe: every Series that was built from `labels` can share the same object, because nobody can change it.

`is_unique`, `duplicated`, `union`, `intersection`, `difference` make the set behaviour explicit, and `RangeIndex` is the compact special case for `0..n-1`. Lesson 9 builds on this; the only thing to internalise now is that **the index is data, not decoration** — it is hashed, aligned and preserved, and it survives merges, sorts and arithmetic.

### Nested dicts

> "pandas will interpret the outer dictionary keys as the columns, and the inner keys as the row indices" (PDA p. 134)

```console
$ python3 -c "
import pandas as pd
populations = {'Ohio': {2000: 1.5, 2001: 1.7, 2002: 3.6}, 'Nevada': {2001: 2.4, 2002: 2.9}}
f = pd.DataFrame(populations)
print(f.to_string())
print(f.index.tolist(), f.columns.tolist())
"
      Ohio  Nevada
2000   1.5     NaN
2001   1.7     2.4
2002   3.6     2.9
[2000, 2001, 2002] ['Ohio', 'Nevada']
```

The union of the inner keys becomes the index, and the gaps become `NaN` — the same alignment rule as the Series example, applied on both axes at once. This is how a JSON-per-entity dump becomes a frame.

### `to_numpy` chooses a dtype for you

> "If the DataFrame's columns are different data types, the data type of the returned array will be chosen to accommodate all of the columns" (PDA p. 136)

```console
$ python3 -c "
import pandas as pd
f = pd.DataFrame({'year': [2000, 2001], 'state': ['Ohio', 'Nevada'], 'pop': [1.5, 2.4]})
print(f.to_numpy(), f.to_numpy().dtype)
print(f['pop'].to_numpy(), f['pop'].to_numpy().dtype)
"
[[2000 'Ohio' 1.5] [2001 'Nevada' 2.4]] object
[1.5 2.4] float64
```

Converting the whole mixed frame forces `object`; converting one numeric column gives a real `float64` array. That is the practical answer to "why is my array full of Python objects": you converted a mixed frame instead of the columns you needed.

## Limits and failure modes

- **Alignment is silent.** `s1 + s2`, assigning a Series, and `concat` all align on labels and insert `NaN` without warning.
- **`NaN` forces floats.** An `int64` column with one missing value becomes `float64`, and large integers lose precision past `2**53` (lesson 11's nullable dtypes fix this).
- **Dot access collides with methods** and breaks on spaces; use brackets.
- **Rows are slow.** A row of a mixed frame is an `object` Series.
- **Copy-on-write is always on here.** The book's view semantics (PDA p. 134) no longer apply; mutate through the frame, not through an extracted column.
- **`debt`-style all-NaN columns get `object` dtype**, which is not the same as a nullable float.
- **`in` tests the index**, not the values; `value in series` is a very common misreading.
- **The book's `object` string dtype prints as `StringDtype`** in pandas 3, so any `.dtype == object` check from the book's era is now False for string columns.
- **No notebook** is shown: Jupyter is not installed in this environment, so `head()`/`tail()` output is rendered as text rather than as the book's Figure 5-1 Jupyter screenshot.

## Connections

- **Lesson 5**'s ndarray is `.values`; **lesson 8** is what labels add.
- **Lesson 9** makes selection exact: `loc` versus `iloc`, and the copy question again.
- **Lesson 10** is `describe`, `value_counts` and `corr` — the first things to run on a new frame.
- **Lesson 11** picks up the dtype line above; **lesson 12** picks up `NaN`.
- **Lesson 14** constructs frames from files, which is how this happens in real work.
- **Lesson 23**'s reshaping is what replaces row-wise thinking.
- **Lesson 30** stores these objects in files designed for them.

## Check yourself

1. What are the three layers of a Series, and which attribute holds each?
2. What does `in` test on a Series — index or values?
3. Why does `obj3 + obj4` contain `NaN` in two rows?
4. What happens when you assign a Series to a column whose index does not match?
5. Why did `debt` come out as `object` rather than `float64`?
6. Does mutating a column extracted from a DataFrame change the frame in pandas 3? What did the book say?
7. Why is `df.column` riskier than `df["column"]`?
8. Why can pandas share one `Index` object between many Series?
9. What dtype does `to_numpy()` return for a mixed frame, and why?

### Answers

1. Labels (`.index`, an `Index`), values (`.values`/`.array`/`.to_numpy()`, an array), and dtype (`.dtype`, the dtype of those values).
2. The index — `"b" in obj2` asks whether `b` is a label, not whether `7` is a value.
3. Alignment takes the union of the two indexes; `California` exists only in one and `Utah` only in the other, so each contributes a `NaN`.
4. The Series is realigned to the frame's index by label; non-matching rows become `NaN`, silently.
5. It contains no data at all, so pandas cannot infer a type and leaves it as `object` — which is *not* a nullable float.
6. No. pandas 3 is copy-on-write by default, so the extracted column is effectively a copy; the book (pandas 1.4) said it was a view and that mutations propagated.
7. A column name can shadow a method (`df.count`), contain spaces, or start with a digit; brackets always address the column.
8. Because an `Index` is immutable — nobody can mutate the shared object, so sharing is safe and cheap.
9. `object`, because no single numeric dtype can hold strings and numbers and floats at once.

## Exercises

1. Build a Series from a list and from a dict, print `.index`, `.values`, `.dtype`, and explain the difference in index origin.
2. Create two Series with overlapping-but-shifted indexes and add them; explain every `NaN` in the result by name.
3. Set `.name` on a Series and on its index, then put it into a DataFrame and show where the names appear.
4. Construct a DataFrame from a dict of lists, reorder the columns, and add a column that does not exist in the data. What is its dtype?
5. Assign a scalar, a list of the wrong length, and a misaligned Series to a column; record the three outcomes.
6. Extract a column, mutate it, and prove whether the frame changed. Then do the same with `frame.loc[...]` and compare.
7. Build a frame from a nested dict of dicts and identify the index and columns.
8. Call `.to_numpy()` on a mixed frame and on a single numeric column; compare dtypes.
9. Take an `Index` of three labels, try to mutate it, and try to append to it; describe both outcomes.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Series is an ordered dict | PDA p. 126 | "Another way to think about a Series is as a fixed-length, ordered dictionary, as it is a mapping of index values to data values." |
| pandas builds on NumPy idiom | PDA p. 123 | "pandas adopts significant parts of NumPy’s idiomatic style of array-based computing" |
| The import convention | PDA p. 124 | "Whenever you see pd. in code, it’s referring to pandas" |
| Index identifies data points | PDA p. 125 | "Often, you’ll want to create a Series with an index identifying each data point with a label" |
| Label selection | PDA p. 125 | "Compared with NumPy arrays, you can use labels in the index when selecting single values or a set of values" |
| Missing labels become NaN | PDA p. 127 | "since no value for “California” was found, it appears as NaN (Not a Number), which is considered in pandas to mark missing or NA values. Since “Utah” was not included in states, it is excluded from the resulting object." |
| isna/notna | PDA p. 127 | "The isna and notna functions in pandas should be used to detect missing data" |
| Alignment is a join | PDA p. 128 | "If you have experience with databases, you can think about this as being similar to a join operation." |
| Names | PDA p. 128 | "Both the Series object itself and its index have a name attribute, which integrates with other areas of pandas functionality" |
| DataFrame definition | PDA p. 129 | "A DataFrame represents a rectangular table of data and contains an ordered, named collection of columns, each of which can be a different value type (numeric, string, Boolean, etc.)." |
| Column order | PDA p. 130 | "If you specify a sequence of columns, the DataFrame’s columns will be arranged in that order" |
| Missing columns | PDA p. 131 | "If you pass a column that isn’t contained in the dictionary, it will appear with missing values in the result" |
| Two ways to get a column | PDA p. 131 | "A column in a DataFrame can be retrieved as a Series either by dictionary-like notation or by using the dot attribute notation" |
| Columns carry the index | PDA p. 132 | "Note that the returned Series have the same index as the DataFrame, and their name attribute has been appropriately set." |
| loc and iloc | PDA p. 132 | "Rows can also be retrieved by position or name with the special iloc and loc attributes" |
| Assignment | PDA p. 132 | "Columns can be modified by assignment. For example, the empty debt column could be assigned a scalar value or an array of values" |
| Series assignment realigns | PDA p. 133 | "When you are assigning lists or arrays to a column, the value’s length must match the length of the DataFrame. If you assign a Series, its labels will be realigned exactly to the DataFrame’s index, inserting missing values in any index values not present" |
| Column was a view (book) | PDA p. 134 | "The column returned from indexing a DataFrame is a view on the underlying data, not a copy. Thus, any in-place modifications to the Series will be reflected in the DataFrame. The column can be explicitly copied with the Series’s copy method." |
| Nested dicts | PDA p. 134 | "pandas will interpret the outer dictionary keys as the columns, and the inner keys as the row indices" |
| to_numpy promotion | PDA p. 136 | "If the DataFrame’s columns are different data types, the data type of the returned array will be chosen to accommodate all of the columns" |
| Index holds the labels | PDA p. 136 | "pandas’s Index objects are responsible for holding the axis labels (including a DataFrame’s column names) and other metadata (like the axis name or names)." |
| Labels become an Index | PDA p. 136 | "Any array or other sequence of labels you use when constructing a Series or DataFrame is internally converted to an Index" |
| Why immutability matters | PDA p. 136 | "Immutability makes it safer to share Index objects among data structures" |
| Index is set-like | PDA p. 137 | "an Index also behaves like a fixed-size set" |
