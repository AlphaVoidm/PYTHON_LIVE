# apply, transform and windows

Lesson 24 covered the "apply a scalar reduction" half of split-apply-combine. This lesson is the other half: functions that return a **table** per group, functions that return a **same-length** series, and functions that look only at a *window* of rows.

The book's contract for `apply` is refreshingly short:

> "What occurs inside the function passed is up to you; it must either return a pandas object or a scalar value." (PDA p. 337)

That freedom is the point and the danger. The three tools of this lesson — `apply`, `transform`, rolling windows — differ only in what they may return, and choosing the wrong one produces working code with the wrong shape.

## `apply`: anything, per group

The book's `top` function returns a *frame* per group:

```python
def top(df, n=5, column="tip_pct"):
    return df.sort_values(column, ascending=False)[:n]
```

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
def top(df, n=2):
    return df.sort_values('tip_pct', ascending=False)[:n]
print(tips.groupby('smoker').apply(top, include_groups=False).round(3).to_string())
"
            total_bill   tip   day    time  size  tip_pct
smoker
No     232       11.61  3.39   Sat  Dinner     2    0.292
       149        7.51  2.00  Thur   Lunch     2    0.266
Yes    172        7.25  5.15   Sun  Dinner     2    0.710
       178        9.60  4.00   Sun  Dinner     2    0.417
```

**Divergence — the biggest one in this lesson:** the book's call is `tips.groupby("smoker").apply(top)` and its output *keeps* the `smoker` column, because each group DataFrame contained its own key. In pandas 3 the grouping columns are **never** passed to the function, and asking for them is an error:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print('columns seen by the function:', g.apply(lambda d: ','.join(d.columns)).iloc[0])
try:
    g.apply(lambda d: d['day'].iloc[0], include_groups=True)
except ValueError as e:
    print('ValueError:', e)
"
columns seen by the function: total_bill,tip,smoker,time,size
ValueError: include_groups=True is no longer allowed.
```

So a per-group function that reads the key column — extremely common in older pandas code — now fails or, worse, silently produces a different result. The three replacements:

| You wanted | Now |
| --- | --- |
| `d["key"].iloc[0]` inside the function | the group name is the index of the `apply` result |
| the key column in the output | `.reset_index()` the result, or join it back |
| iterate with access to the key | `for name, group in df.groupby("key")` |

### What `apply` returns depends on what you return

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print('scalar ->', type(g.apply(lambda d: d['size'].sum(), include_groups=False)).__name__, g.apply(lambda d: d['size'].sum(), include_groups=False).index.tolist())
print('Series ->', g.apply(lambda d: pd.Series({'n': len(d), 'mean_tip': d['tip'].mean()}), include_groups=False).round(3).to_string())
print('frame  ->', g.apply(lambda d: d.head(2)[['tip']], include_groups=False).shape)
"
scalar -> Series ['Fri', 'Sat', 'Sun', 'Thur']
Series ->            n  mean_tip
day
Fri   19.0     2.735
Sat   87.0     2.993
Sun   76.0     3.255
Thur  62.0     2.771
frame  -> (8, 1)
```

Read those three shapes carefully:

- **scalar** → a Series indexed by group key. Equivalent to an aggregation (lesson 24), and slower.
- **Series** → a DataFrame with the Series' index as columns and the group key as the row index. This is how you compute several statistics per group in one pass.
- **DataFrame** → each group's frame is stacked, with the group key added as an outer index level. `(8, 1)` above is 4 groups × 2 rows. That is the "keep the top n per group" shape.

The fourth possibility — returning a *different number of rows per group* — is legal with `apply` and impossible with `transform`. That is the real dividing line.

### `group_keys`

> "In the preceding examples, you see that the resulting object has a hierarchical index formed from the group keys, along with the indexes of each piece of the original object. You can disable this by passing group_keys=False to groupby" (PDA p. 338)

```python
tips.groupby("smoker", group_keys=False).apply(top, include_groups=False)
```

With `group_keys=False` the result keeps the **original row labels** instead of a `(key, original_index)` MultiIndex. That matters when you want to join the result back to the source frame: original labels make the join trivial, a MultiIndex makes it a `reset_index(drop=True)` first.

## `transform`: same shape, always

> "Suppose instead we wanted to produce a Series of the same shape as df['value'] but with values replaced by the average grouped by 'key'." (PDA p. 348)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print('shape:', g['tip'].transform('mean').shape)
print('first values:', g['tip'].transform('mean').head(2).round(3).tolist())
print('pct of group mean:', (tips['tip'] / g['tip'].transform('mean')).round(3).head(3).tolist())
"
shape: (244,)
first values: [3.255, 3.255]
pct of group mean: [0.31, 0.51, 1.075]
```

This is the canonical use: each row's value divided by its group's mean, in one aligned expression with no merge and no index change. `transform` broadcasts the group-level scalar back to every row of that group.

> "Like apply, transform works with functions that return Series, but the result must be the same size as the input." (PDA p. 349)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print(g['tip'].transform(lambda s: s - s.mean()).head(3).round(3).tolist())
print(g['tip'].transform(lambda s: s.rolling(2).mean()).head(3).round(3).tolist())
"
[-2.245, -1.595, 0.245]
[nan, 1.335, 2.58]
```

Two things to read from the second line:

- **The first value is `NaN`** because a two-row rolling mean has no full window there — `min_periods` defaults to the window size.
- **NaNs propagate silently.** `transform` will happily return a series with holes in it, and downstream arithmetic then scatters `NaN` through your report. Check `.isna().sum()` after any windowed transform.

### When `transform` beats `apply`

| Task | `apply` | `transform` |
| --- | --- | --- |
| One number per group | works (Series out) | `transform("mean")` |
| Same-length aligned result | awkward (index gymnastics) | **correct tool** |
| Different row counts per group | **correct tool** | impossible |
| Several functions at once | re-implement per group | list support is limited (see below) |

The Cookbook's % of group recipe is the same idea, written before `transform` had a string alias:

> "pd.core.groupby.DataFrameGroupBy.transform guarantees to return a like-indexed object to the caller, which makes it ideal for performing calculations like % of group" (PCB p. 264)

**Divergence:** passing a *list* to `SeriesGroupBy.transform` is still unimplemented:

```
NotImplementedError: Passing a list to SeriesGroupBy.transform is not yet supported
```

So "mean and std per group, broadcast" needs two `transform` calls (or `apply` returning a Series, then a join).

## Rolling windows

A window function looks at neighbours rather than at a whole group. `rolling` is the tool, and the first thing to internalise is the `NaN` prefix:

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([1.0, 2, 3, 4, 5])
print('rolling(3)        :', s.rolling(3).mean().tolist())
print('rolling(3, min_p=1):', s.rolling(3, min_periods=1).mean().tolist())
print('expanding         :', s.expanding().mean().round(3).tolist())
print('ewm(span=3)       :', s.ewm(span=3).mean().round(4).tolist())
"
rolling(3)        : [nan, nan, 2.0, 3.0, 4.0]
rolling(3, min_p=1): [1.0, 1.5, 2.0, 3.0, 4.0]
expanding         : [1.0, 1.5, 2.0, 2.5, 3.0]
ewm               : [1.0, 1.6667, 2.4286, 3.2667, 4.1613]
```

Four different answers to "smooth this series", and each has a use:

| Function | Window | First values |
| --- | --- | --- |
| `rolling(n)` | last *n* rows, full windows only | `NaN` until row *n* |
| `rolling(n, min_periods=1)` | last *n* rows, any count | defined from row 1 |
| `expanding()` | all rows so far | cumulative mean |
| `ewm(span=n)` | exponentially weighted, all history | defined from row 1 |

`ewm`'s weights decay by `alpha = 2 / (span + 1)`, which is why `1 → 1.6667` rather than `1.5`: the newest point counts more. The book's section 11.7 covers moving windows statistically; lesson 27 revisits them for time series.

### Windows *inside* groups

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print('groupby.rolling shape:', g.rolling(3)['tip'].mean().shape)
print('via transform:', g['tip'].transform(lambda s: s.rolling(3).mean()).head(4).round(3).tolist())
"
groupby.rolling shape: (244,)
via transform: [nan, nan, 2.057, 2.823]
```

Both compute a per-day rolling mean, and the difference is the output's index:

- **`groupby(...).rolling(n)`** returns a MultiIndex (day, original index), and its row order is grouped — so it does **not** align with the original frame.
- **`transform(lambda s: s.rolling(n).mean())`** returns a like-indexed Series that can be assigned back as a column.

For "add a 7-day moving average per customer", the `transform` form is almost always what you want, because the result drops straight into `df["ma7"] = ...`.

## The performance contract

The Cookbook is unusually direct about which tool to reach for:

> "As mentioned in the introduction to this recipe, transformations and aggregations can work naturally together alongside the GroupBy concept" (PCB p. 135)

and about `apply` specifically:

> "Apply is a commonly used method, to the point that I would argue it is overused. The .agg, .transform, ..." (PCB p. 138)

The practical ranking, slowest to fastest:

1. **`agg` with a string alias** — vectorised C, one pass.
2. **`transform` with a string alias** — vectorised, broadcasting.
3. **`transform` with a Python function** — one Python call per group; acceptable at thousands of groups, painful at millions.
4. **`apply`** — one Python call per group *plus* result assembly, and the assembly can be quadratic if the groups are many and the results small.

The Cookbook's own example of code that has to use `map`/`apply` is a column with **mixed types**, where no vectorised path exists:

> ".agg or .transform are not suitable here because we do not have a uniform data type – we really have to inspect each element to make a decision on how to handle it." (PCB p. 136)

That is the honest criterion: use a Python function when the data forces you to, not when the code is merely convenient.

## Group-wise analysis

The book spends the rest of the chapter on `apply` as a research tool, and two examples are worth keeping in mind as patterns rather than code:

- **Quantile buckets** (PDA p. 339): `pd.cut` produces a Categorical, "The Categorical object returned by cut can be passed directly to groupby", and a `get_stats` function returning a small DataFrame gives min/max/count/mean per bucket. That is lesson 19's `cut` meeting lesson 24's `groupby` meeting this lesson's `apply`.
- **Group-wise linear regression** (PDA p. 347): a `regress` function using `statsmodels` returns `result.params` — a Series — so `apply` collects one row of coefficients per group. That is the shape "one fitted model per entity" always has.

`statsmodels` is not installed in this sandbox, so the regression example is described and not executed — the same honest gap as lesson 15's `lxml`.

## Limits and failure modes

- **Grouping columns are no longer passed to `apply`** in pandas 3, and `include_groups=True` raises.
- **`apply`'s result type depends on what the function returns** — scalar, Series and DataFrame give three different shapes.
- **`group_keys=False`** keeps original row labels; the default builds a MultiIndex.
- **`transform` must return one value per row**; different lengths raise `ValueError: Function does not reduce`.
- **`transform` propagating `NaN`** (e.g. from `rolling`) is silent.
- **`transform` with a list of functions raises `NotImplementedError`** for SeriesGroupBy.
- **`rolling` drops the first `n-1` values** unless you set `min_periods`.
- **`groupby().rolling()` returns a MultiIndex-ordered result**, not one aligned to the input.
- **Python functions in `transform`/`apply` cost one call per group**, and `apply` adds assembly overhead.
- **`apply` on an empty frame** can return an empty DataFrame with unexpected columns.
- **The book's `statsmodels` example cannot run here** — the library is absent.

## Connections

- **Lesson 6**'s vectorised operations are what `agg`/`transform` still use internally.
- **Lesson 12**'s missing values are what `transform` propagates.
- **Lesson 13**'s categoricals let `cut` output be a group key directly.
- **Lesson 19**'s `cut`/`qcut` are the bins used in the book's quantile example.
- **Lesson 21**'s MultiIndex is what `apply` and `groupby().rolling()` return.
- **Lesson 22**'s merge is how single-string-alias `transform` results get joined back.
- **Lesson 24** covered the aggregation half; this lesson the rest.
- **Lesson 27** applies windows and resampling to time series.
- **Lesson 34** measures the cost difference between the four approaches.

## Check yourself

1. What may a function passed to `apply` return?
2. What changed about grouping columns in `apply` in pandas 3?
3. What shape results from returning a scalar, a Series, and a DataFrame from `apply`?
4. What does `group_keys=False` change?
5. What does `transform` guarantee, and what can it not do?
6. Why does `rolling(3).mean()` start with two `NaN`s, and how do you avoid that?
7. Why does `groupby().rolling()` not align with the original frame?
8. When is a Python function in `transform` justified?
9. What does `ewm` do differently from `rolling`?
10. Why is `apply` described as overused?

### Answers

1. A pandas object or a scalar.
2. They are excluded from the groups, and `include_groups=True` now raises `ValueError`.
3. A Series indexed by group key; a DataFrame with the returned Series' index as columns; a stacked frame with the group key as an outer index level.
4. Whether the group key becomes an outer index level of the result, or original row labels are kept.
5. One value per input row, with the input's index; it cannot return a different number of rows per group.
6. Because a full window requires three points; `min_periods=1` (or `expanding`) defines the early values.
7. It returns a MultiIndex of (group key, original index) in grouped order, so its row order differs from the input.
8. When the data has no uniform dtype, so no vectorised path exists.
9. `ewm` weights recent observations more heavily over all history, instead of using a fixed-size window.
10. It is a Python call per group plus result assembly, while `agg`/`transform` with string aliases are vectorised.

## Exercises

1. Write a `top` function returning the two largest `tip_pct` rows per group and run it with `apply`.
2. Return a scalar, a Series and a DataFrame from `apply` and describe all three shapes.
3. Reproduce the `include_groups=True` `ValueError` and rewrite the function without the key column.
4. Compare `apply` with and without `group_keys=False`.
5. Use `transform("mean")` to compute each row's percentage of its group mean.
6. Try `transform` with a function that returns fewer rows and paste the error.
7. Compare `rolling(3)`, `rolling(3, min_periods=1)`, `expanding()` and `ewm(span=3)` on the same series.
8. Compute a per-day rolling mean with `groupby().rolling()` and with `transform`, and compare indexes.
9. Time `agg("sum")` against `apply(sum)` on a frame with many groups.
10. Describe how you would run one regression per group and what `apply` would return.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The apply contract | PDA p. 337 | "What occurs inside the function passed is up to you; it must either return a pandas object or a scalar value." |
| group_keys | PDA p. 338 | "In the preceding examples, you see that the resulting object has a hierarchical index formed from the group keys, along with the indexes of each piece of the original object. You can disable this by passing group_keys=False to groupby" |
| cut output groups | PDA p. 339 | "The Categorical object returned by cut can be passed directly to groupby" |
| Group regressions | PDA p. 347 | "you can use groupby to perform more complex group-wise statistical analysis, as long as the function returns a pandas object or scalar value" |
| transform purpose | PDA p. 348 | "Suppose instead we wanted to produce a Series of the same shape as df['value'] but with values replaced by the average grouped by 'key'." |
| transform string alias | PDA p. 349 | "For built-in aggregation functions, we can pass a string alias as with the GroupBy agg method" |
| transform size rule | PDA p. 349 | "Like apply, transform works with functions that return Series, but the result must be the same size as the input." |
| normalize either way | PDA p. 350 | "We can obtain equivalent results in this case using either transform or apply" |
| transform is like-indexed | PCB p. 264 | "pd.core.groupby.DataFrameGroupBy.transform guarantees to return a like-indexed object to the caller, which makes it ideal for performing calculations like % of group" |
| transforms and aggregations compose | PCB p. 135 | "transformations and aggregations can work naturally together alongside the GroupBy concept" |
| mixed dtypes need apply | PCB p. 136 | ".agg or .transform are not suitable here because we do not have a uniform data type – we really have to inspect each element to make a decision on how to handle it." |
| apply is overused | PCB p. 138 | "Apply is a commonly used method, to the point that I would argue it is overused." |
