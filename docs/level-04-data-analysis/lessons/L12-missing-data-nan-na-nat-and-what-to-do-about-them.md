# Missing data: `NaN`, `NA`, `NaT`, and what to do about them

Missing data is not a dtype detail, it is a claim about the world. A blank cell can mean *we did not measure it*, *we measured it and the instrument failed*, *it does not apply*, or *someone deleted it*. pandas gives you one sentinel and no opinion, which is why every cleaning decision in this lesson is a decision about meaning rather than syntax.

The book sets out the problem and the vocabulary:

> "We call this a sentinel value: when present, it indicates a missing (or null) value" (PDA p. 204)

> "In pandas, we've adopted a convention used in the R programming language by referring to missing data as NA, which stands for not available. In statistics applications, NA data may either be data that does not exist or that exists but was not observed (through problems with data collection, for example)." (PDA p. 204)

And the design goal: "The pandas project has attempted to make working with missing data consistent across data types. Functions like pandas.isna abstract away many of the annoying details." (PDA p. 205)

## Four sentinels, one test

In pandas 3 there are four objects that mean "missing", and they are not interchangeable:

| Sentinel | Type | Lives in |
| --- | --- | --- |
| `np.nan` | a float | `float64` columns, NumPy arrays |
| `None` | a Python object | `object` columns, and converted on construction |
| `pd.NA` | pandas' own | nullable extension types (`Int64`, `boolean`, `string`) |
| `pd.NaT` | "not a time" | `datetime64` and timedelta columns |

```console
$ python3 -c "
import pandas as pd, numpy as np
print([pd.isna(x) for x in (np.nan, None, pd.NA, pd.NaT, 0, '', 'NA')])
"
[True, True, True, True, False, False, False]
```

`pd.isna` is the only test you should use. It is `True` for all four sentinels, and — crucially — `False` for `0`, `""` and the string `"NA"`. That last one matters: a CSV with the literal text `NA` in a numeric column will be parsed as missing *if* you tell `read_csv` to treat it that way (lesson 15), and as the string `"NA"` if you do not.

The failure modes of the wrong tests:

```console
$ python3 -c "
import numpy as np, pandas as pd
print('np.nan == np.nan ->', np.nan == np.nan)
print('np.nan is pd.NA ->', np.nan is pd.NA)
s = pd.Series([1.0, np.nan])
print('(s == s).tolist() ->', (s == s).tolist())
print('s.isna().tolist() ->', s.isna().tolist())
"
np.nan == np.nan -> False
np.nan is pd.NA -> False
(s == s).tolist() -> [True, False]
s.isna().tolist() -> [False, True]
```

`NaN != NaN` is IEEE 754 behaviour, not a pandas bug, and it means **any equality-based dedup, join or filter silently mishandles missing values**. `s == s` being false at position 1 is the smallest possible demonstration of that.

## `isna`, `notna`, and counting the damage

The table of methods the book gives (PDA p. 205, Table 7-1) is short: `dropna`, `fillna`, `isna`, `notna`. Everything else is a decision about which of those to call.

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([1.2, -3.5, np.nan, 0])
print('isna:', s.isna().tolist(), '| notna:', s.notna().tolist())
print('sum:', s.sum(), '| mean:', round(float(s.mean()), 6))
print('numpy sum:', np.sum(s.to_numpy()))
"
isna: [False, False, True, False] | notna: [True, True, False, True]
sum: -2.3 | mean: -0.766667
numpy sum: nan
```

pandas skipped the missing value, NumPy did not, and both are "correct". The practical consequence: **your first three lines on any new frame should be `shape`, `isna().sum()` and `dtypes`.** That tuple tells you how much data you have, how much is missing in each column, and what the columns claim to be.

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'x': [1.0, np.nan, 3.0], 'y': ['a', None, 'c']})
print(df.isna().to_string())
print(df.isna().sum().to_dict())
"
       x      y
0  False  False
1   True   True
2  False  False
{'x': 1, 'y': 1}
```

`isna().sum()` gives a per-column count, and `df.isna().mean()` gives the fraction — the number you compare against a threshold. "Drop columns with more than 30% missing" is one line: `df.loc[:, df.isna().mean() < 0.3]`.

## Dropping

> "dropna by default drops any row containing a missing value" (PDA p. 206)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame([[1., 6.5, 3.], [1., np.nan, np.nan], [np.nan, np.nan, np.nan], [np.nan, 6.5, 3.]])
print(data.dropna().to_string())
print(data.dropna(how='all').to_string())
"
     0    1    2
0  1.0  6.5  3.0
     0    1    2
0  1.0  6.5  3.0
1  1.0  NaN  NaN
3  NaN  6.5  3.0
```

"Passing how="all" will drop only rows that are all NA" (PDA p. 206) — and note what a difference that makes: `dropna()` kept **one** row out of four, `dropna(how="all")` kept three. On a real dataset the first call can delete most of your data without saying so. That is why `dropna()` should always be followed by a `shape` check, and why the filter should be written as an explicit mask when the reason matters.

`axis="columns"` drops columns instead of rows, and on the frame above it returns an empty frame — every column has at least one missing value. That is the correct answer and a useful warning.

> "You can indicate this with the thresh argument" (PDA p. 207)

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame(np.arange(21.).reshape(7, 3))
df.iloc[:4, 1] = np.nan
df.iloc[:2, 2] = np.nan
print(df.dropna(thresh=2).index.tolist())
print(df.dropna().index.tolist())
"
[2, 3, 4, 5, 6]
[4, 5, 6]
```

`thresh=2` means "keep rows with at least two non-missing values", which kept five rows; plain `dropna()` kept three. Thresholds are the honest version of dropping: you declare how much missingness you will tolerate, rather than discovering it in a `shape` afterwards.

"Keep in mind that these functions return new objects by default" (PDA p. 206) — `dropna` does not modify in place unless you pass `inplace=True`, which this level avoids.

## Filling

`fillna` takes a scalar, a dict (per column) or a Series (aligned!), and it has an interpolation mode.

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame(np.arange(21.).reshape(7, 3))
df.iloc[:4, 1] = np.nan
df.iloc[:2, 2] = np.nan
print(df.fillna({1: 0.5, 2: 0}).iloc[:3].to_string())
"
     0    1    2
0  0.0  0.5  0.0
1  3.0  0.5  0.0
2  6.0  0.5  8.0
```

"Calling fillna with a dictionary, you can use a different fill value for each column" (PDA p. 208). Per-column fills are the minimum viable imputation: a count column fills with 0, a price column with its median, a category column with "unknown".

`ffill` and `bfill` carry values along an axis:

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'a': [1.0, np.nan, np.nan, 4.0], 'b': [np.nan, 2.0, np.nan, 5.0]})
print(df.ffill().to_string())
print(df.ffill(limit=1).to_string())
"
     a    b
0  1.0  NaN
1  1.0  2.0
2  1.0  2.0
3  4.0  5.0
     a    b
0  1.0  NaN
1  1.0  2.0
2  NaN  2.0
3  4.0  5.0
```

"The same interpolation methods available for reindexing (see Table 5-3) can be used with fillna" (PDA p. 208), and Table 7-2 lists the arguments: `value`, `method`, `axis`, `limit`, `inplace` (PDA p. 209).

**Divergence:** the book's spelling is `df.fillna(method="ffill")`, which in pandas 3 raises `TypeError: NDFrame.fillna() got an unexpected keyword argument 'method'`. The method was deprecated through 2.x and removed; use `df.ffill()` and `df.bfill()` (or `df.interpolate(method=...)`). Old code with `fillna(method=...)` now fails loudly, which is the good kind of breakage.

### Imputation by statistic

> "With fillna you can do lots of other things such as simple data imputation using the median or mean statistics" (PDA p. 209)

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([1., np.nan, 3.5, np.nan, 7])
print(s.fillna(s.mean()).round(3).tolist())
print(s.interpolate().tolist())
"
[1.0, 3.833, 3.5, 3.833, 7.0]
[1.0, 2.25, 3.5, 5.25, 7.0]
```

Mean imputation gives both holes the same value (3.833); linear interpolation gives them the values implied by their neighbours (2.25 and 5.25). Interpolation is *better* when the data is a time series sampled evenly and the gaps are short; it is *wrong* when the gaps are long, because it invents a straight line that nothing in the data supports.

Three things to say out loud before any imputation:

1. **Imputing mean or median shrinks variance.** You are adding values that are, by construction, average — so every downstream standard deviation, correlation and p-value is biased toward "no effect".
2. **Imputing must be done inside the resampling split.** Computing the mean on the full dataset and then cross-validating leaks the test set into the training set. Lesson 35's pipeline is where that fix lives.
3. **Imputation needs a flag.** Add `was_missing` before you fill, or you will never be able to tell imputed rows from observed ones — and the flag is often more predictive than the imputed value.

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'x': [1.0, None, 3.0]})
df['x_was_missing'] = df['x'].isna()
df['x'] = df['x'].fillna(df['x'].median())
print(df.to_dict('list'))
"
{'x': [1.0, 2.0, 3.0], 'x_was_missing': [False, True, False]}
```

## Nullable types and the missing value that is not a float

Lesson 11 introduced `pd.NA`. Here is what it buys you at the aggregation level:

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([1, 2, np.nan, 4], dtype='Int64')
print('mean:', s.mean())
print('median fill:', s.fillna(s.median()).tolist(), s.fillna(s.median()).dtype)
b = pd.Series([True, None, False], dtype='boolean')
print('sum:', b.sum(), '| isna:', b.isna().tolist())
"
mean: 2.3333333333333335
median fill: [1, 2, 2, 4] Int64
boolean sum: 1 | isna: [False, True, False]
```

The integer column stayed an integer after filling, and `sum()` on a nullable boolean counts the `True`s while ignoring the `NA`. With the legacy dtypes, the same fill would have produced a float column and `sum` would have counted `True` as 1 and `NA` as 0 — the same number, arrived at by a wrong route.

`pd.NA` has one behaviour to internalise: it **propagates through comparisons** rather than resolving to `False`.

```console
$ python3 -c "
import pandas as pd
i = pd.Series([1, 2, None], dtype='Int64')
print((i > 1).tolist(), (i > 1).dtype)
try:
    bool(pd.NA)
except TypeError as e:
    print('bool(pd.NA):', e)
"
[False, True, <NA>] boolean
bool(pd.NA): boolean value of NA is ambiguous
```

This is SQL's three-valued logic, and it is a feature: "we do not know whether it is greater than 1" is different from "no". But it means a mask with `<NA>` in it cannot be used blindly — `df.loc[mask]` with `NA` in the mask raises or drops rows depending on the operation, and `mask.sum()` skips them. Be explicit: `mask = (i > 1).fillna(False)`.

## `NaT`: missing time

Timestamps get their own sentinel because `NaN` is not a datetime:

```console
$ python3 -c "
import pandas as pd
d = pd.Series(pd.to_datetime(['2020-01-01', None, '2020-01-03']))
print(d.tolist())
print(d.dtype)
print((d + pd.Timedelta(days=1)).tolist())
"
[Timestamp('2020-01-01 00:00:00'), NaT, Timestamp('2020-01-03 00:00:00')]
datetime64[us]
[Timestamp('2020-01-02 00:00:00'), NaT, Timestamp('2020-01-04 00:00:00')]
```

`NaT` behaves like `NaN` in arithmetic — it propagates — and `pd.isna` catches it. Note the dtype: `datetime64[us]` (microseconds), where older pandas would say `datetime64[ns]`. The unit is inferred from the data and is a real difference when you compare across versions; lesson 19 treats it properly.

`ffill` on a date column carries the last known timestamp forward, which is exactly right for "state changed" logs and exactly wrong for "measurement taken" logs. And `fillna(pd.Timestamp(...))` allows a specific placeholder — the same imputation-is-a-claim warning applies.

## Duplicates, the sibling problem

Missing data and duplicate rows arrive together, and the same two methods handle the second:

> "The DataFrame method duplicated returns a Boolean Series indicating whether each row is a duplicate (its column values are exactly equal to those in an earlier row) or not" (PDA p. 210)

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'k1': ['one', 'two', 'one', 'two'], 'k2': [1, 1, 1, 1]})
print(df.duplicated().tolist())
print(df.drop_duplicates().to_string())
print(df.drop_duplicates(keep='last').index.tolist())
"
[False, False, True, True]
    k1  k2
0  one   1
1  two   1
[2, 3]
```

"duplicated and drop_duplicates by default keep the first observed value combination" (PDA p. 211), so the four-row frame above collapses to rows 0 and 1 — and with `keep="last"` it collapses to rows 2 and 3 instead, which are the same two *values* at different positions. "Passing keep="last" will return the last one". The subtlety that bites in practice: `duplicated` treats two `NaN`s in the same column as **not** equal in some versions and equal in others, and it does not treat `NaN` and `0` as the same at all. Deduplicating a frame with missing keys can therefore keep rows you consider identical — check `df.duplicated(subset=[...])` on the columns that actually identify a record, and decide about `NaN` explicitly.

## Limits and failure modes

- **`NaN != NaN`**, so equality-based dedup, joins and filters silently mishandle missing values.
- **Never test `x is np.nan` or `x == np.nan`.** Use `pd.isna(x)`.
- **`dropna()` with no arguments deletes any row with any missing value.** Always print the shape before and after.
- **`fillna(method=...)` is gone** in pandas 3 — use `.ffill()` / `.bfill()`.
- **Mean/median imputation shrinks variance** and biases downstream statistics; interpolation invents trends across long gaps.
- **Imputation leaks** if fitted before a train/test split.
- **`pd.NA` propagates through comparisons** and `bool(pd.NA)` raises; fill the mask with `False` when you need a two-valued result.
- **`dropna` and `fillna` return new objects** unless `inplace=True`.
- **`isna().sum()` is per column; `isna().mean()` is the fraction** — the second is what thresholds use.
- **`NaT` is not `NaN`** and the datetime unit (`us` versus `ns`) differs from the book's era.
- **Dropping is a decision, and pandas will not record it for you.** If a report says "n = 812" you owe the reader the count you started with.

## Connections

- **Lesson 11**'s nullable dtypes are what make `pd.NA` possible.
- **Lesson 10**'s `count` versus `len` is the first symptom of everything here.
- **Lesson 13**'s cleaning workflow is `isna` + `dropna`/`fillna` + flags, applied in order.
- **Lesson 15**'s `na_values`, `keep_default_na` and `na_filter` control which strings become missing at load time.
- **Lesson 19** handles `NaT` properly; **lesson 20** time zones.
- **Lesson 22** is joins, where missing keys quietly change row counts.
- **Lesson 24**'s `groupby` has its own `dropna` argument for group keys.
- **Lesson 35**'s pipelines prevent imputation leakage.

## Check yourself

1. Name the four sentinels and the one function that detects all of them.
2. Why is `s == s` not all `True` when `s` has a `NaN`?
3. What is the difference between `dropna()` and `dropna(how="all")` on a 4-row frame with one complete row?
4. What does `thresh=2` mean?
5. Why is mean imputation a statistical decision and not a formatting one?
6. How do `ffill` and `interpolate` differ on a gap of two values?
7. What does `bool(pd.NA)` do, and why?
8. Which method is gone from `fillna` in pandas 3, and what replaces it?
9. Why should you add a `was_missing` column before filling?

### Answers

1. `np.nan`, `None`, `pd.NA`, `pd.NaT`; `pd.isna` returns `True` for all four.
2. Because `NaN == NaN` is `False` by IEEE 754; equality cannot see missing values.
3. `dropna()` keeps only rows with **no** missing values; `how="all"` keeps every row that is not entirely missing.
4. Keep rows with at least two non-missing values.
5. Because imputed values are average by construction, so they reduce variance and bias every subsequent statistic toward "no effect".
6. `ffill` repeats the last observed value through the gap; `interpolate` draws a line between the surrounding values.
7. It raises `TypeError: boolean value of NA is ambiguous`, because "unknown" has no truth value.
8. `method` (e.g. `fillna(method="ffill")`); `.ffill()` and `.bfill()` replace it.
9. So that imputed rows remain distinguishable from observed ones — and the flag itself is often predictive.

## Exercises

1. Build a Series with `np.nan`, `None` and `pd.NA` in it and show that `pd.isna` catches all three.
2. Show `np.nan == np.nan`, `np.nan is pd.NA`, and `(s == s)` for a two-element Series with one missing value.
3. Construct a 4×3 frame with a complete row, a partially missing row and an all-missing row; run `dropna()`, `how="all"`, `axis="columns"` and `thresh=2`.
4. Fill a frame with a scalar, a dict and an aligned Series, and explain the difference.
5. Use `ffill(limit=1)` and `bfill()` on the same frame and compare.
6. Compare mean imputation, median imputation and linear interpolation on a short series with two gaps.
7. Build a nullable `Int64` column with a hole and show that filling keeps it integral.
8. Make a boolean mask from a nullable comparison, show the `<NA>`, and fix it with `.fillna(False)`.
9. Create a datetime column with a missing value, add a timedelta, and confirm `NaT` propagates.
10. Take a frame with duplicate rows including a missing key, and show what `duplicated()` and `drop_duplicates()` do.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Sentinel value | PDA p. 204 | "We call this a sentinel value: when present, it indicates a missing (or null) value" |
| Why "NA" | PDA p. 204 | "In pandas, we’ve adopted a convention used in the R programming language by referring to missing data as NA, which stands for not available. In statistics applications, NA data may either be data that does not exist or that exists but was not observed (through problems with data collection, for example)." |
| Consistency goal | PDA p. 205 | "The pandas project has attempted to make working with missing data consistent across data types. Functions like pandas.isna abstract away many of the annoying details." |
| The four methods | PDA p. 205 | "Table 7-1. NA handling object methods" |
| dropna default | PDA p. 206 | "dropna by default drops any row containing a missing value" |
| how="all" | PDA p. 206 | "Passing how="all" will drop only rows that are all NA" |
| New objects | PDA p. 206 | "Keep in mind that these functions return new objects by default" |
| thresh | PDA p. 207 | "You can indicate this with the thresh argument" |
| fillna per column | PDA p. 208 | "Calling fillna with a dictionary, you can use a different fill value for each column" |
| Interpolation methods | PDA p. 208 | "The same interpolation methods available for reindexing (see Table 5-3) can be used with fillna" |
| Imputation | PDA p. 209 | "With fillna you can do lots of other things such as simple data imputation using the median or mean statistics" |
| Table 7-2 | PDA p. 209 | "Table 7-2. fillna function arguments" |
| duplicated | PDA p. 210 | "The DataFrame method duplicated returns a Boolean Series indicating whether each row is a duplicate (its column values are exactly equal to those in an earlier row) or not" |
| keep first | PDA p. 211 | "duplicated and drop_duplicates by default keep the first observed value combination" |
| keep="last" | PDA p. 211 | "Passing keep="last" will return the last one" |
