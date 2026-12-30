# Categorical data

A categorical column is a promise about a column's values: *these are the only ones there are*. pandas stores that promise as an integer code per row plus a table of the allowed values, which is what makes it small, fast to group, and — the part tutorials skip — able to fail loudly when a value outside the domain appears.

The book's framing starts from the repetition in real data:

> "Frequently, a column in a table may contain repeated instances of a smaller set of distinct values." (PDA p. 236)

```console
$ python3 -c "
import pandas as pd
values = pd.Series(['apple', 'orange', 'apple', 'apple'] * 2)
print('unique:', pd.unique(values).tolist())
print(values.value_counts().to_string())
"
unique: ['apple', 'orange']
apple     6
orange    2
```

"Many data systems (for data warehousing, statistical computing, or other uses) have developed specialized approaches for representing data with repeated values for more efficient storage and computation." (PDA p. 236) This is one of them: dictionary encoding.

## The representation

The idea is the one lesson 3 met in the shape of `setdefault` grouping, and lesson 8 met as a dict:

```console
$ python3 -c "
import pandas as pd
c = pd.Categorical(['apple', 'orange', 'apple', 'apple'])
print('values:', c.tolist())
print('categories:', c.categories.tolist())
print('codes:', c.codes.tolist())
"
values: ['apple', 'orange', 'apple', 'apple']
categories: ['apple', 'orange']
codes: [0, 1, 0, 0]
```

> "This representation as integers is called the categorical or dictionary-encoded representation. The array of distinct values can be called the categories, dictionary, or levels of the data. In this book we will use the terms categorical and categories. The integer values that reference the categories are called the category codes or simply codes." (PDA p. 237)

So a categorical is three things: a `categories` index (the dictionary), an integer `codes` array (one per row), and an `ordered` flag. Everything else is arithmetic on the codes.

The book shows the round trip through the dictionary:

```console
$ python3 -c "
import pandas as pd
dim = pd.Series(['apple', 'orange'])
values = pd.Series(['apple', 'orange', 'apple', 'apple'])
codes = dim.take([0, 1, 0, 0])
print('take restores the values:', codes.tolist())
"
take restores the values: ['apple', 'orange', 'apple', 'apple']
```

"We can use the take method to restore the original Series of strings" (PDA p. 237). `take` is positional selection, the same operation `iloc` performs on rows but at the array level — and it is the exact inverse of `codes`.

### Why bother

> "The categorical representation can yield significant performance improvements when you are doing" (PDA p. 237) … group operations, and it also shrinks memory. The book's measurement on ten million labels:

> "labels.memory_usage(deep=True)" gives 600000128 bytes, and "categories.memory_usage(deep=True)" gives 10000540 (PDA p. 242)

Sixty times smaller. Interestingly, the book then says the conversion itself is a one-time cost: `%time labels.astype('category')` took 577 ms for ten million rows. Both numbers are from 2021 hardware; the *ratio* is what travels, and lesson 11 measured 2,878 → 422 bytes on 244 rows of the tips data.

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
cat = tips.assign(day=tips['day'].astype('category'))
print('as str:', tips['day'].memory_usage(deep=True))
print('as category:', cat['day'].memory_usage(deep=True))
print(cat['day'].dtype)
"
as str: 2878
as category: 422
category
```

### The accessor

"The special accessor attribute cat provides access to categorical methods" (PDA p. 243) — the same pattern as lesson 11's `.str`:

| Accessor | Gives you |
| --- | --- |
| `.cat.codes` | the integer codes (`int8`, or `-1` for missing) |
| `.cat.categories` | the allowed values, as an `Index` |
| `.cat.ordered` | `True` if the categories declare an order |
| `.cat.rename_categories(...)` | relabel |
| `.cat.add_categories(...)` / `.remove_categories(...)` | widen / narrow the domain |
| `.cat.set_categories(...)` | replace the domain wholesale |
| `.cat.remove_unused_categories()` | trim to what is observed |
| `.cat.as_ordered()` / `.as_unordered()` | turn the order on or off |

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['a', 'b', 'a', None], dtype='category')
print('codes (note the -1):', s.cat.codes.tolist())
print('isna:', s.isna().tolist())
print('renamed:', s.cat.rename_categories({'a': 'A', 'b': 'B'}).tolist())
"
codes (note the -1): [0, 1, 0, -1]
isna: [False, False, False, True]
renamed: ['A', 'B', 'A', nan]
```

**`-1` means missing.** A missing categorical value has no code, so `codes` uses `-1` as the sentinel — a fact that contradicts the fact that `-1` is a perfectly good integer in other contexts. Never compare `codes` to `-1` as if it were data; use `isna()`.

## Building one

Three constructors, and they are not equivalent:

```console
$ python3 -c "
import pandas as pd
a = pd.Categorical(['foo', 'bar', 'foo'], categories=['foo', 'bar', 'baz'])
print('explicit categories:', a.categories.tolist(), a.codes.tolist())
b = pd.Categorical.from_codes([0, 1, 2], ['foo', 'bar', 'baz'], ordered=True)
print('from_codes ordered:', b.tolist(), b.ordered)
c = pd.Series(['foo', 'bar'], dtype='category')
print('astype default sorts:', c.cat.categories.tolist())
"
explicit categories: ['foo', 'bar', 'baz'] [0, 1, 0]
from_codes ordered: ['foo', 'bar', 'baz'] True
astype default sorts: ['bar', 'foo']
```

That last line is a real trap: when you do not name the categories, pandas takes them from the observed values and **sorts them** — so the codes depend on the data, not on the order you wrote. Two files with the same values in a different order get different codes. If codes matter (and they do whenever you store them, join on them, or feed them to a model), construct the `CategoricalDtype` explicitly:

```console
$ python3 -c "
import pandas as pd
dtype = pd.CategoricalDtype(['low', 'med', 'high'], ordered=True)
s = pd.Series(['med', 'low', 'high'], dtype=dtype)
print(s.tolist(), s.cat.ordered)
print(s.min(), s.max())
"
['med', 'low', 'high'] True
low high
```

`min()`/`max()` only mean something on an **ordered** categorical, and they use the declared order, not alphabetical order — `low` < `med` < `high` even though `'high' < 'low'` lexicographically.

### The domain is enforced

This is the feature that makes categoricals more than a memory trick. The cookbook puts it as a definition:

> "The main point of the categorical data type is to define an acceptable set of domain values that your pd.Series can contain." (PCB p. 56)

> "the values used at the time you construct your categorical pd.Series define the set of acceptable domain values that can be used" (PCB p. 57)

```console
$ python3 -c "
import pandas as pd
ser = pd.Series(['foo', 'bar', 'foo'], dtype=pd.CategoricalDtype())
try:
    ser.iloc[2] = 'qux'
except TypeError as e:
    print('TypeError:', e)
"
TypeError: Cannot setitem on a Categorical with a new category (qux), set the categories first
```

A typo in a categorical column raises instead of creating a new category. That is the strongest argument for the dtype in a data-cleaning pipeline: `'Londn'` cannot sneak into a column of `'London'`, `'Paris'`, `'Berlin'`.

The cookbook also documents the ugly part — missing values:

> "unfortunately, there is a rather large gap in the pandas API that prevents missing values from propagating with categorical types" (PCB p. 59)

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['foo', 'bar', pd.NA], dtype=pd.CategoricalDtype())
print(s.tolist())
print('categories:', s.cat.categories.tolist())
"
['foo', 'bar', nan]
categories: ['bar', 'foo']
```

You supplied `pd.NA` and got `nan` back, and the categories are sorted. The cookbook's warning is worth repeating verbatim: "This can lead to very surprising behavior, even if you think you are properly using the pd.NA sentinel" (PCB p. 59). Categorical columns are the one place in pandas where lesson 11's nullable discipline breaks down.

## Binning into categories: `cut` and `qcut`

The most common way a categorical is born in an analysis is discretisation — turning a continuous column into intervals.

`cut` uses **edges you choose**; `qcut` uses **equal-sized groups**:

```console
$ python3 -c "
import pandas as pd, numpy as np
draws = np.random.default_rng(12345).standard_normal(1000)
print(pd.Series(pd.cut(draws, [-4, -1, 0, 1, 4])).value_counts().sort_index().to_dict())
print('qcut quartiles:', [round(float(i.right), 3) for i in pd.qcut(draws, 4).categories])
"
{Interval(-4, -1, closed='right'): 164, Interval(-1, 0, closed='right'): 332, Interval(0, 1, closed='right'): 343, Interval(1, 4, closed='right'): 161}
qcut quartiles: [-0.675, 0.013, 0.687, 3.211]
```

`cut` gave four unequal bins (332 and 343 in the middle, 161 and 164 in the tails) because a normal distribution is dense in the middle. `qcut` gave four bins of **250 each** by finding the quantile edges — which is why its edges are not round numbers.

"While useful, the exact sample quartiles may be less useful for producing a report than quartile names. We can achieve this with the labels argument to qcut" (PDA p. 241):

```console
$ python3 -c "
import pandas as pd, numpy as np
draws = np.random.default_rng(12345).standard_normal(1000)
bins = pd.qcut(draws, 4, labels=['Q1', 'Q2', 'Q3', 'Q4'])
print('categories:', bins.categories.tolist())
print('codes[:10]:', bins.codes[:10].tolist())
print(pd.Series(draws).groupby(bins, observed=False).agg(['count', 'mean']).round(3).to_string())
"
categories: ['Q1', 'Q2', 'Q3', 'Q4']
codes[:10]: [0, 3, 0, 1, 1, 0, 0, 2, 2, 0]

     count   mean
Q1     250 -1.294
Q2     250 -0.304
Q3     250  0.344
Q4     250  1.288
```

The `codes[:10]` line is the book's exact output (PDA p. 241) — `[0, 3, 0, 1, 1, 0, 0, 2, 2, 0]` — reproduced because lesson 7 established that `default_rng(seed=12345)` is deterministic. The groupby then shows the point of the labels: a per-quartile summary you could put in a report, with the four means climbing monotonically as they must.

"The labeled bins categorical does not contain information about the bin edges in the data, so we can use groupby to extract some summary statistics" (PDA p. 241). That sentence is the reason to keep both: the *categorical* is for grouping and plotting, the *edges* are for the methods section of whatever you are writing.

One pandas-3 detail: `pd.qcut` on a NumPy array returns a bare `Categorical` object, not a Series — so `.cat` does not exist on it and you reach for `.categories`/`.codes` directly, or wrap it in `pd.Series(...)`. Older pandas returned a Series here, and a lot of blog code assumes it.

## Grouping and the `observed` argument

Grouping by a categorical groups by **code**, which is why it is fast:

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['a', 'b', 'a'], dtype='category')
print(s.groupby(s, observed=True).size().to_dict())
w = s.cat.add_categories(['z'])
print(w.groupby(w, observed=False).size().to_dict())
"
{'a': 2, 'b': 1}
{'a': 2, 'b': 1, 'z': 0}
```

The unused category `z` appears with a count of zero when `observed=False`. That behaviour is the whole reason `observed` exists:

- **`observed=False`** (the historical default) reports every category, including those with no rows — good for reports that must show a stable set of rows, and the source of "my groupby has 40 groups and 30 of them are empty".
- **`observed=True`** skips unused categories — faster, and what you usually want in pandas 3, where the default has flipped to `observed=True` for groupby.

Lesson 24 treats grouped aggregation properly; the point here is that the dtype changes the *set of groups*, not just the storage.

## Dummy variables

`get_dummies` turns a categorical into indicator columns — the representation most statistical models want:

```console
$ python3 -c "
import pandas as pd
print(pd.get_dummies(pd.Series(['a', 'b', 'a'], name='k')).to_string())
print('dtype:', pd.get_dummies(pd.Series(['a', 'b'])).dtypes.unique().tolist())
"
       a      b
0   True  False
1  False   True
2   True  False
dtype: [dtype('bool')]
```

Note the dtype: **`bool`**, where the book's pandas produced `uint8` zeros and ones. That matters when you hand the matrix to a model or to `to_numpy()` — a boolean array is fine for most, but any code expecting 0/1 integers needs `.astype(int)`.

The book's warning about scale is worth keeping: "For much larger data, this method of constructing indicator variables with multiple membership is not especially speedy." (PDA p. 223) `get_dummies` on a column with 20,000 distinct categories creates 20,000 columns; a categorical *code* column plus a model that understands categories (or target encoding) is the alternative.

## Limits and failure modes

- **The domain is a commitment.** Adding a value that is not a category raises; use `.cat.add_categories` or rebuild the dtype.
- **Codes are data-dependent unless you name the categories.** `astype('category')` sorts the observed values, so codes differ between datasets.
- **`-1` is the code for missing**, and it is not a valid category index.
- **Missing values degrade to `nan`** (PCB p. 59), breaking lesson 11's `pd.NA` discipline.
- **`ordered=True` is required for `min`/`max`/`sort_values` to respect a meaningful order**; unordered comparisons raise.
- **Unused categories survive filtering** and inflate `value_counts`/`groupby` until you call `remove_unused_categories()`.
- **`observed` changes the number of groups**, which changes your denominators.
- **`qcut` can fail on heavy ties** (`ValueError: Bin edges must be unique`) — fall back to `rank(method="first")` then `qcut`, or use `cut`.
- **`get_dummies` returns `bool`** in pandas 3, not `uint8`.
- **`.cat` does not exist on a bare `Categorical`** returned by `pd.qcut`/`pd.cut` on an array; wrap it in a Series.
- **No memory numbers are extrapolated**: the book's 600 MB → 10 MB is its ten-million-row measurement, ours is 2,878 → 422 bytes on 244 rows.

## Connections

- **Lesson 3**'s dict grouping and lesson 11's category dtype are the same idea at different levels.
- **Lesson 10**'s `value_counts` is where the memory/behaviour difference first shows.
- **Lesson 12**'s missing-data rules change under categoricals — one of the few places `pd.NA` does not propagate.
- **Lesson 14** is datetimes, the other "rich" dtype with its own rules.
- **Lesson 24**'s groupby and **lesson 25**'s pivot both specialise on categoricals.
- **Lesson 26**'s plotting uses the declared category order for axis ticks.
- **Lesson 34** measures the memory and speed ratios for real.

## Check yourself

1. What are the three parts of a categorical?
2. Why does `astype('category')` produce different codes for the same values in a different order?
3. What code does a missing categorical value get, and why does that matter?
4. What error do you get when assigning a value outside the domain?
5. What is the difference between `cut` and `qcut`?
6. Why do the two produce different bin counts on a normal sample?
7. What does `observed=False` do to a groupby?
8. Why might `min()` on a categorical raise?
9. What dtype does `get_dummies` return in pandas 3?
10. What is the categorical-specific gap in missing-value handling?

### Answers

1. The `categories` index, the integer `codes` array, and the `ordered` flag.
2. Because with no explicit categories pandas takes them from the observed values and sorts them; the sort order fixes the codes.
3. `-1`; it is a sentinel that is not a valid category position, so code comparisons can silently treat missing as "before everything".
4. `TypeError: Cannot setitem on a Categorical with a new category (...), set the categories first`.
5. `cut` bins by edges you pass; `qcut` bins by quantiles so each bin has (approximately) the same number of observations.
6. A normal sample is dense in the middle, so fixed-width edge bins hold far more observations there than in the tails.
7. It reports every category in the groupby result, including categories with zero rows.
8. Ordering is only defined when `ordered=True`; on an unordered categorical `min`/`max` are undefined.
9. `bool` (True/False), not the `uint8` 0/1 of earlier versions.
10. Categoricals do not reliably carry `pd.NA`; missing values degrade to `nan` and the categories get re-sorted.

## Exercises

1. Build the apple/orange Series, print `unique`, `value_counts`, then a `Categorical` and its `categories`/`codes`.
2. Round-trip a categorical through `codes` and `take` and confirm you get the original values.
3. Convert a column with `astype('category')` twice, once with unordered values, and compare `categories` ordering.
4. Construct an explicit `CategoricalDtype` with an order and show that `min`, `max` and `sorted` respect it.
5. Try assigning a new value to a categorical column and capture the `TypeError`.
6. Create a categorical with a missing value and inspect `codes`, `isna()` and the returned sentinel.
7. Bin 1,000 normal draws with `cut` at fixed edges and with `qcut` at four quantiles; compare the counts.
8. Add `labels=` to `qcut` and group the original values by the quartile labels.
9. Group by a categorical with an unused category, with `observed=True` and `observed=False`.
10. Run `get_dummies` on a small categorical and check the dtype; then `.astype(int)` and compare.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Repetition motivates the type | PDA p. 236 | "Frequently, a column in a table may contain repeated instances of a smaller set of distinct values." |
| Specialised representations | PDA p. 236 | "Many data systems (for data warehousing, statistical computing, or other uses) have developed specialized approaches for representing data with repeated values for more efficient storage and computation." |
| Dictionary encoding | PDA p. 237 | "This representation as integers is called the categorical or dictionary-encoded representation. The array of distinct values can be called the categories, dictionary, or levels of the data. In this book we will use the terms categorical and categories. The integer values that reference the categories are called the category codes or simply codes." |
| take restores values | PDA p. 237 | "We can use the take method to restore the original Series of strings" |
| Performance claim | PDA p. 237 | "The categorical representation can yield significant performance improvements when you are doing" |
| Memory measurement | PDA p. 242 | "labels.memory_usage(deep=True)" |
| Conversion cost | PDA p. 242 | "The conversion to category is not free, of course, but it is a one-time cost" |
| The cat accessor | PDA p. 243 | "The special accessor attribute cat provides access to categorical methods" |
| set_categories | PDA p. 243 | "We can use the set_categories method to change them" |
| value_counts shows empty | PDA p. 244 | "cat_s2.value_counts()" |
| Trimming categories | PDA p. 244 | "we can use the remove_unused_categories method to trim unobserved categories" |
| Table 7-7 | PDA p. 244 | "Table 7-7. Categorical methods for Series in pandas" |
| qcut labels | PDA p. 241 | "While useful, the exact sample quartiles may be less useful for producing a report than quartile names. We can achieve this with the labels argument to qcut" |
| Codes of the labelled bins | PDA p. 241 | "bins.codes[:10]" |
| Bins lose the edges | PDA p. 241 | "The labeled bins categorical does not contain information about the bin edges in the data, so we can use groupby to extract some summary statistics" |
| get_dummies slowness | PDA p. 223 | "For much larger data, this method of constructing indicator variables with multiple membership is not especially speedy." |
| Domain values | PCB p. 56 | "The main point of the categorical data type is to define an acceptable set of domain values that your pd.Series can contain." |
| Construction fixes the domain | PCB p. 57 | "the values used at the time you construct your categorical pd.Series define the set of acceptable domain values that can be used" |
| Codes and categories | PCB p. 58 | "If you inspect pd.Series.cat.codes, you will see a like-sized pd.Series, but the value foo is replaced with the number 0, and the value bar is replaced with the value 1" |
| The missing-value gap | PCB p. 59 | "unfortunately, there is a rather large gap in the pandas API that prevents missing values from propagating with categorical types" |
| Surprising behaviour | PCB p. 59 | "This can lead to very surprising behavior, even if you think you are properly using the pd.NA sentinel" |
