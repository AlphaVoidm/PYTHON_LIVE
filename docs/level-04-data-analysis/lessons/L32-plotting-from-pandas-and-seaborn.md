# Plotting from pandas and seaborn

Lesson 31 built plots object by object. This lesson uses the two libraries that build them *for* you — pandas' `.plot` accessor and seaborn — and the price of that convenience: choices made silently on your behalf.

The book frames the trade-off exactly:

> "matplotlib can be a fairly low-level tool. You assemble a plot from its base components: the data display (i.e., the type of plot: line, bar, box, scatter, contour, etc.), legend, title, tick labels, and other annotations. In pandas, we may have multiple columns of data, along with row and column labels. pandas itself has built-in methods that simplify creating visualizations from DataFrame and Series objects." (PDA p. 298)

and the Cookbook explains why seaborn exists on top of both:

> "It does not do any drawing itself, instead deferring the heavy lifting to Matplotlib. However, for users working with a pd.DataFrame, seaborn offers beautiful visualizations out of the box and an API that abstracts a lot of things you would have to do when working more directly with Matplotlib." (PCB p. 212)

So the stack is: **matplotlib draws, pandas wires a DataFrame to matplotlib, seaborn adds statistical defaults and an x/y/hue API.**

## pandas' `.plot` is a family, not a function

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np
df = pd.DataFrame(np.arange(1, 41.).reshape(10, 4), columns=list('ABCD'), index=np.arange(0, 100, 10))
print('kinds:', [k for k in ('line','bar','barh','hist','box','kde','density','area','scatter','pie') if hasattr(df.plot, k)])
ax = df.plot()
print('lines:', len(ax.lines), '| legend:', [t.get_text() for t in ax.get_legend().get_texts()], '| type:', type(ax).__name__)
print('subplots=True ->', type(df.plot(subplots=True)).__name__, len(df.plot(subplots=True)))
"
kinds: ['line', 'bar', 'barh', 'hist', 'box', 'kde', 'density', 'area', 'scatter', 'pie']
lines: 4 | legend: ['A', 'B', 'C', 'D'] | type: Axes
subplots=True -> ndarray 4
```

Every `kind` is reachable two ways — `df.plot(kind="bar")` or `df.plot.bar()` — and both are the same function.

> "DataFrame's plot method plots each of its columns as a different line on the same subplot, creating a legend automatically" (PDA p. 300)

That "each column becomes a series, each series a legend entry" rule is the whole mental model of pandas plotting, and it explains both the good and the bad: it works for four columns, and it produces an unreadable hairball for forty. `subplots=True` is the escape — one axes per column, returned as an `ndarray`.

Note also what pandas returns: **an `Axes`**, not a figure. Which means lesson 31's object model still applies — `ax = df.plot(); ax.set_title(...)` works, and if you want the figure you ask for it (`ax.figure`).

A styling nicety the book uses for print output:

> "Here I used plt.style.use('grayscale') to switch to a color scheme more suitable for black and white publication, since some readers will not be able to see the full color plots." (PDA p. 300)

`plt.style.use` is global, so it applies to every subsequent plot in the session — set it once at the top of a notebook, not inside a plotting function.

## Bars, stacking, and the legend title from columns

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np
df = pd.DataFrame(np.arange(1, 41.).reshape(10, 4), columns=list('ABCD'), index=np.arange(0, 100, 10))
print('bar patches:', len(df.plot.bar().patches))
pos = pd.DataFrame(np.arange(1., 41.).reshape(10,4), columns=list('ABCD'))
print('area stacked patches:', len(pos.plot.area(stacked=True).patches))
mixed = pd.DataFrame(np.random.default_rng(0).standard_normal((4,2)))
try:
    mixed.plot.area(stacked=True)
except ValueError as e:
    print('stacked mixed-sign ERR:', e)
"
bar patches: 40
area stacked patches: 0
stacked mixed-sign ERR: When stacked is True, each column must be either all positive or all negative. Column '0' contains both positive and negative values
```

Forty patches for ten rows × four columns: one `Rectangle` per column per row, exactly as lesson 31's patch model predicts. The `area` count of **0** is not a failure — an area chart is drawn with `fill_between`, whose output lives in `ax.collections`, not `ax.patches`. Counting patches is a bar-chart diagnostic; do not generalise it.

The error message is the useful part. Stacked areas and bars are only meaningful when every column has the same sign, because stacking is addition along a signed axis; pandas refuses rather than producing a nonsense chart. If you need signed stacking, plot separate lines.

Legend titles come from the data structure, not from you:

> "Note that the name "Genus" on the DataFrame's columns is used to title the legend." (PDA p. 303)

So set `df.columns.name` (and `df.index.name`) deliberately — they appear in the plot.

## Histograms and density

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np
s = pd.Series(np.random.default_rng(0).normal(size=50))
ax = s.plot.hist(bins=15)
print('fresh figure, patches:', len(ax.patches))
"
fresh figure, patches: 15
```

But run that histogram straight after a bar chart without passing `ax=` and the count is wrong:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np
df = pd.DataFrame(np.arange(1, 41.).reshape(10, 4), columns=list('ABCD'))
df.plot.bar()
s = pd.Series(np.random.default_rng(0).normal(size=50))
ax = s.plot.hist(bins=15)
print('after a bar chart, patches:', len(ax.patches))
"
after a bar chart, patches: 55
```

55 is 40 bars + 15 histogram bins. pandas' `.plot` draws onto **the current axes** when you do not pass `ax=`, so the histogram was drawn on top of the bar chart. This is the single most common pandas-plotting surprise: sequential `.plot` calls in one script overlay unless you create a figure first. Use `fig, ax = plt.subplots(); s.plot.hist(bins=15, ax=ax)`.

> "A histogram is a kind of bar plot that gives a discretized display of value frequency. The data points are split into discrete, evenly spaced bins, and the number of data points in each bin is plotted." (PDA p. 309)

One patch per bin, so `bins=15` gives fifteen rectangles. The bin count is the single most consequential choice in a histogram: too few hides structure, too many shows noise as shape. Always plot two bin counts before believing a gap.

**Divergence:** `Series.plot.kde()` requires SciPy, which is not installed here, so pandas' kernel-density path fails outright. Note the asymmetry that surprises people:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np, seaborn as sns
s = pd.Series(np.random.default_rng(0).normal(size=50))
print('seaborn kdeplot:', type(sns.kdeplot(s)).__name__)
"
seaborn kdeplot: Axes
```

The same smooth curve is available from seaborn without SciPy, because seaborn 0.13 computes the KDE itself. Conclusion: for density, `sns.kdeplot` is the portable call; `s.plot.kde()` is the one that depends on your environment.

## seaborn: same data, different API

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import pandas as pd, numpy as np, seaborn as sns
rng = np.random.default_rng(0)
tips = pd.DataFrame({'total_bill': rng.uniform(8, 50, 60).round(2), 'tip': rng.uniform(1, 10, 60).round(2),
    'day': rng.choice(['Thur','Fri','Sat','Sun'], 60), 'time': rng.choice(['Lunch','Dinner'], 60)})
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
sns.barplot(tips, x='day', y='tip', hue='time', ax=ax)
print('patches:', len(ax.patches), '| legend:', [t.get_text() for t in ax.get_legend().get_texts()])
"
patches: 10 | legend: ['Lunch', 'Dinner']
```

The call signature is the philosophical difference:

> "Note the difference in the call signature when using seaborn's API – with seaborn, you will provide the pd.DataFrame as an argument and explicitly choose the x, y, and hue arguments." (PCB p. 213)

pandas asks "which columns should be series?"; seaborn asks "what is on x, what is on y, what splits the colour?" That is why seaborn handles **long** (tidy) frames natively and pandas prefers **wide** frames: the same data reshaped differently suits the two APIs.

Ten patches = 4 days × 2 times + 2 spare levels the sample never used; seaborn reserves a slot per hue level so the legend stays stable. That is a feature (colour consistency across panels) and a trap (empty bars in small samples).

The reason to reach for seaborn at all:

> "With data that requires aggregation or summarization before making a plot, using the seaborn package can make things much simpler" (PDA p. 306)

A `sns.barplot` computes the group means *and* a confidence interval for you. Which brings the most important caveat in this lesson: **that interval is a statistical claim you did not ask for.** Modern seaborn lets you turn it off, and on small groups you should:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns
sns.catplot(x=['a','a','b'], y=[1,2,3], kind='bar', errorbar=None)
print('errorbar=None ok')
import warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    sns.barplot(x=['a','a','b'], y=[1,2,3], ci=95)
    print('ci= warning:', str(w[0].message).strip().splitlines()[0] if w else 'none')
"
errorbar=None ok
ci= warning: The `ci` parameter is deprecated. Use `errorbar=('ci', 95)` for the same effect.
```

`ci=` still works but is deprecated; `errorbar=None` removes the interval entirely, `errorbar="sd"` shows spread instead of uncertainty about the mean, and `errorbar=("ci", 95)` is the modern spelling. A bar with a default CI over three points is a picture of an assumption.

### Regression, pairs, and categorical grids

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns, pandas as pd, numpy as np
rng = np.random.default_rng(0)
d = pd.DataFrame({'x': rng.uniform(0, 10, 30)}); d['y'] = d['x'] * 2 + rng.normal(size=30)
fig, ax = plt.subplots(); sns.regplot(d, x='x', y='y', ax=ax)
print('regplot lines:', len(ax.lines), '| collections:', len(ax.collections))
g = sns.pairplot(d); print('pairplot axes:', len(g.axes.ravel()))
d2 = d.assign(grp=rng.choice(['a','b'], 30))
g2 = sns.catplot(data=d2, x='y', y='grp', kind='box'); print('catplot axes:', len(g2.axes.ravel()))
g3 = sns.catplot(data=d2, x='y', y='grp', kind='box', col='grp', col_wrap=2); print('col axes:', len(g3.axes.ravel()))
g4 = sns.catplot(kind='swarm', data=d2, x='grp', y='y', col='grp'); print('swarm axes:', len(g4.axes.ravel()))
"
regplot lines: 1 | collections: 2
pairplot axes: 4
catplot axes: 1
col axes: 2
swarm axes: 2
```

> "We can then use seaborn's regplot method, which makes a scatter plot and fits a linear regression line" (PDA p. 312)

`regplot` draws one `Line2D` (the fit) plus two collections (the scatter and the confidence band). `pairplot` gives an *n × n* matrix of axes — 4 for 2 variables — which is why it stops being useful past about six columns.

> "In exploratory data analysis, it's helpful to be able to look at all the scatter plots among a group of variables; this is known as a pairs plot or scatter plot matrix." (PDA p. 312)

`catplot` is seaborn's figure-level wrapper: `kind=` picks the mark, `col=` splits into panels, `col_wrap=` sets how many per row.

> "The first argument of note is kind=, through which we will tell seaborn to draw "swarm" plots for us. The col= argument dictates the field used to generate individual charts, and the col_wrap= argument tells us how many charts can be put together in a row" (PCB p. 220)

and the Cookbook's reason for reaching for a swarm plot is the one you will hit in practice — a violin plot shows distribution but not volume:

> "the violin plot still makes it difficult to discern how many ratings there were per decade" (PCB p. 218)

**Divergence — `sns.load_dataset` needs the network.** Every seaborn tutorial starts with `sns.load_dataset("tips")`; here that call fails:

```console
$ python3 -c "
import seaborn as sns
try:
    sns.load_dataset('tips')
except Exception as e:
    print(type(e).__name__, e)
"
URLError <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
```

So the transcripts in this lesson use a synthetic tips-shaped frame with the same column names. The *calls* are unchanged — that is the point of naming columns in the seaborn API.

## When pandas or seaborn is the wrong tool

> "As is common in open source, there many options for creating graphics in Python (too many to list). Since 2010, much development effort has been focused on creating interactive graphics for publication on the web. With tools like Altair, Bokeh, and Plotly, it's now possible to specify dynamic, interactive graphics in Python that are intended for use with web browsers." (PDA p. 317)

The book's recommendation is still the practical default: static figures from matplotlib and its wrappers, interactive tools only when the interaction is the deliverable. A dashboard is an application; a report figure is an image; do not build the second with the first.

## Limits and failure modes

- **`.plot` returns an `Axes`**, not a `Figure`; use `ax.figure` when you need the canvas.
- **`.plot` without `ax=` draws on the current axes**, so sequential plots overlay (40 bars + 15 bins = 55 patches).
- **Every column becomes a series**, so wide frames produce hairballs; use `subplots=True` or reshape to long.
- **`subplots=True` returns an `ndarray`** of axes, not a single axes.
- **`plt.style.use` is global and persistent** for the session.
- **Legend titles come from `columns.name`/`index.name`**, so name them deliberately.
- **Stacked bars/areas require same-sign columns**; mixed signs raise `ValueError`.
- **Area charts have zero patches** — they use collections, so patch counting is a bar-only check.
- **Bin counts change the story** in a histogram; plot two.
- **`Series.plot.kde()` needs SciPy** (absent here) while `sns.kdeplot` does not.
- **seaborn computes aggregation and confidence intervals by default**; disable with `errorbar=None`.
- **`ci=` is deprecated** in favour of `errorbar=("ci", 95)`.
- **seaborn reserves a colour/patch slot per hue level**, so small samples show empty bars.
- **`sns.load_dataset` requires network access**, which this sandbox does not grant.
- **`pairplot` is quadratic** in the number of columns.
- **Figure-level functions** (`catplot`, `pairplot`, `relplot`) return a `FacetGrid`, not an `Axes`, so `ax.set_title` will fail on them.

## Connections

- **Lesson 31**'s figure/axes/artist model is what both libraries return.
- **Lesson 22**'s wide `DataFrame.plot()` is column-per-line; the tips frame is long and needs seaborn's x/y/hue.
- **Lesson 26**'s pivot tables are often the input to a stacked bar chart.
- **Lesson 29**'s resampled series is what a line plot usually shows.
- **Lesson 30**'s rolling means go on the same axes with `alpha`.
- **Lesson 33** chooses chart type from the question, with these two APIs as the tools.

## Check yourself

1. What does `df.plot()` do with four columns?
2. What type does `df.plot()` return, and how do you get the figure?
3. What does `subplots=True` return?
4. Why do area charts report zero patches?
5. Why does a stacked area chart refuse mixed-sign columns?
6. Where does a "Genus" legend title come from?
7. Why does `Series.plot.kde()` fail here while `sns.kdeplot` works?
8. What is the difference between pandas' and seaborn's call signatures?
9. What statistical object does `sns.barplot` add by default, and how do you remove it?
10. What replaced `ci=`?
11. Why does a 2-variable `pairplot` have 4 axes?
12. What type does `catplot` return, and what breaks because of it?

### Answers

1. Plots each column as a line on one axes with an automatic legend.
2. An `Axes`; `ax.figure` (or pass `fig, ax` yourself).
3. A NumPy array of axes, one per column.
4. Area charts are drawn with `fill_between`, whose artists land in `ax.collections`.
5. Because stacking is signed addition and pandas refuses to invent a convention.
6. From `df.columns.name`, which pandas uses as the legend title.
7. Simpler: pandas calls SciPy for the KDE; seaborn 0.13 implements its own.
8. pandas plots columns of a wide frame; seaborn takes `data` plus explicit `x`, `y`, `hue`.
9. A confidence interval for the mean, bootstrapped by default; remove with `errorbar=None`.
10. `errorbar=`, e.g. `("ci", 95)` or `"sd"` or `None`.
11. It is an n × n grid with diagonal density plots: 2 × 2 = 4.
12. A `FacetGrid`, so axes-level calls like `set_title` must go through `g.axes` or `g.set_titles`.

## Exercises

1. Plot a four-column frame with `df.plot()` and with `subplots=True`; report the return types.
2. Set `df.columns.name` and show it appearing as the legend title.
3. Produce a stacked area chart from positive columns, then add one negative column and capture the `ValueError`.
4. Count patches for a bar chart and collections for an area chart of the same data.
5. Plot a histogram with 5, 15 and 50 bins and describe what changes.
6. Show `s.plot.kde()` failing and `sns.kdeplot` succeeding on the same series.
7. Draw a `sns.barplot` with and without `errorbar=None` and say what the whiskers mean.
8. Draw a `sns.regplot` and identify which artist is the fit and which is the band.
9. Build a `catplot` with `col=` and `col_wrap=` and count the panels.
10. Explain why `sns.load_dataset("tips")` fails here and what you did instead.
11. Take a wide frame and reshape it to long for seaborn, then plot both and compare readability.
12. Write the one-line check that would catch a `pairplot` on twenty columns before it runs.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| matplotlib is low level | PDA p. 298 | "matplotlib can be a fairly low-level tool. You assemble a plot from its base components" |
| pandas simplifies | PDA p. 298 | "pandas itself has built-in methods that simplify creating visualizations from DataFrame and Series objects." |
| seaborn is a high-level library | PDA p. 298 | "Another library is seaborn, a high-level statistical graphics library built on matplotlib." |
| Column per line | PDA p. 300 | "DataFrame's plot method plots each of its columns as a different line on the same subplot, creating a legend automatically" |
| Grayscale style | PDA p. 300 | "Here I used plt.style.use('grayscale') to switch to a color scheme more suitable for black and white publication" |
| Legend title from columns | PDA p. 303 | "Note that the name “Genus” on the DataFrame’s columns is used to title the legend." |
| seaborn does aggregation | PDA p. 306 | "With data that requires aggregation or summarization before making a plot, using the seaborn package can make things much simpler" |
| Histogram definition | PDA p. 309 | "A histogram is a kind of bar plot that gives a discretized display of value frequency." |
| Density plot | PDA p. 309 | "A related plot type is a density plot, which is formed by computing an estimate of a continuous probability distribution that might have generated the observed data." |
| regplot | PDA p. 312 | "We can then use seaborn’s regplot method, which makes a scatter plot and fits a linear regression line" |
| pairs plot | PDA p. 312 | "In exploratory data analysis, it’s helpful to be able to look at all the scatter plots among a group of variables; this is known as a pairs plot or scatter plot matrix." |
| catplot kinds | PDA p. 315 | "catplot supports other plot types that may be useful depending on what you are trying to display." |
| Interactive tools | PDA p. 317 | "With tools like Altair, Bokeh, and Plotly, it’s now possible to specify dynamic, interactive graphics in Python that are intended for use with web browsers." |
| seaborn defers drawing | PCB p. 212 | "It does not do any drawing itself, instead deferring the heavy lifting to Matplotlib." |
| seaborn API signature | PCB p. 213 | "with seaborn, you will provide the pd.DataFrame as an argument and explicitly choose the x, y, and hue arguments" |
| Violin hides volume | PCB p. 218 | "the violin plot still makes it difficult to discern how many ratings there were per decade" |
| catplot kind/col/col_wrap | PCB p. 220 | "The col= argument dictates the field used to generate individual charts, and the col_wrap= argument tells us how many charts can be put together in a row" |
