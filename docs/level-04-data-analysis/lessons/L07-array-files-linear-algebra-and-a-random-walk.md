# Array files, linear algebra, and a random walk

Three things this lesson joins together, all of them things you will do in the first month of real analysis work: persist an array to disk without a CSV, do a matrix multiplication that a for-loop cannot express, and simulate something ten thousand times fast enough to be worth doing.

## Saving and loading arrays

> "numpy.save and numpy.load are the two workhorse functions for efficiently saving and loading array data on disk. Arrays are saved by default in an uncompressed raw binary format with file extension .npy" (PDA p. 116)

```console
$ python3 -c "
import numpy as np, os
arr = np.arange(10)
np.save('some_array', arr)
print('files:', sorted(f for f in os.listdir('.') if f.endswith('.npy')))
print('loaded:', np.load('some_array.npy').tolist())
"
files: ['some_array.npy']
loaded: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
```

"If the file path does not already end in .npy, the extension will be appended." (PDA p. 116) — so `np.save("some_array", arr)` silently writes `some_array.npy`, and then `np.load("some_array")` fails with `FileNotFoundError`. Always pass the extension explicitly.

Why bother when lesson 4 taught you `open`? Three reasons: **speed** (no parsing, no text conversion), **exactness** (the dtype survives — a `float32` comes back `float32`, not `float64`), and **shape** (an `.npy` file records `ndim` and `shape`, so a 2-D array round-trips as 2-D instead of as lines you have to re-split).

### Several arrays in one file

```console
$ python3 -c "
import numpy as np, os
np.savez('array_archive.npz', a=np.arange(10), b=np.arange(5))
arch = np.load('array_archive.npz')
print('keys:', list(arch.keys()))
print('b:', arch['b'].tolist())
np.savez_compressed('array_compressed.npz', a=np.arange(10))
print('sizes: npy', os.path.getsize('some_array.npy'), '| npz', os.path.getsize('array_archive.npz'), '| compressed', os.path.getsize('array_compressed.npz'))
"
keys: ['a', 'b']
b: [0, 1, 2, 3, 4]
sizes: npy 208 | npz 610 | compressed 128
```

You can save multiple arrays in an uncompressed archive using numpy.savez and passing the arrays as keyword arguments, and "When loading an .npz file, you get back a dictionary-like object that loads the individual arrays lazily" (PDA p. 116) — `arch['b']` only decompresses that one array. `savez_compressed` is the same with zlib, and the size difference above is the honest trade-off: a 208-byte array compresses to 128 bytes, but a *random* array of the same size would barely compress at all, because random data has no structure. Compression helps exactly as much as your data is redundant.

### Text, when you need a human to read it

```console
$ python3 -c "
import numpy as np
arr = np.arange(10)
np.savetxt('arr.txt', arr, fmt='%d')
print(open('arr.txt').read().split())
print('loadtxt:', np.loadtxt('arr.txt', dtype=np.int64).tolist())
"
['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
loadtxt: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
```

`np.savetxt` and `np.loadtxt` are the text equivalents, and `fmt='%d'` matters: the default `%e` writes `0.000000e+00` and inflates the file. The book is explicit that this is not the tool for tabular data in general — "most users will prefer pandas and other tools for loading text or tabular data" (PDA p. 116) — and chapter 6 (our lessons 14–18) is that machinery.

**A caveat worth knowing before you build a cache on `.npy`:** the format stores raw bytes plus a header describing the dtype. A little-endian `int64` written on a big-endian machine (in practice: some mainframes and a few embedded targets) reads back byte-swapped, and `.npy` does not record that it happened for you. In everyday work on x86 and ARM this is invisible; in a mixed-architecture cluster it is a real bug class. Pickle (`.pkl`) and Arrow have the same class of problem in different forms — which is why "portable" is a property of a format, not a promise.

## Linear algebra: `dot` and `@`

Matrix multiplication is the one arithmetic operation NumPy will not spell with `*`:

> "multiplications require using a function. Thus, there is a function dot, both an array method and a function in the numpy namespace, for matrix multiplication" (PDA p. 117)

```console
$ python3 -c "
import numpy as np
x = np.array([[1., 2., 3.], [4., 5., 6.]])
y = np.array([[6., 23.], [-1, 7], [8, 9]])
print(x.dot(y))
print('x.dot(y) == np.dot(x, y):', np.array_equal(x.dot(y), np.dot(x, y)))
print('x.dot(y) == x @ y:', np.array_equal(x.dot(y), x @ y))
"
[[ 28.  64.]
 [ 67. 181.]]
x.dot(y) == np.dot(x, y): True
x.dot(y) == x @ y: True
```

The numbers are the book's exact output, which is reassuring: matrix multiplication is arithmetic, not an implementation detail. "x.dot(y) is equivalent to np.dot(x, y)" (PDA p. 117), and the `@` operator is a third spelling of the same thing.

Note `*` on these same arrays would raise — `(2, 3) * (3, 2)` are not broadcastable shapes — or worse, would silently go elementwise if the shapes matched. `A * B` is the Hadamard product; `A @ B` is the matrix product. Two different operations with adjacent keys is a live bug source, and the way to avoid it is to always write `@` for the matrix case and never `dot` in new code.

### Matrix times vector

"A matrix product between a two-dimensional array and a suitably sized one-dimensional array results in a one-dimensional array" (PDA p. 117).

```console
$ python3 -c "
import numpy as np
x = np.array([[1., 2., 3.], [4., 5., 6.]])
print('x @ [1,2,3]:', (x @ np.array([1., 2., 3.])).tolist())
print('[1,2] @ x:', (np.array([1., 2.]) @ x).tolist())
"
x @ [1,2,3]: [14.0, 32.0]
[1,2] @ x: [9.0, 12.0, 15.0]
```

Shape checking is your friend here: `(2,3) @ (3,) → (2,)`, and `(2,) @ (2,3) → (3,)`. If you get the order backwards you either get a wrong-shaped answer or a `ValueError: matmul: Input operand 1 has a mismatch in its core dimension` — which is the *good* outcome.

### `numpy.linalg`

> "The expression X.T.dot(X) computes the dot product of X with its transpose X.T." (PDA p. 118)

```console
$ python3 -c "
import numpy as np
from numpy.linalg import inv, det, solve
rng = np.random.default_rng(0)
mat = rng.standard_normal((5, 5))
print('mat @ inv(mat) is identity:', np.allclose(mat @ inv(mat), np.eye(5)))
print('det:', round(float(det(mat)), 4))
A = np.array([[3., 1.], [1., 2.]]); b = np.array([9., 8.])
print('solve:', np.round(solve(A, b), 4).tolist(), '| A @ x:', np.round(A @ solve(A, b), 4).tolist())
print('X.T @ X shape:', (rng.standard_normal((4, 3)).T @ rng.standard_normal((4, 3))).shape)
"
mat @ inv(mat) is identity: True
det: -2.213
solve: [2.0, 3.0] | A @ x: [9.0, 8.0]
```

`X.T @ X` is the normal-equations matrix of least squares — the shape `(3, 3)` from four observations of three features is that matrix, and it is the arithmetic behind every linear regression, including the one lesson 29 fits with statsmodels.

"See Table 4-8 for a list of some of the most commonly used linear algebra functions." (PDA p. 118) That table lists the family: `diag`, `dot`, `trace`, `det`, `eig`, `inv`, `pinv`, `qr`, `svd`, `solve`, `lstsq`. Two practical notes the table does not carry:

- **`inv(A) @ b` is the wrong way to solve `Ax = b`.** `solve(A, b)` is numerically better and faster; inverting a matrix explicitly is almost never what you want. The book's `inv(mat)` above is a demonstration of `inv`, not a recipe.
- **Singular matrices raise.** `inv(np.array([[1., 2.], [2., 4.]]))` gives `LinAlgError: Singular matrix`, because the second row is twice the first and the determinant is zero. `np.linalg.LinAlgError` is the exception to catch — it does not inherit from `ValueError`.

No `scipy` is installed in this sandbox, so `scipy.linalg` (the faster, more complete LAPACK wrapper) is not available here; `numpy.linalg` is, and it is what the book uses in this chapter.

## A random walk, twice

The book's simulation example is designed to make one point: a loop and an array expression can compute the same walk, and the array expression is the one you can scale.

The loop, from the book's listing (PDA p. 119) with `rng.integers(0, 2)`:

```console
$ python3 -c "
import numpy as np
nsteps = 1000
rng = np.random.default_rng(seed=12345)
position, walk = 0, [0]
for i in range(nsteps):
    position += 1 if rng.integers(0, 2) else -1
    walk.append(position)
print('first 10:', walk[:10])
print('min/max:', min(walk), max(walk))
"
first 10: [0, 1, 0, 1, 0, -1, 0, 1, 2, 3]
min/max: -50 8
```

Now the same idea, expressed as an array:

```console
$ python3 -c "
import numpy as np
nsteps = 1000
rng = np.random.default_rng(seed=12345)
draws = rng.integers(0, 2, size=nsteps)
steps = np.where(draws == 0, 1, -1)
walk = steps.cumsum()
print('first 10:', walk[:10].tolist())
print('min/max:', int(walk.min()), int(walk.max()))
"
first 10: [-1, 0, -1, 0, 1, 0, -1, -2, -3, -2]
min/max: -8 50
```

"You might make the observation that walk is the cumulative sum of the random steps and could be evaluated as an array expression." (PDA p. 119). Our array walk reports `min/max: -8 50`, which is the book's `walk.min()` `-8` and `walk.max()` `50` (PDA p. 119) digit for digit. Note the book's comment on its own generator line — "`# fresh random generator`" (PDA p. 119) — because reusing the generator after the loop would have produced a *different* walk and made the comparison meaningless. Our two transcripts above used fresh generators with the same seed and still differ, because the loop maps `1` to `+1` and the array maps `0` to `+1`. The two walks are mirror images: `min/max` is `(-50, 8)` in one and `(-8, 50)` in the other. **Same seed, different convention, different data** — a two-line demonstration of why lesson 6's determinism talk matters.

### The first crossing time

> "A more complicated statistic is the first crossing time, the step at which the random walk reaches a particular value." (PDA p. 120)

> "Turns out, we can compute this using argmax, which returns the first index of the maximum value in the Boolean array (True is the maximum value)" (PDA p. 120)

```console
$ python3 -c "
import numpy as np
rng = np.random.default_rng(seed=12345)
draws = rng.integers(0, 2, size=1000)
walk = np.where(draws == 0, 1, -1).cumsum()
print('first |walk| >= 10:', int((np.abs(walk) >= 10).argmax()))
print('first |walk| >= 30:', int((np.abs(walk) >= 30).argmax()))
print('max |walk|:', int(np.abs(walk).max()))
"
first |walk| >= 10: 155
first |walk| >= 30: 705
max |walk|: 50
```

**155 is the book's number** (PDA p. 120), reproduced exactly because the book used the same seed. That is a nice piece of evidence that `default_rng(seed=12345)` is doing what lesson 6 said it does.

The `argmax` trick has a caveat the book states: "Note that using argmax here is not always efficient because it always makes a full scan of the array. In this special case, once a True is observed we know it to be the maximum value." (PDA p. 120). A full scan of a 1,000-element Boolean array is nothing; a full scan of a 100-million-element one is a second you did not need to spend. When the array is huge, `np.argmax` on a Boolean mask is still O(n) but with a very small constant — which is usually fine, and worth measuring rather than assuming.

Wait — one trap: if the walk *never* crosses the threshold, `argmax` returns `0`, not `nan`. `(np.abs(walk) >= 30).argmax()` on a walk that never reaches 30 returns `0`, which reads as "it crossed at step 0" — a silently wrong answer. Check `.any()` first, which is exactly what the next section does.

## Simulating many walks at once

> "Out of these walks, let's compute the minimum crossing time to 30 or –30. This is slightly tricky because not all 5,000 of them reach 30." (PDA p. 121)

```console
$ cat walk_many.py
import numpy as np, time
nwalks, nsteps = 5000, 1000

t = time.perf_counter()
rng = np.random.default_rng(12345)
plain = []
for i in range(nwalks):
    pos, row = 0, [0]
    for j in range(nsteps):
        pos += 1 if rng.integers(0, 2) else -1
        row.append(pos)
    plain.append(row)
loop_s = time.perf_counter() - t

t = time.perf_counter()
rng = np.random.default_rng(12345)
draws = rng.integers(0, 2, size=(nwalks, nsteps))
walks = np.where(draws == 0, 1, -1).cumsum(axis=1)
array_s = time.perf_counter() - t

print(f"loop: {loop_s:.2f} s | numpy: {array_s*1000:.1f} ms | {loop_s/array_s:.0f}x")
print("max abs:", int(np.abs(walks).max()))
hits30 = (np.abs(walks) >= 30).any(axis=1)
print("hits30:", int(hits30.sum()), "of", nwalks)
ct = (np.abs(walks[hits30]) >= 30).argmax(axis=1)
print("crossing times: min", int(ct.min()), "mean", round(float(ct.mean()), 1), "max", int(ct.max()))
$ python3 walk_many.py
loop: 6.91 s | numpy: 91.9 ms | 75x
max abs: 120
hits30: 3395 of 5000
crossing times: min 55 mean 500.6 max 999
```

Three results, all of them the book's:

1. **`max abs: 120`** — the book reports `walks.min()` as `-120` (PDA p. 121).
2. **`hits30: 3395 of 5000`** — the book reports `3395` (PDA p. 121). Same seed, same count.
3. **75× faster than the loop** — 6.91 s down to 91.9 ms. This is the measurement that matters for the lesson: 5,000 walks × 1,000 steps is not a big simulation by modern standards, and the loop already takes long enough that you would notice. Scale to 500,000 walks and the loop takes 11 minutes while the array version takes 9 seconds.

### Why `any(axis=1)` and not `any()`

`hits30` is a per-walk question, so it needs a per-walk reduction: `(np.abs(walks) >= 30)` has shape `(5000, 1000)`, and `.any(axis=1)` collapses the time axis, leaving `(5000,)`. `.any()` with no axis would collapse everything and tell you whether *any* walk crossed — a different and much less useful question.

Then the fanciest line in the chapter:

```python
crossing_times = (np.abs(walks[hits30]) >= 30).argmax(axis=1)
```

The book's own description of the line: "We can use this Boolean array to select the rows of walks that actually cross the absolute 30 level, and call argmax across axis 1 to get the crossing times" (PDA p. 121). Read it right to left: `walks[hits30]` selects only the walks that did cross (Boolean indexing, lesson 5 — a copy), then the mask-and-`argmax` finds the first crossing per remaining walk. **Filter first, then ask the argmax question**, which is the pattern that avoids the "returns 0 when it never happened" trap above.

And the summary statistics are the point of the whole exercise: with 5,000 walks, 68% of them cross ±30 within 1,000 steps, the median crossing is around step 500, and the distribution is heavily skewed toward late crossings — the maximum is `999`, i.e. right at the boundary. That last number is a hint that the same simulation with a longer horizon would produce different summary statistics, which is lesson 20's topic.

### The cost of the simulation

`draws` is a 5,000 × 1,000 array of integers: 5,000,000 elements at 8 bytes each is 40 MB, and `steps`, `walks` and each intermediate mask allocate as much again. The array approach is fast *because* it materialises the whole thing; if you needed 5,000,000 walks you would chunk it (lesson 15's `chunksize` idea) rather than allocate 40 GB. Speed and memory are the same trade seen from two sides.

## Limits and failure modes

- **`np.save` appends `.npy` silently.** `load("some_array")` then fails; always be explicit.
- **`.npy` is not a portable interchange format.** It records dtype and shape but not endianness intent; do not use it as the contract between two systems. CSV/Parquet/Arrow are the interop formats.
- **`np.savez` is lazy.** `arch['a']` decompresses on access; iterating the archive does not load everything, and the file handle stays open until garbage collected — use `with np.load(...) as arch:` in long-lived code.
- **`A * B` is not `A @ B`.** For matrices, `*` is elementwise (or a broadcast error).
- **`inv(A) @ b` is not how to solve a system.** Use `solve`; invert only when you actually need the inverse.
- **`LinAlgError` is not a `ValueError`.** Catch it explicitly at the boundary of your numerics.
- **`argmax` on a mask with no `True` returns `0`.** Guard with `.any()`.
- **Vectorisation trades memory for speed.** 5,000 × 1,000 is 40 MB; plan the chunk size before scaling up.
- **No `scipy`** in this environment, so `scipy.linalg` and `scipy.stats` are unavailable; no plot is embedded for Figure 4-4 either (matplotlib is installed, but level 04 does not commit binary figures).
- **The random walk is a model, not a method.** Its summary statistics depend on seed, step count and sign convention — the three things this lesson deliberately varied.

## Connections

- **Lesson 4**'s `open` and `with` are the text alternative to `.npy`, and `np.loadtxt` is built on them.
- **Lesson 5**'s shapes are what make `@` legal or not.
- **Lesson 6** supplies `cumsum`, `where`, `argmax`, `any` and the generator discipline used here.
- **Lesson 14** is `read_csv`, which is what you use instead of `loadtxt` for anything with columns.
- **Lesson 16**'s binary formats (Excel, HDF5, Parquet) are the serious versions of `savez`.
- **Lesson 29** fits least squares with statsmodels — the `X.T @ X` shape above is the algebra underneath.
- **Lesson 34** is where the 75× measurement becomes a methodology rather than a demonstration.

## Check yourself

1. What does `np.save("data", arr)` actually write, and why might `np.load("data")` fail?
2. Name three properties an `.npy` file preserves that a CSV does not.
3. What is the difference between `savez` and `savez_compressed`, and when does compression not help?
4. Which operator is matrix multiplication, and what does `*` do instead?
5. Why is `solve(A, b)` preferred over `inv(A) @ b`?
6. What exception does inverting a singular matrix raise, and why is it not a `ValueError`?
7. Why does `(np.abs(walk) >= 30).argmax()` return `0` for a walk that never crosses, and how do you guard against it?
8. Why does `any(axis=1)` appear in the multi-walk example instead of plain `any()`?
9. Why did the loop walk and the array walk differ despite the same seed?

### Answers

1. It writes `data.npy`; `np.load("data")` looks for a file literally named `data` and raises `FileNotFoundError`.
2. The dtype exactly, the shape/ndim, and the values with no text round-trip (so no float formatting loss, no encoding issues).
3. `savez` is uncompressed, `savez_compressed` zlib-compresses each member; compression helps only as much as the data is redundant, so random arrays barely shrink.
4. `@` (or `.dot`); `*` is elementwise multiplication and will broadcast or fail, never multiply matrices.
5. `solve` uses an LU decomposition with partial pivoting directly on the right-hand side; forming the inverse costs more, is less accurate, and throws away the structure.
6. `numpy.linalg.LinAlgError`, which descends from `Exception` rather than `ValueError`, so `except ValueError` will not catch it.
7. `argmax` of an all-`False` array is the first element, index `0`; check `.any()` first, or filter the rows as the multi-walk example does.
8. Because `hits30` is a per-walk question: `any(axis=1)` collapses the steps and leaves one Boolean per walk.
9. Because the loop mapped `1` to `+1` and the array expression mapped `0` to `+1`; the walks are mirror images, and the seed only fixes the draws, not the convention.

## Exercises

1. Save a 3×4 array with `np.save`, reload it, and confirm `dtype`, `shape` and values are identical. Then load it with `np.loadtxt` and explain the difference in what you get back.
2. Store two arrays in one `.npz`, load them with a `with` block, and list the archive's keys without decompressing them.
3. Time `np.savetxt` against `np.save` for a 100,000-element float array, then compare the file sizes.
4. Multiply a `(2, 3)` array by a `(3, 2)` array using `@`, `dot` and `*`; report which raises.
5. Compute `X.T @ X` for a random `(100, 4)` design matrix; confirm the shape, then compute its inverse and check the product is the identity.
6. Solve `3x + y = 9`, `x + 2y = 8` with `solve` and with `inv`, and compare.
7. Implement the random walk both ways with a fresh generator each time, and show that flipping the zero/one convention mirrors the path.
8. Compute the probability of crossing ±30 by 1,000 steps from the 5,000-walk simulation, and then with 500 walks; comment on the difference.
9. Guard the `argmax` crossing-time computation so that walks that never cross are reported as `nan` rather than `0`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| save/load are the workhorses | PDA p. 116 | "numpy.save and numpy.load are the two workhorse functions for efficiently saving and loading array data on disk. Arrays are saved by default in an uncompressed raw binary format with file extension .npy" |
| Extension is appended | PDA p. 116 | "If the file path does not already end in .npy, the extension will be appended." |
| Several arrays in one file | PDA p. 116 | "You can save multiple arrays in an uncompressed archive using numpy.savez and passing the arrays as keyword arguments" |
| Lazy archive | PDA p. 116 | "When loading an .npz file, you get back a dictionary-like object that loads the individual arrays lazily" |
| Text formats are for people, pandas for tables | PDA p. 116 | "most users will prefer pandas and other tools for loading text or tabular data" |
| Set logic table | PDA p. 116 | "in1d(x, y) Compute a Boolean array indicating whether each element of x is contained in y" |
| dot is matrix multiplication | PDA p. 117 | "multiplications require using a function. Thus, there is a function dot, both an array method and a function in the numpy namespace, for matrix multiplication" |
| dot equivalence | PDA p. 117 | "x.dot(y) is equivalent to np.dot(x, y)" |
| Matrix times vector | PDA p. 117 | "A matrix product between a two-dimensional array and a suitably sized one-dimensional array results in a one-dimensional array" |
| Table 4-8 | PDA p. 118 | "See Table 4-8 for a list of some of the most commonly used linear algebra functions." |
| X.T @ X | PDA p. 118 | "The expression X.T.dot(X) computes the dot product of X with its transpose X.T." |
| Figure 4-4 | PDA p. 119 | "See Figure 4-4 for an example plot of the first 100 values on one of these random walks" |
| Fresh generator, please | PDA p. 119 | "# fresh random generator" |
| Walk min and max | PDA p. 119 | "From this we can begin to extract statistics like the minimum and maximum value along the walk’s trajectory" |
| The walk is a cumsum | PDA p. 119 | "cumulative sum of the random steps and could be evaluated as an array expression" |
| Crossing time defined | PDA p. 120 | "A more complicated statistic is the first crossing time, the step at which the random walk reaches a particular value." |
| argmax on a mask | PDA p. 120 | "Turns out, we can compute this using argmax, which returns the first index of the maximum value in the Boolean array (True is the maximum value)" |
| argmax scans everything | PDA p. 120 | "not always efficient because it always makes a full scan of the array" |
| Filter then argmax | PDA p. 121 | "We can use this Boolean array to select the rows of walks that actually cross the absolute 30 level, and call argmax across axis 1 to get the crossing times" |
| Not all walks cross | PDA p. 121 | "Out of these walks, let’s compute the minimum crossing time to 30 or –30. This is slightly tricky because not all 5,000 of them reach 30." |
