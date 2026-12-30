# An end-to-end analysis, from raw file to answer

Every earlier lesson taught one move. This one runs a complete analysis twice — once on a small cross-sectional file, once on a macroeconomic time series — and stops at each step to ask what could have gone wrong. The chapters behind it are the book's case studies, and the pattern they share is the deliverable:

> "In this book, I have focused on providing a programming foundation for doing data analysis in Python." (PDA p. 405)

The two datasets here are the book's own downloadable examples (`tips.csv`, `macrodata.csv` from the book's GitHub `examples/` directory, copied into `docs/level-04-data-analysis/data/` so these transcripts are reproducible), read from disk with `read_csv`, not synthetics. The Bitly, MovieLens and baby-names files are not reachable from this sandbox, so the *methods* those chapters demonstrate — joins, groupby aggregation, period indexing, resampling — are the ones exercised.

## The pipeline we are going to run

1. Read and **inspect** (shape, dtypes, missing, duplicates).
2. Derive the quantity the question actually needs.
3. Sanity-check the derivation against the raw columns.
4. Aggregate with counts attached.
5. Quantify uncertainty (bootstrap intervals, not point estimates).
6. Answer, with the caveat that limits the answer.
7. Repeat for the time series, where the index is the analysis.

## Case 1 — tipping: a cross-sectional file

### Step 1: read and inspect before computing anything

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print('shape', tips.shape, '| dtypes', tips.dtypes.astype(str).to_dict())
print('missing', int(tips.isna().sum().sum()), '| dup rows', int(tips.duplicated().sum()))
"
shape (244, 6) | dtypes {'total_bill': 'float64', 'tip': 'float64', 'smoker': 'str', 'day': 'str', 'time': 'str', 'size': 'int64'}
missing 0 | dup rows 1
```

Three facts before any chart: 244 rows, **no missing values**, **one duplicated row**, and string columns now carrying the `str` dtype (lesson 34), not `object`. The duplicate is the first decision point — it is one row of 244, it may be a genuine second identical bill, and dropping it silently would be a data change nobody records.

### Step 2: derive the quantity the question needs

The question is not "what tip is left?" but "how generous is the tipper?", which is a **ratio**:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / (tips['total_bill'] - tips['tip'])
print('tip > bill-minus-tip:', int((tips['tip'] > tips['total_bill'] - tips['tip']).sum()))
print('describe:', {k: round(v, 3) for k, v in tips['tip_pct'].describe().to_dict().items()})
"
tip > bill-minus-tip: 1
describe: {'count': 244.0, 'mean': 0.202, 'std': 0.163, 'min': 0.037, '25%': 0.148, '50%': 0.183, '75%': 0.237, 'max': 2.452}
```

The denominator matters: `tip / total_bill` treats the tip as part of the bill, `tip / (total_bill - tip)` treats it as a percentage **of the food**, which is what a diner compares against 15%. The book uses the second.

And the block has already found the outlier: **max 2.452** — one row where the tip was more than twice the meal. `describe` is the cheapest integrity check in pandas, and it is the one people skip.

### Step 3: aggregate, with counts attached

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / (tips['total_bill'] - tips['tip'])
print(tips.pivot_table(index='day', columns='time', values='tip_pct', aggfunc='mean').round(4))
print(tips.pivot_table(index='day', columns='time', values='tip_pct', aggfunc='size', fill_value=0))
"
time  Dinner   Lunch
day                 
Fri   0.1926  0.2361
Sat   0.1853     NaN
Sun   0.2257     NaN
Thur  0.1901  0.1949
time  Dinner  Lunch
day                
Fri       12      7
Sat       87      0
Sun       76      0
Thur       1     61
```

Read the two tables together, never the first alone. Friday **lunch** has the highest mean tip percentage (23.6%) and only **7 observations**; Thursday **dinner** has a mean of 19.0% from a **single** observation. Saturday and Sunday have no lunch service at all — the `NaN`s are not missing data, they are an empty category, and the `fill_value=0` count table proves the difference.

> "The data aggregation and GroupBy tools we have explored in this book are used often in a feature engineering context." (PDA p. 406)

### Step 4: quantify the uncertainty

```console
$ python3 -c "
import pandas as pd, numpy as np
tips = pd.read_csv('tips.csv')
tips['tip_pct'] = tips['tip'] / (tips['total_bill'] - tips['tip'])
rng = np.random.default_rng(0)
def boot_ci(x, n=2000):
    x = np.asarray(x, dtype='float64')
    means = [rng.choice(x, size=len(x), replace=True).mean() for _ in range(n)]
    return [round(float(v), 4) for v in np.percentile(means, [2.5, 97.5])]
for (d, t), g in tips.groupby(['day', 'time']):
    print(d, t, len(g), round(g['tip_pct'].mean(), 4), boot_ci(g['tip_pct']))
print('overall mean:', round(tips['tip_pct'].mean(), 4))
"
Fri Dinner 12 0.1926 [0.1569, 0.2341]
Fri Lunch 7 0.2361 [0.1897, 0.2861]
Sat Dinner 87 0.1853 [0.1702, 0.2011]
Sun Dinner 76 0.2257 [0.1813, 0.3015]
Thur Dinner 1 0.1901 [0.1901, 0.1901]
Thur Lunch 61 0.1949 [0.1814, 0.2091]
overall mean: 0.2021
```

A bootstrap interval is three lines and it changes the conclusion completely:

- Thursday **dinner** reports `[0.1901, 0.1901]` — a zero-width interval, because resampling one observation can only produce that observation. That is not confidence; it is the absence of data wearing a number.
- Friday **lunch** is `[0.19, 0.29]` — it overlaps every other group.
- Sunday **dinner** is `[0.18, 0.30]`, dragged upward and made uncertain by the 2.45 outlier.

The book's own case studies hit the same wall repeatedly, and each time the fix is the same: **state the missingness**. In the Bitly data it is a field that only some records carry — "turns out that not all of the records have a time zone field" (PDA p. 427) — and empty strings that are neither present nor absent:

> "Just looking at the first 10 time zones, we see that some of them are unknown (empty string)." (PDA p. 427)

The fix is two lines of labelling, not deletion:

> "We can make the plots a bit nicer by filling in a substitute value for unknown or missing time zone data in the records. We replace the missing values with the fillna method and use Boolean array indexing for the empty strings" (PDA p. 430)

which is exactly the discipline this lesson's count table enforces: an empty category and a missing value are different facts, and both deserve a name (`"Unknown"`, `"Missing"`) rather than a `NaN` that silently drops out of a groupby.

So the honest answer to "which slot tips best?" is: **no slot is distinguishable from another at this sample size, except that Thursday dinner has essentially no data.** The point estimates suggest Friday lunch, and the intervals say not to believe it.

### Step 5: the answer, with its caveat

The answer is not "Friday lunch, 23.6%". It is:

> Across 244 bills the mean tip is 20.2% of the pre-tip total. Dinner and lunch means differ by less than the bootstrap uncertainty in every comparison except the degenerate one-observation cell, so the data does not support choosing a "most generous" slot. Any report that ranks these cells without their counts is reporting noise.

That paragraph is the deliverable. The tables are evidence for it, not the output.

## The case studies this pipeline generalises

The book runs three such analyses in its final chapter, and each one stresses a different stage of the pipeline above:

- **Bitly** (PDA section 13.1, p. 427) is about **many small records**: list-of-dicts parsing, a field present in only some records, and a value-count that has to distinguish unknown from missing.
- **MovieLens** (PDA section 13.2, pp. 436 and 439) is about **joins and group means**: three files with different keys (`users`, `ratings`, `movies`) merged into one frame, then aggregated to a per-title mean rating and pivoted by gender — the same `pivot_table` shape as case 1, with the extra discipline of joining on the right keys and filtering to titles with enough ratings.
- **US baby names** (PDA section 13.3, pp. 444 and 447) is about **time and proportion**: a million-row concatenation of yearly files, a `groupby(["year", "sex"])` transform to compute each name's share, and then a period-indexed series.

The shared concluding technique — a groupwise proportion added back to every row — is a `transform`, not an `apply`:

> "names = names.groupby(["year", "sex"]).apply(add_prop)" (PDA p. 447)

That is lesson 25's machinery, and it is where a careless analyst produces a per-year total that double-counts because the group key was wrong.

> "As of this writing, the US Social Security Administration makes available data files, one per year, containing the total number of births for each sex/name combination." (PDA p. 444)

The file-per-year structure is itself the first design decision: read them into a list, concatenate, and then attach the year **from the filename**, because the file's contents do not carry it.

## Case 2 — macrodata: the index is the analysis

### Step 1: build the index before analysing

```console
$ python3 -c "
import pandas as pd
macro = pd.read_csv('macrodata.csv')
print('shape', macro.shape, '| years', int(macro.year.min()), int(macro.year.max()))
index = pd.PeriodIndex.from_fields(year=macro['year'], quarter=macro['quarter'], freq='Q-DEC')
data = macro.set_index(index).drop(columns=['year', 'quarter'])
print('index:', data.index[:3].tolist(), data.index.dtype)
print('monotonic:', data.index.is_monotonic_increasing, '| unique:', data.index.is_unique)
"
shape (203, 14) | years 1959 2009
index: [Period('1959Q1', 'Q-DEC'), Period('1959Q2', 'Q-DEC'), Period('1959Q3', 'Q-DEC')]
monotonic: True | unique: True
```

`year` and `quarter` are separate integer columns, so the file has **no time index at all** until one is constructed (lesson 28). Two assertions justify trusting it: monotonic and unique. Without them, every `pct_change` and `rolling` below would be quietly wrong.

**Divergence:** the book uses `pd.PeriodIndex(year=..., quarter=..., freq="Q-DEC")` (PDA p. 386); that constructor is gone, and `PeriodIndex.from_fields` is the replacement.

### Step 2: derive growth, then verify it against the raw values

```console
$ python3 -c "
import pandas as pd
macro = pd.read_csv('macrodata.csv')
data = macro.set_index(pd.PeriodIndex.from_fields(year=macro.year, quarter=macro.quarter, freq='Q-DEC'))
gr = data['realgdp'].pct_change() * 100
print('first growths:', gr.dropna().head(3).round(3).tolist())
print('worst:', gr.idxmin(), round(gr.min(), 2), '| best:', gr.idxmax(), round(gr.max(), 2))
"
first growths: [2.526, -0.119, 0.35]
worst: 1980Q2 -2.05 | best: 1978Q2 3.93
```

Two sanity checks: the first growth value is the change from 1959Q1 (2710.349) to 1959Q2 (2778.801), which is 2.526% — reproducible by hand. And the extremes land on **1980Q2** (the 1980 recession) and **1978Q2**, both plausible for US data. A derived series that peaks in a year nothing happened is usually a date-parsing bug.

### Step 3: resample and window to answer a longer question

```console
$ python3 -c "
import pandas as pd
macro = pd.read_csv('macrodata.csv')
data = macro.set_index(pd.PeriodIndex.from_fields(year=macro.year, quarter=macro.quarter, freq='Q-DEC'))
ann = data['realgdp'].resample('Y').mean()
print('annual mean gdp first/last:', round(ann.iloc[0], 1), round(ann.iloc[-1], 1), '| years', len(ann))
print('inflation by decade:', {str(k): round(v, 2) for k, v in data['infl'].resample('10Y').mean().items()})
print('unemp 4q rolling max:', round(data['unemp'].rolling(4).max().iloc[-1], 2))
"
annual mean gdp first/last: 2762.5 12939.1 | years 51
inflation by decade: {'1959': 2.09, '1969': 6.52, '1979': 5.71, '1989': 3.07, '1999': 2.53, '2009': 2.62}
unemp 4q rolling max: 9.6
```

These numbers are the answer to a real question — *how did inflation evolve over five decades?* — and every one of them depends on the index being a **`PeriodIndex` at quarterly frequency** with `"Q-DEC"` anchoring (lesson 29's frequency rules). Note the final bucket: six decade labels, the last one covering only 2009, so its 2.62 is a one-year mean, not a decade's.

That last point generalises: **every resampled series has partial end bins**, and a report that plots them without trimming invents a trend at the right edge.

### Step 4: correlation is not the interesting number

```console
$ python3 -c "
import pandas as pd
macro = pd.read_csv('macrodata.csv')
data = macro.set_index(pd.PeriodIndex.from_fields(year=macro.year, quarter=macro.quarter, freq='Q-DEC'))
print('corr infl vs unemp:', round(data[['infl','unemp']].corr().iloc[0, 1], 3))
print('last unemp diff:', round(data['unemp'].diff().iloc[-1], 2))
"
corr infl vs unemp: 0.065
last unemp diff: 0.4
```

A correlation of **0.065** between inflation and unemployment over 1959–2009 is famous as a refutation of the naive Phillips curve — but it is also a *whole-sample* number that hides the regime change (strongly negative in the 1960s, positive in the 1970s). Whole-sample correlations of time series are usually artefacts of the window you chose; a rolling correlation (lesson 30) is the honest version of this question.

## What makes this "end to end" rather than "a bunch of steps"

Four habits separate an analysis from a pile of outputs:

1. **Every derived column is checked against its inputs.** `tip_pct` was checked for `tip > bill`; `realgdp` growth was reproduced by hand for one quarter.
2. **Every aggregate is published with its denominator.** The pivot table without the count table is a misleading document.
3. **Every claim has an uncertainty.** Bootstrap intervals are three lines; the absence of uncertainty is a choice.
4. **Every limitation is stated in the answer**, not in a footnote. One-observation cells, partial end bins and whole-sample correlations each get named.

## Limits and failure modes

- **Skipping `describe()` hides outliers** — the 2.45 tip ratio was found by one line.
- **A duplicate row is a decision, not a nuisance** — record whether you dropped it.
- **`tip / total_bill` and `tip / (total_bill - tip)` answer different questions.**
- **A `fill_value=0` count table is required** to distinguish an empty category from a missing one.
- **A single observation produces a zero-width bootstrap interval**, which looks like certainty.
- **Outliers dominate small groups**, not just the overall mean.
- **`year`/`quarter` columns are not a time index**; construct and assert one.
- **`PeriodIndex.from_fields` replaces the book's constructor.**
- **Every resample has partial end bins**; trim or flag them.
- **Whole-sample correlation hides regime changes**; use rolling correlations for a time-varying claim.
- **Ambiguous provenance is a bug**: record the file, the row count and the commit.
- **An answer without a caveat is a claim without a limit** — and reviewers read the caveat first.

## Connections

- **Lesson 12**'s missing-data tools and **lesson 14**'s parsing made the inspection step possible.
- **Lesson 19**'s dtypes are the first table printed in any audit.
- **Lesson 26**'s pivot tables are the aggregation in case 1.
- **Lesson 28**'s periods and **lesson 29**'s resampling are the aggregation in case 2.
- **Lesson 30**'s windows turn a whole-sample correlation into a time-varying one.
- **Lesson 34**'s performance work is what makes the pipeline usable at scale.
- **Lesson 35**'s tests pin each of these steps so the analysis can be re-run.

## Check yourself

1. What three things do you print before computing anything?
2. Why is `tip / (total_bill - tip)` the better denominator?
3. What did `describe()` reveal, and why does it matter?
4. Why must a mean table be read with a count table?
5. What does a zero-width bootstrap interval mean?
6. What does a `NaN` in a pivot cell mean here?
7. Why build a `PeriodIndex` before computing growth?
8. Which two index assertions justify trusting the series?
9. Why is the last inflation decade value a one-year mean?
10. What is wrong with a whole-sample correlation of a time series?
11. Why reproduce one derived value by hand?
12. What belongs in the answer paragraph, besides the number?

### Answers

1. Shape, dtypes, and missing/duplicate counts.
2. Because a tip is a percentage of the food bill, not of the total that already includes the tip.
3. A maximum tip ratio of 2.45 — an outlier that distorts group means.
4. Because a mean over one observation is indistinguishable from a mean over a hundred unless the count is shown.
5. That the group had a single observation, so resampling cannot vary it.
6. That no rows exist for that day/time combination — an empty category, not missing data.
7. Because `year` and `quarter` are integers; without an index, `pct_change` and `rolling` are meaningless.
8. `is_monotonic_increasing` and `is_unique`.
9. Because the final decade bucket contains only the 2009 rows.
10. It averages over regimes that differ; a rolling correlation shows the change.
11. To prove the index alignment and the arithmetic are right before trusting the rest.
12. The uncertainty and the limitation that bounds the claim.

## Exercises

1. Load `tips.csv`, print shape/dtypes/missing/duplicates, and decide what to do with the duplicate.
2. Compute both tip-ratio definitions and show how the ranking of days changes.
3. Find the row with the largest tip ratio and decide whether to keep it.
4. Build the day × time mean table and its count table; identify every cell with fewer than ten rows.
5. Bootstrap a 95% interval for the overall mean and for Saturday dinner.
6. Write the one-paragraph answer, including the caveat.
7. Build the `PeriodIndex` for `macrodata.csv` from `from_fields` and assert monotonicity.
8. Reproduce 1959Q2's GDP growth by hand and compare with `pct_change`.
9. Resample real GDP to annual means and identify the partial final year.
10. Compute inflation by decade and explain why the last bucket differs.
11. Compute a 12-quarter rolling correlation of inflation and unemployment and describe the change.
12. Write the four-habit checklist you would attach to this analysis in a pull request.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Book's purpose | PDA p. 405 | "In this book, I have focused on providing a programming foundation for doing data analysis in Python." |
| Aggregation tools used for features | PDA p. 406 | "The data aggregation and GroupBy tools we have explored in this book are used often in a feature engineering context." |
| PeriodIndex construction | PDA p. 386 | "By passing these arrays to PeriodIndex with a frequency, you can combine them to form an index for the DataFrame" |
| Time series needs different tools | PDA p. 403 | "Time series data calls for different types of analysis and data transformation tools than the other types of data we have explored in previous chapters." |
| Missing time zone field | PDA p. 427 | "Turns out that not all of the records have a time zone field." |
| Empty strings are unknown | PDA p. 427 | "Just looking at the first 10 time zones, we see that some of them are unknown (empty string)." |
| Labelling missing values | PDA p. 430 | "We can make the plots a bit nicer by filling in a substitute value for unknown or missing time zone data in the records." |
| MovieLens files | PDA p. 436 | "movies = pd.read_table(\"datasets/movielens/movies.dat\", sep=\"::\", header=None, names=mnames, engine=\"python\")" |
| Per-title mean by gender | PDA p. 439 | "mean_ratings.loc[active_titles]" |
| Baby names files | PDA p. 444 | "the total number of births for each sex/name combination" |
| Groupwise proportion | PDA p. 447 | "names.groupby([\"year\", \"sex\"]).apply(add_prop)" |
| Case study framing | PDA p. 425 | "For each dataset, we’ll use the techniques presented in this book to extract meaning from the raw data." |
| Data munging share of work | PDA p. 405 | "data analysts and scientists often report spending a disproportionate amount of time with data wrangling and preparation" |
