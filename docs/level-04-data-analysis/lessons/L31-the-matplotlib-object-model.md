# The matplotlib object model

Almost every plotting bug in pandas work is an object-model confusion: someone calls `plt.title()` after `ax.plot()` and the title lands on the wrong figure, or they hold a `Figure` and try to call `.set_xlim`. Three objects explain all of it.

The Cookbook draws the boundary that matters most:

> "In Matplotlib, the figure refers to the drawing area, and an axes or subplot is the region on that figure that you can draw upon. Be careful not to confuse an axes, which is an area for plotting data, with an axis, which refers to the X- or Y-axis." (PCB p. 187)

So the hierarchy is:

```
Figure                      the canvas, one per image, owns everything
└── Axes                    a plotting region, owns its data, limits, ticks, title
    ├── XAxis / YAxis       the rules, tick locations and tick labels
    └── Artists             Line2D, Rectangle (bars), Text, PathPatch, Image …
```

Three consequences follow, and each one is a lesson:

1. **A figure can hold many axes**; `plt.subplots(2, 3)` returns a 2×3 `ndarray` of them.
2. **A title, label or limit belongs to an axes**, not to the figure — `fig.suptitle` is the exception.
3. **Everything drawn is an artist** returned by the drawing call, which is why you can restyle a line after plotting it.

## Building the objects explicitly

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
fig = plt.figure(figsize=(6, 4), dpi=100)
ax = fig.add_subplot(2, 2, 1)
print('types:', type(fig).__name__, type(ax).__name__)
line, = ax.plot([1,2,3], [1,4,9], 'g--')
print('plot returns:', type(line).__name__, '| axes count:', len(fig.axes))
print('xlim', ax.get_xlim(), 'ylim', ax.get_ylim())
ax.set_xlabel('Stages'); ax.set_title('My first matplotlib plot')
print('xlabel:', ax.get_xlabel(), '| title:', ax.get_title())
"
types: Figure Axes
plot returns: Line2D | axes count: 1
xlim (np.float64(0.9), np.float64(3.1)) ylim (np.float64(0.6), np.float64(9.4))
xlabel: Stages | title: My first matplotlib plot
```

Two details worth internalising. **`plot` returns a list of `Line2D` artists** — one per series — which is how you grab a handle for later (`line.set_linewidth(3)`). And **the limits are computed for you with a 5% margin**: x from 1 to 3 becomes 0.9 to 3.1, y from 1 to 9 becomes 0.6 to 9.4. That margin is why "the line touches the edge" almost never happens by default and why annotations near the top of the data still fit.

The book's preferred style is explicit about which object to call:

> "These plot axis objects have various methods that create different types of plots, and it is preferred to use the axis methods over the top-level plotting functions like plt.plot." (PDA p. 284)

`ax.plot(...)` is unambiguous; `plt.plot(...)` draws on "the current axes", a piece of global state that becomes a bug the moment two figures are open.

**Environment note:** there is no display in this sandbox, so every probe forces the `Agg` backend (`matplotlib.use("Agg")` before importing `pyplot`). `plt.show()` then returns immediately and draws nothing — `savefig` is the only way to see a figure. On a laptop in a notebook, `show()` is the interactive path and `savefig` the file path; the object model is identical.

## The grid: `subplots` versus `add_subplot`

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, os
f2, axes = plt.subplots(2, 3, figsize=(8, 4))
print('axes shape:', axes.shape, type(axes).__name__)
f2.tight_layout()
f2.savefig('/tmp/s428/fig/grid.png', dpi=100)
print('saved bytes:', os.path.getsize('/tmp/s428/fig/grid.png'), '| canvas px:', f2.canvas.get_width_height())
print('size inches:', [round(float(x), 2) for x in f2.get_size_inches()], '| dpi', f2.dpi)
"
axes shape: (2, 3) ndarray
saved bytes: 34883 | canvas px: (800, 400)
size inches: [8.0, 4.0] | dpi 100.0
```

`plt.subplots` is the convenience wrapper:

> "To make creating a grid of subplots more convenient, matplotlib includes a plt.subplots method that creates a new figure and returns a NumPy array containing the created subplot objects" (PDA p. 286)

The array is the useful part: `axes[0, 0]` is the top-left axes, and a loop over `axes.ravel()` styles all six. `fig.add_subplot(2, 2, 1)` is the older positional form, still necessary when you want a non-uniform layout.

The pixel arithmetic is worth keeping in mind: `figsize=(8, 4)` at `dpi=100` is exactly 800×400 pixels — which is the `canvas.get_width_height()` output. Publishing at "300 dpi" from the same `figsize` means 2400×1200, and axis-label font sizes that looked fine at 100 dpi will look tiny.

`tight_layout()` fixes the overlap the book warns about:

> "You may notice that the axis labels overlap. matplotlib doesn't check whether the labels overlap" (PDA p. 288)

## Non-uniform layouts with `GridSpec`

The Cookbook's recipe is the one to copy when three charts have different natural shapes — a line, a bar, and a pie:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import pandas as pd, os
ser = pd.Series((x ** 2 for x in range(7)), name='book_sales', index=[f'Day {x+1}' for x in range(7)])
fig = plt.figure(figsize=(7,4))
fig.suptitle('Book Sales Visualized in Different Ways')
gs = GridSpec(2, 2, figure=fig, hspace=.5)
ax0 = fig.add_subplot(gs[0, 0]); ax1 = fig.add_subplot(gs[0, 1]); ax2 = fig.add_subplot(gs[1, :])
ser.plot(ax=ax0); ser.plot(kind='bar', ax=ax1); ser.plot(kind='pie', ax=ax2, labels=None)
print('axes:', len(fig.axes), '| suptitle:', fig.get_suptitle())
fig.savefig('/tmp/s428/fig/books.png', dpi=100)
print('png bytes:', os.path.getsize('/tmp/s428/fig/books.png'))
"
axes: 3 | suptitle: Book Sales Visualized in Different Ways
png bytes: 27944
```

`gs[1, :]` means "the whole bottom row", which is how the pie gets the width a pie needs. Every subplot still receives its own `ax=` — pandas' `.plot()` never decides where a chart goes; it only draws into the axes you hand it.

The Cookbook then fixes each axes individually:

> "we can still modify each axes object individually to rotate labels, remove labels, change titles, etc." (PCB p. 189)

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
ser = pd.Series((x ** 2 for x in range(7)), name='book_sales', index=[f'Day {x+1}' for x in range(7)])
fig, ax = plt.subplots(figsize=(4,3))
ser.plot(kind='bar', ax=ax)
print('before:', repr(ax.get_ylabel()))
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
ax.set_title('Bar chart')
ax.set_ylabel(None)
print('rotation:', ax.get_xticklabels()[0].get_rotation(), '| ylabel:', repr(ax.get_ylabel()))
"
before: 'book_sales'
rotation: 45.0 | ylabel: ''
```

`set_xticklabels` accepts the label objects it just returned, so the idiom is "take what is there, rotate it" rather than "retype the labels" — which matters because retyping loses the formatter and the tick positions. And `set_ylabel(None)` **does** clear the pandas-supplied name here, because the setter treats `None` as "no label" rather than "leave unchanged"; if you are unsure which convention a given setter follows, print the value back as this transcript does.

## Styling: colour, marker, line style, alpha

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
fig, ax = plt.subplots()
l1, = ax.plot([1,2,3], [1,4,9], 'g--')
print('from format string:', l1.get_color(), l1.get_linestyle(), l1.get_marker())
l2, = ax.plot(np.arange(5), np.arange(5)**2, alpha=0.3, linewidth=2)
print('alpha:', l2.get_alpha(), '| linewidth:', l2.get_linewidth(), '| linestyle:', repr(l2.get_linestyle()))
print('colors:', list(plt.rcParams['axes.prop_cycle'].by_key()['color'])[:3])
"
from format string: g -- None
alpha: 0.3 | linewidth: 2.0 | linestyle: '-'
colors: [(0.12156862745098039, 0.4666666666666667, 0.7058823529411765), (1.0, 0.4980392156862745, 0.054901960784313725), (0.17254901960784313, 0.6274509803921569, 0.17254901960784313)]
```

Two ways to style, one rule: the **format string** (`'g--'`) is shorthand for colour + linestyle + marker, and keyword arguments override it. When both are given, keywords win and no warning is issued. The colour cycle is stored as **RGB triples in 0–1**, not hex, so `(0.12, 0.47, 0.71)` is the first default colour — and `'C1'`/`'C2'` are how you refer to the second and third without knowing their values. Note that the marker stayed `None` when the format string omitted one.

`alpha=0.3` is the book's tool for overplotting:

> "The style option alpha=0.3 sets the transparency of the overlaid plot." (PDA p. 286)

On a scatter plot of 50,000 points, alpha is not decoration — it is the only way density becomes visible, because fully opaque points hide each other.

## Ticks, labels, legends, and batch setting

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0,1,2,3,4], [0,1,4,9,16])
ax.set_xticks([0,1,2,3,4]); ax.set_xticklabels(['zero','one','two','three','four'], rotation=30)
ax.set_xlabel('Stages'); ax.set_title('Ticks and labels')
ax.set(xlabel='Stages (batch)', ylabel='values', xlim=(0, 4.5))
print('ticks:', [t.get_text() for t in ax.get_xticklabels()])
print('rotation:', ax.get_xticklabels()[0].get_rotation())
print('batch xlabel:', ax.get_xlabel(), '| xlim:', ax.get_xlim())
"
ticks: ['zero', 'one', 'two', 'three', 'four']
rotation: 30.0
batch xlabel: Stages (batch) | xlim: (np.float64(0.0), np.float64(4.5))
```

> "The axes class has a set method that allows batch setting of plot properties." (PDA p. 292)

`ax.set(...)` is the difference between six lines and one, and it fails loudly on an unknown keyword (`AttributeError: ... object has no property`) rather than silently ignoring it — unlike `set_ylabel(None)` above.

Legends attach to the axes and take their labels from the artists:

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
df = pd.DataFrame({'a':[1,2,3],'b':[3,2,1]})
ax = df.plot()
print('type:', type(ax).__name__, '| lines:', len(ax.lines))
print('legend:', [t.get_text() for t in ax.get_legend().get_texts()])
print('no label ->', ax.plot([0,1],[0,1])[0].get_label())
ax.legend(['first','second'])
print('after legend:', [t.get_text() for t in ax.get_legend().get_texts()])
"
type: Axes | lines: 2
legend: ['a', 'b']
no label -> _child2
after legend: ['first', 'second']
```

An artist with no label gets an underscore-prefixed internal name and is **skipped** by `legend()`. Passing a list of labels to `legend()` overrides all of them by position, which is convenient and fragile — reorder your plots and the labels silently swap.

## Annotations and patches

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4,3))
ax.bar(['a','b','c'], [3,7,2], color='steelblue')
ax.annotate('peak', xy=(1,7), xytext=(1.3,6), arrowprops={'arrowstyle':'->'})
ax.text(0, 3.2, 'first', family='monospace', fontsize=9)
print('texts:', [t.get_text() for t in ax.texts], '| patches:', len(ax.patches))
"
texts: ['peak', 'first'] | patches: 3
```

`ax.text` places a label at data coordinates; `ax.annotate` does the same plus an arrow from the text to a point. Both are `Text`/`Annotation` artists in `ax.texts`.

Bars are `Rectangle` patches — one per bar — which is the point the book makes about compound plots:

> "If you look at the implementation of many familiar plot types, you will see that they are assembled from patches." (PDA p. 296)

`len(ax.patches) == 3` is the proof. Once you know that, restyling one bar is a patch operation (`ax.patches[1].set_facecolor('red')`) rather than a re-plot.

## Saving: the file type is the extension

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4,3))
ax.bar(['a','b','c'], [3,7,2])
fig.savefig('/tmp/s428/fig/bar.pdf')
fig.savefig('/tmp/s428/fig/bar_300.png', dpi=300)
import os
for p in ('/tmp/s428/fig/bar.pdf','/tmp/s428/fig/bar_300.png'):
    print(p.split('/')[-1], os.path.getsize(p), 'bytes')
print('300dpi canvas:', fig.canvas.get_width_height())
"
bar.pdf 6675 bytes
bar_300.png 16465 bytes
300dpi canvas: (400, 300)
```

> "You can save the active figure to file using the figure object's savefig instance method." (PDA p. 296)

Three mechanics worth separating: **the extension chooses the format** (`.pdf` is vector, `.png` is raster), **`dpi` at save time changes the rendered resolution only for that save** (the PNG grew from 34,883 bytes at 100 dpi earlier in this lesson to 16,465 bytes here for a smaller figure at 300 dpi), and **the figure itself keeps its own dpi** — the canvas still reports 400×300 pixels afterwards, because `savefig(dpi=...)` does not mutate the figure.

## Two axes on one plot

```console
$ python3 -c "
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
f2, axs = plt.subplots(1, 2, sharey=True, figsize=(6,3))
axs[0].plot([0,1,2],[0,1,4]); axs[1].plot([0,1,2],[3,2,1])
print('sharey:', axs[0].get_ylim() == axs[1].get_ylim(), axs[0].get_ylim())
axr = axs[1].twinx(); axr.plot([0,1,2],[100,200,50], color='C1')
print('axes on figure:', len(f2.axes))
"
sharey: True (np.float64(-0.2), np.float64(4.2))
axes on figure: 3
```

`sharey=True` is the right fix for comparing magnitudes — two panels with different y-scales can make a doubling look flat. `twinx()` **adds a third axes**, transparent and sharing the x-axis, which is why `len(f2.axes)` is 3. That is also why a twin axis makes two series look correlated when they are not: you have given each series its own scale, so rescaling is invisible to the reader.

## Limits and failure modes

- **`plt.*` functions act on "the current axes"** — a global that misroutes calls once two figures exist.
- **Titles and labels belong to axes**; `fig.suptitle` is the only figure-level title.
- **`plot` returns artists**, so restyling is possible; ignoring the return value is fine, but you cannot restyle what you did not keep.
- **Limits are auto-padded by ~5%**, so the visual origin is rarely zero — a bar chart that must start at zero needs `ax.set_ylim(bottom=0)`.
- **`set_*` setters disagree on `None`**: `set_ylabel(None)` cleared the label here, while other setters ignore `None`; verify rather than assume.
- **`set_xticklabels` without `set_xticks`** warns or shows fewer labels than expected, because the locator decides positions, not you.
- **A legend ignores artists without labels**, and an explicit label list overrides by position.
- **Overlapping labels are not detected**; `tight_layout()` or explicit spacing is on you.
- **`twinx()` adds an axes**, and two y-scales can manufacture apparent correlation.
- **`plt.show()` does nothing under `Agg`**; `savefig` is the only output path here.
- **Figure size × dpi = pixels at save time**, and 300 dpi on a 12-inch figure is a 3600 px image — check before emailing it.
- **The display backend must be chosen before importing pyplot**; calling `matplotlib.use("Agg")` afterwards is a no-op or an error.

## Connections

- **Lesson 22**'s `plot` on a Series is the same axes object, drawn for you.
- **Lesson 23**'s macrodata frame becomes the multi-series line chart here.
- **Lesson 29**'s resampled series is what most of these charts actually show.
- **Lesson 30**'s rolling means are drawn on top of raw series with `alpha` to show both.
- **Lesson 32** moves up a level: pandas' and seaborn's `.plot()` APIs, which choose all of this for you.
- **Lesson 33** chooses the chart type from the question rather than from the API.

## Check yourself

1. What is the difference between a `Figure` and an `Axes`?
2. What does `ax.plot(...)` return, and why does it matter?
3. Why are the default limits 0.9–3.1 for data 1–3?
4. What does `plt.subplots(2, 3)` return?
5. What does `gs[1, :]` select?
6. How do you rotate existing tick labels without retyping them?
7. What does `ax.set(...)` do that individual setters do not?
8. When does `legend()` skip an artist?
9. What is a bar made of, and why does that matter?
10. What determines the saved file format?
11. What does `sharey=True` prevent?
12. Why can `twinx()` mislead?

### Answers

1. A figure is the drawing area; an axes is a region on it that holds data, limits, ticks and a title.
2. A list of `Line2D` artists, one per series — the handles you need to restyle or pass to a legend.
3. Because matplotlib pads the data range by about 5% on each side.
4. A new figure plus a NumPy `ndarray` of axes, shape `(2, 3)`.
5. The entire bottom row of the grid — one axes spanning both columns.
6. `ax.set_xticklabels(ax.get_xticklabels(), rotation=45)`.
7. It sets several properties in one call and raises on unknown property names.
8. When the artist has no label (or a label starting with an underscore).
9. A `Rectangle` patch per bar, so bars can be restyled individually after plotting.
10. The extension of the filename passed to `savefig`; `dpi=` changes resolution for that save only.
11. Two panels with different y-scales, which can make equal changes look different.
12. Because giving each series its own scale hides that one is a rescaled copy of the other.

## Exercises

1. Build a figure with `add_subplot(2, 2, 1)`, plot a line, and print the figure's axes count and the line's type.
2. Recreate the same layout with `plt.subplots(2, 2)` and print the shape of the returned array.
3. Show the 5% padding by plotting 1–3 and printing `get_xlim()`.
4. Set custom tick labels and a 45-degree rotation, then read the rotation back.
5. Use `ax.set(...)` to set xlabel, ylabel and xlim in one call.
6. Plot two labelled series from a DataFrame and print the legend texts, then override them with `legend([...])`.
7. Add one text label and one annotation with an arrow, and print `ax.texts`.
8. Plot three bars and prove they are patches; restyle the middle one by index.
9. Save the same figure as PNG at two dpi values and compare file sizes and canvas pixels.
10. Build a 2×2 grid with `GridSpec`, put the third chart across the bottom row, and add a `suptitle`.
11. Use `sharey=True` on two panels and confirm the limits are identical.
12. Add a `twinx()` and explain why the figure now reports three axes.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Figure versus axes | PCB p. 187 | "In Matplotlib, the figure refers to the drawing area, and an axes or subplot is the region on that figure that you can draw upon." |
| Axes versus axis | PCB p. 187 | "Be careful not to confuse an axes, which is an area for plotting data, with an axis, which refers to the X- or Y-axis." |
| Prefer axes methods | PDA p. 284 | "These plot axis objects have various methods that create different types of plots, and it is preferred to use the axis methods over the top-level plotting functions like plt.plot." |
| subplots convenience | PDA p. 286 | "To make creating a grid of subplots more convenient, matplotlib includes a plt.subplots method that creates a new figure and returns a NumPy array containing the created subplot objects" |
| Overlapping labels | PDA p. 288 | "You may notice that the axis labels overlap. matplotlib doesn't check whether the labels overlap" |
| alpha | PDA p. 286 | "The style option alpha=0.3 sets the transparency of the overlaid plot." |
| Rotation option | PDA p. 292 | "The rotation option sets the x tick labels at a 30-degree rotation." |
| Batch setting | PDA p. 292 | "The axes class has a set method that allows batch setting of plot properties." |
| text and annotate | PDA p. 294 | "You can add annotations and text using the text, arrow, and annotate functions." |
| Assembled from patches | PDA p. 296 | "If you look at the implementation of many familiar plot types, you will see that they are assembled from patches." |
| savefig | PDA p. 296 | "You can save the active figure to file using the figure object's savefig instance method." |
| Format from extension | PDA p. 296 | "The file type is inferred from the file extension." |
| dpi option | PDA p. 296 | "One important option that I use frequently for publishing graphics is dpi, which controls the dots-per-inch" |
| GridSpec layout | PCB p. 188 | "we can use the Matplotlib GridSpec to create a 2x2 grid" |
| Modify each axes | PCB p. 189 | "we can still modify each axes object individually to rotate labels, remove labels, change titles, etc." |
| Rotate tick labels | PCB p. 190 | "ax1.set_xticklabels(ax1.get_xticklabels(), rotation=45)" |
| Legend outside the axes | PCB p. 190 | "put legend to right of chart" |
