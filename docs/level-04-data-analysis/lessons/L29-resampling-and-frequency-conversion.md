# Resampling and frequency conversion

Resampling is the operation that changes a series' frequency — and the one where the *aggregation* you choose silently becomes the meaning of the number. A daily row becoming a monthly row is not a formatting change; it is a claim about what the month's value is.

The book's definition is worth quoting in full because it names all three cases:

> "Resampling refers to the process of converting a time series from one frequency to another. Aggregating higher frequency data to lower frequency is called downsampling, while converting lower frequency to higher frequency is called upsampling. Not all resampling falls into either of these categories; for example, converting W-WED (weekly on Wednesday) to W-FRI is neither upsampling nor downsampling." (PDA p. 387)

That third case is the one people forget: `W-WED` to `W-FRI` is the same number of rows, reshuffled into different weeks.

## `resample` is a groupby with a time rule

> "For time series data, the resample method is semantically a group operation based on a time intervalization." (PDA p. 394)

Which is why almost every groupby aggregation has a resample twin:

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(100.), index=pd.date_range('2000-01-01', periods=100))
print('mean :', ts.resample('ME').mean().round(2).tolist())
print('sum  :', ts.resample('ME').sum().tolist())
print('count:', ts.resample('ME').count().tolist())
print('size :', ts.resample('ME').size().tolist())
print('agg  :', ts.resample('ME').agg(['mean','max']).head(2).to_dict())
print('named:', ts.resample('2ME').agg(total='sum', spread=lambda x: x.max()-x.min()).head(2).to_dict())
"
mean : [15.0, 45.0, 75.0, 95.0]
sum  : [465.0, 1305.0, 2325.0, 855.0]
count: [31, 29, 31, 9]
size : [31, 29, 31, 9]
agg  : {'mean': {Timestamp('2000-01-31 00:00:00'): 15.0, Timestamp('2000-02-29 00:00:00'): 45.0}, 'max': {Timestamp('2000-01-31 00:00:00'): 30.0, Timestamp('2000-02-29 00:00:00'): 59.0}}
named: {'total': {Timestamp('2000-01-31 00:00:00'): 465.0, Timestamp('2000-03-31 00:00:00'): 3630.0}, 'spread': {Timestamp('2000-01-31 00:00:00'): 30.0, Timestamp('2000-03-31 00:00:00'): 59.0}}
```

A 0–99 ramp gives 15 for January, 45 for February and 95 for the nine April days — the last bin is short, and that is the first thing to check in any monthly report. `count` and `size` agree here because nothing is missing; they diverge the moment it is.

**The most important line in the transcript is `count`.** If January has 31 days and a month has 24 valid observations, `mean` silently divides by 24 while `sum` silently adds only 24 days' worth of data. Neither number announces the gap. The Cookbook hits exactly this on sensor data:

> "We still see huge dips in late July and October, which we know go back to a lack of data." (PCB p. 326)

Here is the same failure reproduced, and the diagnostic that exposes it:

```console
$ python3 -c "
import pandas as pd, numpy as np
g = pd.Series(np.ones(31), index=pd.date_range('2017-07-01', periods=31))
g.iloc[5:12] = np.nan
b = g.resample('ME')
print('mean :', round(b.mean().iloc[0], 3))
print('sum  :', b.sum().iloc[0])
print('count:', b.count().iloc[0])
"
mean : 1.0
sum  : 24.0
count: 24
```

The mean is *correct* (1.0 is the average of what was observed) and the sum is *useless* as a monthly total, because 24 days is not July. A dashboard that plots the sum will show a 23% dip that is entirely an artefact of missing rows. Always resample with `mean` plus `count`, or plot both.

## Downsampling: which edge owns the bin

Downsampling needs two decisions, and the book states them as questions:

> "There are a couple things to think about when using resample to downsample data: • Which side of each interval is closed • • How to label each aggregated bin, either with the start of the interval or the end" (PDA p. 389)

Four timestamps, one daily rule, and every combination:

```console
$ python3 -c "
import pandas as pd
four = pd.Series(range(4), index=pd.DatetimeIndex(['2000-01-01 00:00','2000-01-01 12:00','2000-01-02 00:00','2000-01-02 12:00']))
print('default           :', four.resample('D').sum().to_dict())
print('label=right       :', four.resample('D', label='right').sum().to_dict())
print('right/right       :', four.resample('D', closed='right', label='right').sum().to_dict())
print('right/right/origin:', four.resample('D', closed='right', label='right', origin='start').sum().to_dict())
print('left/left         :', four.resample('D', closed='left', label='left').sum().to_dict())
"
default           : {Timestamp('2000-01-01 00:00:00'): 1, Timestamp('2000-01-02 00:00:00'): 5}
label=right       : {Timestamp('2000-01-02 00:00:00'): 1, Timestamp('2000-01-03 00:00:00'): 5}
right/right       : {Timestamp('2000-01-01 00:00:00'): 0, Timestamp('2000-01-02 00:00:00'): 3, Timestamp('2000-01-03 00:00:00'): 3}
right/right/origin: {Timestamp('2000-01-01 00:00:00'): 0, Timestamp('2000-01-02 00:00:00'): 3, Timestamp('2000-01-03 00:00:00'): 3}
left/left         : {Timestamp('2000-01-01 00:00:00'): 1, Timestamp('2000-01-02 00:00:00'): 5}
```

Read it line by line:

- **The default is `closed="left", label="left"`**, so midnight on 2 January belongs to 2 January, and the first day holds values 0 and 1 → sum 1.
- **`label="right"` moves only the names**, not the contents: the same two groups now appear under 2 and 3 January. If your "week ending Saturday" report is labelled with Monday dates, this is the argument you forgot.
- **`closed="right"` moves the boundary**, so midnight belongs to the *previous* bin, and the 1 January bin is empty (`0`) while the 3 January bin catches the trailing value.
- **`origin="start"` changed nothing here**, because the bins already start at the first observation.

The default is not uniform, and the book flags it:

> "The choice of the default values for closed and label might seem a bit odd to some users." (PDA p. 389)

The footnote explains that `"M"`, `"A"`, `"Q"`, `"BM"`, `"BQ"` and `"W"` default to `closed="right"`, everything else to `"left"`. That asymmetry is why month-end labels look right and daily labels look "off by one" if you assume one rule.

> "By passing label="right" you can label them with the right bin edge" (PDA p. 390)

## OHLC: four numbers per bin, one pass

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(100.), index=pd.date_range('2000-01-01', periods=100))
print(ts.resample('10D').ohlc().head(2).to_dict())
"
{'open': {Timestamp('2000-01-01 00:00:00'): 0.0, Timestamp('2000-01-11 00:00:00'): 10.0}, 'high': {Timestamp('2000-01-01 00:00:00'): 9.0, Timestamp('2000-01-11 00:00:00'): 19.0}, 'low': {Timestamp('2000-01-01 00:00:00'): 0.0, Timestamp('2000-01-11 00:00:00'): 10.0}, 'close': {Timestamp('2000-01-01 00:00:00'): 9.0, Timestamp('2000-01-11 00:00:00'): 19.0}}
```

> "In finance, a popular way to aggregate a time series is to compute four values for each bucket: the first (open), last (close), maximum (high), and minimal (low) values." (PDA p. 391)

`ohlc` is a single pass with four outputs, and it is the honest way to summarise a price series: a mean over ten days of a trending series tells you nothing about the range. Note that `open`/`close` depend on **row order**, not on the clock — sort before resampling if the timestamps are not monotonic.

## Upsampling: a decision about placement

> "Upsampling is more nuanced, as before resampling you must make a decision about which end of the time span in the new frequency to place the values. The convention argument defaults to "start" but can also be "end"" (PDA p. 393)

And the filling methods are the same ones `fillna` and `reindex` offer:

> "The same filling or interpolation methods available in the fillna and reindex methods are available for resampling" (PDA p. 392)

```console
$ python3 -c "
import pandas as pd, numpy as np
d = pd.Series([1., np.nan, 3.], index=pd.date_range('2000-01-01', periods=3))
print('asfreq :', d.resample('12h').asfreq().tolist())
print('ffill  :', d.resample('12h').ffill().tolist())
print('bfill  :', d.resample('12h').bfill().tolist())
print('nearest:', d.resample('12h').nearest().tolist())
print('limit  :', d.resample('6h').ffill(limit=1).tolist())
print('interp :', pd.Series([1., np.nan, np.nan, 4.], index=pd.date_range('2000-01-01', periods=4)).resample('12h').interpolate().tolist())
"
asfreq : [1.0, nan, nan, nan, 3.0]
ffill  : [1.0, 1.0, nan, nan, 3.0]
bfill  : [1.0, nan, nan, 3.0, 3.0]
nearest: [1.0, nan, nan, 3.0, 3.0]
limit  : [1.0, 1.0, nan, nan, nan, nan, nan, nan, 3.0]
interp : [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
```

Four observations about these five lines:

- **`asfreq` invents nothing** — it puts the original values at their own bins and `NaN` everywhere else. This is the honest default, and the one that forces you to decide next.
- **`ffill` carries the last observation forward only.** The `NaN` on 2 January stays `NaN` — a forward fill cannot repair a gap in the source, only extend a value that exists.
- **`limit=1`** is how you say "assume the value holds for one period, not forever". Without a limit, a daily sensor reading forward-filled to minutes will happily claim a week of stale data is live.
- **`interpolate` invents values** — linear here. It is the right tool for a smooth physical quantity and the wrong one for a stock level or an event count.

### The placement trap, measured

Upsampling annual data to months is the case where `convention` bites:

```console
$ python3 -c "
import pandas as pd
af = pd.Series([1., 2.], index=pd.DatetimeIndex(['2000-12-31','2001-12-31']))
print('year-end labels :', [(str(i.date()), v) for i, v in af.resample('MS').ffill().items()][:2], '...', len(af.resample('MS').ffill()))
print('counts          :', af.resample('MS').ffill().value_counts().to_dict())
af2 = pd.Series([1., 2.], index=pd.DatetimeIndex(['2000-01-01','2001-01-01']))
print('year-start labels:', len(af2.resample('MS').ffill()), af2.resample('MS').ffill().value_counts().to_dict())
"
year-end labels : [('2000-12-01', nan), ('2001-01-01', 1.0)] ... 13
counts          : {1.0: 12}
year-start labels: 13 {1.0: 12, 2.0: 1}
```

With **year-end** labels, December 2000 is empty, the 2000 figure first appears in January 2001, and the 2001 figure never appears at all — the last observation has no later bin to land in. With **year-start** labels the expansion is exactly what a reader expects: twelve months of 1.0, then 2.0 from January 2001.

The lesson is not "remember a flag"; it is that **annual data labelled 31 December is data about a span, not a point**, and upsampling treats it as a point. Store annual figures at the year start, or keep them as `Period` values (lesson 28) so the span is explicit.

> "This mainly affects the quarterly, annual, and weekly frequencies" (PDA p. 394)

## Grouped resampling: `Grouper` and `groupby(...).resample`

```console
$ python3 -c "
import pandas as pd
g = pd.DataFrame({'key': list('aabb'), 'v': [1., 2, 3, 4]}, index=pd.date_range('2000-01-01', periods=4))
print('by key then time:', g.groupby('key').resample('2D')['v'].sum().to_dict())
print('two-column agg  :', pd.DataFrame({'a': range(10), 'b': range(10)}, index=pd.date_range('2000-01-01', periods=10)).resample('5D').agg({'a':'sum','b':'mean'}).to_dict())
s = pd.Series(range(10), index=pd.date_range('2024-01-01', periods=10, freq='s'))
print('Grouper == resample:', s.groupby(pd.Grouper(freq='3s')).sum().to_dict() == s.resample('3s').sum().to_dict())
"
by key then time: {('a', Timestamp('2000-01-01 00:00:00')): 3.0, ('b', Timestamp('2000-01-03 00:00:00')): 7.0}
two-column agg  : {'a': {Timestamp('2000-01-01 00:00:00'): 10, Timestamp('2000-01-06 00:00:00'): 35}, 'b': {Timestamp('2000-01-01 00:00:00'): 2.0, Timestamp('2000-01-06 00:00:00'): 7.0}}
Grouper == resample: True
```

`groupby("key").resample("2D")` produces a MultiIndex of `(key, bin)`; `unstack` turns it into one column per key (lesson 21). The Cookbook shows that `pd.Grouper` is the same operation spelled as a groupby key:

> "This would be rewritten to get the same result by passing in "3s" to the freq= argument of a pd.Grouper" (PCB p. 313)

That matters because `pd.Grouper` composes with other keys — `groupby(["neighbourhood", pd.Grouper(freq="W")])` — which is how the crime-by-week table is built.

## Weekly anchoring is a choice, not a default

```console
$ python3 -c "
import pandas as pd, numpy as np
d = pd.Series(np.arange(1., 15.), index=pd.date_range('2024-01-01', periods=14))
print('W-SAT:', d.resample('W-SAT').sum().to_dict())
print('W-WED:', d.resample('W-WED').sum().to_dict())
"
W-SAT: {Timestamp('2024-01-06 00:00:00'): 21.0, Timestamp('2024-01-13 00:00:00'): 70.0, Timestamp('2024-01-20 00:00:00'): 14.0}
W-WED: {Timestamp('2024-01-03 00:00:00'): 6.0, Timestamp('2024-01-10 00:00:00'): 49.0, Timestamp('2024-01-17 00:00:00'): 50.0}
```

Both are "weekly"; the totals differ because the weeks are cut in different places, and both start with a partial week (21 and 6 are not real weekly volumes, they are the leftovers of the first partial week). The Cookbook's point:

> "You are free, however, to pick any day of the week for your period to end on." (PCB p. 311)

Always drop or flag the first and last partial bins before plotting a weekly rate, or the first point of your chart will be a lie.

## Periods and resampling, and what pandas 3 removed

The book's `kind="period"` switch turned a resample result into a period index:

```console
$ python3 -c "
import pandas as pd, numpy as np
ts = pd.Series(np.arange(100.), index=pd.date_range('2000-01-01', periods=100))
try:
    ts.resample('ME', kind='period').mean()
except TypeError as e:
    print('TypeError:', e)
print('replacement:', ts.resample('ME').mean().to_period('M').index[:2].tolist())
"
TypeError: NDFrame.resample() got an unexpected keyword argument 'kind'
replacement: [Period('2000-01', 'M'), Period('2000-02', 'M')]
```

**Divergence:** `kind="period"` no longer exists in pandas 3; `to_period` after the resample is the replacement (and is clearer, because it happens after the aggregation you can see).

Two more removals in the same neighbourhood:

```console
$ python3 -c "
import pandas as pd
s = pd.Series(range(4), index=pd.date_range('2024-01-01', periods=4))
for kwargs in ({'fill_method': 'ffill'}, {'kind': 'period'}):
    try:
        s.resample('2D', **kwargs).sum()
    except TypeError as e:
        print(list(kwargs), '->', e)
pi = pd.Series([1., 2, 3], index=pd.period_range('2000-01', periods=3, freq='M'))
try:
    pi.resample('QE').sum()
except ValueError as e:
    print('PeriodIndex QE ->', str(e).split('.')[0])
print('PeriodIndex Q  ->', pi.resample('Q').sum().to_dict())
print('PeriodIndex Y  ->', pi.resample('Y').sum().to_dict())
"
['fill_method'] -> NDFrame.resample() got an unexpected keyword argument 'fill_method'
['kind'] -> NDFrame.resample() got an unexpected keyword argument 'kind'
PeriodIndex QE -> Invalid frequency: QE
PeriodIndex Q  -> {Period('2000Q1', 'Q-DEC'): 6.0}
PeriodIndex Y  -> {Period('2000', 'Y-DEC'): 6.0}
```

- **`fill_method=` is gone** even though Table 11-5 documents it (PDA p. 388); call `.ffill()`/`.bfill()` on the resampler instead.
- **Resampling a `PeriodIndex` needs period aliases**: `"Q"` and `"Y"`, not the timestamp `"QE"`/`"YE"`. The error message names the fix, which is rare enough to be worth noting.
- **A non-datetime index raises** `TypeError: Only valid with DatetimeIndex, TimedeltaIndex or PeriodIndex` — `resample` is not a groupby on an arbitrary key, whatever the docs say about semantics.

## Limits and failure modes

- **`mean` and `sum` hide missing data**; pair them with `count`.
- **The first and last bins are usually partial** — a monthly mean over 9 days is still labelled as a month.
- **`closed`/`label` defaults differ by frequency** (`ME`/`YE`/`QE`/`W` use right-closed).
- **`label="right"` renames bins without moving data**; `closed="right"` moves data.
- **`ffill` without `limit`** turns one observation into an unbounded claim.
- **`interpolate` invents data**; never use it for counts or levels.
- **`ohlc` depends on row order**; sort by timestamp first.
- **Annual-to-monthly upsampling shifts or drops values** when the annual label is a year-end.
- **`kind="period"` and `fill_method=` are removed**; use `to_period` and `.ffill()`.
- **Period aliases differ** from timestamp aliases (`"Q"` vs `"QE"`).
- **`resample` needs a datetime-like index**; convert first.
- **`origin=`** exists but changes nothing when bins already start at the first observation.

## Connections

- **Lesson 26**'s groupby is the same semantics; resample is a time-keyed groupby.
- **Lesson 21**'s MultiIndex is what `groupby(...).resample(...)` returns.
- **Lesson 27**'s frequencies and anchored offsets are the `rule` strings used here.
- **Lesson 28**'s `Period` is the type that makes upsampling placement explicit.
- **Lesson 12**'s `NaN` is what `asfreq` manufactures and `ffill` hides.
- **Lesson 30**'s rolling windows are the alternative to binning: a window moves by one observation, a resample jumps by a bin.

## Check yourself

1. What are the three possible directions of a frequency conversion?
2. Why is `resample` "semantically a group operation"?
3. Which two numbers should you compute to detect missing data in a monthly aggregate?
4. What does `closed` decide, and what does `label` decide?
5. Which frequencies default to `closed="right"`?
6. What does `label="right"` change about the values?
7. What four aggregates does `ohlc` produce, and what does each mean?
8. What is the difference between `asfreq`, `ffill` and `interpolate` on an upsample?
9. What does `limit=` protect against?
10. Why did the year-end-labelled annual series lose its second value?
11. What replaced `kind="period"`?
12. Why does `PeriodIndex.resample("QE")` fail while `"Q"` works?

### Answers

1. Downsampling, upsampling, and neither (e.g. `W-WED` → `W-FRI`).
2. It partitions the timeline into intervals and aggregates each interval, exactly as groupby partitions rows into groups.
3. `mean` (or any central statistic) and `count`.
4. `closed` decides which edge owns a boundary timestamp; `label` decides which edge names the bin.
5. `"ME"`, `"YE"`, `"QE"`, `"BME"`, `"BQE"` and `"W"` — the book's footnote list, in modern aliases.
6. Nothing about the contents; only which timestamp each bin is named with.
7. `open` (first), `high` (max), `low` (min), `close` (last) — in row order, not clock order.
8. `asfreq` places only real observations; `ffill` repeats the last one forward; `interpolate` estimates new values between them.
9. Forward-filling a value far beyond the period it can be trusted for.
10. Because the value is treated as a point at the year's end, so its monthly bin is the *next* year's January span, and the final value has no later bin.
11. `to_period` applied after the resample.
12. A `PeriodIndex` uses period aliases; `"QE"` is a timestamp offset alias and periods want `"Q"`.

## Exercises

1. Resample 100 daily rows to month-end with `mean`, `sum`, `count` and `size`, and explain the differing last values.
2. Create a series with a seven-day gap and show that `sum` dips while `mean` does not; add `count` to expose it.
3. Build the four-timestamp series and produce four different bin tables by varying `closed` and `label`.
4. Compute `ohlc` on a shuffled copy of a series and show why row order matters.
5. Upsample a daily series to 12-hourly with `asfreq`, `ffill(limit=1)`, `bfill` and `interpolate`, and say which is defensible for a price series.
6. Reproduce the annual-to-monthly placement trap with year-end and year-start labels.
7. Resample a daily series to `W-SAT` and `W-WED` and identify the partial bins.
8. Build a two-key groupby plus `pd.Grouper(freq="2D")` and compare it with `groupby("key").resample("2D")`.
9. Trigger the three pandas 3 removals (`kind`, `fill_method`, `"QE"` on a PeriodIndex) and fix each.
10. Take a tz-aware series (lesson 28) and resample it to daily; check whether the DST day has 23 hours of data.
11. Explain why a monthly `sum` is a worse headline number than a monthly `mean` when coverage varies.
12. Write the one-line check that would have caught the sensor dip before it reached a chart.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Definition and three cases | PDA p. 387 | "Resampling refers to the process of converting a time series from one frequency to another. Aggregating higher frequency data to lower frequency is called downsampling, while converting lower frequency to higher frequency is called upsampling. Not all resampling falls into either of these categories; for example, converting W-WED (weekly on Wednesday) to W-FRI is neither upsampling nor downsampling." |
| Resample as groupby | PDA p. 394 | "For time series data, the resample method is semantically a group operation based on a time intervalization." |
| Two downsampling decisions | PDA p. 389 | "There are a couple things to think about when using resample to downsample data" |
| Default is odd | PDA p. 389 | "The choice of the default values for closed and label might seem a bit odd to some users." |
| Right-closed frequencies | PDA p. 389 | "The defaults were chosen to make the results more intuitive, but it is worth knowing that the default is not always one or the other." |
| label=right | PDA p. 390 | "By passing label=\"right\" you can label them with the right bin edge" |
| OHLC definition | PDA p. 391 | "In finance, a popular way to aggregate a time series is to compute four values for each bucket: the first (open), last (close), maximum (high), and minimal (low) values." |
| Fill methods available | PDA p. 392 | "The same filling or interpolation methods available in the fillna and reindex methods are available for resampling" |
| Upsampling placement | PDA p. 393 | "Upsampling is more nuanced, as before resampling you must make a decision about which end of the time span in the new frequency to place the values" |
| convention default | PDA p. 393 | "The convention argument defaults to \"start\" but can also be \"end\"" |
| Annual/quarterly/weekly affected | PDA p. 394 | "This mainly affects the quarterly, annual, and weekly frequencies" |
| fill_method documented | PDA p. 388 | "How to interpolate when upsampling, as in “ffill” or “bfill”" |
| resample is flexible | PDA p. 388 | "resample is a flexible method that can be used to process large time series." |
| 3-second downsample | PCB p. 309 | "pd.Series.resample can be used to downsample the data into a different increment, like every 3 seconds" |
| Aggregation is required | PCB p. 309 | "Resampling also requires the use of an aggregation function to dictate what happens to all records that fall within each increment" |
| Any weekday for weekly | PCB p. 311 | "You are free, however, to pick any day of the week for your period to end on." |
| Grouper equivalence | PCB p. 313 | "This would be rewritten to get the same result by passing in \"3s\" to the freq= argument of a pd.Grouper" |
| Sensor dips are missing data | PCB p. 326 | "We still see huge dips in late July and October, which we know go back to a lack of data." |
