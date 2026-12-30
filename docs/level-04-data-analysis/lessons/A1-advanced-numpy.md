# Advanced NumPy: internals, broadcasting, structured arrays

Every pandas column is a NumPy array with an index bolted on, and every slow pandas operation is usually a NumPy operation done in the wrong shape. This optional appendix-level lesson goes one layer down: what an `ndarray` actually is, how shape changes avoid copying, how broadcasting decides what is legal, and what the ufunc, structured-array and sorting machinery gives you.

> "In this appendix, I will go deeper into the NumPy library for array computing. This will include more internal details about the ndarray type and more advanced array manipulations and algorithms." (PDA p. 473)

The book also fixes the modern random API up front:

> "Throughout the chapters, I will generate random data for many examples that will use the default random number generator in the numpy.random module" (PDA p. 473)

which is why every probe here uses `np.random.default_rng(seed)` rather than the legacy `np.random.seed`.

## What an ndarray is

```console
$ python3 -c "
import numpy as np
a = np.arange(24, dtype='int32').reshape(2, 3, 4)
print('shape', a.shape, '| strides', a.strides, '| itemsize', a.itemsize, '| ndim', a.ndim)
print('C-contiguous:', a.flags['C_CONTIGUOUS'], '| OWNDATA:', a.flags['OWNDATA'])
t = a.T
print('transpose strides', t.strides, '| shares memory:', np.shares_memory(a, t))
"
shape (2, 3, 4) | strides (48, 16, 4) | itemsize 4 | ndim 3
C-contiguous: True | OWNDATA: False
transpose strides (4, 16, 48) | shares memory: True
```

An `ndarray` is **one flat block of memory plus a shape and a stride triple**. The strides say how many bytes to jump to advance one step along each axis: 48 bytes to move between the two 3×4 planes (12 int32s), 16 between rows (4 int32s), 4 between columns (one int32). The transpose did not move a single byte — it reversed the strides. That is why it is instant and why it shares memory.

`OWNDATA: False` on `a` is a reminder that `reshape` on an existing array returns a **view**: the `arange(24)` array is the owner, and `a` is a lens on it.

This is the mental model that explains the rest of the lesson: **most array operations either change the metadata (free) or copy the data (not free)**, and you can tell which by `np.shares_memory`.

## Reshaping without copying

```console
$ python3 -c "
import numpy as np
a = np.arange(24, dtype='int32').reshape(2, 3, 4)
print('reshape(-1, 6):', a.reshape(-1, 6).shape, '| ravel shares:', np.shares_memory(a, a.ravel()))
print('flatten shares:', np.shares_memory(a, a.flatten()))
print('swapaxes(0,2):', a.swapaxes(0, 2).shape, '| T owns data:', a.T.flags['OWNDATA'])
"
reshape(-1, 6): (4, 6) | ravel shares: True | flatten shares: False
swapaxes(0, 2): (4, 3, 2) | T owns data: False
```

> "In many cases, you can convert an array from one shape to another without copying any data. To do this, pass a tuple indicating the new shape to the reshape ar" (PDA p. 476)

The `-1` in `reshape(-1, 6)` means "whatever is needed" — here 24/6 = 4 rows. And the pair to memorise: **`ravel()` returns a view when it can; `flatten()` always copies.** Both give the same values; only one is free.

`swapaxes` is the general transpose (here 3-D swapping axes 0 and 2), and like `.T` it is metadata-only.

## Combining and splitting

```console
$ python3 -c "
import numpy as np
b = np.arange(6).reshape(2, 3)
print('concatenate:', np.concatenate([b, b]).shape, '| vstack:', np.vstack([b, b]).shape, '| hstack:', np.hstack([b, b]).shape)
print('column_stack:', np.column_stack([b, b]).shape, '| stack axis=1:', np.stack([b, b], axis=1).shape)
print('split axis=1:', [x.shape for x in np.split(b, 3, axis=1)])
print('repeat axis=0:', np.repeat(b, 2, axis=0).shape, '| tile (2,1):', np.tile(b, (2, 1)).shape)
"
concatenate: (4, 3) | vstack: (4, 3) | hstack: (2, 6)
column_stack: (2, 6) | stack axis=1: (2, 2, 3)
split axis=1: [(2, 1), (2, 1), (2, 1)]
repeat axis=0: (4, 3) | tile (2, 1): (4, 3)
```

The distinction that trips people: **`concatenate`/`hstack`/`vstack` join along an existing axis; `stack` creates a new one.** `np.stack([b, b], axis=1)` gives `(2, 2, 3)` — a third dimension — which is what pandas does internally when it builds a 3-D array out of a MultiIndex.

`repeat` and `tile` both produced `(4, 3)` here but mean different things: `repeat(b, 2, axis=0)` duplicates each row (`0,0,1,1`), `tile(b, (2,1))` repeats the whole block (`0,1,0,1`). Same shape, different data.

## Indexing, fancy and Boolean

```console
$ python3 -c "
import numpy as np
b = np.arange(6).reshape(2, 3)
print('take [0,2]:', b.take([0, 2], axis=1).tolist(), '| fancy:', b[:, [0, 2]].tolist())
mask = b > 2
print('mask sum:', int(mask.sum()), '| b[mask]:', b[mask].tolist())
print('where:', np.where(b > 2, b, 0).tolist())
"
take [0,2]: [[0, 2], [3, 5]] | fancy: [[0, 2], [3, 5]]
boolean sum: 3 | b[mask]: [3, 4, 5]
where: [[0, 0, 0], [3, 4, 5]]
```

Three idioms to hold separate:

- **Fancy indexing** (`b[:, [0, 2]]`) returns a **copy** — the selected columns are not views.
- **Boolean indexing** (`b[b > 2]`) always returns a **1-D copy**, flattening the selection: 3 elements, not a 2×3 mask-shaped array. That is exactly how pandas' `df[df.x > 2]` behaves for rows.
- **`np.where(cond, a, b)`** keeps the shape and chooses element-wise, which is the vectorised `if/else`.

## Broadcasting: the rules, and the failure message

```console
$ python3 -c "
import numpy as np
x = np.arange(4); y = np.arange(3).reshape(3, 1)
print('(4,) + (3,1) ->', (x + y).shape)
b = np.arange(6).reshape(2, 3)
print('mean-centred:', (b - b.mean(axis=0)).round(3).tolist())
try:
    b + np.arange(4)
except ValueError as e:
    print('mismatch:', e)
"
(4,) + (3,1) -> (3, 4)
mean-centred: [[-1.5, -1.5, -1.5], [1.5, 1.5, 1.5]]
mismatch: operands could not be broadcast together with shapes (2,3) (4,)
```

> "Broadcasting governs how operations work between arrays of different shapes. It can be a powerful feature, but it can cause confusion, even for experienced users." (PDA p. 484)

The rule in one sentence: **align shapes from the right; each pair of dimensions must be equal or one of them must be 1.** `(3,1)` against `(4,)` becomes `(3,4)` by stretching both. `(2,3)` against `(4,)` fails because 3 ≠ 4 and neither is 1 — and the error names both shapes, which is usually enough to see the bug.

The second line is the killer application: `b - b.mean(axis=0)` subtracts a length-3 row from a 2×3 matrix, which broadcasting stretches down both rows. That single expression is what "centre your features" means, and it is why `axis=` is the most consequential argument in NumPy.

**Divergence in practice:** the deprecated `np.float_`, `np.int_` aliases and `np.NaN` are gone in NumPy 2; if a snippet from an older book fails on a name, it is almost always one of those.

## ufunc methods: reduce, accumulate, outer

```console
$ python3 -c "
import numpy as np
b = np.arange(6).reshape(2, 3)
print('add.reduce:', np.add.reduce(b).tolist())
print('add.accumulate row 0:', np.add.accumulate(b[0]).tolist())
print('add.outer shape:', np.add.outer(np.arange(3), np.arange(4)).shape)
print('frompyfunc:', np.frompyfunc(lambda x, y: x + y, 2, 1)([1, 2], [10, 20]).tolist())
"
add.reduce: [3, 5, 7]
add.accumulate row 0: [0, 1, 3]
add.outer shape: (3, 4)
frompyfunc: [11, 22]
```

> "While many NumPy users will only use the fast element-wise operations provided by the universal functions, a number of additional features occasionally can help you write mo" (PDA p. 490)

`reduce` is the axis-wise fold (the `sum` you already use), `accumulate` is the running version (a cumulative sum without `cumsum`), and `outer` computes every pairwise combination. `np.frompyfunc` is the escape hatch the book uses to build a ufunc from Python:

> "numpy.frompyfunc accepts a Python function along with a specification for the number of inputs and outputs." (PDA p. 493)

Note what it returns: an **`object` array** (`[11, 22]` as Python ints), because frompyfunc cannot know your types. It is a prototyping tool, not a performance one.

## Structured arrays: a row type without pandas

```console
$ python3 -c "
import numpy as np
dt = np.dtype([('x', 'i4'), ('y', 'f8')])
s = np.array([(1, 2.5), (3, 4.5)], dtype=dt)
print('dtype:', s.dtype)
print('field x:', s['x'].tolist(), '| field y:', s['y'].tolist())
print('sort by y:', np.sort(s, order='y')['x'].tolist())
nested = np.dtype([('x', [('a', 'f8'), ('b', 'f4')]), ('y', np.int32)])
d = np.array([((1, 2), 5), ((3, 4), 6)], dtype=nested)
print('nested:', d['x']['a'].tolist(), d['y'].tolist())
"
dtype: [('x', '<i4'), ('y', '<f8')]
field x: [1, 3] | field y: [2.5, 4.5]
sort by y: [1, 3]
nested: [1.0, 3.0] [5, 6]
```

> "This enables you to express more complicated, nested structures as a single block of memory in an array." (PDA p. 495)

A structured array is a **record layout**: named fields with their own dtypes, stored contiguously, so a sort by one field moves whole records. That is how NumPy represents a table without pandas — and it is where Arrow's columnar model and pandas' block manager diverge from it. Learn it to understand what a "row" costs: a structured array is row-oriented, which is why pandas abandoned it for columnar blocks.

## Sorting and set operations

```console
$ python3 -c "
import numpy as np
arr = np.array([3, 1, 2])
print('argsort:', np.argsort(arr).tolist(), '| sorted:', np.sort(arr).tolist())
print('lexsort:', np.lexsort((np.array([2, 1, 2]), np.array([1, 1, 0]))).tolist())
print('unique:', np.unique([2, 1, 2, 3]).tolist(), '| isin:', np.isin([1, 5], [1, 2, 3]).tolist())
print('datetime64 diff:', int((np.array(['2024-01-03'], dtype='datetime64[D]') - np.array(['2024-01-01'], dtype='datetime64[D]')) / np.timedelta64(1, 'D')))
"
argsort: [1, 2, 0] | sorted: [1, 2, 3]
lexsort: [2, 1, 0]
unique: [1, 2, 3] | isin: [True, False]
datetime64 diff: 2
```

`argsort` returns **positions**, which is how you sort one array by another (`values[order]`) — the primitive under `sort_values` and `sort_index`. `lexsort` takes a tuple of keys, **the last key primary**, which is how multi-key sorts work without a structured array. `np.isin` is `Series.isin` without the index bookkeeping.

The datetime line shows the appendix's `datetime64` support: a typed date array whose subtraction gives a `timedelta64`, which must be divided by a unit to become a number. That unit dance is exactly what pandas hides — and why lesson 14's `Timedelta` is easier to use but built on this.

## Why the appendix matters for pandas

| NumPy mechanism | Where pandas uses it |
| --- | --- |
| shape + strides | `values`, `.T`, transposed frames, zero-copy column selections |
| views versus copies | copy-on-write, `SettingWithCopyWarning` history |
| broadcasting | `df - df.mean()`, `df.div(series, axis=0)` |
| Boolean indexing | `df[mask]` row filtering |
| fancy indexing | `.iloc[list]`, `reindex`, `take` |
| ufuncs | vectorised arithmetic on numeric columns |
| structured/record arrays | the abandoned row-oriented past of tabular NumPy |
| `argsort`/`lexsort` | `sort_values`, `sort_index`, `rank` |
| `datetime64` | any `datetime64[ns]`/`[us]` column |

## Limits and failure modes

- **`reshape` returns a view only when the layout allows it**; otherwise it copies silently.
- **`ravel()` may copy** if the array is not contiguous — `flatten()` always does.
- **Fancy indexing copies**; you cannot mutate the parent through it.
- **Boolean indexing flattens** the result to 1-D.
- **Broadcasting failures name shapes, not intent** — read the shapes from the right.
- **`(n,)` versus `(n,1)` is the most common broadcasting bug** in data code; use `[:, None]`.
- **`np.frompyfunc` returns `object` arrays**, losing all numeric guarantees.
- **Structured arrays are row-oriented** and slow for column work — pandas is columnar for a reason.
- **`lexsort` sorts by the last key first**, the opposite of reading order.
- **`np.sort` returns a copy**; `arr.sort()` mutates in place and returns `None`.
- **NumPy 2 removed the old scalar aliases** (`np.float_`, `np.int_`); snippets from older books break on names.
- **`itemsize` × number of elements is the real memory cost**, not the shape.

## Connections

- **Lesson 12**'s dtypes are these dtypes with an index attached.
- **Lesson 19**'s categoricals are dictionary encoding over an integer array.
- **Lesson 22**'s `.values`/`to_numpy()` crosses this boundary and loses the index.
- **Lesson 30**'s rolling windows are strided views plus ufunc reductions.
- **Lesson 34**'s memory work is `itemsize` arithmetic at frame scale.
- **Lesson 36**'s model boundary hands these arrays to other libraries.
- **A2** covers the IPython shell where these experiments happen.

## Check yourself

1. What three pieces of metadata define an ndarray's layout?
2. Why is `.T` free?
3. What is the difference between `ravel()` and `flatten()`?
4. Which creates a new axis: `stack` or `concatenate`?
5. Does fancy indexing copy or view?
6. What shape does Boolean indexing return, and why?
7. State the broadcasting rule in one sentence.
8. What does `(n,)` broadcast against differently from `(n,1)`?
9. What does `add.accumulate` compute?
10. Why does `frompyfunc` return `object` arrays?
11. What is a structured array optimised for, and why did pandas move away?
12. Which sort returns positions rather than values?

### Answers

1. Shape, strides and itemsize (plus dtype, which fixes the itemsize).
2. Because it only reverses the strides; no data moves.
3. `ravel()` returns a view when possible; `flatten()` always copies.
4. `stack`; `concatenate` joins along an existing axis.
5. A copy.
6. A 1-D array of the selected values — the mask selects, it does not preserve shape.
7. Align shapes from the right; each dimension pair must match or one must be 1.
8. `(n,)` aligns to the last axis; `(n,1)` aligns to rows.
9. The running (cumulative) application of the ufunc.
10. Because a Python function has no dtype information, so the result is boxed objects.
11. Row-wise record layout; pandas is columnar, so it stores per-column blocks instead.
12. `argsort` (and `lexsort` for multiple keys).

## Exercises

1. Print shape, strides, itemsize and `OWNDATA` for a 3-D array and its transpose.
2. Show that `reshape` shares memory and `flatten` does not.
3. Build the same array with `stack` and with `concatenate` and compare shapes.
4. Demonstrate that fancy indexing returns a copy by mutating the result.
5. Show Boolean indexing flattening a 2-D selection.
6. Produce a broadcasting success `(3,1)+(4,)` and a failure `(2,3)+(4,)` with messages.
7. Centre a matrix by column and by row using broadcasting.
8. Compute a cumulative sum with `add.accumulate` and with `cumsum`.
9. Build a structured array, sort it by one field, and print the other field.
10. Use `argsort` to sort one array by another.
11. Show `np.sort` returning a copy while `arr.sort()` mutates.
12. Subtract two `datetime64[D]` arrays and convert the difference to days.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Appendix purpose | PDA p. 473 | "In this appendix, I will go deeper into the NumPy library for array computing." |
| Default RNG | PDA p. 473 | "Throughout the chapters, I will generate random data for many examples that will use the default random number generator in the numpy.random module" |
| Reshape without copying | PDA p. 476 | "In many cases, you can convert an array from one shape to another without copying any data." |
| put has no axis | PDA p. 484 | "put does not accept an axis argument but rather indexes into the flattened (one- dimensional, C order) version of the array." |
| Broadcasting caution | PDA p. 484 | "Broadcasting governs how operations work between arrays of different shapes. It can be a powerful feature, but it can cause confusion, even for experienced users." |
| Column assignment | PDA p. 490 | "arr[:] = col[:, np.newaxis]" |
| ufunc extras | PDA p. 490 | "a number of additional features occasionally can help you write mo" |
| frompyfunc | PDA p. 493 | "numpy.frompyfunc accepts a Python function along with a specification for the number of inputs and outputs." |
| Nested structures | PDA p. 495 | "This enables you to express more complicated, nested structures as a single block of memory in an array." |
| Nested dtype example | PDA p. 495 | "dtype = [('x', [('a', 'f8'), ('b', 'f4')]), ('y', np.int32)]" |
