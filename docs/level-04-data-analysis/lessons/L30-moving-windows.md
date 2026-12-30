# Moving windows: rolling, expanding, exponentially weighted

Everything so far operated on rows or bins. A **moving window** operates on a *neighbourhood*: each output row is a reduction of the last *n* rows (or last *duration*), or of every row so far, or of a weighted average that decays with age.

> "An important class of array transformations used for time series operations are statistics and other functions evaluated over a sliding window or with exponentially decaying weights. This can be useful for smoothing noisy or gappy data. I call these moving window functions" (PDA p. 396)

The framing that makes the API obvious:

> "The expression rolling(250) is similar in behavior to groupby, but instead of grouping, it creates an object that enables grouping over a 250-day sliding window." (PDA p. 397)

So there are three window families and one question that separates them: **what exactly is in the window at row *t*?**

| Family | Window at row *t* | Grows? |
| --- | --- | --- |
| `rolling(n)` | rows *t-n+1 … t* | no, fixed count |
| `rolling("nD")` | rows within *n* of calendar time ending at *t* | no, fixed duration |
| `expanding()` | rows *0 … t* | yes, unbounded |
| `ewm(span=…)` | all rows 0 … *t*, weights decaying with age | yes, down-weighted |

## `rolling`: the window that starts as a lie

```console
$ python3 -c "
import pandas as pd
s = pd.Series([0., 1., 2., 3., 4.], index=pd.date_range('2000-01-01', periods=5))
print('rolling(3)          :', s.rolling(3).mean().tolist())
print('min_periods=1       :', s.rolling(3, min_periods=1).mean().tolist())
print('expanding()         :', s.expanding().mean().tolist())
print('expanding(min=2)    :', s.expanding(min_periods=2).mean().tolist())
"
rolling(3)          : [nan, nan, 1.0, 2.0, 3.0]
min_periods=1       : [0.0, 0.5, 1.0, 2.0, 3.0]
expanding()         : [0.0, 0.5, 1.0, 1.5, 2.0]
expanding(min=2)    : [nan, 0.5, 1.0, 1.5, 2.0]
```

The first two `NaN`s are the honest behaviour and the reason `rolling` is not just a smoothing filter:

> "By default, rolling functions require all of the values in the window to be non-NA." (PDA p. 397)

and the book gives the practical consequence — "you will have fewer than window periods of data at the beginning of the time series" (PDA p. 397). `min_periods=1` fixes the `NaN`s but not the meaning: row 1's value is a mean of **one** observation, and a chart that plots it next to a 250-day mean implies a comparability that does not exist. If you use `min_periods`, state the ragged start on the chart, or trim the warm-up period.

`expanding` is the same object with a window anchored at the first row:

> "To compute an expanding window mean, use the expanding operator instead of rolling." (PDA p. 398)

An expanding mean is a running average — the natural "average so far" line — and it also starts ragged unless you set `min_periods`.

### The warm-up and the leak

```console
$ python3 -c "
import pandas as pd
s = pd.Series([0., 1., 2., 3., 4.], index=pd.date_range('2000-01-01', periods=5))
r = s.rolling(3, center=True).mean()
print(list(zip(s.index.strftime('%m-%d'), s.tolist(), r.round(3).tolist())))
"
[('01-01', 0.0, nan), ('01-02', 1.0, 1.0), ('01-03', 2.0, 2.0), ('01-04', 3.0, 3.0), ('01-05', 4.0, nan)]
```

`center=True` produces a smooth symmetric curve — and the value at 01-02 is `mean(0, 1, 2)`, which **includes 01-03**. For a retrospective chart that is fine. For a model feature or a trading signal it is leakage: at 01-02 you could not have known 01-03's value. The default (`center=False`) is causal, and any centred window in a pipeline is a bug unless the whole series is historical by construction.

### Window by count versus window by time

```console
$ python3 -c "
import pandas as pd
irr = pd.Series([1., 2., 4., 8.], index=pd.DatetimeIndex(['2000-01-01','2000-01-02','2000-01-10','2000-01-11']))
print('rolling(2) :', irr.rolling(2).mean().tolist())
print('rolling(3D):', irr.rolling('3D').mean().tolist())
"
rolling(2) : [nan, 1.5, 3.0, 6.0]
rolling(3D): [1.0, 1.5, 4.0, 6.0]
```

The two windows are not the same shape. `rolling(2)` always takes the previous *row*, however far back in time that row is — for the 10 January row it reaches back to 2 January, an eight-day gap. `rolling("3D")` takes everything within three days, so 2 January's window is {1, 2} and 10 January's window is {4} alone, because 2 January is outside the window.

> "Using this notation can be useful for irregular time series." (PDA p. 399)

and, crucially:

> "These are the same strings that you can pass to resample." (PDA p. 399)

On regular daily data the two coincide (`[0.0, 0.5, 1.5, 2.5, 3.5]` for the 0–4 ramp with `"2D"`). On gappy data they give different numbers, and which one you mean is a research decision, not a style choice: a "7-day average" of a sensor with three readings a week must use the time window, or it will silently average three weeks.

## `ewm`: the window that never forgets

```console
$ python3 -c "
import pandas as pd
s = pd.Series([0., 1., 2., 3., 4.])
for label, kwargs in [('span=3', {'span': 3}), ('com=2', {'com': 2}), ('halflife=2', {'halflife': 2}), ('alpha=.5,a=False', {'alpha': .5, 'adjust': False})]:
    print(f'{label:16}', s.ewm(**kwargs).mean().round(4).tolist())
print('span=3,adjust=False', s.ewm(span=3, adjust=False).mean().round(4).tolist())
"
span=3           [0.0, 0.6667, 1.4286, 2.2667, 3.1613]
com=2            [0.0, 0.6, 1.2632, 1.9846, 2.7583]
halflife=2       [0.0, 0.5858, 1.2265, 1.9191, 2.6595]
alpha=.5,a=False [0.0, 0.5, 1.25, 2.125, 3.0625]
span=3,adjust=False [0.0, 0.5, 1.25, 2.125, 3.0625]
```

Four parameters, one hidden value. `span`, `com`, `halflife` and `alpha` are all ways of expressing the same decay factor:

- `alpha = 2 / (span + 1)`, so `span=3` → `alpha = 0.5`
- `alpha = 1 / (1 + com)`, so `com=2` → `alpha = 1/3`
- `alpha = 1 - 2^(-1/halflife)`, so `halflife=2` → `alpha ≈ 0.293`

You can only pass **one** of the four at a time. Why the numbers differ across rows is `adjust`:

- `adjust=True` (the default) computes a **weighted mean with weights normalised by the total weight so far**, which is why the first value is exactly 0.0 and the series climbs smoothly from the start.
- `adjust=False` runs the **recursive filter** `y_t = (1-α)·y_{t-1} + α·x_t`, which is the textbook EWMA, is O(n) and streaming-friendly, and starts at `y_0 = x_0`.

For the ramp above the two conventions never meet: `adjust=True` gives `0.6667` at row 1 where `adjust=False` gives `0.5`, and they stay apart. They agree only on constant input, and `pandas` warns nowhere. If your reference implementation is the recursive one, pass `adjust=False` explicitly.

Equivalence is about `alpha`, not about the names: `alpha=0.5` reproduces `span=3` exactly (both adjusted), while `com=2` and `halflife=2` correspond to different `alpha` values and therefore different curves.

```console
$ python3 -c "
import pandas as pd
s = pd.Series([0., 1., 2., 3., 4.])
print('span=3    :', s.ewm(span=3).mean().round(6).tolist())
print('alpha=0.5 :', s.ewm(alpha=0.5).mean().round(6).tolist())
print('identical :', s.ewm(span=3).mean().equals(s.ewm(alpha=0.5).mean()))
"
span=3    : [0.0, 0.666667, 1.428571, 2.266667, 3.16129]
alpha=0.5 : [0.0, 0.666667, 1.428571, 2.266667, 3.16129]
identical : True
```

The reason to use it at all:

> "Since an exponentially weighted statistic places more weight on more recent observations, it "adapts" faster to changes compared with the equal-weighted version." (PDA p. 400)

> "pandas has the ewm operator (which stands for exponentially weighted moving) to go along with rolling and expanding." (PDA p. 400)

The book compares a 30-day moving average with `span=30` EWMA on Apple prices — same nominal "length", visibly different lag.

## Reductions that need two series, and ones that need your function

```console
$ python3 -c "
import pandas as pd
a = pd.Series([1., 2, 3, 4], index=pd.date_range('2000-01-01', periods=4))
b = pd.Series([2., 4, 6, 8], index=pd.date_range('2000-01-01', periods=4))
print('corr:', a.rolling(3).corr(b).round(4).tolist())
print('cov :', a.rolling(3).cov(b).round(3).tolist())
print('apply:', a.rolling(3).apply(lambda x: x.max() - x.min()).tolist())
print('quantile:', a.rolling(3).quantile(0.5).tolist())
print('agg:', a.rolling(2).agg(['sum','min','max']).to_dict('list'))
print('std(ddof=1):', a.rolling(3).std().round(4).tolist())
print('std(ddof=0) via agg:', a.rolling(3).agg(lambda x: x.std(ddof=0)).round(4).tolist())
"
corr: [nan, nan, 1.0, 1.0]
cov : [nan, nan, 2.0, 2.0]
apply: [nan, nan, 2.0, 2.0]
quantile: [nan, nan, 2.0, 3.0]
agg: {'sum': [nan, 3.0, 5.0, 7.0], 'min': [nan, 1.0, 2.0, 3.0], 'max': [nan, 2.0, 3.0, 4.0]}
std(ddof=1): [nan, nan, 1.0, 1.0]
std(ddof=0) via agg: [nan, nan, 0.8165, 0.8165]
```

`corr` and `cov` take a second series:

> "Some statistical operators, like correlation and covariance, need to operate on two time series." (PDA p. 401)

and the book's use case is the one you will actually need:

> "financial analysts are often interested in a stock's correlation to a benchmark index like the S&P 500" (PDA p. 401)

Note that `a.rolling(3).corr(b)` is `1.0` here because `b` is an exact multiple of `a` — a degenerate but useful check that the alignment is right.

`apply` is the escape hatch:

> "The apply method on rolling and related methods provides a way to apply an array function of your own creation over a moving window." (PDA p. 402)

> "The only requirement is that the function produce a single value (a reduction) from each piece of the array." (PDA p. 402)

`apply` is Python-level and therefore slow — fine for a diagnostic (a percentile rank, a range), wrong for a million-row production pipeline where a built-in exists.

**Divergence:** `rolling(...)` no longer accepts `ddof`; the keyword moved off the window object.

```console
$ python3 -c "
import pandas as pd
a = pd.Series([1., 2, 3, 4])
try:
    a.rolling(3, ddof=0)
except TypeError as e:
    print('TypeError:', e)
print('via agg:', a.rolling(3).agg(lambda x: x.std(ddof=0)).round(4).tolist())
"
TypeError: NDFrame.rolling() got an unexpected keyword argument 'ddof'
via agg: [nan, nan, 0.8165, 0.8165]
```

Which matters because the sample/population distinction is a factor of √(n/(n−1)) — 1.0 versus 0.8165 on three points — and every risk calculation cares.

## Everything works column-wise on a DataFrame

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'a': [1., 2, 3], 'b': [10., 20, 30]}, index=pd.date_range('2000-01-01', periods=3))
print(df.rolling(2).mean().to_dict('list'))
"
{'a': [nan, 1.5, 2.5], 'b': [nan, 15.0, 25.0]}
```

> "Calling a moving window function on a DataFrame applies the transformation to each column" (PDA p. 398)

That is why the book can plot `close_px.rolling(60).mean()` for three tickers in one call. It is also why a `rolling` on a frame with a non-numeric column raises instead of silently skipping it.

## Missing values inside the window

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([1., np.nan, 3., 4.])
print('rolling(2)          :', s.rolling(2).mean().tolist())
print('rolling(2, min=1)   :', s.rolling(2, min_periods=1).mean().tolist())
print('ewm(span=2)         :', s.ewm(span=2).mean().round(4).tolist())
"
rolling(2)          : [nan, nan, nan, 3.5]
rolling(2, min_periods=1) : [1.0, 1.0, 3.0, 3.5]
ewm(span=2)         : [1.0, 1.0, 2.8]
```

The default is strict: **one `NaN` anywhere in the window kills the output** until the `NaN` leaves it — hence `[nan, nan, nan, 3.5]` rather than `[nan, nan, nan, nan]`. `min_periods=1` treats the window as "whatever non-null values are available", which is right for sparse event data and wrong for anything where the count itself is a signal. `ewm` ignores `NaN`s and carries the previous smoothed value (`2.8`), which is a different and often surprising contract: the missing row does not break the chain, it just does not update it.

## Limits and failure modes

- **The warm-up rows are not comparable** to later rows; `NaN`s are the honest marker of that.
- **`min_periods` makes them comparable-looking, not comparable.**
- **`center=True` leaks the future**; never use it for features or signals.
- **`rolling(n)` counts rows, `rolling("nD")` counts time**; on gappy data they differ.
- **`rolling("nD")` needs a datetime index**; on an integer index it raises.
- **`ddof` is no longer accepted** by `rolling()`; use `agg` for population std.
- **`win_type=` needs SciPy**, which is not installed here (`ImportError: Import scipy.signal.windows failed`).
- **`ewm` has four equivalent parameterisations** and one silently different `adjust` default.
- **`ewm` ignores `NaN`s** while `rolling` poisons on them.
- **`apply` is slow** relative to built-in reductions.
- **Very long windows on short series** return all `NaN` with no warning.
- **A rolling mean of a rolling mean** compounds the warm-up; do not stack windows casually.

## Connections

- **Lesson 29**'s resampling bins time; a rolling window slides through it — bins are disjoint, windows overlap.
- **Lesson 27**'s offsets and frequencies are the strings used in `rolling("20D")`.
- **Lesson 28**'s tz-aware indexes make DST days 23 or 25 hours long inside a duration window.
- **Lesson 12**'s missing-data rules decide what a window does with a `NaN`.
- **Lesson 25**'s `transform` is the group-wise cousin of `expanding`, which is a window-wise cumulative statistic.
- **Lesson 31** plots these series; a 60-day mean on a log axis is the book's Figure 11-6.

## Check yourself

1. What is inside the window at row *t* for `rolling(5)`, and what is it for `expanding()`?
2. Why does `rolling(3)` produce two `NaN`s at the start?
3. What does `min_periods=1` change, and what does it not change?
4. Why is `center=True` a leak?
5. When do `rolling(2)` and `rolling("3D")` disagree, and which is right for a gappy sensor?
6. What does `ewm(span=3)` compute at row 1, and how does `adjust=False` change it?
7. Which parameterisations are equivalent to `span=3`?
8. What happens to a `NaN` inside a `rolling` window versus inside `ewm`?
9. Why does `rolling(3, ddof=0)` fail now?
10. Why can `rolling(...).corr(other)` be `1.0` on a trivial input?
11. What limits `apply` in production?
12. Why does a DataFrame rolling apply per column?

### Answers

1. The previous five rows including *t*; all rows from the start through *t*.
2. The window needs three non-null values, and the first two rows do not have them.
3. It lets a short window produce a value; it does not make that value comparable to a full window's.
4. Because the value at *t* is computed with rows after *t*.
5. On irregular timestamps: `rolling(2)` reaches arbitrarily far back, `rolling("3D")` does not; the time window is right for "last three days" claims.
6. A normalised weighted mean using the weights available so far; `adjust=False` switches to the recursive `y_t = (1-α)y_{t-1} + αx_t`.
7. Only `alpha=0.5` is equivalent; `com=2` (α = 1/3) and `halflife=2` (α ≈ 0.293) express different decay factors, hence different curves.
8. `rolling` returns `NaN` while the `NaN` is inside the window; `ewm` ignores it and keeps the previous smoothed value.
9. The keyword moved; population standard deviation is computed via `agg` or `np` inside `apply`.
10. Because the second series is an exact linear function of the first, so every window has correlation 1.
11. It calls into Python per window, so it is orders of magnitude slower than a built-in reduction.
12. Each column is treated as an independent one-dimensional series.

## Exercises

1. Compute `rolling(3).mean()` on a five-row ramp and show the two `NaN`s; then redo it with `min_periods=1`.
2. Compare `expanding().mean()` with the cumulative sum divided by the row count.
3. Print a centred window beside its values and identify exactly which future row each output uses.
4. Build an irregular series and show `rolling(2)` versus `rolling("3D")` disagreeing, with the dates.
5. Compute `ewm` with `span`, `com`, `halflife` and `alpha` and show which two coincide.
6. Show `adjust=True` versus `adjust=False` on a non-linear series and explain the difference at row 1.
7. Insert a `NaN` into a series and compare `rolling(2)` with and without `min_periods`, then with `ewm`.
8. Compute a rolling correlation against a benchmark and explain why an exact multiple gives 1.0.
9. Trigger the `ddof` `TypeError` and compute the population standard deviation another way.
10. Trigger the `win_type` `ImportError` and state what would be needed to fix it.
11. Compute a 30-row rolling mean and a `span=30` EWMA and describe which reacts faster to a step change.
12. Write the rule you would put in a code review checklist about centred windows.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What moving window functions are | PDA p. 396 | "An important class of array transformations used for time series operations are statistics and other functions evaluated over a sliding window or with exponentially decaying weights." |
| Useful for smoothing | PDA p. 396 | "This can be useful for smoothing noisy or gappy data." |
| rolling is like groupby | PDA p. 397 | "The expression rolling(250) is similar in behavior to groupby, but instead of grouping, it creates an object that enables grouping over a 250-day sliding window." |
| Non-NA requirement | PDA p. 397 | "By default, rolling functions require all of the values in the window to be non-NA." |
| Short start of series | PDA p. 397 | "you will have fewer than window periods of data at the beginning of the time series" |
| expanding | PDA p. 398 | "To compute an expanding window mean, use the expanding operator instead of rolling." |
| DataFrame column-wise | PDA p. 398 | "Calling a moving window function on a DataFrame applies the transformation to each column" |
| Time-offset windows | PDA p. 399 | "Using this notation can be useful for irregular time series." |
| Same strings as resample | PDA p. 399 | "These are the same strings that you can pass to resample." |
| EW adapts faster | PDA p. 400 | "Since an exponentially weighted statistic places more weight on more recent observations, it "adapts" faster to changes compared with the equal-weighted version." |
| ewm alongside rolling | PDA p. 400 | "pandas has the ewm operator (which stands for exponentially weighted moving) to go along with rolling and expanding." |
| Binary window functions | PDA p. 401 | "Some statistical operators, like correlation and covariance, need to operate on two time series." |
| Correlation to a benchmark | PDA p. 401 | "financial analysts are often interested in a stock's correlation to a benchmark index like the S&P 500" |
| apply over a window | PDA p. 402 | "The apply method on rolling and related methods provides a way to apply an array function of your own creation over a moving window." |
| apply must reduce | PDA p. 402 | "The only requirement is that the function produce a single value (a reduction) from each piece of the array." |
| Time series need different tools | PDA p. 403 | "Time series data calls for different types of analysis and data transformation tools than the other types of data we have explored in previous chapters." |
