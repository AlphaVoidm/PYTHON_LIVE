# Transforming columns: map, replace, binning and dummies

The previous four lessons moved data between formats. This one changes its *shape*: one column becomes another column, a numeric column becomes categories, a categorical column becomes a block of indicator columns. The book calls the whole section "Data Transformation" and opens with the reason it deserves a chapter:

> "For many datasets, you may wish to perform some transformation based on the values in an array, Series, or column in a DataFrame." (PDA p. 211)

There are five tools, and the trick is knowing which one is not a loop in disguise.

## `map`: the value-level tool

> "The map method on a Series (also discussed in "Function Application and Mapping" on page 158) accepts a function or dictionary-like object containing a mapping to do the transformation of values" (PDA p. 212)

The book's meat example, executed:

```console
$ python3 -c "
import pandas as pd
meat = pd.DataFrame({'food': ['bacon', 'pulled pork', 'bacon', 'pastrami', 'corned beef', 'bacon', 'pastrami', 'honey ham', 'nova lox'],
                     'ounces': [4, 3, 12, 6, 7.5, 8, 3, 5, 6]})
m = {'bacon': 'pig', 'pulled pork': 'pig', 'pastrami': 'cow', 'corned beef': 'cow', 'honey ham': 'pig', 'nova lox': 'salmon'}
meat['animal'] = meat['food'].map(m)
print(meat.to_string())
"
       food  ounces  animal
0     bacon     4.0     pig
1  pulled pork  3.0     pig
2     bacon    12.0     pig
3  pastrami     6.0     cow
4  corned beef   7.5     cow
5     bacon     8.0     pig
6  pastrami     3.0     cow
7  honey ham     5.0     pig
8   nova lox     6.0  salmon
```

Three properties of `map` are worth memorising, because they are what make it different from a Python dict lookup in a loop:

1. **A missing key becomes `NaN`, not `KeyError`.** `meat['food'].map({'bacon': 'pig'})` gives `['pig', nan, 'pig', nan, ...]`. That is a data-quality feature: it shows you which values you forgot to classify.
2. **It is a dict lookup, not a function call per row** (when you pass a dict), so it is fast on millions of rows.
3. **`map` only exists on a Series.** For a whole DataFrame you need `DataFrame.map` (below), because "map this one column" and "map every cell" are different operations.

`map` also accepts a function — one that takes a scalar and returns a scalar. When the mapping is total (every value is covered), the codes can become a proper dtype:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips['smoker'].map({'No': False, 'Yes': True}).dtype)
"
bool
```

The text column became a real boolean column, which is what `tips['smoker'] == 'No'` only pretends to be.

### `DataFrame.map`, and the `applymap` that is gone

Until pandas 2.1 the tool for "apply a function to every cell" was `DataFrame.applymap`. It is **removed in pandas 3**; the replacement is `DataFrame.map`:

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame(np.random.default_rng(0).standard_normal((4, 4)))
print(df.map(lambda x: f'{x:.2f}').iloc[0].tolist())
try:
    df.applymap(lambda x: x)
except AttributeError as e:
    print('applymap:', type(e).__name__, str(e)[:55])
"
['0.13', '-0.13', '0.64', '0.10']
applymap: AttributeError 'DataFrame' object has no attribute 'applymap'
```

The name change is an improvement: `Series.map` and `DataFrame.map` now mean the same thing at two levels, and the second is unavoidably slow (a Python call per cell), which its name no longer hides.

## `replace`: values, not positions

`map` transforms *every* value. `replace` substitutes *some* values and leaves the rest alone, which is what cleaning sentinel codes requires:

> "The -999 values might be sentinel values for missing data. To replace these with NA values that pandas understands, we can use replace, producing a new Series" (PDA p. 213)

```console
$ python3 -c "
import pandas as pd, numpy as np
s = pd.Series([-999, 1, 2, -999, -1000, 3])
print('scalar:', s.replace(-999, np.nan).tolist())
print('list  :', s.replace([-999, -1000], np.nan).tolist())
print('pairs :', s.replace([-999, -1000], [np.nan, 0]).tolist())
print('dict  :', s.replace({-999: np.nan, -1000: 0}).tolist())
print('dtype :', s.replace([-999, -1000], np.nan).dtype)
"
scalar: [nan, 1.0, 2.0, nan, -1000.0, 3.0]
list  : [nan, 1.0, 2.0, nan, nan, 3.0]
pairs : [nan, 1.0, 2.0, nan, 0.0, 3.0]
dict  : [nan, 1.0, 2.0, nan, 0.0, 3.0]
dtype : float64
```

Four spellings, one method. The int column became `float64` the moment `NaN` entered — lesson 11's upcast, triggered by a transformation rather than by a parse.

> "The data.replace method is distinct from data.str.replace, which performs element-wise string substitution." (PDA p. 214)

That sentence prevents a whole class of bug: `replace("a", "b")` on a string column replaces *the whole value* if it equals `"a"`, while `.str.replace("a", "b")` replaces every occurrence *inside* the string (lesson 20). `"banana"` is untouched by the first and becomes `"bbnbnb"` under the second.

**Divergence:** `replace` no longer downcasts by default and `inplace=True` is gone from the pandas 3 API in the same way as everywhere else; assign the result. The `downcast` argument still exists and is a trap — it silently changes dtypes when the values allow it.

## Renaming axes

> "Like values in a Series, axis labels can be similarly transformed by a function or mapping of some form to produce new, differently labeled objects." (PDA p. 214)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame(np.arange(12).reshape((3, 4)), index=['Ohio', 'Colorado', 'New York'], columns=['one', 'two', 'three', 'four'])
print('index.map:', data.index.map(lambda x: x[:4].upper()).tolist())
print('rename   :', data.rename(index={'OHIO': 'INDIANA'}, columns={'three': 'peekaboo'}).columns.tolist())
"
index.map: ['OHIO', 'COLO', 'NEW ']
rename   : ['one', 'two', 'peekaboo', 'four']
```

- **`rename`** takes dicts (rename these labels), functions (apply to every label) or `axis=`, and leaves everything else alone.
- **`df.index.map(...)`** returns a new Index you must assign; it is the right tool when *every* label changes.
- "rename saves you from the chore of copying the DataFrame manually and assigning new values to its index and columns attributes" (PDA p. 215) — and unlike assignment, it cannot silently misalign.

## Discretization: turning numbers into bins

> "Continuous data is often discretized or otherwise separated into "bins" for analysis." (PDA p. 215)

The book's age example uses `pd.cut` with explicit edges `[18, 25, 35, 60, 100]`:

```console
$ python3 -c "
import pandas as pd
ages = [20, 22, 25, 27, 21, 23, 37, 31, 61, 45, 41, 32]
cats = pd.cut(ages, [18, 25, 35, 60, 100])
print(cats.tolist()[:4])
print('counts:', cats.value_counts().sort_index().to_dict())
"
[Interval(18, 25, closed='right'), Interval(18, 25, closed='right'), Interval(18, 25, closed='right'), Interval(25, 35, closed='right')]
counts: {Interval(18, 25, closed='right'): 5, Interval(25, 35, closed='right'): 3, Interval(35, 60, closed='right'): 3, Interval(60, 100, closed='right'): 1}
```

The result is a **Categorical of Intervals** — lesson 13's type, arriving from a different direction — and the book spells out the notation:

> "In the string representation of an interval, a parenthesis means that the side is open (exclusive), while the square bracket means it is closed (inclusive). You can change which side is closed by passing right=False" (PDA p. 216)

```console
$ python3 -c "
import pandas as pd
ages = [20, 22, 25, 27, 21, 23, 37, 31, 61, 45, 41, 32]
print('right=False:', pd.cut(ages, [18, 25, 35, 60, 100], right=False).categories.tolist())
print('labels     :', pd.cut(ages, [18, 25, 35, 60, 100], labels=['Youth', 'YoungAdult', 'MiddleAged', 'Senior']).tolist()[:4])
print('precision  :', pd.cut([0.1234, 1.5678], 3, precision=2).categories.tolist())
"
right=False: [Interval(18, 25, closed='left'), Interval(25, 35, closed='left'), Interval(35, 60, closed='left'), Interval(60, 100, closed='left')]
labels     : ['Youth', 'Youth', 'Youth', 'YoungAdult']
precision  : [Interval(0.12, 0.6, closed='right'), Interval(0.6, 1.09, closed='right'), Interval(1.09, 1.57, closed='right')]
```

Three things that catch people out:

- **`right=True` is the default**, so `25` lands in `(18, 25]`, not in `(25, 35]`. Age 25 is in the first bin; age 25.0001 is in the second.
- **A value equal to the lowest edge is excluded** under `(18, 25]`. Pass `include_lowest=True` to keep it: `pd.cut([18, 25], [18, 25, 35], include_lowest=True)` gives `Interval(17.999, 25.0, closed='right')` for both.
- **Passing an `int` instead of a list asks for that many equal-width bins** over the data's range (`pd.cut(x, 3)`), and `precision=` controls how the edges are rounded.

> "You can override the default interval-based bin labeling by passing a list or array to the labels" (PDA p. 216) — and with `labels`, the result is still a Categorical, so `value_counts` keeps all bins in order even when one is empty (lesson 13's `observed`).

`qcut` (quantile bins) was covered in lesson 13; the distinction stands: **`cut` bins by value, `qcut` bins by count.**

## Detecting and filtering outliers

Binning is one way to tame extremes. The book's other way is to filter them, using vectorised masks rather than a loop:

```console
$ python3 -c "
import pandas as pd, numpy as np
df = pd.DataFrame(np.random.default_rng(0).standard_normal((4, 4)))
print('rows with any |x| > 1:', len(df[(df.abs() > 1).any(axis='columns')]))
print('np.sign:', np.sign(df).iloc[0].tolist())
"
rows with any |x| > 1: 3
np.sign: [1.0, -1.0, 1.0, 1.0]
```

"The statement np.sign(data) produces 1 and –1 values based on whether the values in data are positive or negative" (PDA p. 219). Both are lesson 9's Boolean indexing applied to a DataFrame: `.any(axis="columns")` reduces the mask row-wise, `np.sign` gives an element-wise indicator. `np.clip` is the third tool — it caps values at thresholds instead of removing the rows.

## Permutation and sampling

> "Permuting (randomly reordering) a Series or the rows in a DataFrame is possible using the numpy.random.permutation function." (PDA p. 219)

```console
$ python3 -c "
import pandas as pd, numpy as np
d5 = pd.DataFrame(np.arange(5 * 7).reshape((5, 7)))
samp = np.random.default_rng(1).permutation(5)
print('permutation:', samp.tolist())
print('take       :', d5.take(samp).index.tolist())
print('sample     :', d5.sample(n=3, random_state=1).index.tolist())
print('frac       :', len(d5.sample(frac=0.4, random_state=1)))
"
permutation: [4, 0, 1, 2, 3]
take       : [4, 0, 1, 2, 3]
sample     : [2, 1, 4]
frac       : 2
```

**Divergence:** the book uses `np.random.permutation` on the global NumPy state (lesson 7's problem). The transcript above uses `default_rng(1)` and `sample(random_state=1)`; the book's own text was written before the generator split.

> "To select a random subset without replacement (the same row cannot appear twice), you can use the sample method on Series and DataFrame" (PDA p. 220)

The three sampling calls and when to use them:

| Call | Meaning | Keep the index? |
| --- | --- | --- |
| `df.sample(n=3)` | 3 random rows, no repeats | yes (so you can trace back) |
| `df.sample(frac=0.4)` | 40% of the rows | yes |
| `df.take(idx)` | rows at these positions | yes |
| `df.sample(n=3).reset_index(drop=True)` | new 0..n-1 labels | no |

`sample` also takes `weights=`, which is how survey data and class balancing are done: `tips.sample(n=3, random_state=0, weights="size")` draws tables proportionally to party size.

## Indicator variables

> "Another type of transformation for statistical modeling or machine learning applications is converting a categorical variable into a dummy or indicator matrix. If a column in a DataFrame has k distinct values, you would derive a matrix or DataFrame with k columns containing all 1s and 0s." (PDA p. 221)

```console
$ python3 -c "
import pandas as pd
key = pd.DataFrame({'key': ['b', 'b', 'a', 'c', 'a', 'b'], 'data1': range(6)})
print(pd.get_dummies(key['key']).to_string())
print('dtype:', pd.get_dummies(key['key']).dtypes.unique())
print('prefix:', pd.get_dummies(key, columns=['key'], prefix='k').columns.tolist())
print('drop_first:', pd.get_dummies(key['key'], drop_first=True).columns.tolist())
"
       a      b      c
0  False   True  False
1  False   True  False
2   True  False  False
3  False  False   True
4   True  False  False
5  False   True  False
dtype: [dtype('bool')]
prefix: ['data1', 'k_a', 'k_b', 'k_c']
drop_first: ['b', 'c']
```

**Divergence:** the book's output is `0` and `1` (its pandas returned `uint8`); pandas 3 returns **`bool`** (lesson 13 flagged the same thing). Sums still work — `bool` sums as integers — but anything that writes the frame to a format that does not support booleans will show `True`/`False`, and a linear-model library may want floats. `astype(int)` is the explicit conversion.

`drop_first=True` drops one column to avoid the **dummy variable trap**: with all k indicators plus an intercept, the columns are perfectly collinear. It is not needed for pandas analysis, and it is essential for regression.

### Multiple membership

A column of `"A|B|C"` needs one indicator per token, not per value:

> "If a row in a DataFrame belongs to multiple categories, we have to use a different approach to create the dummy variables." (PDA p. 222)

```console
$ python3 -c "
import pandas as pd
genres = pd.Series(['Animation|Children\'s|Comedy', 'Adventure|Children\'s|Fantasy', 'Comedy|Romance'])
print(genres.str.get_dummies('|').to_string())
print('dtype:', genres.str.get_dummies('|').dtypes.unique())
"
   Adventure  Animation  Children's  Comedy  Fantasy  Romance
0          0          1           1       1        0        0
1          1          0           1       0        1        0
2          0          0           0       1        0        1
```

`Series.str.get_dummies(sep)` is the whole recipe: split on the separator and produce one indicator per distinct token. Note the dtype — `int64`, not `bool` here — a small inconsistency in the API worth knowing before you concatenate the two kinds of dummies.

The book's own version builds the same thing with a loop and `pd.Series(...).str.get_dummies`, then warns:

> "For much larger data, this method of constructing indicator variables with multiple membership is not especially speedy. It would be better to write a lower-level function that writes directly to a NumPy array, and then wrap the result in a DataFrame." (PDA p. 223)

### Bins plus dummies

"A useful recipe for statistical applications is to combine pandas.get_dummies with a discretization function like pandas.cut" (PDA p. 223):

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
binned = pd.cut(tips['total_bill'], [0, 10, 20, 30, 60], labels=['low', 'mid', 'high', 'vhigh'])
print(pd.get_dummies(binned).sum().to_dict())
"
{'low': 17, 'mid': 130, 'high': 65, 'vhigh': 32}
```

`cut` → Categorical → `get_dummies` → indicator block, in one line, with counts you can sanity-check (17 + 130 + 65 + 32 = 244, the length of `tips`).

## `pipe`: readability without temporaries

The Cookbook's argument for `pipe` is about naming intermediate frames:

> "The alternative approach is to express your code as a pipeline, where each step accepts and returns a pd.DataFrame" (PCB p. 148)

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
def add_tip_pct(df): return df.assign(tip_pct=df['tip'] / df['total_bill'])
def only_dinner(df): return df[df['time'] == 'Dinner']
print(tips.pipe(add_tip_pct).pipe(only_dinner).pipe(lambda d: d.groupby('day')['tip_pct'].mean()).round(4).to_dict())
"
{'Fri': 0.1589, 'Sat': 0.1532, 'Sun': 0.1669, 'Thur': 0.1597}
```

`pipe` does exactly one thing: it calls the function with the frame as its first argument. That is enough to turn a stack of assignments into a readable left-to-right expression, with each step testable on its own.

The Cookbook draws the line that matters:

> "While there may be conceptual overlap, generally, in your code, you should think of .map as working element-wise, whereas .agg and .transform will try as best as they can to work with larger sequences of data at once." (PCB p. 138)

| Tool | Operates on | Output shape |
| --- | --- | --- |
| `Series.map` | one value at a time | same length |
| `DataFrame.map` | one cell at a time | same shape |
| `replace` | values matching a pattern | same shape |
| `transform` | a whole column (vectorised) | **same length** |
| `agg` | a whole column (vectorised) | reduced |
| `apply` | whatever you give it | **anything** |

The last row is why the Cookbook calls `apply` "overused" (PCB p. 138). The next unit's groupby lessons are where `agg` and `transform` earn their keep; here the relevant fact is that `map`/`replace` are element-level and `pipe` is structural.

## Limits and failure modes

- **`applymap` no longer exists**; use `DataFrame.map`.
- **`Series.map` with a dict silently produces `NaN` for unmatched keys** — sometimes what you want, sometimes a lost category.
- **`map` with a function is a Python call per element**; prefer a dict, `np.where`, or `pd.cut`.
- **`replace` and `.str.replace` are different operations** on the whole value versus inside it.
- **`replace(..., inplace=True)` is gone** from the pandas 3 API; assign the result.
- **`cut` is right-closed by default**, so the lowest edge is excluded unless `include_lowest=True`.
- **`cut(x, 3)` guesses equal-width bins**, which is rarely what an analyst wants and looks authoritative.
- **`qcut` fails on duplicate edges** when the data has many repeated values; `duplicates="drop"` is the escape (lesson 13).
- **`get_dummies` returns `bool`** in pandas 3, while `str.get_dummies` returns `int64`.
- **`get_dummies(drop_first=True)`** is for regression, not for analysis; dropping a level loses information.
- **Sampling without `random_state` is not reproducible**, and `np.random.permutation` still uses the global state.
- **`sample` keeps the original index**, so downstream positional code must not assume 0..n-1.

## Connections

- **Lesson 6**'s vectorised operations are what `map`/`apply` should be replaced with where possible.
- **Lesson 7**'s `default_rng` is the correct source of randomness for permutation and sampling.
- **Lesson 9**'s Boolean indexing is the outlier filter.
- **Lesson 11**'s dtypes explain why a `replace(..., NaN)` upcasts an int column.
- **Lesson 13**'s categoricals are what `cut`, `qcut` and `get_dummies` produce and consume.
- **Lesson 20** covers `.str.replace` and the other string methods.
- **Lesson 21** covers `explode` as the alternative to `str.get_dummies` for membership columns.
- **Lesson 25** covers `transform` and `apply` inside groupby, where the distinction becomes essential.

## Check yourself

1. What happens when `Series.map` is given a dict that misses a value?
2. Which method replaced `applymap`?
3. How does `Series.replace(-999, np.nan)` differ from `Series.str.replace`?
4. In `pd.cut(ages, [18, 25, 35])`, which bin does 25 fall into, and why?
5. How do you keep a value equal to the lowest edge?
6. What does `pd.cut(x, 3)` mean?
7. Why does `get_dummies` return `bool` here and `str.get_dummies` return `int64`?
8. What is the dummy variable trap, and which argument avoids it?
9. What does `pipe` do that a method chain does not?
10. Why is `sample` preferred over `np.random.permutation` for drawing a subset?

### Answers

1. The value becomes `NaN` — a silent missing value, not an error.
2. `DataFrame.map`.
3. `Series.replace` substitutes whole values; `.str.replace` substitutes substrings inside every value.
4. `(18, 25]` — the intervals are closed on the right by default, so 25 belongs to the first bin.
5. `include_lowest=True`, which extends the first interval's lower edge by a fraction.
6. Split the data's range into 3 equal-width bins.
7. Two different implementations were written at different times; the `get_dummies` one was updated to booleans in pandas 3.
8. Perfect collinearity when every level has an indicator and the model has an intercept; `drop_first=True`.
9. It lets you apply an arbitrary function to the whole frame inside a chain without a temporary variable.
10. `sample` takes `random_state` (reproducible) and can do fractions and weights; `permutation` uses the global NumPy state.

## Exercises

1. Map a dict onto a text column and count the `NaN`s, then fill them with `"unknown"`.
2. Convert `tips["smoker"]` to booleans with `map` and check the dtype.
3. Reproduce the `applymap` `AttributeError` and rewrite the call with `DataFrame.map`.
4. Replace `-999` and `-1000` in a Series in all four spellings and compare the results.
5. Bin the tips `total_bill` into four fixed bins with labels, then count each bin and check the total.
6. Repeat with `right=False` and explain which rows moved.
7. Use `include_lowest=True` with a value equal to the first edge.
8. Rewrite the `cut` + `get_dummies` recipe and verify the counts sum to the row count.
9. Build indicators from a `"A|B"`-style column with `str.get_dummies` and compare dtypes.
10. Write a three-step `pipe` chain that filters, computes a ratio and aggregates.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Why transform | PDA p. 211 | "For many datasets, you may wish to perform some transformation based on the values in an array, Series, or column in a DataFrame." |
| map takes a function or dict | PDA p. 212 | "The map method on a Series (also discussed in “Function Application and Mapping” on page 158) accepts a function or dictionary-like object containing a mapping to do the transformation of values" |
| Sentinels to replace | PDA p. 213 | "The -999 values might be sentinel values for missing data. To replace these with NA values that pandas understands, we can use replace, producing a new Series" |
| replace vs str.replace | PDA p. 214 | "The data.replace method is distinct from data.str.replace, which performs element-wise string substitution." |
| Axis labels transform | PDA p. 214 | "Like values in a Series, axis labels can be similarly transformed by a function or mapping of some form to produce new, differently labeled objects." |
| rename saves chore | PDA p. 215 | "rename saves you from the chore of copying the DataFrame manually and assigning new values to its index and columns attributes." |
| Discretization | PDA p. 215 | "Continuous data is often discretized or otherwise separated into “bins” for analysis." |
| Interval notation | PDA p. 216 | "In the string representation of an interval, a parenthesis means that the side is open (exclusive), while the square bracket means it is closed (inclusive). You can change which side is closed by passing right=False" |
| Custom labels | PDA p. 216 | "You can override the default interval-based bin labeling by passing a list or array to the labels" |
| np.sign | PDA p. 219 | "The statement np.sign(data) produces 1 and –1 values based on whether the values in data are positive or negative" |
| Permutation | PDA p. 219 | "Permuting (randomly reordering) a Series or the rows in a DataFrame is possible using the numpy.random.permutation function." |
| sample without replacement | PDA p. 220 | "To select a random subset without replacement (the same row cannot appear twice), you can use the sample method on Series and DataFrame" |
| Indicator matrix | PDA p. 221 | "Another type of transformation for statistical modeling or machine learning applications is converting a categorical variable into a dummy or indicator matrix." |
| Multiple membership | PDA p. 222 | "If a row in a DataFrame belongs to multiple categories, we have to use a different approach to create the dummy variables." |
| Slow membership dummies | PDA p. 223 | "For much larger data, this method of constructing indicator variables with multiple membership is not especially speedy." |
| cut plus dummies | PDA p. 223 | "A useful recipe for statistical applications is to combine pandas.get_dummies with a discretization function like pandas.cut" |
| Pipe as pipeline | PCB p. 148 | "The alternative approach is to express your code as a pipeline, where each step accepts and returns a pd.DataFrame" |
| map is element-wise | PCB p. 138 | "generally, in your code, you should think of .map as working element-wise, whereas .agg and .transform will try as best as they can to work with larger sequences of data at once" |
