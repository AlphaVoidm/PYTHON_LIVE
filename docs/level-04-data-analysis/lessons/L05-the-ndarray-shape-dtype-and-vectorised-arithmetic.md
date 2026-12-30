# The ndarray: shape, dtype, and vectorised arithmetic

Every pandas column is a NumPy array with a label on it, or an Arrow array with a label on it. That sentence is the whole reason this lesson exists: when a pandas operation surprises you — a dtype that changed, a slice that mutated the frame, a column that became `object` — the explanation is in the ndarray.

The book's two-line motivation:

> "NumPy operations perform complex computations on entire arrays without the need for Python for loops, which can be slow for large sequences. NumPy is faster than regular Python code because its C-based algorithms avoid overhead present with regular interpreted Python code." (PDA p. 85)

And the object itself:

> "An ndarray is a generic multidimensional container for homogeneous data; that is, all of the elements must be the same type." (PDA p. 86)

**Homogeneous** is the constraint that produces both the speed and most of the pain. One dtype per array means one memory layout, one machine instruction per element — and no way to store an integer and a string in the same column without falling back to `object` pointers, which is exactly the slow case lesson 11 is about.

## Creating arrays

```console
$ python3 -c "
import numpy as np
data = np.array([[1.5, -0.1, 3], [0, -3, 6.5]])
print(data)
print('dtype:', data.dtype, '| ndim:', data.ndim, '| shape:', data.shape)
"
[[ 1.5 -0.1  3. ]
 [ 0.  -3.   6.5]]
dtype: float64 | ndim: 2 | shape: (2, 3)
```

Three attributes, and they answer three different questions: `dtype` is *what each element is*, `ndim` is *how many axes*, `shape` is *how long each axis is*. `shape` is a tuple, which is why `arr2.shape[0]` is the row count.

"Since data2 was a list of lists, the NumPy array arr2 has two dimensions, with shape inferred from the data." (PDA p. 87) — inference from nesting, not from a declaration. And "Unless explicitly specified (discussed in “Data Types for ndarrays” on page 88), numpy.array tries to infer a good data type for the array that it creates." (PDA p. 87).

```console
$ python3 -c "
import numpy as np
print('mixed int/float ->', np.array([6, 7.5, 8, 0, 1]).dtype)
print('all ints ->', np.array([6, 7, 8]).dtype)
print('all strings ->', np.array(['a', 'bb']).dtype)
print('zeros:', np.zeros((2, 3)).dtype, '| arange:', np.arange(5).dtype)
"
mixed int/float -> float64
all ints -> int64
all strings -> <U2
```

The mixed list became `float64` because integers are exactly representable as floats. That widening is a convenience and a trap: an ID column with one missing value becomes `float64`, and `1234567890123456789` stops being exact around `2**53`. That single fact is the reason pandas has nullable integer dtypes (lesson 11).

The string dtype `<U2` is NumPy's fixed-width Unicode — two characters here, because `"bb"` is the longest. "Be cautious when using the numpy.string_ type, as string data in NumPy is fixed size and may truncate input without warning. pandas has more intuitive out-of-the-box behavior on non-numeric data." (PDA p. 91). And in NumPy 2, `np.string_` and `np.unicode_` no longer exist at all:

```console
$ python3 -c "
import numpy as np
for name in ['string_', 'unicode_', 'float_', 'NaN']:
    print(f'{name:10} present: {hasattr(np, name)}')
"
string_    present: False
unicode_   present: False
float_     present: False
NaN        present: False
```

Four names the book uses that are gone. If a tutorial tells you to write `np.float_`, it was written for NumPy 1.x.

"Since NumPy is focused on numerical computing, the data type, if not specified, will in many cases be float64 (floating point)." (PDA p. 88) — which is why `np.zeros(3)` gives floats even though you asked for nothing in particular.

## Casting, truncation and overflow

"You can explicitly convert or cast an array from one data type to another using ndarray's astype method." (PDA p. 90)

```console
$ python3 -c "
import numpy as np
print('astype int8:', np.array([1.0, 2.0, 3.0]).astype(np.int8))
print('float to int truncates:', np.array([1.9, -1.9]).astype(np.int64))
print('int8 overflow via astype:', np.array([128]).astype(np.int8))
print('127 + 1 as int8:', np.array([127], dtype=np.int8) + 1)
"
astype int8: [1 2 3]
float to int truncates: [ 1 -1]
int8 overflow via astype: [-128]
127 + 1 as int8: [-128]
```

Read the last three lines as one warning: **NumPy arithmetic wraps; it does not raise.** `int8` holds −128..127 (the book's range, PDA p. 90), so 128 comes back as −128, and `127 + 1` does the same in a computation rather than a cast. That is the behaviour pandas inherits when you store counts in `int8` to save memory — lesson 34's advice to shrink dtypes comes with this string attached.

`astype` truncates toward zero for floats (`1.9 → 1`, `-1.9 → -1`), which is neither `round` nor `floor`. "If casting were to fail for some reason (like a string that cannot be converted to float64), a ValueError will be raised." (PDA p. 91) — the failure mode you *want*, and pandas turns it into a configurable one (`errors="coerce"`) in lesson 15.

## Vectorised arithmetic

```console
$ python3 -c "
import numpy as np
data = np.array([[1.5, -0.1, 3], [0, -3, 6.5]])
print(data * 10)
print(data + data)
"
[[ 15.  -1.  30.]
 [  0. -30.  65.]]
[[ 3.  -0.2  6. ]
 [ 0.  -6.  13. ]]
```

"In the first example, all of the elements have been multiplied by 10. In the second, the corresponding values in each 'cell' in the array have been added to each other." (PDA p. 86). Two rules cover almost everything:

1. **Array op array** works elementwise when the shapes match.
2. **Array op scalar** applies the scalar to every element ("Arithmetic operations with scalars propagate the scalar argument to each element in the array", PDA p. 92).

And comparisons vectorise too: "Comparisons between arrays of the same size yield Boolean arrays" (PDA p. 92).

### How much faster, really?

The book's measurement: `my_arr * 2` at 715 µs against `[x * 2 for x in my_list]` at 48.8 ms — about 68×. Here is the same experiment in this sandbox:

```console
$ python3 -c "
import numpy as np, time
my_arr = np.arange(1_000_000)
my_list = list(range(1_000_000))
t = time.perf_counter(); a2 = my_arr * 2; numpy_ms = (time.perf_counter()-t)*1000
t = time.perf_counter(); l2 = [x * 2 for x in my_list]; list_ms = (time.perf_counter()-t)*1000
print(f'numpy: {numpy_ms:.2f} ms | list comprehension: {list_ms:.2f} ms | ratio: {list_ms/numpy_ms:.0f}x')
print('same values:', np.array_equal(a2, np.array(l2)))
"
numpy: 5.46 ms | list comprehension: 35.68 ms | ratio: 7x
same values: True
```

**Seven times, not sixty-eight.** Both numbers are honest; they measure different hardware, a different Python build and a different NumPy (2.4.6 versus 1.21). This is the most important methodological point in the lesson: *the direction of a performance claim travels, the magnitude does not.* Never quote a speed-up from a book, or from a blog, or from me, as if it were a property of your machine.

Why is the ratio smaller here rather than larger? Because 1,000,000 small integers multiplied by 2 is dominated by memory traffic, not by interpreter overhead, and this container's memory bandwidth and CPU cache are shared. If you re-run this on a laptop with a fast L3 cache you may see 30× or 80×. That is why lesson 34 makes you measure before you change anything.

## Indexing and slicing, and the view trap

> "An important first distinction from Python's built-in lists is that array slices are views on the original array. This means that the data is not copied, and any modifications to the view will be reflected in the source array." (PDA p. 93)

```console
$ python3 -c "
import numpy as np
arr = np.arange(10)
arr_slice = arr[5:8]
arr_slice[1] = 12345
print('arr after writing to the slice:', arr)
print('slice base is arr:', arr_slice.base is arr)
"
arr after writing to the slice: [    0     1     2     3     4     5 12345     7     8     9]
slice base is arr: True
```

The slice reported its `base` as the original array, which is NumPy's way of saying "I am a window, not a copy". Lesson 3's list slicing did the opposite: `x[:]` copied. Two sequence types, opposite defaults, and the same syntax.

`arr[5:8].copy()` breaks the link (`copy.base is None`), and that is the fix when you want a mutation to be local:

```console
$ python3 -c "
import numpy as np
arr = np.arange(10)
c = arr[5:8].copy()
c[0] = -1
print('arr untouched:', arr)
"
arr untouched: [0 1 2 3 4 5 6 7 8 9]
```

"If you assign a scalar value to a slice, as in arr[5:8] = 12, the value is propagated (or broadcast henceforth) to the entire selection." (PDA p. 93) — assignment broadcasts, which is how you patch a column without a loop.

### Two dimensions

> "In a two-dimensional array, the elements at each index are no longer scalars but rather one-dimensional arrays" (PDA p. 94)

```console
$ python3 -c "
import numpy as np
arr2d = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
print('arr2d[2]:', arr2d[2])
print('arr2d[0][2]:', arr2d[0][2], '| arr2d[0, 2]:', arr2d[0, 2])
print('arr2d[:2]:', arr2d[:2].tolist())
print('arr2d[:2, 1:]:', arr2d[:2, 1:].tolist())
print('arr2d[:, :1]:', arr2d[:, :1].tolist())
"
arr2d[2]: [7 8 9]
arr2d[0][2]: 3 | arr2d[0, 2]: 3
arr2d[:2]: [[1, 2, 3], [4, 5, 6]]
arr2d[:2, 1:]: [[2, 3], [5, 6]]
arr2d[:, :1]: [[1], [4], [7]]
```

"I find it helpful to think of axis 0 as the 'rows' of the array and axis 1 as the 'columns.'" (PDA p. 94). The comma form `arr2d[rows, cols]` is the one pandas adopts as `.iloc[rows, cols]` in lesson 9, and the `[0][2]` versus `[0, 2]` distinction is not cosmetic: the first does two indexing operations (and allocates an intermediate row view), the second does one.

## Boolean indexing

This is where NumPy starts to look like a database.

```console
$ python3 -c "
import numpy as np
names = np.array(['Bob', 'Joe', 'Will', 'Bob', 'Will', 'Joe', 'Joe'])
data = np.array([[4, 7], [0, 2], [-5, 6], [0, 0], [1, 2], [-12, -4], [3, 4]])
print('names == Bob:', names == 'Bob')
print(data[names == 'Bob'])
"
names == Bob: [ True False False  True False False False]
[[4 7]
 [0 0]]
```

"Thus, comparing names with the string "Bob" yields a Boolean array" (PDA p. 98) — and passing that array back into the square brackets selects the matching rows. The mask and the array must have the same length in the indexed axis, which is why pandas raises `IndexingError: Unalignable boolean Series` when your mask came from a differently filtered frame.

Combining conditions uses `&`, `|` and `~`, never `and`/`or`/`not`:

```console
$ python3 -c "
import numpy as np
names = np.array(['Bob', 'Joe', 'Will', 'Bob', 'Will', 'Joe', 'Joe'])
data = np.array([[4, 7], [0, 2], [-5, 6], [0, 0], [1, 2], [-12, -4], [3, 4]])
mask = (names == 'Bob') | (names == 'Will')
print(mask)
print(data[mask].tolist())
print(data[~(names == 'Bob')].tolist())
"
[ True False  True  True  True False False]
[[4, 7], [-5, 6], [0, 0], [1, 2]]
[[0, 2], [-5, 6], [1, 2], [-12, -4], [3, 4]]
```

Why not `and`? Because `and` needs a single truth value per operand, and a Boolean array has one per element — Python raises `ValueError: The truth value of an array with more than one element is ambiguous`. `&` is elementwise-and, and the parentheses are mandatory because `&` binds tighter than `==`.

Masks also assign, which is how you clean data without a loop:

```console
$ python3 -c "
import numpy as np
data = np.array([[4, 7], [0, 2], [-5, 6], [0, 0], [1, 2], [-12, -4], [3, 4]])
data[data < 0] = 0
print(data.tolist())
"
[[4, 7], [0, 2], [0, 6], [0, 0], [1, 2], [0, 0], [3, 4]]
```

"Selecting data from an array by Boolean indexing and assigning the result to a new variable always creates a copy of the data, even if the returned array is unchanged." (PDA p. 99) — so `data[data < 0] = 0` modifies the original (assignment into a selection), while `negative = data[data < 0]` gives you a copy that no longer tracks the source.

## Fancy indexing

"Fancy indexing is a term adopted by NumPy to describe indexing using integer arrays." (PDA p. 100)

```console
$ python3 -c "
import numpy as np
arr = np.zeros((8, 4))
for i in range(8):
    arr[i] = i
print(arr[[4, 3, 0, 6]].tolist())
arr2 = np.arange(32).reshape((8, 4))
print('paired:', arr2[[1, 5, 7, 2], [0, 3, 1, 2]])
print('is it a copy? base =', arr2[[1, 5, 7, 2], [0, 3, 1, 2]].base)
"
[[4.0, 4.0, 4.0, 4.0], [3.0, 3.0, 3.0, 3.0], [0.0, 0.0, 0.0, 0.0], [6.0, 6.0, 6.0, 6.0]]
paired: [ 4 23 29 10]
is it a copy? base = None
```

Two behaviours in one call:

- `arr[[4, 3, 0, 6]]` selects **rows** in that order — a permutation is a single expression.
- `arr2[[1, 5, 7, 2], [0, 3, 1, 2]]` pairs the index arrays: element (1,0), (5,3), (7,1), (2,2) — not the 4×4 outer product you might expect. Use `arr2[np.ix_(rows, cols)]` when you want the block.

"Keep in mind that fancy indexing, unlike slicing, always copies the data into a new array when assigning the result to a new variable." (PDA p. 102). The `base = None` above is the proof. So: slices are views, fancy indexing is a copy, Boolean indexing is a copy. Three indexing modes, two of which copy — and pandas inherits the split.

## Transposing

"Transposing is a special form of reshaping that similarly returns a view on the underlying data without copying anything." (PDA p. 102)

```console
$ python3 -c "
import numpy as np
a = np.arange(6).reshape(2, 3)
print(a.T.tolist())
print('T shares memory:', a.T.base is a or a.T.base is not None)
"
[[0, 3], [1, 4], [2, 5]]
T shares memory: True
```

A transpose is a change of strides, not of bytes, which is why it is free and why writing to `a.T` writes to `a`. pandas' `.T` is the same operation one level up, and lesson 23 uses it for reshaping frames.

## How pandas is built on this

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'n': [3, 1, 2]})
col = df['n'].to_numpy()
print('column as numpy:', col, type(col).__name__)
print('vectorised on the column:', (df['n'] * 10).tolist())
print('mask from numpy:', df[col > 1].index.tolist())
"
column as numpy: [3 1 2] ndarray
vectorised on the column: [30, 10, 20]
mask from numpy: [0, 2]
```

Every operation above has a pandas equivalent because pandas delegates to the array: `df['n'] * 10` is a vectorised multiply plus an index; `df[col > 1]` is Boolean indexing plus label alignment. When a pandas operation is slow, it is usually because the array underneath is `object`; when it raises, it is usually because the mask's index did not match the frame's.

## Limits and failure modes

- **Homogeneity.** One dtype per array; a mixed column becomes `object`, and every operation on it falls back to Python-level loops.
- **Fixed-width strings truncate silently.** `<U2` cannot hold `"long"`. pandas' string dtype is the answer, and the book recommends it (PDA p. 91).
- **Integer overflow wraps.** `int8(127) + 1 == -128`, with no exception.
- **`astype` truncates**, it does not round.
- **Slices are views.** Mutating one mutates the original; use `.copy()` when you mean it.
- **`and`/`or` do not work on arrays.** Use `&`, `|`, `~` with parentheses.
- **Fancy indexing pairs its index arrays.** Use `np.ix_` for the block.
- **The speed-up is machine-dependent.** 7× here, 68× in the book; measure on the machine you care about.
- **Four book names are gone in NumPy 2**: `np.string_`, `np.unicode_`, `np.float_`, `np.NaN`.
- **This lesson does not cover broadcasting beyond scalars.** Appendix A.3 does, and lesson A1 covers it; the book itself defers it (PDA p. 92).
- **`np.empty` returns garbage**, not zeros: "It's not safe to assume that numpy.empty will return an array of all zeros." (PDA p. 88).

## Connections

- **Lesson 3**'s lists are what arrays replace, and its slicing semantics are the opposite of NumPy's.
- **Lesson 6** continues with random numbers, ufuncs and array-oriented programming.
- **Lesson 8** wraps an array in an Index and calls it a Series.
- **Lesson 9**'s `.iloc` is the comma-indexing of this lesson.
- **Lesson 11** is the dtype story, one level up.
- **Lesson 34** measures again, with `%timeit` and memory.
- **Appendix A1** covers the internals: strides, broadcasting, structured arrays.

## Check yourself

1. What do `ndim`, `shape` and `dtype` each tell you?
2. Why did `np.array([6, 7.5, 8])` become `float64`, and why does that matter for an ID column?
3. What does `np.array([128]).astype(np.int8)` produce, and why is there no error?
4. Is `arr[2:5]` a view or a copy? What about `arr[[2, 3, 4]]`? What about `arr[arr > 3]`?
5. Why must you write `(names == "Bob") | (names == "Will")` rather than `names == "Bob" or names == "Will"`?
6. What does `arr2[[1, 5, 7, 2], [0, 3, 1, 2]]` return, and how do you get the 4×4 block instead?
7. Why can a transpose be free?

### Answers

1. `ndim` the number of axes, `shape` the length of each axis, `dtype` the type of every element.
2. Because the list mixed ints and floats and NumPy has to pick one; integers are exactly representable as doubles, so `float64` loses nothing. It matters because a large ID beyond `2**53` is no longer exact in a float, and a missing value will force that widening.
3. `-128`: `int8` wraps on overflow rather than raising.
4. A view, a copy, and a copy respectively — slicing never copies, fancy indexing always does, and Boolean indexing always does.
5. `or` evaluates the truth value of each operand, and a Boolean array has many; NumPy raises. `|` is the elementwise operator.
6. The four paired elements `(1,0), (5,3), (7,1), (2,2)`; use `np.ix_(rows, cols)` for the submatrix.
7. It does not move data, it changes the strides that describe how to walk it.

## Exercises

1. Reproduce the speed comparison on your machine and record the ratio. Then try the same with `my_arr * 2.0` and explain any change.
2. Create an `int8` array containing 127 and add 1. Then do the same with `int64` and explain the difference.
3. Make a 3×4 array of sequential integers, then extract row 1, column 2, the last row, and the first two columns — using both `[i][j]` and `[i, j]` forms.
4. Build the `names`/`data` example and select rows where the name is not `Joe`, then where the first column is negative.
5. Copy a slice, mutate the copy, and prove the original is unchanged using `base`.
6. Take `np.arange(12).reshape(3, 4)`, transpose it, and verify with `shape` and by mutating the transpose.
7. Create an `object` array holding one int and one string, and show what `dtype` and `* 2` do.
8. Convert a pandas column to NumPy with `.to_numpy()`, apply a mask, and use the result to index the frame. Then do it with `df['n'] > 1` directly and compare.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Why vectorise | PDA p. 85 | "NumPy operations perform complex computations on entire arrays without the need for Python for loops, which can be slow for large sequences. NumPy is faster than regular Python code because its C-based algorithms avoid overhead present with regular interpreted Python code." |
| Homogeneous container | PDA p. 86 | "An ndarray is a generic multidimensional container for homogeneous data; that is, all of the elements must be the same type." |
| Elementwise arithmetic | PDA p. 86 | "In the first example, all of the elements have been multiplied by 10. In the second, the corresponding values in each “cell” in the array have been added to each other." |
| Shape is inferred | PDA p. 87 | "Since data2 was a list of lists, the NumPy array arr2 has two dimensions, with shape inferred from the data." |
| dtype is inferred | PDA p. 87 | "Unless explicitly specified (discussed in “Data Types for ndarrays” on page 88), numpy.array tries to infer a good data type for the array that it creates." |
| empty is garbage | PDA p. 88 | "It’s not safe to assume that numpy.empty will return an array of all zeros." |
| float64 default | PDA p. 88 | "Since NumPy is focused on numerical computing, the data type, if not specified, will in many cases be float64 (floating point)." |
| Integer ranges | PDA p. 90 | "For example, int8 (signed 8-bit integer) can represent integers from -128 to 127 (inclusive), while uint8 (unsigned 8-bit integer) can represent 0 through 255." |
| astype casts | PDA p. 90 | "You can explicitly convert or cast an array from one data type to another using ndarray’s astype method." |
| Strings truncate | PDA p. 91 | "Be cautious when using the numpy.string_ type, as string data in NumPy is fixed size and may truncate input without warning. pandas has more intuitive out-of-the-box behavior on non-numeric data." |
| Bad casts raise | PDA p. 91 | "If casting were to fail for some reason (like a string that cannot be converted to float64), a ValueError will be raised." |
| Scalars broadcast | PDA p. 92 | "Arithmetic operations with scalars propagate the scalar argument to each element in the array" |
| Comparisons make masks | PDA p. 92 | "Comparisons between arrays of the same size yield Boolean arrays" |
| Broadcasting is deferred | PDA p. 92 | "Having a deep understanding of broadcasting is not necessary for most of this book" |
| Slices are views | PDA p. 93 | "An important first distinction from Python’s built-in lists is that array slices are views on the original array. This means that the data is not copied, and any modifications to the view will be reflected in the source array." |
| Assignment broadcasts | PDA p. 93 | "If you assign a scalar value to a slice, as in arr[5:8] = 12, the value is propagated (or broadcast henceforth) to the entire selection." |
| Rows are subarrays | PDA p. 94 | "In a two-dimensional array, the elements at each index are no longer scalars but rather one-dimensional arrays" |
| Axis 0 is rows | PDA p. 94 | "I find it helpful to think of axis 0 as the “rows” of the array and axis 1 as the “columns.”" |
| Comparison yields a mask | PDA p. 98 | "Thus, comparing names with the string “Bob” yields a Boolean array" |
| Boolean indexing copies | PDA p. 99 | "Selecting data from an array by Boolean indexing and assigning the result to a new variable always creates a copy of the data, even if the returned array is unchanged." |
| Keyword operators fail | PDA p. 99 | "The Python keywords and and or do not work with Boolean arrays." |
| Fancy indexing defined | PDA p. 100 | "Fancy indexing is a term adopted by NumPy to describe indexing using integer arrays." |
| Fancy indexing copies | PDA p. 102 | "Keep in mind that fancy indexing, unlike slicing, always copies the data into a new array when assigning the result to a new variable." |
| Transpose is a view | PDA p. 102 | "Transposing is a special form of reshaping that similarly returns a view on the underlying data without copying anything." |
