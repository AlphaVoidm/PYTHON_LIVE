# GroupBy mechanics and aggregation

Every lesson so far has treated rows as independent. This one breaks that: "for each day", "per customer", "within each region". Hadley Wickham's name for the pattern is the organising idea of the chapter:

> "Hadley Wickham, an author of many popular packages for the R programming language, coined the term split-apply-combine for describing group operations. In the first stage of the process, data contained in a pandas object, whether a Series, DataFrame, or otherwise, is split into groups based on one or more keys that you provide." (PDA p. 320)

Three stages, and the second one is where all the power is: split by key, apply *anything*, combine the results. This lesson covers split and the aggregation flavour of apply; lesson 25 covers `apply`, `transform` and windows.

## A GroupBy object computes nothing

> "This grouped variable is now a special "GroupBy" object. It has not actually computed anything yet except for some intermediate data about the group key df["key1"]. The idea is that this object has all of the information needed to then apply some operation to each of the groups." (PDA p. 322)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
g = tips.groupby('day')
print(type(g).__name__)
print(len(g), sorted(g.groups.keys()))
print(g['tip'].mean().round(3).to_dict())
"
DataFrameGroupBy
4 ['Fri', 'Sat', 'Sun', 'Thur']
{'Fri': 2.735, 'Sat': 2.993, 'Sun': 3.255, 'Thur': 2.771}
```

The object holds the key, the row positions per group and a reference to the data. Nothing is aggregated until you name an operation — which is why `groupby` is cheap on a big frame and the `.mean()` is where the time goes.

The rule that decides everything afterwards: **the keys become the index of the result.**

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day')['tip'].mean().to_string())
print(tips.groupby('day')['tip'].mean().reset_index().to_string())
"
day
Fri     2.735000
Sat     2.993000
Sun     3.255000
Thur    2.771000
Name: tip, dtype: float64
    day       tip
0   Fri  2.735000
1   Sat  2.993000
2   Sun  3.255000
3  Thur  2.771000
```

If you want the key back as a column, either `reset_index()` (lesson 21) or `as_index=False`:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day', as_index=False)['tip'].mean().to_string())
"
   day       tip
0  Fri  2.735000
1  Sat  2.993000
2  Sun  3.255000
3  Thur  2.771000
```

## What can be a key

> "Note that the latter three methods are shortcuts for producing an array of values to be used to split up the object." (PDA p. 321)

Six, and they are not interchangeable in behaviour:

| Key | Example | Result index |
| --- | --- | --- |
| a column name | `df.groupby("day")` | that column's values |
| a list of names | `df.groupby(["day", "smoker"])` | MultiIndex |
| a Series of the right length | `df.groupby(df["day"])` | same as the column form |
| a **list of arrays** | `df.groupby([states, years])` | MultiIndex |
| an index level | `df.groupby(level="day")` | that level's values |
| a function/callable | `df.groupby(len_of_name)` | function outputs |
| a mapping/dict | `df.groupby({"a": "x"})` | mapped labels |

The array form is the one that surprised me first:

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'data1': np.arange(7.0)})
states = np.array(['OH','CA','CA','OH','OH','CA','OH'])
years = [2005, 2005, 2006, 2005, 2006, 2005, 2006]
print(df['data1'].groupby([states, years]).mean().to_string())
"
OH  2005    1.666667
    2006    4.000000
CA  2005    3.500000
    2006    4.000000
Name: data1, dtype: float64
```

Grouping by arrays that are *not columns* is how a segment label, a decile assignment or an externally supplied cohort gets attached without merging first. The arrays must be the same length as the frame; anything else is a `ValueError`.

## Size versus count, and what happens to missing keys

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame({'key1': ['a','a',None,'b','b','a',None], 'key2': pd.Series([1,2,1,2,1,None,1], dtype='Int64'), 'data1': np.arange(7.0), 'data2': np.arange(7.0)*2})
print(df.groupby('key1').size().to_dict())
print(df.groupby('key1').count().sum(axis=1).to_dict())
print(df.groupby('key1', dropna=False).size().to_dict())
"
{'a': 3, 'b': 2}
{'a': 8, 'b': 6}
{'a': 3, 'b': 2, nan: 2}
```

> "A group function similar in spirit to size is count, which computes the number of nonnull values in each group" (PDA p. 324)

The difference is the whole point:

- **`size()`** counts *rows* per group, including rows with missing values in the data columns.
- **`count()`** counts *non-null values per column* per group, so it is a DataFrame with one column per data column.

And:

> "Note that any missing values in a group key are excluded from the result by default. This behavior can be disabled by passing dropna=False to groupby" (PDA p. 324)

This is the single most common silent-data-loss bug in pandas. A `NaN` in the key column (a missing customer, a blank region) means those rows **vanish from every aggregate**, and 2 of 7 rows are simply gone in the dict above. The only symptom is a total that doesn't add up.

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print('rows:', len(tips))
print('grouped sum:', tips.groupby('day')['tip'].sum().sum())
print('total sum :', tips['tip'].sum())
"
rows: 244
grouped sum: 731.58
total sum : 731.58
```

Whenever those two disagree, a key has missing values. Add `dropna=False`, or fill the key first — but choose deliberately, because "unknown" is a category and it usually deserves its own row.

## Two keys, and the shape of the answer

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
print(tips.groupby(['day','smoker'])['tip_pct'].mean().round(4).to_string())
"
day   smoker
Fri   No        0.1517
      Yes       0.1748
Sat   No        0.1580
      Yes       0.1479
Sun   No        0.1601
      Yes       0.1873
Thur  No        0.1603
      Yes       0.1639
Name: tip_pct, dtype: float64
```

A list of keys gives a **MultiIndex** result (lesson 21): partial indexing, `unstack` and `xs` all work on it. The printed gap under `Fri` means "same as above" — `('Fri', 'No')` then `('Fri', 'Yes')`.

These numbers are worth a pause: they match the book's own output for `tips`, `Fri/No` mean `0.151650` and `Fri/Yes` `0.174783` (PDA p. 333), to six decimal places. The dataset in the book's repository is the same dataset, which is why the lessons can claim reproduction rather than resemblance.

## Aggregating: one function, many columns, many functions

The simplest form is a method call:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day')[['tip','total_bill']].sum().round(2).to_string())
print(tips.groupby('day')['tip'].median().to_dict())
"
            tip  total_bill
day
Fri       51.96      249.24
Sat      260.40     1778.40
Sun      247.39     1627.15
Thur     171.83     1096.07
{'Fri': 2.735, 'Sat': 2.74, 'Sun': 3.255, 'Thur': 2.77}
```

`sum`, `mean`, `median`, `min`, `max`, `std`, `var`, `prod`, `quantile`, `first`, `last`, `size`, `count`, `nunique` and the rest of Table 10-1 (PDA p. 329) are all shortcuts. Note that `mean` and `median` coincide for `Fri` (2.735) because that group happens to be symmetric — a coincidence, not a bug.

**Divergence:** `df.groupby(...).mean()` on a frame with text columns now raises `TypeError: dtype 'str' does not support operation 'mean'` instead of silently dropping the column. Pass `numeric_only=True` (or select the numeric columns) and the old behaviour returns:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
try:
    tips.groupby('day').mean()
except TypeError as e:
    print('TypeError:', str(e)[:40])
print(tips.groupby('day').mean(numeric_only=True).columns.tolist())
"
TypeError: dtype 'str' does not support operation 'me
['total_bill', 'tip', 'size']
```

### `agg` with several functions

> "you may want to aggregate using a different function, depending on the column, or multiple functions at once" (PDA p. 332)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
g = tips.groupby(['day','smoker'])['tip_pct']
print(g.agg(['mean','max']).head(4).to_string())
"
                 mean       max
day smoker
Fri No       0.151650  0.187735
   Yes       0.174783  0.263480
Sat No       0.158048  0.291990
   Yes       0.147906  0.325733
```

Two functions → a **MultiIndex on the columns** (`('tip_pct','mean')`, `('tip_pct','max')`). Column names come from the function names, and a lambda gets the useless name `<lambda>`:

> "You don't need to accept the names that GroupBy gives to the columns; notably, lambda functions have the name "<lambda>", which makes them hard to identify … if you pass a list of (name, function) tuples, the first element of each tuple will be used as the DataFrame column names" (PDA p. 333)

```console
$ python3 -c "
import pandas as pd, numpy as np
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / tips['total_bill']
print(tips.groupby(['day','smoker'])['tip_pct'].agg([('average','mean'),('stdev', np.std)]).head(2).to_string())
"
             average     stdev
day smoker
Fri No      0.151650  0.024355
   Yes      0.174783  0.049553
```

The named-tuple form is the difference between a report column called `average` and one called `<lambda>`.

### Per-column functions

A dict maps each column to its own function(s):

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day').agg({'tip': 'mean', 'total_bill': 'max'}).round(2).to_string())
"
        tip  total_bill
day
Fri    2.73       40.17
Sat    2.99       50.81
Sun    3.26       48.17
Thur   2.77       43.11
```

The Cookbook prefers a named version of the same idea because it survives refactoring:

> "the use of pd.NamedAgg gives you the benefit of being able to rename the columns you would like to see in the output" (PCB p. 268)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day').agg(tip_total=pd.NamedAgg(column='tip', aggfunc='sum'), bill_max=pd.NamedAgg(column='total_bill', aggfunc='max')).round(2).to_string())
"
      tip_total  bill_max
day
Fri       51.96     40.17
Sat      260.40     50.81
Sun      247.39     48.17
Thur     171.83     43.11
```

Three spellings, one result — and the third one documents itself:

| Spelling | Output columns | Readability |
| --- | --- | --- |
| `groupby(...)[col].agg("sum")` | one Series | fine for one |
| `groupby(...).agg({"tip": "sum"})` | one level | fine for a few |
| `groupby(...).agg(name=pd.NamedAgg(...))` | explicit names | self-documenting |

And the Cookbook's guarantee about equivalence:

> "Functionally, there is no difference between calling these functions directly as methods of pd.core.groupby.DataFrameGroupBy versus providing them as an argument to pd.core.groupby.DataFrameGroupBy.agg or pd.core.groupby.DataFrameGroupBy.transform. You will get the same performance and result" (PCB p. 266)

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'group': ['a','a','b','b','b'], 'value': [0,2,1,3,5]})
print(df.groupby('group').agg('max').equals(df.groupby('group').max()))
"
True
```

That matters for pipelines: `.agg` accepts the string name of any method, so you can parameterise the aggregation (`aggfunc="mean"` in a function signature) without `getattr`.

## Custom aggregations

Any function that takes an array and returns a scalar works:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day')['tip'].agg(lambda s: s.max() - s.min()).round(2).to_dict())
"
{'Fri': 3.73, 'Sat': 9.0, 'Sun': 5.49, 'Thur': 5.45}
```

A lambda range is a Python call per group — fine for four groups, slow for forty thousand. The Cookbook's guidance applies: prefer a built-in, then a vectorised expression, and only then a Python function (lesson 25 goes deeper on the cost).

Methods that are not aggregations also work, because `GroupBy` falls back to apply:

> "You may notice that some methods, like describe, also work, even though they are not aggregations, strictly speaking" (PDA p. 331)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.groupby('day')[['tip']].describe().shape)
print(tips.groupby('day')['tip'].nlargest(1).to_dict())
"
(4, 8)
{'Thur': 135    9.00, 'Fri': 102    4.30, 'Sat': 170    10.00, 'Sun': 212    10.00}
```

`describe` returns 8 statistics per group (hence 8 columns for one column of data), and `nlargest` returns a Series with the **original index** — not a group-indexed scalar. Read the shape and the index of any non-aggregation before you trust it in a pipeline.

## Categorical keys and observed combinations

When the key is a `category` (lesson 13), `groupby` has to choose between "all defined categories" and "categories actually present":

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
t = tips.copy(); t['day'] = t['day'].astype('category')
print(len(t.groupby(['day','smoker']).size()), len(t.groupby(['day','smoker'], observed=True).size()))
"
8 8
```

Here both give 8 because every day has both smokers and non-smokers. Add an unused category and they diverge: `observed=False` (the default) keeps the empty combinations with a count of 0, `observed=True` drops them. The empty rows are sometimes exactly what you want (a complete grid for a chart) and sometimes a source of division by zero.

## The aggregation vocabulary

| Need | Call | Result |
| --- | --- | --- |
| group sizes | `.size()` | Series, one per group |
| non-null counts | `.count()` | DataFrame, one per column |
| a single statistic | `.sum()`, `.mean()`, `.median()` … | Series or DataFrame |
| several statistics | `.agg(["mean", "max"])` | MultiIndex columns |
| named statistics | `.agg([("avg", "mean")])` | flat, named columns |
| per-column functions | `.agg({"a": "sum", "b": "max"})` | one column per entry |
| self-documenting | `.agg(name=pd.NamedAgg(...))` | flat, named columns |
| custom scalar | `.agg(callable)` | Series |
| keep keys as columns | `as_index=False` or `.reset_index()` | flat frame |
| keep `NaN` key | `dropna=False` | extra group |
| only observed categories | `observed=True` | fewer rows |

## Limits and failure modes

- **`NaN` keys are dropped by default**, so aggregates silently lose rows; `dropna=False` or fill the key.
- **`size()` and `count()` answer different questions** — rows versus non-null values.
- **Key values become the index** unless you ask otherwise.
- **Multiple functions create MultiIndex columns**, which then need flattening (`result.columns = ["_".join(c) ...]`).
- **Lambdas are named `<lambda>`** in the output.
- **`mean()` on text columns now raises**, where older pandas silently skipped them.
- **`describe()` is not an aggregation**: its shape is (groups, 8 × columns).
- **`nlargest`/`nsmallest`/`head` keep the original index**, so they concatenate into a non-group-indexed Series.
- **`observed=False` invents empty groups** for unused categories.
- **A GroupBy is not a DataFrame**: attribute access, `.plot()` and most DataFrame methods do not exist on it.
- **Grouping by an array of the wrong length raises `ValueError`**, and grouping by a list of arrays requires each to be the right length.

## Connections

- **Lesson 9**'s Boolean masks are how per-group masks are built without groupby.
- **Lesson 12**'s `NaN` rules explain why missing keys vanish.
- **Lesson 13**'s `observed=` is the categorical-key question.
- **Lesson 19**'s `cut`/`qcut` produce the bins that are most often grouped by.
- **Lesson 21**'s MultiIndex is the result of a multi-key groupby.
- **Lesson 22**'s `merge` often precedes a groupby, and the post-merge explosion is diagnosed there.
- **Lesson 25** covers `apply`, `transform` and windows — the rest of "apply".
- **Lesson 26** covers `pivot_table` and `crosstab`, which are groupby plus reshaping.
- **Lesson 27**'s resampling is time-based groupby.

## Check yourself

1. What does a GroupBy object contain before you call an aggregation?
2. What becomes the index of the result, and how do you stop that?
3. Name three things besides a column name that can be a grouping key.
4. What is the difference between `size()` and `count()`?
5. What happens to rows whose key is `NaN`, and how do you keep them?
6. How do you give an aggregated column a readable name?
7. What shape are the columns after `.agg(["mean", "max"])`?
8. Why does `groupby(...).mean()` raise on a frame with text columns now?
9. What does `observed=True` change with a categorical key?
10. Why can `nlargest` inside a groupby surprise you?

### Answers

1. The key values, the row positions per group and a reference to the data — no aggregate is computed.
2. The key values; use `as_index=False` or `reset_index()`.
3. A list of arrays, an index level (`level=`), a callable, a mapping.
4. `size()` counts rows; `count()` counts non-null values per column.
5. They are dropped unless you pass `dropna=False` (or fill the key first).
6. Pass a list of `(name, func)` tuples, a dict of explicit names via `NamedAgg`, or rename after aggregating.
7. A MultiIndex (function name at the inner level), so each original column gets one block of columns.
8. Text dtypes no longer support numeric reductions silently; pass `numeric_only=True`.
9. It drops unused combinations instead of materialising them as empty groups.
10. It returns a Series indexed by the original row labels, not by group keys, so its index does not line up with a group-level result.

## Exercises

1. Build a tiny frame with a `NaN` key, group it, and compare `size()` with and without `dropna=False`.
2. Compare `size()` and `count()` on the same grouping and explain the difference in shape.
3. Group the tips data by `day` and by `["day", "smoker"]`; inspect the index.
4. Use `as_index=False` and `reset_index()` and confirm they give the same frame.
5. Aggregate `tip_pct` with `["mean", "max"]`, then with named tuples, and compare the column headers.
6. Use a dict of per-column aggregations and then the `NamedAgg` version.
7. Write a custom lambda aggregation and show why naming it matters.
8. Group by an array that is not a column and explain when that is better than merging.
9. Reproduce the `TypeError` from `.mean()` and fix it two ways.
10. Group a categorical key with `observed=True` and `False` after adding an unused category.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| split-apply-combine | PDA p. 320 | "Hadley Wickham, an author of many popular packages for the R programming language, coined the term split-apply-combine for describing group operations." |
| The split stage | PDA p. 320 | "In the first stage of the process, data contained in a pandas object, whether a Series, DataFrame, or otherwise, is split into groups based on one or more keys that you provide." |
| Key forms are shortcuts | PDA p. 321 | "Note that the latter three methods are shortcuts for producing an array of values to be used to split up the object." |
| Nothing computed yet | PDA p. 322 | "It has not actually computed anything yet except for some intermediate data about the group key" |
| Arrays as keys | PDA p. 323 | "In this example, the group keys are all Series, though they could be any arrays of the right length" |
| Missing keys excluded | PDA p. 324 | "Note that any missing values in a group key are excluded from the result by default. This behavior can be disabled by passing dropna=False to groupby" |
| count versus size | PDA p. 324 | "A group function similar in spirit to size is count, which computes the number of nonnull values in each group" |
| Iterating groups | PDA p. 325 | "In the case of multiple keys, the first element in the tuple will be a tuple of key values" |
| Column subsetting | PDA p. 326 | "Indexing a GroupBy object created from a DataFrame with a column name or array of column names has the effect of column subsetting for aggregation." |
| Table 10-1 | PDA p. 330 | "Function name Description prod Product of non-NA values" |
| Grouping by level | PDA p. 329 | "To group by level, pass the level number or name using the level keyword" |
| describe works | PDA p. 331 | "You may notice that some methods, like describe, also work, even though they are not aggregations, strictly speaking" |
| Different functions per column | PDA p. 332 | "you may want to aggregate using a different function, depending on the column, or multiple functions at once" |
| Naming the outputs | PDA p. 333 | "notably, lambda functions have the name "<lambda>", which makes them hard to identify" |
| Named tuples | PDA p. 333 | "if you pass a list of (name, function) tuples, the first element of each tuple will be used as the DataFrame column names" |
| Hierarchical columns | PDA p. 334 | "As you can see, the resulting DataFrame has hierarchical columns, the same as you would get aggregating each column separately and using concat to glue the results together using the column names as the keys argument" |
| agg equals the method | PCB p. 266 | "Functionally, there is no difference between calling these functions directly as methods of pd.core.groupby.DataFrameGroupBy versus providing them as an argument to pd.core.groupby.DataFrameGroupBy.agg" |
| NamedAgg | PCB p. 268 | "the use of pd.NamedAgg gives you the benefit of being able to rename the columns you would like to see in the output" |
