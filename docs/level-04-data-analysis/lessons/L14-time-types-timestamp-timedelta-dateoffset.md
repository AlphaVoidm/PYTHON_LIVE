# Time types: Timestamp, Timedelta, DateOffset

Time is the column that breaks pipelines. Not because pandas lacks tools — it has more than any other part of the library — but because "a date" is at least four different things (an instant, a calendar day, a local wall-clock time, and a duration), and pandas has a distinct type for each.

The book's opening defines the object of study:

> "Time series data is an important form of structured data in many different fields, such as finance, economics, ecology, neuroscience, and physics. Anything that is recorded repeatedly at many points in time forms a time series." (PDA p. 357)

And its taxonomy of regularity: "Many time series are fixed frequency, which is to say that data points occur at regular intervals according to some rule, such as every 15 seconds, every 5 minutes, or once per month. Time series can also be irregular without a fixed unit of time or offset between units." (PDA p. 357)

Everything below is about keeping those two cases apart.

## The four types

| Type | What it is | Example | Missing |
| --- | --- | --- | --- |
| `Timestamp` | one instant | `pd.Timestamp("2011-01-07")` | `NaT` |
| `Timedelta` | a duration | `pd.Timedelta("12 days")` | `NaT` |
| `DatetimeIndex` | an axis of instants | `pd.date_range(...)` | `NaT` |
| `DateOffset` | a calendar rule | `MonthEnd()`, `BDay(1)` | — |

`Timestamp` is pandas' subclass of Python's `datetime`, and it interoperates with the standard library:

```console
$ python3 -c "
from datetime import datetime, timedelta
import pandas as pd
print(datetime(2011, 1, 7) + timedelta(12))
print(pd.Timestamp('2011-01-07') + pd.Timedelta('12 days'))
print(pd.Timestamp('2011-01-07').day_name())
"
2011-01-19 00:00:00
2011-01-19 00:00:00
Friday
```

"You can add (or subtract) a timedelta or multiple thereof to a datetime object to yield a new shifted object" (PDA p. 359) — and the arithmetic is not commutative in the way people expect once time zones or daylight saving enter (lesson 20).

```console
$ python3 -c "
import pandas as pd
ts = pd.Timestamp('2011-01-07')
print(ts.year, ts.month, ts.day, ts.day_of_week, ts.is_month_end)
print(pd.Timestamp('2012-01-31').is_month_end, pd.Timestamp('2012-01-30').is_month_end)
"
2011 1 7 4 False
True False
```

These accessors (`year`, `month`, `day`, `day_of_week`, `day_name()`, `quarter`, `is_month_end`, `is_leap_year`, and about thirty more) are the reason to parse a date at all: a string has no `.day_of_week`.

**Divergence:** `Timestamp.dayofweek` now emits `Pandas4Warning: Timestamp.dayofweek is deprecated ... Use Timestamp.day_of_week instead`. The snake-cased names are the supported spelling in pandas 3; the old spellings still work and warn.

## Parsing: `to_datetime`, and the pandas-3 rule change

```console
$ python3 -c "
import pandas as pd
idx = pd.to_datetime(['2011-07-06', '2011-08-06', None])
print(idx.tolist(), idx.dtype)
print(pd.isna(idx).tolist())
"
[Timestamp('2011-07-06 00:00:00'), Timestamp('2011-08-06 00:00:00'), NaT] datetime64[us]
[False, False, True]
```

"It also handles values that should be considered missing (None, empty string, etc.)" (PDA p. 361) — and "NaT (Not a Time) is pandas's null value for timestamp data." The `us` in `datetime64[us]` is microseconds; the book's pandas printed `datetime64[ns]`. Unit inference is new, and it matters when you compare dtypes across machines.

The book's warning about permissive parsing is still the best summary of the risk:

> "dateutil.parser is a useful but imperfect tool. Notably, it will recognize some strings as dates that you might prefer that it didn't; for example, "42" will be parsed as the year 2042 with today's calendar date." (PDA p. 361)

Now the important change. In the book's pandas, `pd.to_datetime` happily inferred the format per element. In pandas 3 it **refuses** when the strings disagree:

```console
$ python3 -c "
import pandas as pd
try:
    pd.to_datetime(['2011-07-06 12:00:00', '2011-08-06'])
except ValueError as e:
    print('ValueError:', str(e).splitlines()[0])
print(pd.to_datetime(['2011-07-06 12:00:00', '2011-08-06'], format='ISO8601').tolist())
print(pd.to_datetime(['2011-07-06 12:00:00', '2011-08-06'], format='mixed').tolist())
"
ValueError: time data "2011-08-06" doesn't match format "%Y-%m-%d %H:%M:%S". You might want to try:
[Timestamp('2011-07-06 12:00:00'), Timestamp('2011-08-06 00:00:00')]
[Timestamp('2011-07-06 12:00:00'), Timestamp('2011-08-06 00:00:00')]
```

This is a *good* change dressed as an inconvenience: mixed formats in one column are almost always a data-quality signal (two exporters, two locales, or a hand-edited row), and the error names the offending string. The three escapes:

| Situation | Call |
| --- | --- |
| All ISO-8601, mixed precision | `format="ISO8601"` |
| Genuinely per-row formats | `format="mixed"` |
| Known, single format | `format="%d/%m/%Y"` |
| Some rows unparseable | `errors="coerce"` → `NaT` |

```console
$ python3 -c "
import pandas as pd
print(pd.to_datetime('06/07/2011', dayfirst=True))
print(pd.to_datetime('06/07/2011', format='%d/%m/%Y'))
print(pd.to_datetime(['2011-07-06', 'not a date'], errors='coerce').tolist())
"
2011-07-06 00:00:00
2011-07-06 00:00:00
[Timestamp('2011-07-06 00:00:00'), NaT]
```

`06/07/2011` is July 6th under `dayfirst=True` and June 7th without it. There is no way for pandas to know which you meant, which is why lesson 15 insists you pass `parse_dates` and `dayfirst` explicitly at load time.

## A DatetimeIndex is an axis, not a column

"Under the hood, these datetime objects have been put in a DatetimeIndex" (PDA p. 362). Once the index is a DatetimeIndex, dates become labels:

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.date_range('2011-01-01', periods=4, freq='D'))
print(ts['2011-01-03'])
print(ts['2011-01'].tolist())
print(ts['2011-01-02':'2011-01-03'].tolist())
"
3.0
[1.0, 2.0, 3.0, 4.0]
[2.0, 3.0]
```

> "As a convenience, you can also pass a string that is interpretable as a date" (PDA p. 363)

> "For longer time series, a year or only a year and month can be passed to easily select slices of data" (PDA p. 363)

Partial-string indexing (`'2011'`, `'2011-01'`, `'2011-01-03'`) works **only** when the index is a DatetimeIndex, and it is the single biggest practical reason to set one. Note the difference from lesson 9: `ts['2011-01-02':'2011-01-03']` is label slicing, so both ends are included.

Arithmetic aligns on the dates, exactly as lesson 9 taught for any index: "Like other Series, arithmetic operations between differently indexed time series automatically align on the dates" (PDA p. 362). A missing date on one side becomes `NaN`, not an error. That is the mechanism behind every "why is my time series half empty" question.

## Generating dates: `date_range`

```console
$ python3 -c "
import pandas as pd
print(pd.date_range('2012-04-01', periods=3).tolist())
print(pd.date_range('2000-01-01', periods=3, freq='5h').tolist())
print(pd.date_range('2012-01-01', periods=3, freq='MS').tolist())
print(pd.date_range('2012-01-01', periods=3, freq='ME').tolist())
print(pd.date_range('2012-01-01', periods=3, freq='W-MON').tolist())
"
[Timestamp('2012-04-01 00:00:00'), Timestamp('2012-04-02 00:00:00'), Timestamp('2012-04-03 00:00:00')]
[Timestamp('2000-01-01 00:00:00'), Timestamp('2000-01-01 05:00:00'), Timestamp('2000-01-01 10:00:00')]
[Timestamp('2012-01-01 00:00:00'), Timestamp('2012-02-01 00:00:00'), Timestamp('2012-03-01 00:00:00')]
[Timestamp('2012-01-31 00:00:00'), Timestamp('2012-02-29 00:00:00'), Timestamp('2012-03-31 00:00:00')]
[Timestamp('2012-01-02 00:00:00'), Timestamp('2012-01-09 00:00:00'), Timestamp('2012-01-16 00:00:00')]
```

> "By default, pandas.date_range generates daily timestamps. If you pass only a start or end date, you must pass a number of periods to generate" (PDA p. 368)

Five frequency codes cover ninety percent of real work:

| Alias | Meaning | First date from `2012-01-01` |
| --- | --- | --- |
| `"D"` | calendar day | 2012-01-01 |
| `"h"` | hour | 2012-01-01 00:00 |
| `"B"` | business day | 2012-01-02 (Monday) |
| `"MS"` / `"ME"` | month start / month end | 2012-01-01 / 2012-01-31 |
| `"W-MON"` | weekly, anchored on Monday | 2012-01-02 |

**Two alias divergences** that break old code in pandas 3:

- `freq="H"` was renamed to `"h"` — the uppercase form warns or fails depending on the call.
- `freq="M"` now raises `ValueError: Invalid frequency: M` — month-end must be written `"ME"`. The old `"M"` meant "month end", which nobody could remember, so pandas split it into `"MS"` (start) and `"ME"` (end) and removed the ambiguous alias.

"The `T` here stands for minutes" (PDA p. 373) — and it too has been renamed (`"min"`), for the same reason: single letters that are easy to confuse.

## Frequencies and offsets are the same thing

> "Frequencies in pandas are composed of a base frequency and a multiplier. Base frequencies are typically referred to by a string alias, like "M" for monthly or "H" for hourly. For each base frequency, there is an object referred to as a date offset." (PDA p. 370)

So `freq="5h"` is the string form of `Hour(5)`. The object form is what you need when the rule is not a fixed number of seconds:

> "Some frequencies describe points in time that are not evenly spaced. For example, "M" (calendar month end) and "BM" (last business/weekday of month) depend on the number of days in a month and, in the latter case, whether the month ends on a weekend or not. We refer to these as anchored offsets." (PDA p. 371)

```console
$ python3 -c "
import pandas as pd
from pandas.tseries.offsets import BDay, MonthEnd, Hour
ts = pd.Timestamp('2012-01-31')
print('MonthEnd(1):', ts + MonthEnd(1))
print('MonthEnd(2):', ts + MonthEnd(2))
print('BDay(1) from a Friday:', pd.Timestamp('2012-01-06') + BDay(1))
print('Hour(4):', pd.Timestamp('2012-01-01') + Hour(4))
"
MonthEnd(1): 2012-02-29 00:00:00
MonthEnd(2): 2012-03-31 00:00:00
BDay(1) from a Friday: 2012-01-09 00:00:00
Hour(4): 2012-01-01 04:00:00
```

Three things to read off that:

- **`MonthEnd(1)` from January 31st gives February 29th**, not March 31st. Adding "one month end" moves to the *next* anchor, even when you are already on one.
- **`BDay(1)` from Friday January 6th gives Monday the 9th**, skipping the weekend — and it does not know about holidays. That is what `CustomBusinessDay` and a holiday calendar are for.
- **`Hour(4)` is plain arithmetic**, because hours are evenly spaced.

`rollforward` and `rollback` answer the other question — "snap this arbitrary date to the nearest anchor":

```console
$ python3 -c "
import pandas as pd
from pandas.tseries.offsets import MonthEnd
d = pd.Timestamp('2012-02-15')
print('rollforward:', MonthEnd().rollforward(d))
print('rollback:', MonthEnd().rollback(d))
"
rollforward: 2012-02-29 00:00:00
rollback: 2012-01-31 00:00:00
```

The book uses it exactly this way, as a `groupby` key: `ts.groupby(MonthEnd().rollforward).mean()` (PDA p. 374) — snapping every timestamp to its month end and aggregating. It then points out, fairly, that resample does this faster, and that is lesson 27's subject.

## Shifting: moving data without moving labels

> "Shifting refers to moving data backward and forward through time. Both Series and DataFrame have a shift method for doing naive shifts forward or backward, leaving the index unmodified" (PDA p. 371)

```console
$ python3 -c "
import pandas as pd
ts = pd.Series([1.0, 2.0, 3.0], index=pd.date_range('2011-01-01', periods=3, freq='D'))
print(ts.shift(1).to_string())
print(ts.shift(1, freq='D').to_string())
"
2011-01-01    NaN
2011-01-02    1.0
2011-01-03    2.0
Freq: D
2011-01-02    1.0
2011-01-03    2.0
2011-01-04    3.0
Freq: D
```

These are two different operations with one method name:

- **`shift(1)`** moves the *values* down one row and leaves the *labels* alone, so row `2011-01-01` becomes `NaN`. This is the "yesterday's value" operation, and "When we shift like this, missing data is introduced either at the start or the end of the time series" (PDA p. 372).
- **`shift(1, freq="D")`** moves the *labels* forward a day and keeps the values attached. This is the "pretend everything happened a day later" operation, and it introduces no missing data.

The book's warning is worth carrying: "Note that the freq parameter here indicates the offset to apply to the timestamps, but it does not change the underlying frequency of the data, if any." (PDA p. 373)

The payoff is lagged features and differences:

```console
$ python3 -c "
import pandas as pd
ts = pd.Series([1.0, 2.0, 3.0], index=pd.date_range('2011-01-01', periods=3, freq='D'))
print('diff:', ts.diff().tolist())
print('pct_change:', ts.pct_change().round(4).tolist())
"
diff: [nan, 1.0, 1.0]
pct_change: [nan, 1.0, 0.5]
```

"A common use of shift is computing consecutive percent changes in a time series" (PDA p. 372) — and `pct_change` is that use, written once. Lesson 10's stock returns came from exactly this call.

## The `.dt` accessor

A datetime *column* – as opposed to an index – gets the same accessors via `.dt`, the third accessor in this level after `.str` and `.cat`:

```console
$ python3 -c "
import pandas as pd
d = pd.Series(pd.to_datetime(['2011-01-01', '2011-01-05']))
print(d.dt.year.tolist(), d.dt.day_name().tolist())
print((d - d.min()).tolist())
"
[2011, 2011] ['Saturday', 'Wednesday']
[Timedelta('0 days 00:00:00'), Timedelta('4 days 00:00:00')]

```

Subtracting two datetime Series gives `Timedelta`s, which you then convert: `.dt.days`, `.dt.total_seconds()`, or arithmetic with another `Timedelta`. The distinction to keep straight: `Timestamp - Timestamp → Timedelta`, `Timestamp + Timedelta → Timestamp`, and `Timestamp + Timestamp → TypeError`. Two dates do not add up to a date.

## Time zones, in one paragraph

A time zone is not a formatting detail; it is part of the value. pandas keeps two states, **naive** (no zone) and **aware** (zone attached), and refuses to mix them:

```console
$ python3 -c "
import pandas as pd
s = pd.Series(pd.to_datetime(['2012-01-01 10:30', '2012-01-01 23:00']))
aware = s.dt.tz_localize('US/Eastern')
print(aware.tolist())
print(aware.dt.tz_convert('UTC').tolist())
print(aware.dtype)
"
[Timestamp('2012-01-01 10:30:00-0500', tz='US/Eastern'), Timestamp('2012-01-01 23:00:00-0500', tz='US/Eastern')]
[Timestamp('2012-01-01 15:30:00+0000', tz='UTC'), Timestamp('2012-01-02 04:00:00+0000', tz='UTC')]
datetime64[us, US/Eastern]
```

`tz_localize` says "these wall-clock times are in this zone"; `tz_convert` says "show me the same instants in another zone". Confusing the two is the classic time-zone bug, and section 11.4 of the book (PDA p. 374 onward) is the full treatment — lesson 27 covers it for this level.

## Limits and failure modes

- **Mixed formats now raise in `to_datetime`.** Pass `format="ISO8601"`, `format="mixed"`, or an explicit format string.
- **`dayfirst` is a guess you must make explicitly.** `06/07/2011` has two meanings.
- **`freq="M"` and `freq="H"` are gone.** Use `"ME"`, `"MS"`, `"h"`, `"min"`.
- **`dayofweek` is deprecated** in favour of `day_of_week`.
- **The dtype unit is `us` here, not the book's `ns`.** Comparing dtypes across versions is not portable.
- **Partial-string indexing needs a DatetimeIndex**, not a date column. `df["2011-01"]` fails if the dates are a column.
- **`shift(1)` and `shift(1, freq="D")` are different operations** and both are silent.
- **Date arithmetic aligns and fills with `NaN`**, so a join on dates can double your row count or halve your coverage (lesson 22).
- **Offsets know weekends only via `B*` aliases, and holidays not at all.** `CustomBusinessDay` plus a calendar is the real fix.
- **Naive and aware datetimes do not mix**; pandas raises rather than guessing a zone.
- **No parsing of exotic formats is attempted**: locale-specific month names, `%j`-only strings and leap seconds are the book's Table 11-2 territory and are not exercised here.

## Connections

- **Lesson 7**'s `default_rng` discipline is the same idea as fixing a time zone: pin the frame of reference.
- **Lesson 10**'s `pct_change` on stock prices is `shift` + division.
- **Lesson 12**'s `NaT` is the datetime form of missing data.
- **Lesson 15**'s `parse_dates` and `date_format` arguments apply all of this at load time.
- **Lesson 20**'s string work includes date parsing from text.
- **Lesson 27** covers resampling, time zones and rolling windows in depth.
- **Lesson 28** covers periods and date arithmetic at the analysis level.

## Check yourself

1. What are the four time-related types in pandas, and what does each represent?
2. What does `pd.to_datetime(["2011-07-06 12:00:00", "2011-08-06"])` do now, and what did it do in the book?
3. Which sentinel marks a missing timestamp?
4. Why does `ts["2011-01"]` work on a DatetimeIndex and not on a date column?
5. What is the difference between `shift(1)` and `shift(1, freq="D")`?
6. What does `MonthEnd(1)` added to January 31st give, and why?
7. Why is `freq="M"` an error now?
8. What is the difference between `tz_localize` and `tz_convert`?
9. Why is `Timestamp + Timestamp` a `TypeError`?

### Answers

1. `Timestamp` (an instant), `Timedelta` (a duration), `DatetimeIndex` (an axis of instants), `DateOffset` (a calendar rule such as "month end").
2. It raises `ValueError` because the two strings have different formats; the book's pandas inferred per element. Use `format="ISO8601"`, `format="mixed"` or an explicit format.
3. `NaT`, detected by `pd.isna`.
4. Partial-string indexing is a feature of the DatetimeIndex itself; a date column is just values, so nothing interprets `"2011-01"` as a range.
5. `shift(1)` moves values and leaves labels, creating a `NaN` at the start; `shift(1, freq="D")` moves the labels and keeps values, creating no missing data.
6. February 29th — "one month end" moves to the next anchor rather than staying put.
7. The ambiguous month-end alias was split into `"MS"` (start) and `"ME"` (end) and the old `"M"` removed.
8. `tz_localize` attaches a zone to naive wall-clock times; `tz_convert` translates already-aware instants into another zone's wall clock.
9. Two instants do not make an instant; the result would be a duration, and pandas requires you to be explicit.

## Exercises

1. Create a `Timestamp` and print `year`, `month`, `day`, `day_of_week` and `day_name()`.
2. Add a `Timedelta` and a Python `timedelta` to the same date and confirm they agree.
3. Parse a list with `None` in it and show the `NaT` and the `isna` mask.
4. Trigger the mixed-format `ValueError`, then fix it three ways.
5. Parse `06/07/2011` with and without `dayfirst` and explain the difference.
6. Build a DatetimeIndex with `date_range` at `D`, `h`, `B`, `MS` and `W-MON`, and describe each first date.
7. Demonstrate that `freq="M"` raises and `freq="ME"` works.
8. Add `MonthEnd(1)`, `MonthEnd(2)` and `BDay(1)` to dates on and off an anchor.
9. Compare `shift(1)` and `shift(1, freq="D")` on the same Series, then compute `diff` and `pct_change`.
10. Localize a naive column to a zone, convert it to UTC, and show that the instants are equal.
11. Slice a DatetimeIndex series by year, by month and by an explicit date range.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What a time series is | PDA p. 357 | "Time series data is an important form of structured data in many different fields, such as finance, economics, ecology, neuroscience, and physics. Anything that is recorded repeatedly at many points in time forms a time series." |
| Fixed versus irregular | PDA p. 357 | "Many time series are fixed frequency, which is to say that data points occur at regular intervals according to some rule, such as every 15 seconds, every 5 minutes, or once per month. Time series can also be irregular without a fixed unit of time or offset between units." |
| Timedelta arithmetic | PDA p. 359 | "You can add (or subtract) a timedelta or multiple thereof to a datetime object to yield a new shifted object" |
| Missing strings | PDA p. 361 | "It also handles values that should be considered missing (None, empty string, etc.)" |
| dateutil is imperfect | PDA p. 361 | "dateutil.parser is a useful but imperfect tool. Notably, it will recognize some strings as dates that you might prefer that it didn’t; for example, "42" will be parsed as the year 2042 with today’s calendar date." |
| DatetimeIndex | PDA p. 362 | "Under the hood, these datetime objects have been put in a DatetimeIndex" |
| Alignment | PDA p. 362 | "Like other Series, arithmetic operations between differently indexed time series automatically align on the dates" |
| String dates | PDA p. 363 | "As a convenience, you can also pass a string that is interpretable as a date" |
| Year and month slices | PDA p. 363 | "For longer time series, a year or only a year and month can be passed to easily select slices of data" |
| Daily default | PDA p. 368 | "By default, pandas.date_range generates daily timestamps. If you pass only a start or end date, you must pass a number of periods to generate" |
| What "D" means | PDA p. 367 | "The string "D" is interpreted as daily frequency." |
| Frequencies and offsets | PDA p. 370 | "Frequencies in pandas are composed of a base frequency and a multiplier. Base frequencies are typically referred to by a string alias, like "M" for monthly or "H" for hourly. For each base frequency, there is an object referred to as a date offset." |
| Anchored offsets | PDA p. 371 | "We refer to these as anchored offsets" |
| Shifting defined | PDA p. 371 | "Shifting refers to moving data backward and forward through time. Both Series and DataFrame have a shift method for doing naive shifts forward or backward, leaving the index unmodified" |
| Shift creates NaN | PDA p. 372 | "When we shift like this, missing data is introduced either at the start or the end of the time series." |
| Why shift | PDA p. 372 | "A common use of shift is computing consecutive percent changes in a time series" |
| freq does not resample | PDA p. 373 | "Note that the freq parameter here indicates the offset to apply to the timestamps, but it does not change the underlying frequency of the data, if any." |
| T is minutes | PDA p. 373 | "The T here stands for minutes." |
| rollforward as a groupby key | PDA p. 374 | "ts.groupby(MonthEnd().rollforward).mean()" |
