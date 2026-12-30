# Pivot tables and cross-tabulation

A pivot table is what a spreadsheet user builds with a drag-and-drop: rows on one dimension, columns on another, numbers in the cells. In pandas it is `groupby` plus reshuffling, with two extra abilities that a raw `groupby` does not have — **margins** (partial totals) and **automatic spreading of a second key across columns**.

The book introduces it as a convenience over groupby:

> "there is also a top-level pandas.pivot_table function. In addition to providing a convenience interface to groupby, pivot_table can add partial totals, also known as margins." (PDA p. 352)

That sentence is the whole justification. Everything `pivot_table` does can be done with `groupby` + `unstack` + arithmetic; `pivot_table` does it in one call and adds the totals.

## The smallest pivot table

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.pivot_table(index=['day','smoker'], values=['size','tip']).round(3).to_string())
"
              size    tip
day  smoker
Fri  No      2.250  2.812
     Yes     2.067  2.714
Sat  No      2.556  3.103
     Yes     2.476  2.875
Sun  No      2.930  3.168
     Yes     2.579  3.517
Thur No      2.489  2.674
     Yes     2.353  3.030
```

Index by two keys, mean of two values. That is identical to `tips.groupby(['day','smoker'])[['size','tip']].mean()` — no reshaping yet, because there is no `columns=` argument.

**Divergence:** the book's call is `tips.pivot_table(index=["day", "smoker"])` with no `values=`, and its pandas aggregated *all numeric columns*. In pandas 3 that raises:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
try:
    tips.pivot_table(index=['day','smoker'])
except TypeError as e:
    print('TypeError:', e)
"
TypeError: dtype 'str' does not support operation 'mean'
```

Same rule as lesson 24's `groupby().mean()`: text columns no longer vanish quietly. Pass `values=` — which you should do anyway, because "whatever numeric columns happen to exist" is not a specification.

## Spreading a second key into columns

This is the transformation people mean by "pivot":

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
print(tips.pivot_table(index=['time','day'], columns='smoker', values=['tip_pct','size'], margins=True).round(6).to_string())
"
                  size                       tip_pct
smoker             No       Yes       All        No       Yes       All
time   day
Dinner Fri   2.000000  2.222222  2.166667  0.139622  0.165347  0.158916
       Sat   2.555556  2.476190  2.517241  0.158048  0.147906  0.153152
       Sun   2.929825  2.578947  2.842105  0.160113  0.187250  0.166897
       Thur  2.000000       NaN  2.000000  0.159744       NaN  0.159744
Lunch  Fri   3.000000  1.833333  2.000000  0.187735  0.188937  0.188765
       Thur  2.500000  2.352941  2.459016  0.160311  0.163863  0.161301
All          2.668874  2.408602  2.569672  0.159328  0.163196  0.160803
```

Those numbers match the book's own table (PDA p. 353) to six decimal places — `Dinner/Fri/No` is `2.000000` and `0.139622`, `All/All/All` is `2.569672` and `0.160803`. The dataset and the computation are the book's; only the pandas version differs.

Four things to read in that frame:

- **Rows**: `index=['time','day']` became a MultiIndex (lesson 21), so `Dinner` is a level, not a repeated label.
- **Columns**: `columns='smoker'` spread two values across the top level, giving a two-level column MultiIndex (`('size','No')`, `('size','Yes')`, …).
- **`NaN`s mean "no rows in that cell"** — there were no Thursday dinners with smokers in this sample. `NaN` is not zero; a mean over zero rows does not exist.
- **`margins=True` adds `All`**, and:

> "Here, the All values are means without taking into account smoker versus non-smoker (the All columns) or any o" (PDA p. 353)

Read that carefully, because it is the most misunderstood part of pivot tables: **the `All` column is the mean over all rows in that row-group, not the mean of the two cell means.** With equal group sizes those coincide; here they do not — `Dinner/Fri` has 4 non-smokers and 15 smokers, so `All = (4·2.000 + 15·2.222)/19 = 2.167`, which is closer to the smoker value. Margins weight by row count, which is usually what you want and is never what "average of the displayed numbers" gives you.

> "We could augment this table to include partial totals by passing margins=True. This has the effect of adding All row and column labels, with corresponding values being the group statistics for all the data within a single tier" (PDA p. 352)

You can rename it:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.pivot_table(index='day', values='tip', margins=True, margins_name='TOTAL').tail(1).round(2).to_dict())
"
{'tip': {'TOTAL': 3.0}}
```

## `aggfunc`: what goes in the cells

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.pivot_table(index='day', values='tip', aggfunc=['mean','count']).round(2).to_string())
print(tips.pivot_table(index='day', values=['tip','size'], aggfunc={'tip': 'sum', 'size': 'max'}).round(2).to_string())
"
      mean count
       tip   tip
day
Fri   2.73    19
Sat   2.99    87
Sun   3.26    76
Thur  2.77    62
       size     tip
day
Fri       4   51.96
Sat       5  260.40
Sun       6  247.39
Thur      6  171.83
```

- **A list of functions** produces a MultiIndex column per value column — here `('tip','mean')` and `('tip','count')`.
- **A dict** maps each column to its own function, and the columns stay flat.
- **`"count"` is the row count per cell**, which is how you check whether a `NaN` means "no rows" or "all rows missing".

The full option list is the book's Table 10-2 (PDA p. 354): `values`, `index`, `columns`, `aggfunc`, `fill_value`, `dropna`, `margins`, `margins_name`, `observed`.

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
print(tips.pivot_table(index=['time','day'], columns='smoker', values='tip_pct', fill_value=0).round(3).to_string())
"
smoker          No    Yes
time   day
Dinner Fri   0.140  0.165
       Sat   0.158  0.148
       Sun   0.160  0.187
       Thur  0.160  0.000
Lunch  Fri   0.188  0.189
       Thur  0.160  0.164
```

`fill_value=0` turns the missing Thursday-dinner-smoker cell into `0.000`, which **changes the meaning**: 0% tip is a very different claim from "no data". Use it when you will feed the table into a heat map or a matrix operation where `NaN` breaks things, and never in a report a human will read.

## `crosstab`: counting combinations

`pd.crosstab` is the counting special case, and it takes *columns* rather than a frame plus keys:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(pd.crosstab(tips['day'], tips['smoker']).to_string())
print(pd.crosstab(tips['day'], tips['smoker'], margins=True).iloc[-1].to_dict())
"
smoker  No  Yes
day
Fri      4   15
Sat     45   42
Sun     57   19
Thur    45   17
{'No': 151, 'Yes': 93, 'All': 244}
```

- **Equivalent to** `tips.pivot_table(index='day', columns='smoker', values='tip', aggfunc='count')` — but shorter and without needing a value column.
- **`margins=True`** adds the `All` row and column, and 151 + 93 = 244 checks out.
- **`normalize=`** turns counts into proportions:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(pd.crosstab(tips['day'], tips['smoker'], normalize='index').round(3).to_string())
"
smoker     No    Yes
day
Fri     0.211  0.789
Sat     0.517  0.483
Sun     0.750  0.250
Thur    0.726  0.274
```

| `normalize=` | Divides by |
| --- | --- |
| `"index"` / `"all"` | row total / grand total |
| `"columns"` | column total |
| `True` | grand total (same as `"all"`) |

`normalize="index"` is the one to reach for: "what fraction of Friday parties smoked" is a fair comparison across days with different totals, while raw counts mostly compare sample sizes.

`crosstab` also accepts arrays (not just Series) and a list of keys on either side, and `pd.crosstab(df.a, df.b, values=df.c, aggfunc="sum")` gives a sum instead of a count.

## `pivot_table` is `groupby` + `unstack`

The relationship is exact, and proving it is the best way to understand the function:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
g = tips.groupby(['day','smoker'])['tip_pct'].mean()
p = tips.pivot_table(index='day', columns='smoker', values='tip_pct')
print('equal:', p.round(10).equals(g.unstack().round(10)))
"
equal: True
```

So the mental model is:

1. `groupby(index + columns)` and aggregate → a Series with a MultiIndex.
2. `unstack(columns)` → the wide table.

Everything else (`margins`, `fill_value`, `dropna`, column ordering) is convenience layered on top. Once you see that, you can stop being surprised by the column MultiIndex: it is an unstacked level, which is exactly where lesson 23 said unstacked levels go.

## When to use which of the four

| Task | Tool | Why |
| --- | --- | --- |
| one number per group | `groupby().agg()` | no reshaping needed |
| same-length per-row result | `groupby().transform()` | aligned output |
| reshape with unique keys, no aggregation | `pivot` | lesson 23; raises on duplicates |
| reshape **with** aggregation | `pivot_table` | handles duplicates, margins |
| counts of two categoricals | `crosstab` | shortest, `normalize=` built in |
| a report for humans | `pivot_table` + `margins` | totals included |

The dividing line between `pivot` and `pivot_table` is duplicates: `pivot` refuses them, `pivot_table` aggregates them. If your keys are unique, `pivot` is clearer; if they are not, `pivot_table` is the only correct choice.

## Reading a pivot table critically

A pivot table hides three things, and each has a check:

1. **The counts behind the cells.** `aggfunc=["mean","count"]` or a second `crosstab` shows whether a mean is over 3 rows or 300.
2. **The `NaN`s.** Are they "no rows" or "missing values"? `count` distinguishes them; `fill_value` hides them.
3. **The margins' weighting.** An `All` column is a weighted mean, not an average of averages — the two differ whenever group sizes differ.

The fourth check is about the *index*: after pivoting, the row labels are group keys, not row numbers, so any later `merge` needs `reset_index()`.

## Limits and failure modes

- **`pivot_table` without `values=` now raises** on frames with text columns, where older pandas silently used the numeric ones.
- **`NaN` cells mean "no rows"**, not zero; `fill_value=0` changes the meaning.
- **`margins=True` computes weighted totals**, not the mean of the displayed cells.
- **`aggfunc` as a list creates a column MultiIndex**, which must be flattened before export.
- **`dropna=True` (the default) drops all-`NaN` columns**, which can remove a category you needed to see.
- **`observed=False` with categorical keys** creates empty combinations.
- **The result's index is a group key**, so `reset_index()` before merging.
- **`crosstab(normalize="index")` normalises over the row total**, which is not the same as `"columns"`.
- **`pivot` (without `_table`) raises on duplicates**; do not confuse the two functions.
- **Pivot tables are not tidy data**: they are for reading and for plotting, and should be melted (lesson 23) before further computation.

## Connections

- **Lesson 13**'s categoricals decide the `observed=` behaviour of empty cells.
- **Lesson 19**'s `cut`/`qcut` produce bins that become pivot rows.
- **Lesson 21**'s MultiIndex is the structure of the row and column keys.
- **Lesson 23**'s `pivot`, `unstack` and `melt` are the naked versions of these operations.
- **Lesson 24**'s `groupby` is what `pivot_table` runs underneath.
- **Lesson 25**'s `transform` is how a cell's underlying rows get compared to the cell's mean.
- **Lesson 27**'s time-based `resample` is the temporal sibling of these tables.
- **Lesson 31**'s plotting turns pivot tables into heat maps.

## Check yourself

1. What does `pivot_table` add over `groupby`?
2. What does `columns=` do to the result's column index?
3. What does a `NaN` cell mean, and what does `fill_value=0` change?
4. Why is the `All` column not the average of the `No` and `Yes` columns?
5. How do you show both a mean and a count per cell?
6. What is the `crosstab` equivalent of `pivot_table(index=..., columns=..., aggfunc="count")`?
7. What does `normalize="index"` divide by?
8. Prove the relationship between `pivot_table` and `groupby(...).unstack()`.
9. When do you use `pivot` instead of `pivot_table`?
10. What must you do to a pivot result before merging it back?

### Answers

1. Margins (partial totals), spreading a second key into columns, `fill_value`, and `aggfunc` convenience.
2. It becomes the column MultiIndex, with `values` at the outer level when several values are aggregated.
3. That no rows fell in that cell; `fill_value=0` replaces it with a real zero, which is a different claim.
4. Because it is the mean over all rows in that group — weighted by row counts — not the unweighted mean of the two cell means.
5. `aggfunc=["mean","count"]`, or a second crosstab of counts.
6. `pd.crosstab(index_series, columns_series)` (optionally with `margins=True`).
7. The row total, so each row sums to 1.
8. `tips.pivot_table(index='day', columns='smoker', values='tip_pct').round(10).equals(tips.groupby(['day','smoker'])['tip_pct'].mean().unstack().round(10))` → `True`.
9. When the keys are unique and you want a straight reshape without an aggregation.
10. `reset_index()`, because the row labels are group keys, not row numbers.

## Exercises

1. Build a pivot table of mean `tip` by `day` and `smoker` and compare it with `groupby(...).mean().unstack()`.
2. Add `margins=True` and verify the `All` column is the weighted mean, not the simple average.
3. Reproduce the `TypeError` from `pivot_table(index=[...])` without `values=` and fix it.
4. Use `aggfunc=["mean","count"]` and explain both column levels.
5. Use a dict of per-column `aggfunc` values.
6. Apply `fill_value=0` and describe what information was lost.
7. Build a `crosstab` with `margins=True` and check the totals against the frame length.
8. Normalise the same crosstab by index and by columns and compare the numbers.
9. Rename the margins row with `margins_name=`.
10. Explain why a `NaN` in the Thursday-dinner-smoker cell is not a zero.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What pivot_table adds | PDA p. 352 | "there is also a top-level pandas.pivot_table function. In addition to providing a convenience interface to groupby, pivot_table can add partial totals, also known as margins." |
| Default aggregation | PDA p. 352 | "suppose you wanted to compute a table of group means (the default pivot_table aggregation type) arranged by day and smoker on the rows" |
| Margins meaning | PDA p. 353 | "Here, the All values are means without taking into account smoker versus non-smoker (the All columns) or any o" |
| Table 10-2 | PDA p. 354 | "Table 10-2. pivot_table options" |
| values default | PDA p. 354 | "Column name or names to aggregate; by default, aggregates all numeric columns" |
| aggfunc options | PDA p. 354 | "Aggregation function or list of functions ("mean" by default); can be any function valid in a groupby context" |
| fill_value | PDA p. 354 | "Replace missing values in the result table" |
| dropna | PDA p. 354 | "If True, do not include columns whose entries are all NA" |
| margins | PDA p. 354 | "Add row/column subt" |
| What margins do | PDA p. 352 | "This has the effect of adding All row and column labels, with corresponding values being the group statistics for all the data within a single tier" |
| crosstab is a frequency table | PDA p. 304 | "The pandas.crosstab function is a convenient way to compute a simple frequency table from two DataFrame columns" |
| crosstab example | PDA p. 305 | "party_counts = pd.crosstab(tips["day"], tips["size"])" |
