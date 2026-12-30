# From DataFrame to model: statsmodels and scikit-learn

The last analytical chapter of the book is about a boundary, not a model: the moment a `DataFrame` becomes `X` and `y` for a library that has never heard of pandas. Everything that can go wrong — dtype, alignment, dummies, missing values — goes wrong exactly at that boundary, and it goes wrong *silently*.

> "The point of contact between pandas and other analysis libraries is usually NumPy arrays." (PDA p. 406)

> "While details of "good" feature engineering are out of scope for this book, I will show some methods to make switching between data manipulation with pandas and modeling as painless as possible." (PDA p. 406)

**Environment note, stated up front:** `statsmodels`, `scikit-learn`, `patsy` and `scipy` are all **not installed** in this sandbox:

```console
$ python3 -c "
for m in ('statsmodels.formula.api', 'sklearn.linear_model', 'patsy'):
    try:
        __import__(m)
    except ImportError as e:
        print(m, '->', e)
"
statsmodels.formula.api -> No module named 'statsmodels'
sklearn.linear_model -> No module named 'sklearn'
patsy -> No module named 'patsy'
```

So this lesson does the honest thing: it reproduces the **data-preparation half** exactly (that is the half that belongs to pandas), and computes the fits with `numpy.linalg.lstsq`, which is the algorithm underneath both libraries. No transcript here claims to be a statsmodels or scikit-learn session.

## The boundary: `to_numpy` and its dtype trap

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'x0':[1,2,3,4,5], 'x1':[0.01,-0.01,0.25,-4.1,0.0],
                     'y':[-1.5,0.0,3.6,1.3,-2.0], 'category':['a','b','a','a','b']})
print('whole frame :', data.to_numpy().dtype, data.to_numpy().shape)
print('numeric only:', data[['x0','x1','y']].to_numpy().dtype)
"
whole frame : object (5, 4)
numeric only: float64
```

> "To turn a DataFrame into a NumPy array, use the to_numpy method" (PDA p. 406)

One string column is enough to make the whole array **`object`** — NumPy's escape hatch for mixed types — and every model library will either reject it or, worse, coerce it. Always select numeric columns explicitly (or encode the categoricals first) and check `.dtype` before you pass the array on.

## Dummy variables, and the trap inside them

```console
$ python3 -c "
import pandas as pd
data = pd.DataFrame({'x0':[1,2,3,4,5], 'x1':[0.01,-0.01,0.25,-4.1,0.0],
                     'y':[-1.5,0.0,3.6,1.3,-2.0], 'category':['a','b','a','a','b']})
dummies = pd.get_dummies(data.category, prefix='category')
print(dummies)
print('dtypes:', dummies.dtypes.astype(str).to_dict())
joined = data.drop('category', axis=1).join(dummies)
print('columns:', list(joined.columns))
"
   category_a  category_b
0        True       False
1       False        True
2        True       False
3        True       False
4       False        True
dtypes: {'category_a': 'bool', 'category_b': 'bool'}
columns: ['x0', 'x1', 'y', 'category_a', 'category_b']
```

The recipe is the book's:

> "If we wanted to replace the 'category' column with dummy variables, we create dummy variables, drop the 'category' column, and then join the result" (PDA p. 408)

**Divergence:** `get_dummies` now produces **`bool`** columns, where the book's output shows `1` and `0` integers. The values are equivalent, but `to_numpy()` on a bool column gives `bool`, not `float64`, and some code paths (matrix rank, division) behave differently. Cast deliberately: `.astype("int8")` or include them in a float conversion.

And the trap the book warns about:

> "There are some nuances to fitting certain statistical models with dummy variables" (PDA p. 408)

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame({'x0':[1,2,3,4,5], 'x1':[0.01,-0.01,0.25,-4.1,0.0], 'category':['a','b','a','a','b']})
d = pd.get_dummies(data.category, prefix='category')
X = data[['x0','x1']].join(d).to_numpy(dtype='float64')
A = np.column_stack([np.ones(len(X)), X])
print('shape:', A.shape, '| rank:', np.linalg.matrix_rank(A))
"
shape: (5, 5) | rank: 4
```

Five columns, rank 4: with an intercept present, the two dummies are perfectly collinear with it (`a + b = 1`). The model is unidentified — coefficients become arbitrary, and `lstsq` silently returns the minimum-norm solution. The fix is to **drop one dummy** (`drop_first=True` or slicing `[:, 1:]`), which is what every modelling library does internally for you and what a hand-built matrix does not.

## A real fit, one level below the libraries

```console
$ python3 -c "
import pandas as pd, numpy as np
data = pd.DataFrame({'x0':[1,2,3,4,5], 'x1':[0.01,-0.01,0.25,-4.1,0.0], 'y':[-1.5,0.0,3.6,1.3,-2.0], 'category':['a','b','a','a','b']})
d = pd.get_dummies(data.category, prefix='category')
J = data.drop('category', axis=1).join(d)
X = J[['x0','x1','category_a']].to_numpy(dtype='float64')
y = J['y'].to_numpy()
A = np.column_stack([np.ones(len(X)), X])
coef, res, rank, sv = np.linalg.lstsq(A, y, rcond=None)
pred = A @ coef
print('intercept + coefs:', np.round(coef, 4).tolist(), '| rank:', rank)
print('R2:', round(1 - ((y-pred)**2).sum()/((y-y.mean())**2).sum(), 4))
print('residuals:', np.round(y - pred, 4).tolist())
"
intercept + coefs: [-2.2385, 0.3541, 0.1508, 2.6207] | rank: 4
R2: 0.3076
residuals: [-2.2378, 1.5319, 2.1179, 0.1199, -1.5319]
```

This is what `statsmodels.OLS` and `sklearn.linear_model.LinearRegression` compute: prepend an intercept (statsmodels does it for you via its formula API, sklearn only with `fit_intercept=True`), solve least squares, report coefficients and R². Doing it once by hand is the best defence against treating those libraries as magic — and the weakest possible model (5 rows, 3 predictors) is a useful reminder that `R² = 0.31` on five points is not evidence of anything.

`np.linalg.lstsq` returns four things: coefficients, residuals (empty when the system is underdetermined), **rank**, and singular values. Rank is the number that would have told you about the dummy trap.

## What the formula API would do — and why it exists

> "patsy provides for other ways to transform categorical data, including transformations for terms with a particular ordering." (PDA p. 415)

Patsy's job is to turn `y ~ x0 + x1 + category` into a design matrix, and the book's key warning is about the operator:

> "Because the plus symbol (+) in the context of Patsy formulas does not mean addition, when you want to add columns from a dataset by name, you must wrap them in the special I function" (PDA p. 412)

So `y ~ x0 + x1` means "two terms", while `y ~ I(x0 + x1)` means "one derived column, the sum". That single distinction is why formulas are both convenient and treacherous; and since patsy is not installed here, this section is read-only knowledge, not a transcript.

The design-matrix output shows why the formula layer is worth it: it standardises, centres and expands terms, records term names, and drops one level of each categorical automatically (PDA p. 412's `DesignMatrix` prints "Intercept", "standardize(x0)", "center(x1)").

## Train/test, and the index that survives

```console
$ python3 -c "
import pandas as pd, numpy as np
rng = np.random.default_rng(0)
n = 200
d = pd.DataFrame({'x': rng.normal(size=n)}); d['y'] = 3*d['x'] + rng.normal(scale=0.5, size=n)
mask = rng.random(n) < 0.7
train, test = d[mask], d[~mask]
def fit(frame):
    A = np.column_stack([np.ones(len(frame)), frame['x']])
    return np.linalg.lstsq(A, frame['y'].to_numpy(), rcond=None)[0]
c = fit(train)
p = np.column_stack([np.ones(len(test)), test['x']]) @ c
r2 = 1 - ((test['y'].to_numpy()-p)**2).sum()/((test['y'].to_numpy()-test['y'].mean())**2).sum()
print('train coefs:', np.round(c, 3).tolist(), '| test R2:', round(float(r2), 4))
print('surviving index labels:', train.index[:5].tolist())
"
train coefs: [-0.049, 2.99] | test R2: 0.9676
```

Two pandas-specific notes. First, the recovered slope is **2.99** against a true 3.0 — the demonstration that hold-out error is the only honest score. Second, `d[mask]` keeps the **original index labels** (`[0, 1, 5, 10, 11]`), which is good for traceability and dangerous if you later concatenate prediction frames: pandas will align on those labels and silently reorder. Reset or keep deliberately, and if you build a results frame, use the same index as the test frame.

## Alignment: the bug that only pandas can cause

```console
$ python3 -c "
import pandas as pd
a = pd.Series([1.,2,3], index=['x','y','z'])
b = pd.Series([10.,20,30], index=['z','y','x'])
print('pandas adds by label:', (a+b).to_dict())
print('numpy adds by position:', (a.to_numpy()+b.to_numpy()).tolist())
"
pandas adds by label: {'x': 31.0, 'y': 22.0, 'z': 13.0}
numpy adds by position: [11.0, 22.0, 33.0]
```

The same two objects give different sums depending on whether you go through pandas or NumPy. **Feature and label must be aligned before the array boundary**, and the safe pattern is to build one frame containing `X` columns and `y` together (as the transcripts above do with `join`), then extract — never to subset two frames independently and hope the labels agree.

## Missing values stop models, quietly or loudly

```console
$ python3 -c "
import numpy as np
A = np.column_stack([np.ones(3), np.array([1., np.nan, 3.])])
y = np.array([1., 2., 3.])
try:
    np.linalg.lstsq(A, y, rcond=None)
except np.linalg.LinAlgError as e:
    print('LinAlgError:', e)
"
LinAlgError: SVD did not converge in Linear Least Squares
```

A single `NaN` in the design matrix makes least squares fail — with a message that says nothing about missing data. That is the *loud* failure. The quiet one is a `dropna()` upstream that keeps the model running with 30% fewer rows and a different population. The book's Titanic section is exactly this problem, measured:

> "I would like to use Age as a predictor, but it has missing data. There are a number of ways to do missing data imputation" (PDA p. 421)

and the counts it prints (`Age 177`, `Cabin 687`, `Embarked 2`) are the reason every modelling lesson becomes a missing-data lesson first. **Impute or drop deliberately, and record how many rows each decision removed.**

## The interface contract, summarised

| Step | pandas call | Failure if skipped |
| --- | --- | --- |
| select features | `df[cols]` | string column makes array `object` |
| encode categories | `pd.get_dummies(..., drop_first=True)` | collinearity, rank deficiency |
| align features with label | one frame, then extract | silent misalignment on labels |
| handle missing | `dropna`/`fillna` with a record | `LinAlgError` or a changed population |
| convert | `.to_numpy(dtype="float64")` | `object` arrays, bool columns |
| add intercept | `np.column_stack([ones, X])` | wrong coefficients in hand-rolled fits |
| score out of sample | hold-out split | overfitting mistaken for skill |

## Limits and failure modes

- **`statsmodels`, `sklearn`, `patsy`, `scipy` are absent here**; every fit in this lesson is NumPy.
- **One non-numeric column makes `to_numpy()` dtype `object`.**
- **`get_dummies` returns `bool`** in pandas 3, not `0/1` integers.
- **All-dummy plus intercept is rank-deficient**; drop one level.
- **`lstsq` returns the minimum-norm solution silently** when rank-deficient.
- **`NaN` in `X` raises `LinAlgError: SVD did not converge`**, an unhelpful message.
- **`dropna()` changes the population**, so record the row count before and after.
- **`.values`/`to_numpy()` discards the index**, which is exactly when alignment bugs appear.
- **Pandas addition is by label**, NumPy addition is by position — mixing them is the classic silent error.
- **A high R² on few rows means nothing**, and an in-sample R² is not a score.
- **`fit_intercept` differs by library**; sklearn needs `fit_intercept=True` to match statsmodels' default.
- **Feature engineering belongs upstream** in pandas — groupby/rolling features (lessons 24, 30), not inside the model code.

## Connections

- **Lesson 19**'s categorical dtype and **lesson 26**'s reshaping are the preprocessing this lesson's boundary consumes.
- **Lesson 30**'s rolling windows are the standard way to build time-series features.
- **Lesson 34**'s dtype discipline prevents the `object` array.
- **Lesson 35**'s tests are how you pin the exact design matrix the model sees.
- **Lesson 37**'s capstone runs a complete pipeline end to end.
- **Lesson 38** names the ecosystem libraries (scikit-learn, statsmodels, pyarrow) that sit beyond this chapter.

## Check yourself

1. Why is `to_numpy()` on a mixed frame of dtype `object`?
2. What does `get_dummies` return in pandas 3 that it did not before?
3. Why do both dummies plus an intercept make the model unidentified?
4. How do you detect that problem numerically?
5. What do the four outputs of `np.linalg.lstsq` mean?
6. Which library adds an intercept for you, and how does sklearn differ?
7. What does `~` mean in a formula, and why is `+` not addition?
8. Why keep the original index after a train/test split, and what risk comes with it?
9. How do pandas and NumPy differ when adding two misaligned Series?
10. What error does a `NaN` in `X` produce, and why is it misleading?
11. Why is in-sample R² not a score?
12. What belongs upstream of the model boundary?

### Answers

1. Because NumPy arrays are homogeneous, so mixed types fall back to Python objects.
2. `bool` columns rather than `0/1` integers.
3. The dummies sum to the intercept column, so the columns are linearly dependent.
4. `np.linalg.matrix_rank` of the design matrix is less than the number of columns.
5. Coefficients, residuals, rank, singular values.
6. statsmodels (formula API) by default; sklearn only with `fit_intercept=True`.
7. `~` separates response from predictors; `+` adds separate terms, and `I()` is needed for actual addition.
8. Traceability back to source rows; the risk is accidental label alignment when combining frames later.
9. pandas aligns by label; NumPy adds positionally.
10. `LinAlgError: SVD did not converge in Linear Least Squares`; it never mentions missing values.
11. Because the model has already seen those rows; only held-out error estimates generalisation.
12. Feature engineering: joins, groupbys, windows and encodings, all in pandas.

## Exercises

1. Build a mixed frame and show `to_numpy()` returns `object`; then fix it.
2. Create dummies for a three-level column and print their dtype.
3. Show the rank deficiency with an intercept, then fix it with one fewer dummy.
4. Fit a two-predictor model with `lstsq` and compute R² by hand.
5. Compare your coefficients with a closed-form normal-equation solution.
6. Split a frame 70/30 by a boolean mask and check the surviving index labels.
7. Reproduce the label-versus-position addition difference.
8. Insert one `NaN` into `X` and capture the `LinAlgError`.
9. Show that dropping rows for missing data changes the row count and the mean of `y`.
10. Write a function that returns `(X, y)` and a test asserting dtypes and shape.
11. Explain what `I(x0 + x1)` means and why `x0 + x1` does not.
12. List the five checks you would run before handing a frame to a model.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The boundary is NumPy | PDA p. 406 | "The point of contact between pandas and other analysis libraries is usually NumPy arrays." |
| Feature engineering scope | PDA p. 406 | "While details of “good” feature engineering are out of scope for this book, I will show some methods to make switching between data manipulation with pandas and modeling as painless as possible." |
| to_numpy | PDA p. 406 | "To turn a DataFrame into a NumPy array, use the to_numpy method" |
| Dummy recipe | PDA p. 408 | "If we wanted to replace the 'category' column with dummy variables, we create dummy variables, drop the 'category' column, and then join the result" |
| Dummy nuances | PDA p. 408 | "There are some nuances to fitting certain statistical models with dummy variables" |
| I() function | PDA p. 412 | "when you want to add columns from a dataset by name, you must wrap them in the special I function" |
| Design matrix names | PDA p. 412 | "DesignMatrix with shape (5, 2)" |
| patsy transforms | PDA p. 415 | "Patsy provides for other ways to transform categorical data, including transformations for terms with a particular ordering." |
| statsmodels purpose | PDA p. 415 | "statsmodels is a Python library for fitting many kinds of statistical models, performing statistical tests, and data exploration and visualization." |
| Formula API | PDA p. 418 | "Now we can use the statsmodels formula API and Patsy formula strings" |
| Titanic missing data | PDA p. 421 | "I would like to use Age as a predictor, but it has missing data. There are a number of ways to do missing data imputation" |
| Model choice | PDA p. 405 | "Many statistical problems can be solved by simpler techniques like ordinary least squares regression, while other problems may call for more advanced machine learning methods." |
