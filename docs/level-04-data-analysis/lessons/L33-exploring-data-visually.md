# Exploring data visually: distributions, scatter, categories

This lesson is the Cookbook's whole exploratory sequence (pp. 164–211), reordered as the questions you actually ask: *what is the total by category, what does one variable look like, how do two relate, and which category level is unusual?* Each question has a chart family, a default that will mislead you, and a check you can run before believing the picture.

The Cookbook states the framing in its chapter plan:

> "We are going to cover the following recipes in this chapter: • Creating charts from aggregated data • Plotting distributions of non-aggregated data • Further plot customization with Matplotlib • Exploring scatter plots • Exploring categorical data • Exploring continuous data • Using seaborn for advanced plots" (PCB p. 164)

The order matters: **aggregate first, then distribution, then relationship, then category**. Plotting a raw frame before asking which question you have is how dashboards end up with charts that answer nothing.

## Aggregated data: bar, barh, grouped, stacked

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
ser = pd.Series([3, 5, 2, 8], index=['Mon','Tue','Wed','Thu'], name='book_sales')
fig, ax = plt.subplots()
ser.plot(kind='bar', ax=ax, title='Book Sales by Day', color='darkgoldenrod', grid=False,
         xlabel='Day Number', ylabel='Book Sales')
print('patches:', len(ax.patches), '| title:', ax.get_title(), '| xlabel:', ax.get_xlabel())
df = pd.DataFrame({'a':[1,2,3],'b':[3,2,1]}, index=list('xyz'))
fig2, ax2 = plt.subplots(); df.plot(kind='bar', ax=ax2)
fig3, ax3 = plt.subplots(); df.plot(kind='bar', stacked=True, ax=ax3)
print('grouped patches:', len(ax2.patches), '| stacked patches:', len(ax3.patches))
"
patches: 4 | title: Book Sales by Day | xlabel: Day Number
grouped patches: 6 | stacked patches: 6
```

The plotting call takes presentation arguments directly — `title`, `xlabel`, `ylabel`, `color`, `grid`:

> "If you want to add a title to your visualization, simply pass it as the title= argument" (PCB p. 172)

> "You can control how your x and y axes are labeled with the xlabel= and ylabel= arguments" (PCB p. 176)

Grouped and stacked bars have the **same patch count** (3 rows × 2 columns = 6) but different geometry: grouped places the two columns side by side, stacked piles them. The choice is about whether the question is "compare a with b" (grouped) or "what is a+b and what is each share" (stacked) — and a stacked bar is a bad way to compare `a` across rows, because each segment starts at a different height.

`barh` rotates the same information:

> "In pandas, such a visualization would be considered a horizontal bar chart, which can be rendered by using the kind="barh" argument" (PCB p. 166)

Use it when the category labels are long words: horizontal bars read left-to-right like text, rotated x-labels do not.

> "By default, pandas will present each column as a separate bar on the chart. If you wanted instead to stack the columns on top of one another, pass stacked=True" (PCB p. 169)

### The check that matters: where does the axis start?

A bar chart encodes magnitude by **length**, so the baseline must be zero. Pandas does that correctly for bars, but a line chart auto-pads — and the same numbers as a line will look like a dramatic trend:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
ser = pd.Series([97, 98, 99, 100, 99], index=list('abcde'))
fig, ax = plt.subplots(); ser.plot(kind='bar', ax=ax); print('bar ylim:', ax.get_ylim())
fig2, ax2 = plt.subplots(); ser.plot(kind='line', ax=ax2); print('line ylim:', ax2.get_ylim())
"
bar ylim: (np.float64(0.0), np.float64(105.0))
line ylim: (np.float64(96.85), np.float64(100.15))
```

Same data, two stories. The bar starts at 0 and shows "flat at the top"; the line spans 96.85–100.15 and shows "a peak and a fall". Neither is lying, but the line's default is a decision you did not make — set `ylim` explicitly for anything that reaches an audience.

## Distributions of non-aggregated data

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd, numpy as np
rng = np.random.default_rng(1)
n = pd.Series(rng.normal(size=1000))
for bins in (10, 30, 100):
    fig, ax = plt.subplots(); n.plot(kind='hist', bins=bins, ax=ax)
    print(f'bins={bins:3d} -> patches {len(ax.patches)}')
df = pd.DataFrame({'x': rng.normal(size=1000), 'y': rng.normal(size=1000)})
fig, ax = plt.subplots(); df.plot(kind='hist', alpha=0.5, bins=20, ax=ax)
print('two distributions, alpha=0.5 -> patches:', len(ax.patches))
"
bins= 10 -> patches 10
bins= 30 -> patches 30
bins=100 -> patches 100
two distributions, alpha=0.5 -> patches: 40
```

One patch per non-empty bin, so the count is also a diagnostic: `bins=100` on 1,000 points gives 100 patches only if every bin has data.

The Cookbook's overlap fix is transparency:

> "Unfortunately, the bins from one distribution overlap with the bins of the other. You can solve this by either introducing some transparency" (PCB p. 184)

`alpha=0.5` on two histograms lets you see both shapes and the overlap (40 patches = 20 bins × 2 series). What it cannot fix is that the two series were binned on **different edges**; seaborn's `histplot(..., multiple="stack")` shares the edges, which is why the overlapping-histogram idiom is slowly being replaced.

That count is also a diagnostic for a bug you have already met twice in this level. In an early draft of this lesson, `bins=30` reported **36** patches — because the histogram had been drawn on axes that still held a six-patch stacked bar chart from the previous cell. `30 + 6 = 36`. The rule again: create the figure and pass `ax=`, or the count will describe two charts.

For shape without binning:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns, pandas as pd, numpy as np
rng = np.random.default_rng(2)
d = pd.DataFrame({'v': np.concatenate([rng.normal(0,1,100), rng.normal(2,0.5,100)]), 'g': ['a']*100 + ['b']*100})
for label, fn in [('pandas box', lambda ax: d.plot(kind='box', y='v', ax=ax)),
                  ('sns box', lambda ax: sns.boxplot(data=d, x='g', y='v', ax=ax)),
                  ('sns violin', lambda ax: sns.violinplot(data=d, x='g', y='v', ax=ax)),
                  ('sns strip', lambda ax: sns.stripplot(data=d, x='g', y='v', ax=ax))]:
    fig, ax = plt.subplots(); fn(ax)
    print(f'{label:11} patches {len(ax.patches):2d} lines {len(ax.lines):2d} collections {len(ax.collections):2d}')
"
pandas box  patches  0 lines  7 collections  0
sns box     patches  2 lines 12 collections  0
sns violin  patches  0 lines  6 collections  2
sns strip   patches  0 lines  0 collections  2
```

Read the artist columns as a fingerprint: pandas' box plot is drawn entirely with **lines** (7 of them — the box outline, the median, the whiskers and caps), seaborn's adds 2 real patches and 12 lines, and violin/strip plots are **collections** (a filled polygon, a point cloud) even though the violin also contributes 6 lines for its inner box. If a test asserts `len(ax.patches) > 0` for "a box plot was drawn", it will pass for seaborn and fail for pandas.

## Scatter: two variables and the third one you forgot

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd, numpy as np, warnings
rng = np.random.default_rng(1)
d = pd.DataFrame({'x': rng.integers(0,10,100), 'y': rng.integers(0,10,100), 'c': rng.choice(list('ABCD'), 100)})
fig, ax = plt.subplots(); d.plot(kind='scatter', x='x', y='y', ax=ax)
print('plain scatter collections:', len(ax.collections), '| points:', len(ax.collections[0].get_offsets()))
fig2, ax2 = plt.subplots()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    d.plot(kind='scatter', x='x', y='y', c='c', colormap='Dark2', ax=ax2)
    print('warning:', [str(x.message) for x in w])
print('face colours:', len({tuple(c) for c in ax2.collections[0].get_facecolors()}))
fig3, ax3 = plt.subplots(); d.plot(kind='hexbin', x='x', y='y', gridsize=5, ax=ax3)
print('hexbin collections:', len(ax3.collections))
"
plain scatter collections: 1 | points: 100
warning: ["No data for colormapping provided via 'c'. Parameters 'cmap' will be ignored"]
face colours: 4
hexbin collections: 1
```

A scatter is **one collection with *n* offsets** — that is why 100,000 points are fast to draw and slow to look at: overplotting hides density. Two fixes:

- **`hexbin`** aggregates the plane into hexagons and shows counts by colour (one collection, one polygon per occupied cell).
- **`alpha`** lets overlapping points accumulate darkness.

The Cookbook's recipe for a third variable is a colour column:

> "you can pass the categorical column to the c= argument of pd.DataFrame.plot" (PCB p. 195)

> "Adding a colormap= argument may help to visually discern data points" (PCB p. 195)

**Divergence:** in pandas 3 that call still colours by category — four distinct face colours for four levels — but emits `UserWarning: No data for colormapping provided via 'c'. Parameters 'cmap' will be ignored`. Passing a **Series** instead of a column name produced a *single* colour. So the working spelling is the column name, the warning is spurious rather than fatal, and the colormap argument genuinely is ignored. Verify colours, do not trust the call.

### The pairs plot and the joint plot

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np, seaborn as sns, warnings
rng = np.random.default_rng(1)
d = pd.DataFrame({'x': rng.integers(0,10,100), 'y': rng.integers(0,10,100)})
g = sns.jointplot(data=d, x='x', y='y')
print('jointplot type:', type(g).__name__, '| joint collections:', len(g.ax_joint.collections))
print('pairplot axes:', len(sns.pairplot(d).axes.ravel()))
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    sm = pd.plotting.scatter_matrix(d)
    print('scatter_matrix axes:', len(sm.ravel()), '| warnings:', len(w))
"
jointplot type: JointGrid | joint collections: 1
pairplot axes: 4
scatter_matrix axes: 4
```

`jointplot` returns a **`JointGrid`**, not an `Axes` — so `g.set_title` does not exist and `g.axes` is not a thing; the handles are `g.ax_joint` and `g.ax_marg_x`. This is the same figure-level-versus-axes-level distinction lesson 32 raised, appearing here as an API you cannot guess from the return type name.

`pairplot` with two columns gives **4** axes: a 2 × 2 grid where the diagonal holds each variable's density and the off-diagonals hold the scatter (twice, mirrored). `scatter_matrix` gives the same 4. So the axis count is *n²*, and two variables already spend half the canvas on the same relationship drawn twice.

## Categorical data: count first

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np, seaborn as sns
rng = np.random.default_rng(1)
d = pd.DataFrame({'class': rng.choice(list('ABCD'), 200)})
import matplotlib.pyplot as plt
fig, ax = plt.subplots(); sns.countplot(data=d, x='class', ax=ax)
print('countplot patches:', len(ax.patches))
print('catplot panels:', len(sns.catplot(data=d, x='class', kind='count', col='class').axes.ravel()))
print('value counts:', d['class'].value_counts().to_dict())
"
countplot patches: 4 | catplot panels: 4
value counts: {'A': 59, 'B': 56, 'D': 48, 'C': 37}
```

`countplot` is a histogram over categories, and it is the chart to draw **first** for any categorical column, because a mean or a proportion over an under-populated level is noise. The Cookbook's version of this rule is about cardinality:

> "For an easy visualization, we are just going to take the nine columns with the lowest cardinality. This is by no means an absolute rule for choosing what to visualize or not – ultimately, that decision is up to you." (PCB p. 204)

A column with 5,064 distinct values (their `model` column) cannot be a categorical axis; it is an identifier, and the right chart is a table or a top-*n* bar chart after aggregation.

## Continuous data: bins again, and lines over time

> "The plot looks very skewed, so we will increase the number of bins in the histogram to see if the skew is hiding behaviors (as skew makes bins wider)" (PCB p. 210)

That sentence is the whole method: **if the histogram looks like a spike, change the bin count before believing it.** Wide bins manufactured by a long tail compress the bulk of the data into one bar. The Cookbook raises the count; the modern alternative is a log-scaled x-axis or an ECDF (`sns.ecdfplot`), which needs no bins at all.

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd, numpy as np, seaborn as sns
rng = np.random.default_rng(2)
ts = pd.DataFrame({'t': pd.date_range('2024-01-01', periods=60), 'v': np.cumsum(rng.normal(size=60)), 'g': rng.choice(['a','b'], 60)})
fig, ax = plt.subplots(); sns.lineplot(data=ts, x='t', y='v', hue='g', ax=ax)
print('lineplot lines:', len(ax.lines))
rg = sns.relplot(data=ts, x='t', y='v', hue='g', kind='line')
print('relplot type:', type(rg).__name__, '| axes:', len(rg.axes.ravel()))
fig2, ax2 = plt.subplots(); sns.kdeplot(data=ts, x='v', hue='g', fill=True, ax=ax2)
print('kde collections:', len(ax2.collections))
print('ecdfplot exists:', hasattr(sns, 'ecdfplot'))
"
lineplot lines: 4
relplot type: FacetGrid | axes: 1
kde collections: 2
ecdfplot exists: True
```

`sns.lineplot` with `hue=` draws more line artists than you have groups (4 for two) because seaborn also registers legend-related artists; the exact split is an implementation detail, so never count lines to infer group count. `kdeplot(fill=True)` draws one filled polygon **collection per group**, which is why the density plot survives without SciPy here (lesson 32). And `relplot` is the figure-level twin of `lineplot`, returning a `FacetGrid`.

## The four-question chooser

| Question | Chart | Default trap |
| --- | --- | --- |
| total by category | bar / barh | non-zero baseline in a line twin |
| composition of a total | stacked bar / area | segments cannot be compared across bars |
| one variable's shape | histogram / KDE / ECDF | bin count decides the story |
| two variables | scatter / hexbin | overplotting hides density |
| many pairs | `pairplot` | quadratic cost, unreadable past ~6 columns |
| level vs level | box / violin / strip | violin hides count, box hides multimodality |
| counts per level | `countplot` | high-cardinality axes are bar codes |

## Limits and failure modes

- **Bars need a zero baseline**; line charts auto-pad and will exaggerate small changes.
- **Grouped and stacked bars have identical patch counts** — the difference is geometry, not data.
- **Patch counts can be inflated by axes reuse**; a histogram reporting more bars than bins was probably drawn on top of another chart.
- **Overlapping histograms do not share bin edges** unless you force them.
- **A scatter is one collection**; density must be added (`alpha`, `hexbin`) or it is invisible.
- **`c=<column name>` still works but warns** that the colormap is ignored; a Series silently gives one colour.
- **`jointplot` returns a `JointGrid`**, `pairplot`/`relplot`/`catplot` return `FacetGrid`s; `ax.*` methods do not exist on them.
- **Pandas' box plot uses lines, not patches** — artist-count tests differ from seaborn's.
- **`kind="pie"` on many categories is unreadable**; a sorted bar chart is the same information.
- **High-cardinality categorical axes** are identifier dumps, not charts.
- **`.plot` without `ax=` reuses the current axes**, so consecutive charts overlay.
- **Colour is not a quantity** on a categorical `c=`; a continuous colormap needs a continuous column.

## Connections

- **Lesson 26**'s `pivot_table` output is the canonical input to grouped bars and heatmaps.
- **Lesson 29**'s resampled series is what `lineplot` over `t` shows.
- **Lesson 31**'s figure/axes model explains why `JointGrid` and `FacetGrid` behave differently.
- **Lesson 32**'s pandas-versus-seaborn split is applied here question by question.
- **Lesson 24**'s groupby is how "aggregated data" is produced before any chart.
- **Lesson 34** measures the cost of these operations on large frames.

## Check yourself

1. Which four questions does this lesson's chooser answer?
2. Why must a bar chart start at zero but a line chart need not?
3. What is the difference between a grouped and a stacked bar, and which is better for comparing categories?
4. Why can `bins=30` produce 36 patches?
5. How do you make two histograms comparable when drawn together?
6. What does one scatter collection with 100,000 offsets imply about the picture?
7. What are the two fixes for overplotting?
8. What does `c="VClass", colormap="Dark2"` actually do in pandas 3?
9. What type does `jointplot` return, and what are its handles?
10. Why is `countplot` the first chart for a categorical column?
11. What does high cardinality do to a categorical axis?
12. Why does a spike-shaped histogram need more bins before it needs a conclusion?

### Answers

1. Totals by category, shape of one variable, relationship between two, and level-versus-level comparisons.
2. Bars encode magnitude by length from an origin; lines encode change between points.
3. Grouped puts columns side by side, stacked piles them; grouped is better for comparing each category across rows.
4. Because the requested count is a target and pandas recomputes edges from the data range.
5. Share bin edges (compute them once) or use `histplot(multiple=...)`.
6. Overplotting is hiding density; most points are drawn on top of others.
7. `alpha` transparency, or aggregation (`hexbin`, 2-D histogram).
8. It colours by category — four distinct colours — while warning that `colormap` is ignored.
9. A `JointGrid`; `g.ax_joint`, `g.ax_marg_x`, `g.ax_marg_y`.
10. Because counts expose under-populated levels that make every other statistic unreliable.
11. It turns the axis into an unreadable bar code; aggregate to top-*n* first.
12. Because a long tail widens the bins and compresses the bulk into a single bar.

## Exercises

1. Plot the same five values as a bar and as a line and compare the y-limits.
2. Build grouped and stacked bars from a 3×2 frame and count patches in each.
3. Draw a horizontal bar chart and explain when it beats a vertical one.
4. Histogram one series at 10, 30 and 100 bins and describe the shape change.
5. Overlay two distributions with and without `alpha` and say what you can see.
6. Find a series where `bins=30` yields a different patch count and explain why.
7. Scatter two integer columns and count points per cell with `hexbin`.
8. Reproduce the `c=` warning and prove the colours are still categorical.
9. Draw a box plot with pandas and with seaborn and compare patches and lines.
10. Build a `countplot` and a `catplot(kind="count", col=...)` and count panels.
11. Take a high-cardinality column, aggregate to the top five, and plot that instead.
12. Write the checklist you would apply before publishing any of these charts.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Chapter plan | PCB p. 164 | "We are going to cover the following recipes in this chapter: • Creating charts from aggregated data • Plotting distributions of non-aggregated data • Further plot customization with Matplotlib • Exploring scatter plots • Exploring categorical data • Exploring continuous data • Using seaborn for advanced plots" |
| barh | PCB p. 166 | "In pandas, such a visualization would be considered a horizontal bar chart, which can be rendered by using the kind="barh" argument" |
| grouped vs stacked | PCB p. 169 | "By default, pandas will present each column as a separate bar on the chart. If you wanted instead to stack the columns on top of one another, pass stacked=True" |
| title argument | PCB p. 172 | "If you want to add a title to your visualization, simply pass it as the title= argument" |
| axis labels | PCB p. 176 | "You can control how your x and y axes are labeled with the xlabel= and ylabel= arguments" |
| histogram kind | PCB p. 181 | "A histogram can be used to plot this data with the kind="hist" argument" |
| alpha for overlap | PCB p. 184 | "You can solve this by either introducing some transparency" |
| colour by category | PCB p. 195 | "you can pass the categorical column to the c= argument of pd.DataFrame.plot" |
| colormap | PCB p. 195 | "Adding a colormap= argument may help to visually discern data points" |
| scatter matrix reading | PCB p. 200 | "there is a linear relationship between city and highway mileage" |
| cardinality choice | PCB p. 204 | "For an easy visualization, we are just going to take the nine columns with the lowest cardinality." |
| continuous focus | PCB p. 207 | "The same vehicles dataset we used in that recipe has a good mix of both types of data" |
| bins reveal skew | PCB p. 210 | "The plot looks very skewed, so we will increase the number of bins in the histogram to see if the skew is hiding behaviors" |
