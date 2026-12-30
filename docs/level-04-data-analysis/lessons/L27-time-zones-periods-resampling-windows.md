# Time zones, periods, resampling and windows

Lesson 14 covered the *types* of time. This lesson covers what you do with a time *axis*: attach a zone, convert to calendar periods, aggregate to a coarser frequency, and smooth over a sliding window.

The book's definition of the central operation:

> "Resampling refers to the process of converting a time series from one frequency to another. Aggregating higher frequency data to lower frequency is called downsampling, while converting lower frequency to higher frequency is called upsampling. Not all resampling falls into either of these categories; for example, converting W-WED (weekly on Wednesday) to W-FRI is neither upsampling nor downsampling." (PDA p. 387)

Downsampling loses information (it aggregates), upsampling invents it (it fills or interpolates), and the third case shifts labels. Every decision in this lesson is one of those three.

## Time zones: two operations, constantly confused

> "Conversion from naive to localized (reinterpreted as having been observed in a particular time zone) is handled by the tz_localize method" (PDA p. 376)

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1,2,3], index=pd.date_range('2012-03-10 04:30', periods=3, freq='D'))
east = s.tz_localize('US/Eastern')
print(east.to_string())
print(east.tz_convert('UTC').to_string())
"
2012-03-10 04:30:00-05:00    1
2012-03-11 04:30:00-04:00    2
2012-03-12 04:30:00-04:00    3
Freq: D
2012-03-10 09:30:00+00:00    1
2012-03-11 08:30:00+00:00    2
2012-03-12 08:30:00+00:00    3
Freq: D
```

Read the two blocks together — this is the lesson in miniature:

- **`tz_localize`** says "these wall-clock readings were taken in US/Eastern". The *labels stay the same* and the offsets are attached.
- **The offsets differ**: `-05:00` before the daylight-saving switch on 2012-03-11, `-04:00` after. Same wall clock (`04:30`), different instants.
- **`tz_convert("UTC")`** keeps the instants and changes the readings: 09:30 UTC before the switch, 08:30 after. The elapsed time between the first two rows is **23 hours**, not 24.

> "pandas wraps pytz's functionality so you can ignore its API outside of the time zone names" (PDA p. 375)

That is still true with modern pandas (which now uses `zoneinfo` under the hood): you pass strings like `"US/Eastern"` or `"Europe/Berlin"`, not tzinfo objects. `pytz` itself is no longer a hard dependency, and `pytz.common_timezones` — the book's way of listing valid names — now comes from a separate package:

```console
$ python3 -c "
import importlib
for m in ('pytz', 'zoneinfo'):
    try:
        importlib.import_module(m); print(m, 'available')
    except ImportError: print(m, 'MISSING')
"
pytz MISSING
zoneinfo available
```

**Honest omission:** `pytz` is not installed here, so the book's `pytz.common_timezones[-5:]` cannot be run. `zoneinfo.available_timezones()` gives the same list from the standard library.

### The two DST errors, and why they are errors

Twice a year a wall clock is ambiguous or impossible, and pandas refuses to guess:

```console
$ python3 -c "
import pandas as pd
gap = pd.Series([1], index=pd.to_datetime(['2012-03-11 02:30']))
try:
    gap.tz_localize('US/Eastern')
except ValueError as e:
    print('spring forward:', str(e)[:60])
print('shift_forward:', gap.tz_localize('US/Eastern', nonexistent='shift_forward').tolist())
amb = pd.Series([1], index=pd.to_datetime(['2012-11-04 01:30']))
try:
    amb.tz_localize('US/Eastern')
except ValueError as e:
    print('fall back:', str(e)[:45])
print('ambiguous=[True]:', amb.tz_localize('US/Eastern', ambiguous=[True]).tolist())
"
spring forward: 2012-03-11 02:30:00 is a nonexistent time due to daylight savings time. Try
shift_forward: [1]
fall back: Cannot infer dst time from 2012-11-04 01:30:0
ambiguous=[True]: [1]
```

- **Spring forward**: 02:30 never happened. `nonexistent="shift_forward"` (or `"shift_backward"`, or a `Timedelta`) decides what to do.
- **Fall back**: 01:30 happened *twice* (once in DST, once in standard time). `ambiguous=True/False` or a list chooses which. The default raises.

The right response to both errors is not to silence them but to decide: a log file that says 01:30 on that date needs an external rule (usually "events are in insertion order") to be interpreted at all. That is a data question, not a pandas question.

### Resampling a tz-aware series

```console
$ python3 -c "
import pandas as pd
idx = pd.date_range('2012-03-09', periods=4, freq='12h', tz='US/Eastern')
s = pd.Series(1.0, index=idx)
print(s.resample('D').sum().to_string())
print(s.resample('6h').count().head(4).to_string())
"
2012-03-09 00:00:00-05:00    2.0
2012-03-10 00:00:00-05:00    2.0
Freq: D
2012-03-09 00:00:00-05:00    1
2012-03-09 06:00:00-05:00    0
2012-03-09 12:00:00-05:00    1
2012-03-09 18:00:00-05:00    0
Freq: 6h
```

Resampling a localized series bins by **local** calendar days, so a DST day is 23 or 25 hours of real time but still one calendar day. That is usually what a business report wants and never what a physics calculation wants. Convert to UTC first if you need uniform intervals.

## Periods: intervals, not instants

A `Timestamp` is a point; a `Period` is a **span**, which is why it is the right type for "Q3 2012" or "the month of March".

> "You can think of Period("2011", "A-DEC") as being a sort of cursor pointing to a span of time, subdivided by monthly periods." (PDA p. 381)

```console
$ python3 -c "
import pandas as pd
print(pd.period_range('2000-01', periods=3, freq='M').tolist())
p = pd.Period('2011', freq='Y-DEC')
print(p.asfreq('M', how='start'), '|', p.asfreq('M', how='end'))
idx = pd.date_range('2000-01-01', periods=3, freq='D')
ts = pd.Series([1.0, 2, 3], index=idx)
print(ts.to_period('M').index.tolist())
"
[Period('2000-01', 'M'), Period('2000-02', 'M'), Period('2000-03', 'M')]
2011-01 2011-12
[Period('2000-01', 'M'), Period('2000-01', 'M'), Period('2000-01', 'M')]
```

- **`asfreq(freq, how=)`** converts a period to a different frequency, and `how="start"`/`"end"` decides which end of the span you land on. A fiscal year `A-JUN` starting in July is the book's example: `how="start"` gives `2010-07`, `how="end"` gives `2011-06`.
- **`to_period("M")` collapses many timestamps onto one period**, which is a *grouping* operation in disguise. Three January days become three identical `2000-01` labels — perfect for grouping, dangerous as an index because it is no longer unique.
- **`to_timestamp()`** converts back, and "The to_timestamp method returns the Timestamp at the start of the period by default." (PDA p. 383)

**Divergence:** the annual alias `"A-DEC"` is now `"Y-DEC"` — `pd.Period("2011", freq="A-DEC")` raises `ValueError: Invalid frequency: A-DEC … Did you mean Y-DEC?`. Every `"A-…"` in the book's period examples has been renamed.

Period arithmetic is the reason to use periods at all: `p.asfreq("B", how="end") - 1` is "the business day before the end of the period", and the book builds "4 p.m. on the second-to-last business day of the quarter" out of exactly that (PDA p. 383). Periods understand calendars in a way that timestamps alone do not.

## Downsampling

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(100.0), index=pd.date_range('2000-01-01', periods=100, freq='D'))
print(ts.resample('ME').mean().head(3).to_string())
print(ts.resample('ME').agg(['mean','max']).head(2).round(2).to_string())
print(ts.resample('10D').ohlc().head(2).to_string())
"
2000-01-31    15.0
2000-02-29    45.0
2000-03-31    75.0
Freq: ME
             mean   max
2000-01-31  15.0  30.0
2000-02-29  45.0  59.0
             open  high   low  close
2000-01-01   0.0   9.0   0.0    9.0
2000-01-11  10.0  19.0  10.0   19.0
```

- **`resample("ME")`** is a groupby by month-end bucket, and it accepts the same aggregation vocabulary as lesson 24: a method, a list of methods, a dict, a lambda.
- **`ohlc()`** is the finance shortcut: "In finance, a popular way to aggregate a time series is to compute four values for each bucket: the first (open), last (close), maximum (high), and minimal (low) values. By using the ohlc aggregate function, you will obtain a DataFrame having columns containing these four aggregates, which are efficiently computed in a single function call" (PDA p. 391).

**Divergence:** `resample("M")` raises `ValueError: Invalid frequency: M` — the month-end alias is `"ME"` now, exactly as lesson 14 found for `date_range`. The book's `ts.resample("M").mean()` examples must be written `"ME"`, and `"A-DEC"` becomes `"YE-DEC"`.

### `closed` and `label`: which edge owns a bin

This is the subtlest part of resampling, and the book draws it:

> "The resulting time series is labeled by the timestamps from the left side of each bin. By passing label="right" you can label them with the right bin edge" (PDA p. 390)

```console
$ python3 -c "
import pandas as pd
t = pd.Series([1,2,3,4], index=pd.to_datetime(['2000-01-01 00:00','2000-01-01 00:02','2000-01-01 00:07','2000-01-01 00:12']))
print(t.resample('5min').sum().to_string())
print(t.resample('5min', closed='right', label='right').sum().to_string())
"
2000-01-01 00:00:00    3
2000-01-01 00:05:00    3
2000-01-01 00:10:00    4
Freq: 5min
2000-01-01 00:00:00    1
2000-01-01 00:05:00    2
2000-01-01 00:10:00    3
2000-01-01 00:15:00    4
Freq: 5min
```

Four points at `00:00`, `00:02`, `00:07`, `00:12`, and two different answers:

| Setting | Bin `[00:00, 00:05)` gets | Bin labelled |
| --- | --- | --- |
| default (`closed="left"`, `label="left"`) | 00:00 and 00:02 → 3 | `00:00` |
| `closed="right"`, `label="right"` | nothing (00:00 belongs to the previous, `(-00:05, 00:00]`) → 1 | `00:00` |

The `closed` argument changes **which values fall in which bucket**; `label` changes only **what the bucket is called**. Changing both at once moves data *and* renames it, which is why a report can silently disagree with another report by exactly one bucket's worth of rows.

The book's rule of thumb: for "end of period" reporting (monthly sales, daily closes), `closed="right", label="right"` matches how people talk about periods; the default (`left`) matches how programmers think about intervals.

## Upsampling

Going to a finer frequency needs a decision about what to put in the new rows:

```console
$ python3 -c "
import pandas as pd
m = pd.Series([1.0, 2.0], index=pd.date_range('2000-01-01', periods=2, freq='ME'))
print('asfreq:', m.resample('D').asfreq().head(3).tolist())
print('ffill :', m.resample('D').ffill().head(3).tolist())
"
asfreq: [1.0, nan, nan]
ffill : [1.0, 1.0, 1.0]
```

> "Upsampling is more nuanced, as before resampling you must make a decision about which end of the time span in the new frequency to place the values." (PDA p. 393)

- **`asfreq()`** puts the value at the matching label and leaves the rest `NaN` — honest, and useless for plotting.
- **`ffill()`/`bfill()`** carry values forward/backward — the standard for "monthly values shown daily".
- **`interpolate()`** draws a line between known points — invents data, sometimes defensibly.
- **`fill_value=`** on `asfreq` fills with a constant.

> "The same filling or interpolation methods available in the fillna and reindex methods are available for resampling" (PDA p. 392)

Whichever you choose, the new rows are *not observations*. Any statistic computed after upsampling inherits that; lesson 12's missing-data reasoning applies in full.

## Resampling grouped data

> "Suppose that a DataFrame contains multiple time series, marked by an additional group key column" (PDA p. 395)

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'key': ['a']*50 + ['b']*50, 'v': np.arange(100.0)}, index=pd.date_range('2000-01-01', periods=100, freq='D'))
print(df.groupby('key').resample('2ME')['v'].sum().head(4).to_dict())
"
{('a', Timestamp('2000-01-31 00:00:00')): 465.0, ('a', Timestamp('2000-03-31 00:00:00')): 760.0, ('b', Timestamp('2000-02-29 00:00:00')): 545.0, ('b', Timestamp('2000-04-30 00:00:00')): 3180.0}
```

`groupby(...).resample(...)` produces a MultiIndex `(key, timestamp)` — one series per entity, resampled independently. The rows are interleaved by group, so `.unstack("key")` (lesson 23) is the usual next step:

```python
by_key = df.groupby("key").resample("2ME")["v"].sum().unstack("key")
```

> "One constraint with using pandas.Grouper is that the time must be the index of the Series or DataFrame." (PDA p. 396)

`pd.Grouper(key="time", freq="5min")` lets you group by a *column* inside a normal `groupby`, but that column must then be a datetime column, and `resample` itself always needs a datetime **index**. That is the most common `resample` error: `KeyError`/`TypeError` because the timestamps are still a column. `set_index("time")` first, or use `Grouper`.

## Moving windows

> "An important class of array transformations used for time series operations are statistics and other functions evaluated over a sliding window or with exponentially decaying weights. This can be useful for smoothing noisy or gappy data." (PDA p. 396)

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(100.0), index=pd.date_range('2000-01-01', periods=100, freq='D'))
print('rolling(3):', ts.rolling(3).mean().head(4).tolist())
print('rolling(\"3D\"):', ts.rolling('3D').mean().head(4).tolist())
print('expanding max:', ts.expanding().max().head(3).tolist())
print('ewm:', ts.ewm(span=10).mean().head(3).round(4).tolist())
"
rolling(3): [nan, nan, 1.0, 2.0]
rolling("3D"): [0.0, 0.5, 1.0, 2.0]
expanding max: [0.0, 1.0, 2.0]
ewm: [0.0, 0.1818, 0.5122]
```

- **`rolling(3)`** is a fixed count of observations; the first two are `NaN`.
- **`rolling("3D")`** is a fixed *time* window: "The rolling function also accepts a string indicating a fixed-size time offset" (PDA p. 399) — the sentence continues that this "can be useful for irregular time series".. It includes all observations in the last three days, so the first row already has one. (In the printed book this sentence is interrupted by a margin note, which is why the quotation stops where it does.)
- **`expanding()`** is a growing window from the start — a cumulative statistic.
- **`ewm(span=10)`** is exponential weighting: every past observation counts, recent ones more.

Lesson 25 introduced these on grouped data; here the difference that matters is *which* window definition fits the data:

| Window | Use when |
| --- | --- |
| `rolling(n)` | the data is regularly sampled |
| `rolling("7D")` | the sampling is irregular (trading days, events) |
| `expanding()` | you want a running total or cumulative mean |
| `ewm(span=n)` | you want smoothing with no hard cutoff |

**Divergence:** the book's `close_px.rolling(20).mean()` example plots with `matplotlib` and uses `plt` figures (PDA p. 399, Figure 11-6). This sandbox has matplotlib, but the lesson does not reproduce the book's chart; the numbers above are the same computation.

## The resampling vocabulary

| Need | Call | Note |
| --- | --- | --- |
| monthly sums | `ts.resample("ME").sum()` | `"M"` is gone |
| several statistics | `ts.resample("ME").agg(["mean","max"])` | MultiIndex columns |
| OHLC bars | `ts.resample("5min").ohlc()` | first/last/min/max |
| bins closed on the right | `resample(freq, closed="right", label="right")` | matches human period talk |
| fill gaps when upsampling | `.ffill()` / `.interpolate()` | invents rows |
| per-entity resampling | `df.groupby(key).resample(freq)` | unstack after |
| group by a time column | `pd.Grouper(key="time", freq=...)` | needs a datetime dtype |
| periods instead of timestamps | `resample(freq, kind="period")` | period index output |
| rolling mean | `ts.rolling(n).mean()` | `NaN` prefix |
| time-based rolling | `ts.rolling("7D").mean()` | irregular-safe |

## Limits and failure modes

- **`"M"`, `"A-DEC"`, `"T"` and `"H"` aliases are gone** — use `"ME"`, `"Y-DEC"`, `"min"`, `"h"`.
- **`tz_localize` and `tz_convert` are not interchangeable**; one attaches, one translates.
- **DST creates nonexistent and ambiguous times**, and `tz_localize` raises rather than guessing.
- **Resampling a tz-aware series bins by local calendar**, so DST days are 23/25 hours.
- **`closed` changes which rows are counted; `label` only renames** — changing both moves data.
- **Upsampling invents rows**; `asfreq` leaves `NaN`, `ffill` copies, `interpolate` draws lines.
- **`resample` needs a DatetimeIndex**, not a datetime column (`set_index` or `Grouper`).
- **`to_period` makes labels non-unique**, so it is for grouping, not for an index you will join on.
- **`Period` aliases changed** (`A-DEC` → `Y-DEC`), and the old ones raise.
- **Rolling windows default to `min_periods=window`**, so the head of every series is `NaN`.
- **`pytz` is not installed** in this sandbox; `zoneinfo` covers time zone names.

## Connections

- **Lesson 9**'s label slicing works on datetime indexes and is the base of partial-date selection.
- **Lesson 12**'s missing data is what upsampling produces.
- **Lesson 14**'s `Timestamp`/`Timedelta`/`DateOffset` are the types this lesson operates on.
- **Lesson 21**'s MultiIndex is what `groupby().resample()` returns.
- **Lesson 23**'s `unstack` turns per-entity resampled series into a wide panel.
- **Lesson 24**'s aggregation vocabulary is reused verbatim by `resample`.
- **Lesson 25**'s `transform` is how a rolling mean gets added back as a column.
- **Lesson 28** treats date arithmetic and business calendars.
- **Lesson 31**'s plotting is where these series become charts.

## Check yourself

1. What is the difference between `tz_localize` and `tz_convert`?
2. Why does the UTC value change by an hour after the DST switch?
3. What happens at a spring-forward time, and what are the options?
4. What is a `Period` that a `Timestamp` is not?
5. What does `to_period("M")` do to three January days?
6. What is the difference between `closed` and `label`?
7. What does `asfreq` do when upsampling, compared with `ffill`?
8. Why does `groupby().resample()` return a MultiIndex?
9. Why must the timestamps be an index for `resample`?
10. When is `rolling("7D")` better than `rolling(7)`?

### Answers

1. `tz_localize` attaches a zone to naive wall-clock readings; `tz_convert` re-expresses already-aware instants in another zone.
2. Because the offsets differ across the DST boundary: the same wall clock is a different instant.
3. The local time does not exist; `tz_localize` raises unless you pass `nonexistent="shift_forward"`, `"shift_backward"` or a `Timedelta`.
4. A span of time (a month, a quarter) with calendar arithmetic, rather than a single instant.
5. It maps all of them to the same `2000-01` label, so the index is no longer unique.
6. `closed` decides which timestamps fall in a bin; `label` decides what the bin is called.
7. `asfreq` places values only at matching labels and leaves `NaN`s; `ffill` carries the last value forward into every new row.
8. Because the result is one resampled series per group, and the key plus the timestamp identify each row.
9. `resample` operates on the time axis; a datetime column is not an axis. Use `set_index` or `pd.Grouper(key=...)`.
10. When the observations are irregularly spaced, so a count of 7 covers an unpredictable amount of time.

## Exercises

1. Localize a naive series to `US/Eastern`, convert it to UTC, and verify the instants are equal.
2. Show the offset change across the DST boundary.
3. Reproduce the `nonexistent` error and fix it with `shift_forward`.
4. Reproduce the ambiguous-time error and resolve it with `ambiguous=True`.
5. Resample a 12-hour tz-aware series to daily and explain the local-day binning.
6. Convert a daily series to periods and back; check the labels.
7. Resample a 100-day series to month-end with `sum`, `agg(["mean","max"])` and `ohlc`.
8. Show the four-point `closed`/`label` table and explain which point moved.
9. Upsample a monthly series to daily with `asfreq`, `ffill` and `interpolate`, and compare.
10. Compute a per-key resample, unstack the result, and describe the shape.
11. Compare `rolling(3)`, `rolling("3D")`, `expanding()` and `ewm(span=10)` on one series.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| pytz wrapping | PDA p. 375 | "pandas wraps pytz’s functionality so you can ignore its API outside of the time zone names" |
| pytz dependency | PDA p. 375 | "Since pandas has a hard dependency on pytz, it isn’t necessary to install it separately." |
| tz_localize | PDA p. 376 | "Conversion from naive to localized (reinterpreted as having been observed in a particular time zone) is handled by the tz_localize method" |
| tz_convert | PDA p. 377 | "ts_eastern.tz_convert("UTC")" |
| Period as cursor | PDA p. 381 | "You can think of Period("2011", "A-DEC") as being a sort of cursor pointing to a span of time, subdivided by monthly periods." |
| to_timestamp default | PDA p. 383 | "The to_timestamp method returns the Timestamp at the start of the period by default." |
| What resampling is | PDA p. 387 | "Resampling refers to the process of converting a time series from one frequency to another. Aggregating higher frequency data to lower frequency is called downsampling, while converting lower frequency to higher frequency is called upsampling." |
| resample mean | PDA p. 388 | "ts.resample("M").mean()" |
| label=right | PDA p. 390 | "The resulting time series is labeled by the timestamps from the left side of each bin. By passing label="right" you can label them with the right bin edge" |
| OHLC | PDA p. 391 | "In finance, a popular way to aggregate a time series is to compute four values for each bucket: the first (open), last (close), maximum (high), and minimal (low) values." |
| filling on resample | PDA p. 392 | "The same filling or interpolation methods available in the fillna and reindex methods are available for resampling" |
| upsampling nuance | PDA p. 393 | "Upsampling is more nuanced, as before resampling you must make a decision about which end of the time span in the new frequency to place the values." |
| Grouped time series | PDA p. 395 | "Suppose that a DataFrame contains multiple time series, marked by an additional group key column" |
| Grouper constraint | PDA p. 396 | "One constraint with using pandas.Grouper is that the time must be the index of the Series or DataFrame." |
| moving windows | PDA p. 396 | "An important class of array transformations used for time series operations are statistics and other functions evaluated over a sliding window or with exponentially decaying weights." |
| time-offset rolling | PDA p. 399 | "The rolling function also accepts a string indicating a fixed-size time offset" |
