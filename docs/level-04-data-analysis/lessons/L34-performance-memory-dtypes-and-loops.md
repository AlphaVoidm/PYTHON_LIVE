# Performance: memory, dtypes, and cutting loops

Performance work in pandas is not micro-optimisation; it is a small number of structural decisions made early: **right dtypes, right shapes, no Python loops over rows, and no `apply` where a built-in exists.** This lesson measures each one, because the sizes of the effects are what make the discipline stick.

The book's list is exactly that list:

> "Adapting data processing code to use NumPy generally makes things much faster, as array operations typically replace otherwise comparatively extremely slow pure Python loops. Here are some tips to help get the best performance out of the library: • Convert Python loops and conditional logic to array operations and Boolean • array operations. • Use broadcasting whenever possible. • • Use arrays views (slicing) to avoid copying data. • • Utilize ufuncs and ufunc methods. • If you can’t get the performance you require after exhausting the capabilities provided by NumPy alone, consider writing code in C, FORTRAN, or Cython." (PDA p. 505)

and the Cookbook frames its chapter as the same lesson learned from incidents:

> "The recipes presented in this chapter are common mistakes I see by pandas users of all experience levels. While well-intentioned, improper usage" (PCB p. 331)

## Measure memory before you optimise it

```console
$ python3 -c "
import pandas as pd
n = 100_000
obj = pd.Series(['alpha','beta','gamma','delta'] * (n // 4))
cat = obj.astype('category')
print('object   ', obj.dtype, obj.memory_usage(deep=True))
print('category ', cat.dtype, cat.memory_usage(deep=True))
print('default string dtype:', pd.Series(['a','b']).dtype)
"
object    str 1275132
category  category 100184
default string dtype: str
```

Two results, both important:

- **Categorical storage is ~12.7× smaller** here (100 KB versus 1.3 MB) because four strings become four dictionary entries plus 100,000 small integer codes. The saving scales with cardinality, not row count: 100,000 distinct strings in a categorical would be *larger* than the strings.
- **`dtype` prints as `str`, not `object`.** pandas 3 defaults string data to the dedicated string dtype, which is the change the Cookbook describes:

> "I intentionally put "solved" in quotes because, while pandas 1.0 did introduce the pd.StringDtype(), it was not used by default by many construction and I/O methods until the 3.0 release. In effect, unless you told pandas otherwise, you would end up with dtype=object for all your string data in the 2.x series." (PCB p. 332)

and the Cookbook adds the quality argument for leaving `object` behind:

> "Odds are just silently setting things to missing values like that is not the behavior you wanted, but with the object data type, you lose a lot of control over your data quality." (PCB p. 333)

> "If you are working with pandas 3.0 and beyond, you will also see that, when PyArrow is installed, pd.StringDtype becomes significantly faster." (PCB p. 333)

**`memory_usage(deep=True)` is essential** — without `deep`, a `str`/`category` column reports only its pointers, which is why so many "my frame is small" claims are wrong by a factor of two or ten.

## Choose dtypes deliberately, and know what `convert_dtypes` does not buy you

```console
$ python3 -c "
import pandas as pd
n = 100_000
df = pd.DataFrame({'a':[0]*n, 'b':[2**8]*n, 'c':[2**16]*n, 'd':[2**32]*n})
print('default   :', df.dtypes.astype(str).to_dict(), df.memory_usage(deep=True).sum())
conv = df.convert_dtypes(dtype_backend='numpy_nullable')
print('nullable  :', conv.dtypes.astype(str).to_dict(), conv.memory_usage(deep=True).sum())
print('downcast  :', df.astype({'a':'int8','b':'int16','c':'int32'}).memory_usage(deep=True).sum())
"
default   : {'a': 'int64', 'b': 'int64', 'c': 'int64', 'd': 'int64'} 3200132
nullable  : {'a': 'Int64', 'b': 'Int64', 'c': 'Int64', 'd': 'Int64'} 3600132
downcast  : 1500132
```

This is the transcript that corrects a common misconception. `convert_dtypes(dtype_backend="numpy_nullable")` gave **`Int64` columns that use 12% *more* memory**, not less. Its job is missing-value semantics (nullable integers instead of floats), not shrinking the frame. The Cookbook is candid about the naming:

> "Please note that the numpy_nullable term is a bit of a misnomer. The argument would have probably been better named pandas_nullable or even just pandas or nullable" (PCB p. 334)

Actual memory savings come from **narrowing**: `int8`/`int16`/`int32` for `a`/`b`/`c` halved the frame (3.2 MB → 1.5 MB) because those columns hold 1, 256 and 65,536 — values that fit in a byte or two. The skill is reading `df.describe()`/`df.max()` and choosing the smallest type that cannot overflow.

> "To illustrate the impact of picking proper data types, let's start with a relatively large pd.DataFrame composed of Python integers" (PCB p. 336)

The Cookbook's automated version of the same move is `pd.to_numeric(..., downcast="signed")`, which picks the narrowest signed type that fits:

> "As a convenience, pandas can try and infer better sizes for you with a call pd.to_numeric. Passing the downcast="signed" argument will ensure that we continue to work with signed integers" (PCB p. 337)

## The loop tax, measured

```console
$ python3 -c "
import pandas as pd, numpy as np, time
s = pd.Series(np.arange(1_000_000, dtype='float64'))
t = time.perf_counter(); total = 0.0
for v in s: total += v
loop = time.perf_counter() - t
t = time.perf_counter(); total2 = float(s.sum())
vec = time.perf_counter() - t
print('python loop', round(loop, 4), '| s.sum()', round(vec, 6), '| ratio', round(loop / vec, 1))
vals = np.random.default_rng(0).normal(size=200_000)
t = time.perf_counter(); a = [max(0.0, v) for v in vals]; list_t = time.perf_counter() - t
t = time.perf_counter(); b = np.maximum(0.0, vals); np_t = time.perf_counter() - t
print('list comprehension', round(list_t, 4), '| np.maximum', round(np_t, 5), '| ratio', round(list_t / np_t, 1))
"
python loop 0.1016 | s.sum() 0.001599 | ratio 63.5
list comprehension 0.0285 | np.maximum 0.00085 | ratio 33.5
```

The Cookbook makes the same point from the other end — the loop *works*, and that is the trap:

> "Looping over the pd.Series and accumulating your own result will yield the same number" (PCB p. 338)

> "With pd.Series.sum, pandas performs the summation of elements in a lower-level language like C, avoiding any interaction with the Python runtime. In pandas speak, we would refer to this as a vectorized function." (PCB p. 338)

A 1-million-row sum is 100 ms in Python and 1.6 ms in pandas — **63×**. A clipped array is **33×** faster as a ufunc than as a comprehension. Neither number is about cleverness; both are about not paying the interpreter per element.

### Row iteration is the worst of all

```console
$ python3 -c "
import pandas as pd, numpy as np, time
rng = np.random.default_rng(0)
df = pd.DataFrame({'a': rng.integers(0, 5, 20_000), 'b': rng.normal(size=20_000)})
def t(f):
    s = time.perf_counter(); f(); return time.perf_counter() - s
t_iter  = t(lambda: [r.b for _, r in df.iterrows()])
t_tup   = t(lambda: [r.b for r in df.itertuples()])
t_vec   = t(lambda: df['b'].to_numpy())
print('iterrows  ', round(t_iter, 4))
print('itertuples', round(t_tup, 4))
print('to_numpy  ', round(t_vec, 5))
print('ratios    ', round(t_iter / t_vec, 1), round(t_tup / t_vec, 1))
"
iterrows   0.4898
itertuples 0.008
to_numpy    0.00013
ratios     3874.6 63.0
```

Three ways to read the same 20,000 values: `iterrows` is **3,875×** slower than `to_numpy()`, and `itertuples` is 63× slower. `iterrows` is the worst API in pandas for large frames because it builds a `Series` per row (with its index and dtype inference). If you must iterate, `itertuples` — but the real answer is that you almost never must.

## `apply` where a built-in exists

```console
$ python3 -c "
import pandas as pd, numpy as np, time
rng = np.random.default_rng(0)
vals = rng.normal(size=200_000)
df = pd.DataFrame({'x': vals, 'y': vals * 2})
def t(f):
    s = time.perf_counter(); f(); return time.perf_counter() - s
t_apply = t(lambda: df.apply(lambda row: row['x'] + row['y'], axis=1))
t_vec   = t(lambda: df['x'] + df['y'])
print('apply(axis=1)', round(t_apply, 4), '| vectorised', round(t_vec, 5), '| ratio', round(t_apply / t_vec, 1))
"
apply(axis=1) 0.9862 | vectorised 0.00076 | ratio 1299.4
```

**1,299×** for a column addition. `axis=1` apply is a Python function call per row plus Series construction — the same trap as `iterrows` with a friendlier face.

### But `groupby.apply` is not always the villain

```console
$ python3 -c "
import pandas as pd, numpy as np, time
rng = np.random.default_rng(0)
small = pd.DataFrame({'a': rng.integers(0, 5, 20_000), 'b': rng.normal(size=20_000)})
big = pd.DataFrame({'a': rng.integers(0, 20_000, 200_000), 'b': rng.normal(size=200_000)})
def t(f):
    s = time.perf_counter(); f(); return time.perf_counter() - s
print('5 groups    : apply', round(t(lambda: small.groupby('a').apply(lambda x: x['b'].max(), include_groups=False)), 4),
      '| max', round(t(lambda: small.groupby('a')['b'].max()), 5))
print('20000 groups: apply', round(t(lambda: big.groupby('a').apply(lambda x: x['b'].max(), include_groups=False)), 4),
      '| max', round(t(lambda: big.groupby('a')['b'].max()), 4))
"
5 groups    : apply 0.004 | max 0.00548
20000 groups: apply 1.0635 | max 0.0069
```

With **five** groups, `apply` is *faster* than the built-in — the per-group Python overhead is amortised over 4,000 rows each, and `apply` needs no group-index bookkeeping. With **20,000** groups it is **153× slower**, because now the Python call dominates. The lesson is not "never apply"; it is **"measure with your group count"**, because the crossover is real and the shape of your key distribution decides which side you are on.

**Divergence:** `groupby(...).apply` now requires `include_groups=` to be explicit when the function touches grouping columns; pandas 3 raises `TypeError` if you pass a function that references them without it. Passing `include_groups=False` is the forward-compatible spelling.

## Tools named by the book, and what is missing here

```console
$ python3 -c "
import pandas as pd, numpy as np
import importlib.util as u
print('numba:', 'installed' if u.find_spec('numba') else 'missing')
print('numexpr:', 'installed' if u.find_spec('numexpr') else 'missing')
df = pd.DataFrame({'x':[1.0,2.0],'y':[3.0,4.0]})
print('eval:', pd.eval('df.x + df.y').tolist())
print('copy_on_write:', pd.options.mode.copy_on_write)
"
numba: missing
numexpr: installed
eval: [4.0, 6.0]
copy_on_write: True
```

`pd.eval`/`df.query` route through **numexpr** for large frames, which is why they can beat plain expressions — but only when numexpr is installed and the arrays are big. `numba`, the book's JIT compiler, is absent here, so every "compile the loop" recipe is described rather than run.

**Divergence:** `pd.options.mode.copy_on_write` is deprecated and always `True` in pandas 3 — setting it does nothing and warns (`Pandas4Warning`). The behaviour it enabled is now the only behaviour:

```console
$ python3 -c "
import pandas as pd
pd.options.mode.copy_on_write = False
"
Pandas4Warning: The 'mode.copy_on_write' option is deprecated. Copy-on-Write can no longer be disabled (it is always enabled with pandas >= 3.0), and setting the option has no impact.
```

Practically: **slices no longer alias their parent**, so "modify the slice and the original changes" bugs are gone — but so is the free memory sharing that made some old code fast. `df.copy()` is explicit and cheap-ish; unbounded slicing copies silently.

The Cookbook reaches the same conclusion from a mutation benchmark:

> "In essence, any time you try to mutate a pd.Series or pd.DataFrame, you end up with a copy of the original data. While this behavior is now easier to anticipate, it also means that mutations are" (PCB p. 340)

and gives the practical rule:

> "Although pandas allows you to mutate data, the cost impact of doing so varies by data type. In some cases, it can be prohibitively expensive, so you will be best served trying to minimize mutations you have to perform at all costs." (PCB p. 339)

## Contiguity, for the cases that need it

The book's lowest-level performance note is about memory layout:

> "In this example, summing the rows of these arrays should, in theory, be faster for arr_c than arr_f since the rows are contiguous in memory." (PDA p. 506)

Row sums of a C-contiguous array walk memory in order; the same operation on an F-contiguous array strides. The measured difference in the book is 444 µs versus 581 µs — a real 30%, but only for array-sized work in tight loops, and it vanishes once you are inside pandas' own kernels.

> "When constructing a view on an array, keep in mind that the result is not guaranteed to be contiguous" (PDA p. 507)

That is the reason a "view" can be slower than a copy: `arr_c[:, :50]` is neither C- nor F-contiguous, so downstream operations lose their streaming access pattern.

## The order to optimise in

1. **Does it need to be fast?** Time the whole pipeline. Most "slow pandas" is a slow *query* or a slow file read, not slow arithmetic.
2. **Fix the dtype.** Strings to `category` (if low cardinality), integers to the narrowest safe width, floats to `float32` only if precision allows.
3. **Remove row loops.** `iterrows` → vectorised; `apply(axis=1)` → column arithmetic.
4. **Replace `apply` with a built-in** when the group count is high.
5. **Reduce copies.** Select columns first, then rows; `astype` once, not per operation.
6. **Chunk or go out-of-core** (Parquet, Arrow, DuckDB) when the frame genuinely does not fit.
7. **Only then** consider numba/Cython/C.

## Limits and failure modes

- **`memory_usage()` without `deep=True` lies** about object and string columns.
- **`convert_dtypes` is about nullability**, not size; it can increase memory.
- **Categorical wins only at low cardinality**; high-cardinality categories can be larger than strings.
- **Narrowing dtypes can overflow**; check `min()`/`max()` before casting.
- **`iterrows` is the slowest iteration API** and silently upcasts dtypes.
- **`apply(axis=1)` is a loop with extra steps** (~1,300× slower than column arithmetic here).
- **`groupby.apply` can beat built-ins on few groups**; measure at your group count.
- **`include_groups=` is now required** in pandas 3 for group-touching functions.
- **`numexpr` speeds up `eval`/`query` only when installed and when arrays are large.**
- **`numba` is not installed here**, so JIT recipes are read, not run.
- **Copy-on-Write is mandatory in pandas 3**, and the option is deprecated.
- **Contiguity matters only in tight loops**; it is the last thing to optimise, not the first.
- **Benchmarks on tiny frames mislead** — overhead dominates and ratios invert.

## Connections

- **Lesson 12**'s dtype machinery is what `convert_dtypes` and nullable types act on.
- **Lesson 19**'s `category` dtype is the biggest single memory win.
- **Lesson 25**'s `apply`/`transform` is where the groupby performance cliff lives.
- **Lesson 29**'s resampling and **lesson 30**'s windows are implemented in C and are worth preferring over hand-rolled loops.
- **Lesson 36**'s model code is where "convert to a NumPy array once" pays off.
- **Lesson 37**'s capstone runs the whole pipeline, and this is the lesson you apply when it is too slow.

## Check yourself

1. Why is `deep=True` needed for a truthful memory number?
2. What does a `category` column store instead of strings?
3. When is a categorical *worse* than a string column?
4. What problem does `convert_dtypes(dtype_backend="numpy_nullable")` actually solve?
5. How did the transcript halve a frame's memory?
6. How much slower was a Python loop than `Series.sum()` here?
7. How much slower was `iterrows` than `to_numpy()`?
8. Why is `apply(axis=1)` slow?
9. When can `groupby.apply` beat `groupby.max()`?
10. What does `include_groups=False` mean?
11. What changed about Copy-on-Write in pandas 3?
12. Why does contiguity matter only sometimes?

### Answers

1. Without it, only the pointers to strings/objects are counted, not the strings.
2. A small integer code per row plus a dictionary of the distinct values.
3. When cardinality approaches the row count, the dictionary costs more than the codes save.
4. Missing-value semantics — nullable `Int64` instead of `int64`-with-floats — not memory.
5. By narrowing `int64` columns to `int8`/`int16`/`int32`.
6. 63.5× slower (0.10 s versus 0.0016 s on a million rows).
7. 3,875× slower.
8. It builds a `Series` and calls Python once per row.
9. When there are few groups and each group is large, so the per-group Python overhead is amortised.
10. Exclude the grouping columns from the frame passed to the function — required in pandas 3.
11. It can no longer be disabled; slices never alias their parent.
12. Because it only affects streaming access in tight loops over large arrays; pandas' kernels handle layout internally.

## Exercises

1. Measure `memory_usage(deep=True)` for a string column and its categorical twin at 4 and at 50,000 distinct values.
2. Halve a frame's memory by narrowing integer dtypes; verify no value overflowed.
3. Show that `convert_dtypes` increases memory on an all-integer frame and explain why.
4. Time a Python loop, a comprehension and a vectorised sum on the same million values.
5. Compare `iterrows`, `itertuples` and `to_numpy()` on 20,000 rows and report ratios.
6. Replace an `apply(axis=1)` with column arithmetic and confirm identical results.
7. Find the group count at which `groupby.apply` stops beating `groupby.max()` on your machine.
8. Trigger the `include_groups` error and fix it.
9. Check whether `numexpr` is installed and time `query` on a large frame with and without it.
10. Show that a slice no longer aliases its parent under Copy-on-Write.
11. Explain why an F-contiguous array is slower for row sums and when this matters.
12. Write the checklist you would run before concluding "pandas is slow".

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Performance tips list | PDA p. 505 | "Convert Python loops and conditional logic to array operations and Boolean" |
| Views over copies | PDA p. 505 | "Use arrays views (slicing) to avoid copying data." |
| Beyond NumPy | PDA p. 505 | "If you can’t get the performance you require after exhausting the capabilities provided by NumPy alone, consider writing code in C, FORTRAN, or Cython." |
| Contiguity claim | PDA p. 506 | "summing the rows of these arrays should, in theory, be faster for arr_c than arr_f since the rows are contiguous in memory" |
| Views may not be contiguous | PDA p. 507 | "When constructing a view on an array, keep in mind that the result is not guaranteed to be contiguous" |
| Common mistakes | PCB p. 331 | "The recipes presented in this chapter are common mistakes I see by pandas users of all experience levels." |
| String dtype history | PCB p. 332 | "you would end up with dtype=object for all your string data in the 2.x series" |
| numpy_nullable misnomer | PCB p. 334 | "Please note that the numpy_nullable term is a bit of a misnomer." |
| Intro to dtype impact | PCB p. 336 | "To illustrate the impact of picking proper data types, let’s start with a relatively large pd.DataFrame composed of Python integers" |
| object loses control | PCB p. 333 | "Odds are just silently setting things to missing values like that is not the behavior you wanted, but with the object data type, you lose a lot of control over your data quality." |
| StringDtype faster | PCB p. 333 | "If you are working with pandas 3.0 and beyond, you will also see that, when PyArrow is installed, pd.StringDtype becomes significantly faster." |
| downcast infer | PCB p. 337 | "As a convenience, pandas can try and infer better sizes for you with a call pd.to_numeric." |
| loop yields same number | PCB p. 338 | "Looping over the pd.Series and accumulating your own result will yield the same number" |
| vectorized means C | PCB p. 338 | "With pd.Series.sum, pandas performs the summation of elements in a lower-level language like C, avoiding any interaction with the Python runtime." |
| mutation cost | PCB p. 339 | "Although pandas allows you to mutate data, the cost impact of doing so varies by data type." |
| CoW copies | PCB p. 340 | "any time you try to mutate a pd.Series or pd.DataFrame, you end up with a copy of the original data." |
