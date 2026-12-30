# Time zones and period arithmetic

Lesson 14 gave you the four time types; lesson 27 gives you ranges and offsets. This lesson is about the two decisions those types force: **which zone** a wall-clock reading belongs to, and **which calendar span** a date sits inside.

The Cookbook is blunt about which mistake matters more:

> "By far, the most common mistakes with temporal data that I come across stem from a misunderstanding of timezones." (PCB p. 298)

And it explains why a naive datetime is not merely "less precise":

> "These timestamps represent events that occurred at or close to midnight on days ranging from January 1 through January 3, 2024. However, what these datetimes cannot tell us is where these events occurred; midnight in New York City happens at a different point in time than in Dubai, so it is tough to pinpoint an exact point in time that these events happened." (PCB p. 299)

The second half — periods — is the opposite problem: a `Timestamp` is too *precise* for "Q3 2012", and a `Period` stores a span without pretending it is an instant.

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


## Period arithmetic: what timestamps cannot do

A period knows its own boundaries, so calendar arithmetic becomes exact:

```console
$ python3 -c "
import pandas as pd
p = pd.Period('2012Q3', freq='Q-DEC')
print(p, '|', p.start_time, '|', p.end_time)
print('p+1:', p + 1, '| p-2:', p - 2)
print('asfreq M:', p.asfreq('M', how='start'), p.asfreq('M', how='end'))
print('diff:', pd.Period('2012-03', freq='M') - pd.Period('2011-12', freq='M'))
print('ordinal:', pd.Period('2012-03', freq='M').ordinal)
"
2012Q3 | 2012-07-01 00:00:00 | 2012-09-30 23:59:59.999999
p+1: 2012Q4 | p-2: 2012Q1
asfreq M: 2012-07 2012-09
diff: <3 * MonthEnds>
ordinal: 506
```

Four things work here that do not work on a `Timestamp`:

- **`p + 1` is "the next quarter"**, not "90 days later". Period arithmetic respects the calendar, so it never lands mid-quarter.
- **`start_time` / `end_time`** give the exact instants the period covers, which is how you convert a monthly series to a daily one honestly (and how you decide whether the end is inclusive).
- **Subtracting two periods gives an offset** (`<3 * MonthEnds>`), not a `Timedelta` — three months, whose number of days depends on which months.
- **`ordinal`** is the period's integer position in its own frequency, which is what makes "every third month" easy.

The book's own use of this machinery is a small puzzle: "4 P.M. on the second-to-last business day of the quarter" (PDA p. 383), built as `(p.asfreq("B", how="end") - 1).asfreq("T", how="start") + 16 * 6`. Here is the modern spelling and its result:

```console
$ python3 -c "
import pandas as pd
p = pd.Period('2012Q3', freq='Q-DEC')
p4pm = (p.asfreq('B', how='end') - 1).asfreq('min', how='start') + 16 * 60
print(p4pm, '|', p4pm.to_timestamp())
"
2012-09-27 16:00 | 2012-09-27 16:00:00
```

Q3 2012 ended on Sunday 30 September; the last business day was Friday the 28th, so the second-to-last is Thursday the 27th, at 16:00. Every step of that sentence is calendar logic that a `Timedelta` cannot express.

**Divergence:** this call emits `FutureWarning: Period with BDay freq is deprecated and will be removed in a future version. Use a DatetimeIndex with BDay freq instead.` The result is still correct; the warning is telling you that business-day *periods* are on their way out in favour of business-day *indexes*, so any pipeline built on `asfreq("B")` has a migration ahead of it.

### Building period indexes

```console
$ python3 -c "
import pandas as pd
print(pd.period_range('2011Q1', periods=4, freq='Q-DEC').tolist())
print(pd.PeriodIndex.from_fields(year=[2011, 2012], quarter=[1, 2], freq='Q').tolist())
s = pd.Series([1.0, 2, 3], index=pd.period_range('2011-01', periods=3, freq='M'))
print(s.to_timestamp().index.tolist())
print(s.asfreq('Q').to_dict())
"
[Period('2011Q1', 'Q-DEC'), Period('2011Q2', 'Q-DEC'), Period('2011Q3', 'Q-DEC'), Period('2011Q4', 'Q-DEC')]
[Period('2011Q1', 'Q-DEC'), Period('2012Q2', 'Q-DEC')]
[Timestamp('2011-01-01 00:00:00'), Timestamp('2011-02-01 00:00:00'), Timestamp('2011-03-01 00:00:00')]
{Period('2011Q1', 'Q-DEC'): 3.0}
```

**Divergence:** the book constructs period indexes with `pd.PeriodIndex(year=..., quarter=..., freq="Q")` (PDA p. 386). That constructor no longer accepts keyword components — `pd.PeriodIndex.from_fields(...)` is the replacement, as lesson 23 found for the macrodata pipeline.

Note what `s.asfreq("Q")` did: it **aggregated nothing**. `asfreq` on a Series of periods converts each label to the coarser period and keeps only the last value per new label (3.0 for Q1). Converting frequency and aggregating are different operations; if you wanted a sum, you want `resample` (lesson 29) or a groupby on the period index.

### Periods versus timestamps: a decision table

| You are modelling | Use | Why |
| --- | --- | --- |
| an instant (a trade, a log line) | `Timestamp` | the instant is the fact |
| a span someone named ("Q3", "March") | `Period` | the span is the fact |
| a calendar bucket to group by | `PeriodIndex` | labels are exact and sortable |
| a fixed interval (every 12 hours) | `Timedelta` | no calendar involved |
| a calendar rule (month end) | `DateOffset` | lesson 27 |
| a wall clock in a place | `Timestamp` + tz | this lesson |

The trap is returning a `Period` where an instant is expected: a `Period` has no timezone and no sub-period resolution, so `period.to_timestamp()` silently picks the **start** of the span (PDA p. 383). If your data means "the end of March", convert with `how="end"` at the period stage or add the offset explicitly.

## Converting back, and dropping zones for interoperability

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1, 2], index=pd.date_range('2012-06-01 09:30', periods=2, freq='D', tz='US/Eastern'))
print(s.index.tz)
print(s.index.tz_localize(None).tolist())
"
US/Eastern
[Timestamp('2012-06-01 09:30:00'), Timestamp('2012-06-02 09:30:00')]
```

`tz_localize(None)` **removes** the zone and keeps the local wall clock — it is not a conversion, and the instants change meaning. The Cookbook recommends it only when a downstream system cannot store zones:

> "As a matter of practice, it is usually best to keep your datetimes attached to a timezone, which will mitigate the risk of being misinterpreted on a different date or at a different point in time. However, not all systems and databases that you may interact with will be able to retain this information, forcing you to drop it for interoperability." (PCB p. 300)

If you must drop it, drop it at the boundary — convert to UTC, then localize to `None` — so that the stored values are at least unambiguous relative to each other.

## Limits and failure modes

- **`tz_localize` and `tz_convert` are not interchangeable**; one attaches a zone, the other translates instants.
- **DST creates nonexistent and ambiguous wall-clock times**, and `tz_localize` raises rather than guessing.
- **`tz_localize(None)` discards the zone** without converting; the numbers stay, the meaning changes.
- **`"A-DEC"` is now `"Y-DEC"`**, and `"T"` is `"min"`; old aliases raise.
- **Business-day periods are deprecated** (`asfreq("B")` on a Period warns).
- **`PeriodIndex(year=..., quarter=...)` is gone**; use `from_fields`.
- **`asfreq` on a period Series does not aggregate** — it relabels and keeps one value per new label; use `resample`/`groupby` to aggregate.
- **`to_timestamp()` lands on the period's start**, so "end of month" needs `how="end"` upstream.
- **Periods have no timezone**; localizing a period index is not possible, only its timestamps.
- **`pytz` is not installed here**; `zoneinfo` provides the time zone database.

## Connections

- **Lesson 12**'s missing data is what `Period` values become when converted across frequencies with no observation (lesson 29).
- **Lesson 14**'s `Timestamp`, `Timedelta` and `DateOffset` are the primitives used here.
- **Lesson 21**'s MultiIndex is what a period-indexed frame becomes after resampling by key.
- **Lesson 23**'s macrodata pipeline builds a `PeriodIndex` and converts it to timestamps.
- **Lesson 27**'s `date_range` and offsets are the timestamp counterpart of `period_range`.
- **Lesson 29**'s resampling is aggregation by period, done properly.
- **Lesson 30**'s windows operate on either index type.

## Check yourself

1. What does `tz_localize` do that `tz_convert` does not?
2. Why does the UTC value of a fixed wall clock change after a DST switch?
3. What are the two DST failure modes, and how do you resolve each?
4. What is a `Period` that a `Timestamp` is not?
5. What does `p + 1` mean for a quarterly period?
6. What does `asfreq("M", how="end")` on an annual period give?
7. Why does `s.asfreq("Q")` not sum anything?
8. Where does `to_timestamp()` place a period?
9. What does `tz_localize(None)` do, and when is it acceptable?
10. Why can a PeriodIndex not be localized?

### Answers

1. It attaches a zone to naive wall-clock readings; `tz_convert` re-expresses already-aware instants in another zone.
2. Because the zone's offset changes at the DST boundary; the same wall clock is a different instant.
3. Nonexistent times (spring forward) — resolve with `nonexistent="shift_forward"`/`"shift_backward"`; ambiguous times (fall back) — resolve with `ambiguous=True/False`/a list.
4. A span of time with calendar arithmetic and exact boundaries, rather than a single instant.
5. The next quarter, not 90 days later.
6. The last month inside that year — `2011-12` for `2011` — which is the fiscal-year `how=` logic.
7. `asfreq` relabels periods and keeps one value per new label; aggregation needs `resample` or `groupby`.
8. At the start of the period, unless `how="end"` was used upstream.
9. It removes the zone without converting; acceptable at a system boundary, preferably after converting to UTC.
10. A period is a calendar span, not an instant; only timestamps can carry an offset.

## Exercises

1. Localize a naive series to two different zones and show that `tz_convert("UTC")` gives different instants.
2. Show the offset change across the DST boundary and compute the real elapsed time between two rows.
3. Reproduce both DST errors and fix each with the appropriate argument.
4. Build a quarterly period and print `start_time`, `end_time`, `p + 1` and `p - 2`.
5. Compute 4 p.m. on the second-to-last business day of a quarter and verify the weekday.
6. Build the same index with `period_range` and `PeriodIndex.from_fields`.
7. Convert a monthly period index to timestamps and check which day you land on.
8. Convert a monthly Series to a quarterly period index with `asfreq` and explain what was kept.
9. Drop a timezone with `tz_localize(None)` and explain what changed about the meaning of the values.
10. Explain why the book recommends keeping zones and dropping them only at boundaries.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Timezones are the top mistake | PCB p. 298 | "By far, the most common mistakes with temporal data that I come across stem from a misunderstanding of timezones." |
| Naive timestamps are ambiguous | PCB p. 299 | "These timestamps represent events that occurred at or close to midnight on days ranging from January 1 through January 3, 2024. However, what these datetimes cannot tell us is where these events occurred; midnight in New York City happens at a different point in time than in Dubai, so it is tough to pinpoint an exact point in time that these events happened." |
| Keep the zone | PCB p. 300 | "As a matter of practice, it is usually best to keep your datetimes attached to a timezone, which will mitigate the risk of being misinterpreted on a different date or at a different point in time." |
| Dropping for interoperability | PCB p. 300 | "However, not all systems and databases that you may interact with will be able to retain this information, forcing you to drop it for interoperability." |
| pytz wrapping | PDA p. 375 | "pandas wraps pytz’s functionality so you can ignore its API outside of the time zone names" |
| tz_localize | PDA p. 376 | "Conversion from naive to localized (reinterpreted as having been observed in a particular time zone) is handled by the tz_localize method" |
| tz_convert | PDA p. 377 | "ts_eastern.tz_convert("UTC")" |
| Period as cursor | PDA p. 381 | "You can think of Period("2011", "A-DEC") as being a sort of cursor pointing to a span of time, subdivided by monthly periods." |
| asfreq how | PDA p. 381 | "p.asfreq("M", how="start")" |
| 4pm puzzle | PDA p. 383 | "to get the timestamp at 4 P.M. on the second-to-last business day of the quarter, you could do" |
| to_timestamp default | PDA p. 383 | "The to_timestamp method returns the Timestamp at the start of the period by default." |
| to_period | PDA p. 384 | "Series and DataFrame objects indexed by timestamps can be converted to periods with the to_period method" |
| PeriodIndex from arrays | PDA p. 386 | "By passing these arrays to PeriodIndex with a frequency, you can combine them to form an index for the DataFrame" |
| PeriodIndex from fields | PDA p. 386 | "index = pd.PeriodIndex(year=data["year"], quarter=data["quarter"], freq="Q-DEC")" |
