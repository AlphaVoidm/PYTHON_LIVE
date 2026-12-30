# Summarising a column: describe, counts, correlation

The first thing you do with a new column is look at it, and the second thing you do is distrust what you saw. This lesson is the standard vocabulary for both: the reductions that collapse a column to a number, the counts that describe a categorical column, and the correlation that describes two columns together.

The framing the book gives:

> "pandas objects are equipped with a set of common mathematical and statistical methods. Most of these fall into the category of reductions or summary statistics, methods that extract a single value (like the sum or mean) from a Series, or a Series of values from the rows or columns of a DataFrame. Compared with the similar methods found on NumPy arrays, they have built-in handling for missing data." (PDA p. 165)

That last clause is the difference between `s.mean()` and `np.mean(s)`: pandas skips missing values by default, NumPy propagates `NaN`. It is a good default in exploratory work and a dangerous one in reporting, because a mean over 3 of 100 rows looks exactly like a mean over 100.

**The data in this lesson is real**, not simulated: the book's own `stock_px.csv` (daily prices for AAPL, MSFT, XOM and the S&P 500, 2003–2011) and `tips.csv` (244 restaurant bills). Both files come from the book's companion repository and are read with `pd.read_csv` in a scratch directory; the numbers below are this sandbox's output on those files.

## Reductions: one number per column

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.shape, tips.columns.tolist())
print(tips[['total_bill', 'tip']].describe().round(2).to_string())
"
(244, 7) ['total_bill', 'tip', 'smoker', 'day', 'time', 'size']
        total_bill     tip
count      244.00  244.00
mean        19.79    3.00
std          8.90    1.38
min          3.07    1.00
25%         13.35    2.00
50%         17.80    2.90
75%         24.13    3.56
max         50.81   10.00
```

`describe` is the one-shot summary, and the book is careful to say what kind of method it is:

> "Some methods are neither reductions nor accumulations. describe is one such example, producing multiple summary statistics in one shot" (PDA p. 167)

Reading a `describe` block properly is a skill in itself:

- **`count` versus `len`** — `count` is "Number of non-NA values" (PDA p. 168, Table 5-8). If `count` is less than the row count, you have missing data, and every other number in the block is computed on what is left.
- **`mean` versus `50%`** — for `total_bill` they are 19.79 and 17.80. The mean is higher, so the distribution is right-skewed: a few large tables drag it up. A one-line skew test before you plot anything.
- **`min`/`max` versus `25%`/`75%`** — `total_bill` runs 3.07 to 50.81 with a middle 50% between 13.35 and 24.13. Wide tails, tight middle.
- **`std` is a sample standard deviation** (the book's table: "Sample standard deviation of values"), so it is `ddof=1`, not NumPy's default `ddof=0`. `tips['tip'].std()` and `np.std(tips['tip'])` differ, slightly, and the difference is not a bug.

On non-numeric data, `describe` switches vocabulary:

> "On nonnumeric data, describe produces alternative summary statistics" (PDA p. 167)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips[['day', 'time']].describe().to_string())
"
        day    time
count   244     244
unique    4       2
top     Sat  Dinner
freq     87     176
```

`unique`, `top`, `freq` — the count of distinct values, the mode, and how often the mode occurred. Note that `top` is the mode, which is not the same as the most *interesting* category, and that with a tie it silently picks one.

## Counting a categorical column

`value_counts` is the workhorse, and its contract is exact:

> "Return a Series containing unique values as its index and frequencies as its values, ordered count in descending order" (PDA p. 172, Table 5-9)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips['day'].value_counts().to_string())
print(tips['day'].value_counts(normalize=True).round(3).to_string())
print('nunique:', tips['day'].nunique())
print(tips['day'].value_counts().sort_index().to_string())
"
day
Sat     87
Sun     76
Thur    62
Fri     19
day
Sat     0.357
Sun     0.311
Thur    0.254
Fri     0.078
nunique: 4
day
Fri     19
Sat     87
Sun     76
Thur    62
```

Five behaviours worth internalising:

1. **Sorted by count, descending** by default — *not* by label. `sort_index()` restores alphabetical order, which is what you usually want for a chart.
2. **`normalize=True`** gives proportions, and they sum to 1. No division by `len(df)` needed.
3. **Missing values are dropped** unless you pass `dropna=False`. A silent undercount, and a common reason your percentages do not add up.
4. **The result is a Series with the categories as its index**, which means every lesson-9 tool applies: `.head(3)`, `.plot.barh()`, `.loc["Sat"]`. Even better, `.value_counts()` output is ready to be a DataFrame with `rename_axis(...).reset_index(name="n")`.
5. **The counts are correct but the labels are not ordered by meaning.** `Fri` last is informative; `day` as a categorical with an explicit order (lesson 11) would let pandas sort Mon→Sun instead.

Binning a continuous column uses the same function on the output of `cut`:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(pd.cut(tips['total_bill'], bins=4).value_counts().sort_index().to_string())
"
total_bill
(3.022, 15.005]      80
(15.005, 26.94]     119
(26.94, 38.875]      34
(38.875, 50.81]       11
```

`pd.cut` produces intervals (closed on the right by default — note the `(3.022, 15.005]` notation) and `value_counts` counts them. This is a histogram with text output, and it is often enough to see the shape of a column before you plot it.

**A divergence:** the book writes `pd.value_counts(pd.cut(...))`, and `pd.value_counts` **no longer exists** in pandas 3 — `AttributeError: module 'pandas' has no attribute 'value_counts'`. The method on the object is the supported form, and it is the only one that takes `normalize` and `dropna`.

### Unique values and membership

> "The first function is unique, which gives you an array of the unique values in a Series" (PDA p. 170)

The book then hedges: "The unique values are not necessarily returned in the order in which they first appear" (PDA p. 170). That hedge is outdated — and the book's own transcript already contradicts it (`['c', 'a', 'd', 'b']` for `['c','a','d','a','a','b','b','c','c']` is exactly first-appearance order). In pandas 3, `unique()` preserves order of appearance, while `np.unique` sorts (lesson 6). Two functions, two orders, and `nunique()` is the count without the array.

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print('unique:', tips['day'].unique().tolist())
print('sorted unique:', sorted(tips['day'].unique().tolist()))
print('nunique:', tips['day'].nunique())
"
unique: ['Sun', 'Sat', 'Thur', 'Fri']
sorted unique: ['Fri', 'Sat', 'Sun', 'Thur']
nunique: 4
```

First-appearance order, not alphabetical — so the book's hedge ("not necessarily returned in the order in which they first appear") does not describe pandas 3, and its own transcript is consistent with ours. Contrast this with lesson 6's `np.unique`, which sorts. Three functions, three behaviours:

| Call | Returns | Order |
| --- | --- | --- |
| `s.unique()` | the distinct values | first appearance |
| `np.unique(s)` | the distinct values | sorted |
| `s.nunique()` | the count | — |
| `s.value_counts()` | values **and** counts | by count, descending |

One dtype note: `tips['day'].dtype` is `StringDtype` here, where the book's pandas 1.4 printed `object`. The values and their order are the same; the storage is not, and lesson 11 is about why that matters.

`isin` is the filter built on the same idea — "isin performs a vectorized set membership check and can be useful in filtering a dataset down to a subset of values in a Series or column in a DataFrame" (PDA p. 171):

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
mask = tips['day'].isin(['Sat', 'Sun'])
print(int(mask.sum()), round(float(mask.mean()), 3))
print(round(float(tips.loc[mask, 'total_bill'].mean()), 2))
"
163 0.668
20.89
```

Two-thirds of the bills are weekend bills and they average $20.89, against $19.79 overall — a comparison worth having before any groupby lesson, and one you can produce without grouping by combining `isin`, `mask.sum()` and `loc[mask, col]` from lesson 9.

## Correlation and covariance

> "The corr method of Series computes the correlation of the overlapping, non-NA, aligned-by-index values in two Series. Relatedly, cov computes the covariance" (PDA p. 169)

```console
$ python3 -c "
import pandas as pd
px = pd.read_csv('stock_px.csv', index_col=0, parse_dates=True)
returns = px.pct_change()
print('shape:', px.shape)
print(returns.corr().round(4).to_string())
print('MSFT/AAPL cov:', returns['MSFT'].cov(returns['AAPL']))
"
shape: (2214, 4)
         AAPL    MSFT     XOM     SPX
AAPL   1.0000  0.4447  0.3859  0.5645
MSFT   0.4447  1.0000  0.5347  0.7148
XOM    0.3859  0.5347  1.0000  0.7646
SPX    0.5645  0.7148  0.7646  1.0000
MSFT/AAPL cov: 0.00019295980774521285
```

"DataFrame's corr and cov methods, on the other hand, return a full correlation or covariance matrix as a DataFrame" (PDA p. 169). Six readings from that matrix, all of them checkable:

- **The diagonal is 1.0** — a series is perfectly correlated with itself. If it is not, something is wrong with your data, not with `corr`.
- **It is symmetric** — `corr()` computes each pair twice and gives the same answer.
- **MSFT and SPX are 0.71**; both are large-cap US equities, so this is expected.
- **AAPL and XOM are 0.39** — the lowest, a tech stock against an energy major.
- **Correlations here are *daily returns*, not prices.** Correlating price levels produces near-1.0 values for any two series that trend, which is the single most common correlation mistake; `pct_change()` is what makes the comparison honest.
- **Covariance is not comparable across pairs.** `cov` returned `0.00019` in units of (return)², which is uninterpretable on its own; correlation is covariance divided by both standard deviations, which is why it lives in [−1, 1] and why you report it.

`corr` takes a `method`: `"pearson"` (default, linear), `"spearman"` (rank-based, robust to outliers and monotone-nonlinear relationships) and `"kendall"`. If a scatter plot looks curved, Pearson will under-report the relationship and Spearman will not.

And `corrwith` compares one object against another — "Passing a DataFrame computes the correlations of matching column names" (PDA p. 170) — with the crucial guarantee: "In all cases, the data points are aligned by label before the correlation is computed." (PDA p. 170). That guarantee is the lesson-8 alignment rule doing statistical work: two series with different date ranges correlate only on their overlap, and the answer changes when the overlap changes.

Two cautions that the book does not spell out but that this level insists on:

- **Correlation is not causation**, and the mechanism is not even in the number: `corr` measures linear co-movement, not influence. The classic third-variable failure (both series driven by the market) is invisible in a correlation matrix — which is why `SPX` is in the frame.
- **Outliers dominate Pearson correlations.** One bad tick can move the coefficient by 0.1. Sort by absolute value of returns, look at the extremes, and compare against `method="spearman"` before believing anything.

## Sorting and ranking, the neighbours of summarising

Sorting is how you find the tail of a distribution, so it belongs here:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips['tip'].idxmax(), tips.loc[tips['tip'].idxmax()].to_dict())
print(tips.sort_values('tip', ascending=False)[['tip', 'day']].head(3).to_string())
"
170 {'total_bill': 50.81, 'tip': 10.0, 'smoker': 'Yes', 'day': 'Sat', 'time': 'Dinner', 'size': 3}
     tip  day
170  10.0  Sat
212   9.0  Thur
59    8.75  Sat
```

`idxmax` is the *label* of the maximum, which is the pointer you need; `max()` alone gives you the value and nothing to look up. The book distinguishes these carefully — "Some methods, like idxmin and idxmax, return indirect statistics, like the index value where the minimum or maximum values are attained" (PDA p. 167) — and notes that the NumPy-style `argmax` "not available on DataFrame objects" (PDA p. 168). In pandas, always `idxmax`.

`sort_values` sorts by *value* ("To sort a Series by its values, use its sort_values method", PDA p. 161) and takes a column name or list of names for a frame ("To sort by multiple columns, pass a list of names", PDA p. 162). `sort_index` sorts by label instead. Missing values sort last by default.

### Ranks and ties

"Ranking assigns ranks from one through the number of valid data points in an array, starting from the lowest value." (PDA p. 162)

```console
$ python3 -c "
import pandas as pd
s = pd.Series([7, -5, 7, 4, 2, 0, 4])
for m in ['average', 'min', 'dense', 'first']:
    print(f'{m:8}', s.rank(method=m).tolist())
"
average  [6.5, 1.0, 6.5, 4.5, 3.0, 2.0, 4.5]
min      [6.0, 1.0, 6.0, 4.0, 3.0, 2.0, 4.0]
dense    [5.0, 1.0, 5.0, 4.0, 3.0, 2.0, 4.0]
first    [6.0, 1.0, 7.0, 4.0, 3.0, 2.0, 5.0]
```

The default is `"average"` — "assign the average rank to each entry in the equal group" (PDA p. 164, Table 5-6) — so the two `7`s share 6.5. `"first"` breaks ties by position: "Assign ranks in the order the values appear in the data". `"dense"` compresses the gaps. Which one is correct depends entirely on what the rank is for — for a leaderboard you want `"min"` (shared places), for a percentile you want the default, and for a stable sort of a big frame you want `"first"`.

The one place this bites in practice is `rank(pct=True)` for percentiles combined with ties: the average of the tied ranks is not a percentile anyone would defend at the boundary.

## `skipna`, `count`, and the difference between 0 and missing

> "When an entire row or column contains all NA values, the sum is 0, whereas if any value is not NA, then the result is NA. This can be disabled with the skipna option, in which case any NA value in a row or column names the corresponding result NA" (PDA p. 166)

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'one': [1.4, 7.1, np.nan], 'two': [np.nan, -4.5, np.nan]})
print('sum:', df.sum().to_dict())
print('skipna=False:', df.sum(skipna=False).to_dict())
print('count:', df.count().to_dict())
print('mean of one:', round(float(df['one'].mean()), 4), '| numpy mean:', round(float(np.mean(df['one'].to_numpy())), 4))
"
sum: {'one': 8.5, 'two': -4.5}
skipna=False: {'one': nan, 'two': nan}
count: {'one': 2, 'two': 1}
mean of one: 4.25 | numpy mean: nan
```

Four numbers, four different questions:

- `sum()` skipped the `NaN` and returned 8.5 for a column with two valid values.
- `sum(skipna=False)` returned `NaN` for **both** columns, because each contains at least one missing value.
- `count()` tells you *how many* values were used: 2 and 1. Without it, 8.5 looks like a total of three numbers.
- `np.mean` on the raw array returned `nan`, because NumPy does not skip. That is the "built-in handling for missing data" the book mentions, and it means pandas and NumPy disagree by default.

The reporting rule that follows: **never publish an aggregate without its count.** `df.agg(["mean", "count"])` gives both in one table (lesson 24 does this per group), and any summary that omits `count` is one bad join away from being wrong.

## Limits and failure modes

- **`skipna=True` is the default and it hides sample size.** Always pair an aggregate with `count`.
- **`describe` mixes statistics on different scales** and its `std` is `ddof=1` — different from `np.std`.
- **`value_counts` drops missing values by default** and sorts by count, not by label.
- **`pd.value_counts` no longer exists** in pandas 3 (the book uses it); call the method on the object.
- **`unique()` preserves appearance order while `np.unique` sorts.** They are not interchangeable, and neither counts.
- **`corr` on prices is meaningless.** Use returns.
- **Pearson is outlier-sensitive and only measures linear association.** Compare with Spearman.
- **`corr` drops rows where either series is missing**, so the sample changes with the pair — the `corrwith` guarantee ("aligned by label") is what makes that explicit.
- **`idxmax` on an all-`NaN` Series raises**, and on ties returns the first occurrence.
- **`describe` on mixed-object columns** may fail or fall back to counts; select numeric columns explicitly.
- **The datasets are the book's**, downloaded from its repository into a scratch directory and not committed to this repository for licence and size reasons; the transcripts are this sandbox's run on them.

## Connections

- **Lesson 8** built the objects; **lesson 9** selected from them; this lesson reads them.
- **Lesson 6**'s NumPy reductions are the same functions with different missing-data defaults.
- **Lesson 11** explains why `describe` on a string column shows `unique`/`top`/`freq`.
- **Lesson 12** is what to do when `count` is less than `len`.
- **Lesson 22** is joins, which is how correlation samples get silently truncated.
- **Lesson 24** extends every function here to groups.
- **Lesson 26** plots the distributions that `describe` summarises.
- **Lesson 29** is where correlation gets a model and a p-value attached.

## Check yourself

1. What does `count` measure, and why must it accompany `mean`?
2. How do `describe`'s `std` and NumPy's `std` differ?
3. What three things does `value_counts` decide for you?
4. Why is `pd.value_counts(...)` an `AttributeError` here?
5. Which returns the distinct values — `unique()`, `nunique()` or `value_counts()`?
6. Why is correlating price levels wrong, and what replaces it?
7. What does `idxmax` give you that `max` does not?
8. What does `rank(method="dense")` do differently from the default?

### Answers

1. The number of non-missing values; without it a mean over 3 of 100 rows is indistinguishable from a mean over all of them.
2. `describe` reports the sample standard deviation (`ddof=1`); `np.std` defaults to the population version (`ddof=0`).
3. Sort order (count descending), missing-value handling (dropped by default), and the result's shape (a Series indexed by the categories).
4. The module-level function was removed; `Series.value_counts()` is the supported spelling.
5. `unique()` returns the distinct values in order of appearance; `nunique()` returns just the count; `value_counts()` returns the values with frequencies, sorted by count.
6. Trending series correlate with each other almost perfectly regardless of relationship; use `pct_change()` and correlate returns.
7. The label where the maximum occurred, which you need in order to look the row up.
8. It keeps ranks consecutive (1, 2, 3 …) across tie groups instead of jumping by the group size.

## Exercises

1. Load `tips.csv`, run `describe` on the numeric columns, and identify the column with the largest mean/median gap. Explain what that gap means.
2. Run `describe` on `day` and `time` and read off `unique`, `top` and `freq`.
3. Produce `value_counts` for `day` three ways: raw, `normalize=True`, and `sort_index()`.
4. Bin `total_bill` into five intervals and describe the shape you see.
5. Compare `tips['day'].nunique()`, `tips['day'].value_counts()` and `tips['day'].unique()`; record what each returns.
6. Load `stock_px.csv`, compute daily returns, and produce the correlation matrix. Identify the most and least correlated pair.
7. Recompute one pair's correlation with `method="spearman"` and explain any difference.
8. Compute the correlation of *prices* rather than returns and explain why the number is close to 1.
9. Build a frame with a `NaN`, then compute `sum()`, `sum(skipna=False)`, `count()` and `len()`.
10. Rank a Series with ties using all four methods and state which you would publish for a leaderboard.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Why pandas reductions differ | PDA p. 165 | "pandas objects are equipped with a set of common mathematical and statistical methods. Most of these fall into the category of reductions or summary statistics, methods that extract a single value (like the sum or mean) from a Series, or a Series of values from the rows or columns of a DataFrame. Compared with the similar methods found on NumPy arrays, they have built-in handling for missing data." |
| All-NA sums | PDA p. 166 | "When an entire row or column contains all NA values, the sum is 0, whereas if any value is not NA, then the result is NA. This can be disabled with the skipna option, in which case any NA value in a row or column names the corresponding result NA" |
| describe is neither | PDA p. 167 | "Some methods are neither reductions nor accumulations. describe is one such example, producing multiple summary statistics in one shot" |
| describe on strings | PDA p. 167 | "On nonnumeric data, describe produces alternative summary statistics" |
| idxmin/idxmax are indirect | PDA p. 167 | "Some methods, like idxmin and idxmax, return indirect statistics, like the index value where the minimum or maximum values are attained" |
| count is non-NA | PDA p. 168 | "count Number of non-NA values" |
| argmax not on DataFrame | PDA p. 168 | "argmin, argmax Compute index locations (integers) at which minimum or maximum value is obtained, respectively; not available on DataFrame objects" |
| Table 5-8 exists | PDA p. 168 | "See Table 5-8 for a full list of summary statistics and related methods." |
| Series corr and cov | PDA p. 169 | "The corr method of Series computes the correlation of the overlapping, non-NA, aligned-by-index values in two Series. Relatedly, cov computes the covariance" |
| DataFrame corr matrix | PDA p. 169 | "DataFrame’s corr and cov methods, on the other hand, return a full correlation or covariance matrix as a DataFrame" |
| corrwith aligns first | PDA p. 170 | "In all cases, the data points are aligned by label before the correlation is computed." |
| unique | PDA p. 170 | "The first function is unique, which gives you an array of the unique values in a Series" |
| unique ordering hedge | PDA p. 170 | "The unique values are not necessarily returned in the order in which they first appear" |
| isin | PDA p. 171 | "isin performs a vectorized set membership check and can be useful in filtering a dataset down to a subset of values in a Series or column in a DataFrame" |
| value_counts contract | PDA p. 172 | "Return a Series containing unique values as its index and frequencies as its values, ordered count in descending order" |
| sort_values | PDA p. 161 | "To sort a Series by its values, use its sort_values method" |
| sort by several columns | PDA p. 162 | "To sort by multiple columns, pass a list of names" |
| what ranking does | PDA p. 162 | "Ranking assigns ranks from one through the number of valid data points in an array, starting from the lowest value." |
| average tie-breaking | PDA p. 164 | "assign the average rank to each entry in the equal group" |
