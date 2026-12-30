# Date ranges, frequencies and shifting

A `datetime64` column becomes useful the moment it is an *index*: then pandas can slice it by year, align two series on their dates, and generate missing dates for you. This lesson is the machinery that makes that work — `DatetimeIndex` as a container, `date_range` as a generator, offsets as calendar rules, and `shift` as the move that either slides values or slides time.

The book states the frequency idea crisply:

> "Frequencies in pandas are composed of a base frequency and a multiplier." (PDA p. 370)

and defines the harder half:

> "Some frequencies describe points in time that are not evenly spaced. For example, "M" (calendar month end) and "BM" (last business/weekday of month) depend on the number of days in a month and, in the latter case, whether the month ends on a weekend or not. We refer to these as anchored offsets." (PDA p. 371)

The Cookbook explains why a `Timedelta` cannot do that job:

> "However, a pd.Timedelta cannot be used to offset a date or datetime by say one month because a month does not always represent the same duration of time." (PCB p. 301)

## A DatetimeIndex is a container with opinions

```console
$ python3 -c "
import pandas as pd, numpy as np
rng = pd.date_range('2000-01-01', periods=5, freq='D')
ts = pd.Series(np.arange(5.), index=rng)
print(ts.index)
print('dtype', ts.index.dtype, '| freqstr', ts.index.freqstr)
print('align', (ts + ts[::2]).tolist())
"
DatetimeIndex(['2000-01-01', '2000-01-02', '2000-01-03', '2000-01-04', '2000-01-05'], dtype='datetime64[us]', freq='D')
dtype datetime64[us] | freqstr D
align [0.0, nan, 4.0, nan, 8.0]
```

Two things to notice. Alignment works exactly as it does for any index — only matching dates add, everything else is `NaN`, which is the behaviour lesson 12 taught and lesson 22 exploited for joins. And the dtype is **`datetime64[us]`**, microsecond resolution, not the `datetime64[ns]` the book prints (PDA p. 362):

> "pandas stores timestamps using NumPy's datetime64 data type at the nanosecond resolution"

**Divergence:** pandas 3 no longer fixes the resolution at nanoseconds; a range built from second-resolution input stays at `us`. Nothing in this lesson depends on the resolution, but code that assumes `ns` (for example, adding integers to timestamps to mean nanoseconds) breaks.

## Selecting by partial date strings

The signature feature of a datetime index is that a *prefix* of a date is a valid key:

```console
$ python3 -c "
import pandas as pd, numpy as np
long = pd.Series(np.arange(400.), index=pd.date_range('2000-01-01', periods=400))
print('year 2001 rows:', long.loc['2001'].shape)
print('month:', long.loc['2001-05'].shape)
ts = pd.Series(np.arange(5.), index=pd.date_range('2000-01-01', periods=5))
print('slice', ts['2000-01-02':'2000-01-04'].tolist())
print('open slice', ts['2000-01-03':].tolist())
print('truncate', ts.truncate(after='2000-01-03').tolist())
"
year 2001 rows: (365,)
month: (31,)
slice [1.0, 2.0, 3.0]
open slice [2.0, 3.0, 4.0]
truncate [0.0, 1.0, 2.0]
```

That is what the book means by:

> "For longer time series, a year or only a year and month can be passed to easily select slices of data" (PDA p. 363)

Two rules keep this predictable. Slices are **label-inclusive on both ends** — unlike positional slicing, `'2000-01-02':'2000-01-04'` returns three rows. And slices on a sorted datetime index do not require the endpoints to exist: `ts['2000-01-02 12:00':'2000-01-04 12:00']` still selects the rows in between, because pandas is doing a range query, not a key lookup (PDA p. 364).

`truncate` is the same operation spelled as a method, and it reads better when the endpoints are computed:

> "There is an equivalent instance method, truncate, that slices a Series between two dates" (PDA p. 365)

## Duplicate timestamps change the return type

Real event data has two rows in the same second:

```console
$ python3 -c "
import pandas as pd
dup = pd.Series([1, 2, 3, 4], index=pd.to_datetime(['2000-01-01','2000-01-02','2000-01-02','2000-01-03']))
print('is_unique:', dup.index.is_unique)
print('unique key ->', dup['2000-01-01'])
print('duplicate key ->'); print(dup['2000-01-02'])
print('groupby level=0:', dup.groupby(level=0).mean().to_dict())
"
is_unique: False
unique key -> 1
duplicate key -> 
2000-01-02    2
2000-01-02    3
dtype: int64
groupby level=0: {Timestamp('2000-01-01'): 1.0, Timestamp('2000-01-02'): 2.5, Timestamp('2000-01-03'): 4.0}
```

This is the trap the book points at:

> "Indexing into this time series will now either produce scalar values or slices, depending on whether a timestamp is duplicated" (PDA p. 366)

A lookup that sometimes returns a scalar and sometimes a Series is a bug waiting to happen in any function that does not check `is_unique` first. The fix the book gives — `dup_ts.groupby(level=0).mean()` — is the right instinct: aggregate to unique timestamps before you index.

**Divergence:** with a duplicated index, even a *slice* written as `dup['2000-01-01':'2000-01-01']` now raises `DateParseError: Unknown datetime string format` because pandas tries to parse the whole key as one label. Use `.loc['2000-01-01']` or deduplicate first.

## `date_range`: the generator

```console
$ python3 -c "
import pandas as pd
print('start+periods:', pd.date_range(start='2012-04-01', periods=3).tolist())
print('end+periods:', pd.date_range(end='2012-06-01', periods=3).tolist())
print('start+end:', pd.date_range('2000-01-01', '2000-01-05').tolist())
print('4h:', pd.date_range('2000-01-01', periods=3, freq='4h').tolist())
print('90min:', pd.date_range('2000-01-01 09:30', periods=3, freq='90min').tolist())
print('B:', pd.date_range('2000-01-01', periods=3, freq='B').tolist())
print('ME:', pd.date_range('2000-01-31', periods=3, freq='ME').tolist())
print('QE-DEC:', pd.date_range('2012-01-01', periods=3, freq='QE-DEC').tolist())
print('W-FRI:', pd.date_range('2000-01-01', periods=3, freq='W-FRI').tolist())
print('normalize:', pd.date_range('2012-01-01 09:30', periods=2, freq='D', normalize=True).tolist())
"
start+periods: [Timestamp('2012-04-01 00:00:00'), Timestamp('2012-04-02 00:00:00'), Timestamp('2012-04-03 00:00:00')]
end+periods: [Timestamp('2012-05-30 00:00:00'), Timestamp('2012-05-31 00:00:00'), Timestamp('2012-06-01 00:00:00')]
start+end: [Timestamp('2000-01-01 00:00:00'), Timestamp('2000-01-02 00:00:00'), Timestamp('2000-01-03 00:00:00'), Timestamp('2000-01-04 00:00:00'), Timestamp('2000-01-05 00:00:00')]
4h: [Timestamp('2000-01-01 00:00:00'), Timestamp('2000-01-01 04:00:00'), Timestamp('2000-01-01 08:00:00')]
90min: [Timestamp('2000-01-01 09:30:00'), Timestamp('2000-01-01 11:00:00'), Timestamp('2000-01-01 12:30:00')]
B: [Timestamp('2000-01-03 00:00:00'), Timestamp('2000-01-04 00:00:00'), Timestamp('2000-01-05 00:00:00')]
ME: [Timestamp('2000-01-31 00:00:00'), Timestamp('2000-02-29 00:00:00'), Timestamp('2000-03-31 00:00:00')]
QE-DEC: [Timestamp('2012-03-31 00:00:00'), Timestamp('2012-06-30 00:00:00'), Timestamp('2012-09-30 00:00:00')]
W-FRI: [Timestamp('2000-01-07 00:00:00'), Timestamp('2000-01-14 00:00:00'), Timestamp('2000-01-21 00:00:00')]
normalize: [Timestamp('2012-01-01 00:00:00'), Timestamp('2012-01-02 00:00:00')]
```

Read those outputs as answers to design questions:

- **`end` + `periods` counts backwards**, which is how you build "the last 20 trading days" (PDA p. 368).
- **`"B"` skipped 1 and 2 January 2000** because they were Saturday and Sunday. Business frequency is a calendar, not an arithmetic step.
- **`"ME"` gave 29 February**, because 2000 is a leap year; an anchored month-end knows that, a `Timedelta(days=30)` does not.
- **`"W-FRI"` started on 7 January**, the first Friday at or after the start date.
- **`normalize=True`** zeroed the 09:30 time, which is how you turn event timestamps into daily buckets without losing rows.

### Frequencies and their aliases

| Alias | Meaning | Notes |
| --- | --- | --- |
| `D`, `B` | calendar day, business day | `B` skips weekends |
| `W-MON` … `W-SUN` | weekly, anchored on a weekday | anchor is required in practice — pick one |
| `WOM-1FRI` … `WOM-4FRI` | *n*-th weekday of the month | book's example is `WOM-3FRI` |
| `h`, `min`, `s` | sub-daily | `H`, `T` and `S` are retired |
| `ME`, `BME` | month end, business month end | `M` and `BM` are retired |
| `MS`, `BMS` | month start, business month start | |
| `QE-DEC`, `BQE-DEC` | quarter end anchored on December | `Q` alone is retired |
| `QS-DEC` | quarter start | |
| `YE-DEC`, `BYE-DEC` | year end anchored on December | `Y` and `A` are retired |
| `YS-DEC` | year start | |
| `4h`, `90min`, `2D` | multiplier + base | "a base frequency and a multiplier" |

**Divergence — the retired aliases are a hard error now, and the messages disagree:**

```console
$ python3 -c "
import pandas as pd
for alias in ['M', 'H', 'Y-DEC']:
    try:
        pd.date_range('2000-01-01', periods=2, freq=alias)
    except ValueError as e:
        print(alias, '->', e)
"
M -> Invalid frequency: M. Failed to parse with error message: ValueError("'M' is no longer supported for offsets. Please use 'ME' instead.")
H -> Invalid frequency: H. Failed to parse with error message: ValueError('Invalid frequency: H. Did you mean h?') Did you mean h?
Y-DEC -> Invalid frequency: Y-DEC. Failed to parse with error message: ValueError("'Y-DEC' is no longer supported for offsets. Please use 'YE-DEC' instead.")
```

Note the inconsistency worth memorising: `"Y-DEC"` is invalid for **offsets** but still valid for **periods** (`pd.Period("2011", freq="Y-DEC")` from lesson 28 works). Two alias namespaces, one string, different rules.

> "Putting an integer before the base frequency creates a multiple" (PDA p. 370)

so `freq="4h"` and `freq=Hour(4)` are the same request, expressed two ways. The object form matters when the multiplier is computed.

### Anchored, and week-of-month

```console
$ python3 -c "
import pandas as pd
print([str(d.date()) for d in pd.date_range('2012-01-01', '2012-09-01', freq='WOM-3FRI')])
print(pd.date_range('2000-01-01', periods=3, freq='W-FRI').tolist())
"
['2012-01-20', '2012-02-17', '2012-03-16', '2012-04-20', '2012-05-18', '2012-06-15', '2012-07-20', '2012-08-17']
[Timestamp('2000-01-07 00:00:00'), Timestamp('2000-01-14 00:00:00'), Timestamp('2000-01-21 00:00:00')]
```

The third Friday is the 20th in January but the 17th in February — that is the whole point of an anchored frequency, and the reason "three months later" and "same weekday next quarter" are different operations. The book's reason for showcasing it:

> "One useful frequency class is "week of month," starting with WOM. This enables you to get dates like the third Friday of each month" (PDA p. 371)

## Offsets: calendar rules as objects

```console
$ python3 -c "
import pandas as pd
from pandas.tseries.offsets import Day, MonthEnd
now = pd.Timestamp('2011-11-17')
print('+3 Day:', now + 3 * Day())
print('+MonthEnd:', now + MonthEnd(), '| +MonthEnd(2):', now + MonthEnd(2))
print('rollforward:', MonthEnd().rollforward(now), '| rollback:', MonthEnd().rollback(now))
print('onOffset:', MonthEnd().is_on_offset(pd.Timestamp('2011-11-30')), MonthEnd().is_on_offset(now))
"
+3 Day: 2011-11-20 00:00:00
+MonthEnd: 2011-11-30 00:00:00 | +MonthEnd(2): 2011-12-31 00:00:00
rollforward: 2011-11-30 00:00:00 | rollback: 2011-10-31 00:00:00
onOffset: True False
```

This is the sentence to keep:

> "If you add an anchored offset like MonthEnd, the first increment will "roll forward" a date to the next date according to the frequency rule" (PDA p. 373)

`MonthEnd(2)` is **two month-ends forward**, not "the end of the month two months from now" — from 17 November the first increment is 30 November, the second is 31 December. Chaining `+ MonthEnd(1)` twice gives the same answer; `+ MonthEnd(2)` does it in one step and is not the same as `+ pd.DateOffset(months=2)` (which lands on 17 January).

### Anchored offsets applied to a whole Series

The Cookbook's recipe applies a `DateOffset` to a Series in one line:

```console
$ python3 -c "
import pandas as pd
ser = pd.Series(pd.to_datetime(['2024-01-29', '2024-01-30', '2024-01-31']))
print((ser + pd.DateOffset(months=1)).dt.strftime('%Y-%m-%d').tolist())
print((pd.Timestamp('2024-01-01') + pd.DateOffset(months=1, days=2, hours=3)).isoformat())
"
['2024-02-29', '2024-02-29', '2024-02-29']
2024-02-03T03:00:00
```

All three January dates collapse onto 29 February, because February 2024 has no 30th or 31st:

> "For dates that wouldn't exist (e.g., trying to shift January 30 to February 30), pd.DateOffset will try and match to the closest date that does exist within the target month" (PCB p. 302)

**Divergence:** that operation is fine for `pd.DateOffset`, but a *vectorised* offset class like `MonthEnd` added to a Series raises in pandas 3:

```console
$ python3 -c "
import pandas as pd
from pandas.tseries.offsets import MonthEnd
s = pd.Series([1.0, 2.0], index=pd.date_range('2012-01-01', periods=2))
try:
    s + MonthEnd(1)
except TypeError as e:
    print('TypeError:', e)
print('index form:', (s.index + MonthEnd(1)).tolist())
"
TypeError: Concatenation operation is not implemented for NumPy arrays, use np.concatenate() instead. Please do not rely on this error; it may not be given on all Python implementations.
index form: [Timestamp('2012-01-31 00:00:00'), Timestamp('2012-01-31 00:00:00')]
```

Offset the **index**, not the Series, when the values should stay put and only the labels move.

### Business-day arithmetic

```console
$ python3 -c "
import pandas as pd
ser = pd.Series(pd.to_datetime(['2024-01-01', '2024-01-02', '2024-01-03']))
print((ser + pd.offsets.BDay(3)).dt.strftime('%Y-%m-%d %a').tolist())
print((ser + pd.offsets.CustomBusinessDay(n=3, weekmask='Mon Tue Wed Thu')).dt.strftime('%Y-%m-%d').tolist())
"
['2024-01-04 Thu', '2024-01-05 Fri', '2024-01-08 Mon']
['2024-01-04', '2024-01-08', '2024-01-09']
```

The first line reproduces the book's worked example: Monday + 3 business days is Thursday, and Wednesday's jump crosses a weekend into Monday. The second uses a four-day week, and the results shift again:

> "If you work with a business that has different business days from Monday to Friday, you could use the pd.offsets.CustomBusinessDay to set up your own rules for how offsetting should work." (PCB p. 304)

## `shift`: moving values versus moving time

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(1., 6.), index=pd.date_range('2000-01-01', periods=5))
print('shift(1):', ts.shift(1).tolist())
print('shift(-2):', ts.shift(-2).tolist())
print('diff:', ts.diff().tolist())
print('pct_change:', ts.pct_change().round(4).tolist())
print('pct_change(2):', ts.pct_change(2).round(4).tolist())
ms = pd.Series([-0.117388, -0.517795, -0.066748, 0.838639], index=pd.date_range('2000-01-31', periods=4, freq='ME'))
print('shift(2, freq=ME):'); print(ms.shift(2, freq='ME'))
"
shift(1): [nan, 1.0, 2.0, 3.0, 4.0]
shift(-2): [3.0, 4.0, 5.0, nan, nan]
diff: [nan, 1.0, 1.0, 1.0, 1.0]
pct_change: [nan, 1.0, 0.5, 0.3333, 0.25]
pct_change(2): [nan, nan, 2.0, 1.0, 0.6667]
shift(2, freq=ME):
2000-03-31   -0.117388
2000-04-30   -0.517795
2000-05-31   -0.066748
2000-06-30    0.838639
Freq: ME, dtype: float64
```

The distinction the book draws is the whole lesson in one sentence:

> "Because naive shifts leave the index unmodified, some data is discarded. Thus if the frequency is known, it can be passed to shift to advance the timestamps instead of simply the data" (PDA p. 372)

- `shift(1)` keeps every label and pushes the *values* down, manufacturing a `NaN`.
- `shift(2, freq="ME")` keeps every *value* and pushes the labels forward two month-ends, manufacturing no `NaN` at all.
- `shift(2, freq="ME")` is the one you want when "this quarter's number versus last quarter's" must line up by date; `shift(1)` is the one you want when you need the previous row of a sparse series.

Also note `diff()` and `pct_change()` are the idiomatic forms of the two manual expressions you would otherwise write:

> "A common use of shift is computing consecutive percent changes in a time series or multiple time series as DataFrame columns. This expression is: ts / ts.shift(1) - 1" (PDA p. 372)

**Divergence:** the manual expression is now dangerous when the previous value is zero — `ts/ts.shift(1)-1` yields `inf` where `pct_change()` yields `inf` too but warns nothing; and `pct_change(fill_method="pad")`, which the book's era accepted, raises `ValueError: fill_method must be None; got fill_method='pad'.` Gaps are no longer forward-filled implicitly.

## Limits and failure modes

- **`ns` resolution is not guaranteed** any more; the dtype follows the input resolution.
- **Retired aliases are hard errors**: `M`, `H`, `T`, `S`, `Y`, `A`, `Q`, `BM` — use `ME`, `h`, `min`, `s`, `YE`, `QE`, `BME`.
- **Alias namespaces differ**: `Y-DEC` fails for offsets, works for periods.
- **`MonthEnd(n)` is not `DateOffset(months=n)`**; one counts month-ends, the other does calendar-month arithmetic from the anchor day.
- **`DateOffset` clamps to the last valid day** (31 January + 1 month = 29 February), silently, which is right for reports and wrong for expiry dates.
- **Offsets on a Series may raise** for vectorised offset classes; offset the index instead.
- **Partial-string slicing requires a sorted index**; on unsorted data it raises or silently returns nothing.
- **Duplicate timestamps** make lookups return Series instead of scalars, and break slice parsing.
- **`shift` without `freq`** manufactures `NaN`s; `shift` with `freq` moves labels and keeps values.
- **`diff`/`pct_change` on a zero baseline** produce `inf`, not `NaN`.
- **`date_range` with three arguments** (`start`, `end`, `freq`) is fine, but you cannot pass `start`, `end`, `periods` and `freq` all at once — one of the four is always redundant.

## Connections

- **Lesson 14** introduced `Timestamp`, `Timedelta` and the four time types; this lesson turns them into an index.
- **Lesson 12**'s `NaN` is what `shift` manufactures and what `pct_change` propagates.
- **Lesson 22**'s alignment/join machinery is the same alignment shown in the first transcript.
- **Lesson 23** parsed macrodata dates into a `PeriodIndex`; lesson 28 does the period side.
- **Lesson 26**'s `groupby(level=0)` is exactly the deduplication trick for duplicate timestamps.
- **Lesson 28** localises these indexes to zones and converts them to periods.
- **Lesson 29** resamples on the frequencies introduced here.
- **Lesson 30** builds windows over the shifted series produced here.

## Check yourself

1. Why is `datetime64[us]` printed where the book prints `datetime64[ns]`?
2. What is `ts['2001-05']` selecting, and what kind of operation is it?
3. Are datetime slices endpoint-inclusive?
4. Why can a datetime slice have endpoints that are not in the index?
5. What does `is_unique == False` change about `ts[key]`?
6. How do you collapse duplicate timestamps into one row each?
7. What are the three ways to call `date_range`?
8. What does the `freq="B"` calendar skip?
9. Which alias replaced `"M"`, and which replaced `"H"`?
10. What argument makes `date_range` zero out the time of day?
11. What is the difference between `MonthEnd(2)` and `DateOffset(months=2)`?
12. What does `shift(1)` do that `shift(1, freq="D")` does not?

### Answers

1. pandas 3 keeps the input's resolution instead of forcing nanoseconds.
2. All rows in May 2001 — a partial-string range selection, not a key lookup.
3. Yes, both ends, unlike positional slicing.
4. Because it is a range query over a sorted index, so the endpoints only need to be *between* existing labels.
5. Lookups return a Series (all matching rows) instead of a scalar, and slice parsing can break.
6. `groupby(level=0)` plus an aggregation such as `mean()`.
7. `start`+`periods`, `end`+`periods`, `start`+`end` (freq optional, defaults to `D`).
8. Saturdays and Sundays (and nothing else — it is not a holiday calendar).
9. `"ME"` for month end; `"h"` for hourly.
10. `normalize=True`.
11. `MonthEnd(2)` counts two month-ends forward from any date; `DateOffset(months=2)` keeps the day-of-month and clamps if it does not exist.
12. `shift(1)` keeps labels and moves values (creating `NaN`s); `shift(1, freq="D")` keeps values and moves labels.

## Exercises

1. Build a `DatetimeIndex` of 400 days and select one year and one month with partial strings; print the row counts.
2. Show that `'2000-01-02':'2000-01-04'` returns three rows and explain why the right end is included.
3. Build a Series with a duplicated date, show `is_unique`, and both lookup behaviours.
4. Aggregate that duplicated Series with `groupby(level=0).mean()` and compare with `.sum()`.
5. Generate the first three month-ends after 2000-01-01 and confirm leap-year February.
6. Generate the third Friday of each month for 2012 with `WOM-3FRI`.
7. Trigger all three retired-alias errors and fix each.
8. Compute 4 p.m. on each month-end with an offset chain.
9. Reproduce the book's `BDay(3)` example, then redo it with a four-day working week.
10. Show `shift(2)` versus `shift(2, freq="ME")` on the same four-row monthly series and explain which `NaN`s disappeared.
11. Compute `diff()` and `pct_change()` for a series containing a zero and explain the `inf`.
12. Offset the index rather than the Series and explain why the values stay aligned.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Frequencies are base × multiplier | PDA p. 370 | "Frequencies in pandas are composed of a base frequency and a multiplier." |
| Anchored offsets | PDA p. 371 | "Some frequencies describe points in time that are not evenly spaced." |
| Alias + integer | PDA p. 370 | "Putting an integer before the base frequency creates a multiple" |
| WOM example | PDA p. 371 | "One useful frequency class is “week of month,” starting with WOM." |
| Roll forward | PDA p. 373 | "If you add an anchored offset like MonthEnd, the first increment will “roll forward” a date to the next date according to the frequency rule" |
| Nanosecond storage | PDA p. 362 | "pandas stores timestamps using NumPy's datetime64 data type at the nanosecond resolution" |
| Partial selection | PDA p. 363 | "For longer time series, a year or only a year and month can be passed to easily select slices of data" |
| Range slice endpoints | PDA p. 364 | "Because most time series data is ordered chronologically, you can slice with time­ stamps not contained in a ti" |
| truncate | PDA p. 365 | "There is an equivalent instance method, truncate, that slices a Series between two dates" |
| Duplicate lookup | PDA p. 366 | "Indexing into this time series will now either produce scalar values or slices, depend­ ing on whether a timestamp is duplicated" |
| date_range end+periods | PDA p. 368 | "If you pass only a start or end date, you must pass a number of periods to generate" |
| shift rationale | PDA p. 372 | "Because naive shifts leave the index unmodified, some data is discarded. Thus if the frequency is known, it can be passed to shift to advance the timestamps instead of simply the data" |
| pct_change expression | PDA p. 372 | "A common use of shift is computing consecutive percent changes in a time series or multiple time series as DataFrame columns." |
| Timedelta cannot do months | PCB p. 301 | "However, a pd.Timedelta cannot be used to offset a date or datetime by say one month because a month does not always represent the same duration of time." |
| DateOffset clamps | PCB p. 302 | "For dates that wouldn’t exist (e.g., trying to shift January 30 to February 30), pd.DateOffset will try and match to the closest date that does exist within the target month" |
| CustomBusinessDay | PCB p. 304 | "If you work with a business that has different business days from Monday to Friday, you could use the pd.offsets.CustomBusinessDay to set up your own rules for how offsetting should work." |
| DatetimeIndex is a subclass | PCB p. 305 | "If you happen to create a pd.Index using datetime data, it ends up being represented as a special subclass called a pd.DatetimeIndex." |
