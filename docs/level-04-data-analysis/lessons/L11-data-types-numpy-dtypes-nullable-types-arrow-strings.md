# Data types: NumPy dtypes, nullable types, Arrow, and strings

Every surprise in the last three lessons was a dtype in disguise. A missing value that turned an integer column into floats; a string column that printed as `object` in the book and as `str` here; a `describe` that switched from quartiles to counts. This lesson is the model behind those surprises.

The book's own framing is careful about how much you need:

> "This is a newer and more advanced topic that many pandas users do not need to know a lot about, but I present it here for completeness since I will reference and use extension data types in various places in the upcoming chapters." (PDA p. 224)

Pandas 3 has moved the needle: extension types are no longer an optional advanced accessory, they are the default for strings. So the "you don't need to know this" framing is out of date, and that is what this lesson fixes.

The second book is blunter about the same subject, and it states the policy this lesson follows:

> "Despite support for pandas extension and Arrow data types, the default types from pandas were never changed, and in most cases still use NumPy. In the author's opinion, this is very unfortunate" (PCB p. 46)

> "Use pandas extension types, when available. Use Arrow data types, when pandas extension types do not suffice. Use NumPy-backed data types" (PCB p. 46)

That ordering is the spine of this lesson: extension types first, Arrow when extension types run out, NumPy last.

## Why `object` existed

"pandas was originally built upon the capabilities present in NumPy, an array computing library used primarily for working with numerical data. Many pandas concepts, such as missing data, were implemented using what was available in NumPy" (PDA p. 224).

NumPy's model is one dtype per array, and for missing data the only general-purpose float value is `NaN`. So an integer column with a hole had to become `float64`:

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1, 2, 3, None])
print(s.tolist(), '| dtype:', s.dtype)
print(repr(s[3]), type(s[3]).__name__)
"
[1.0, 2.0, 3.0, nan] | dtype: float64
nan float64
```

Three integers became floats, and the missing entry became `np.nan` — a float. "Mainly for backward compatibility reasons, Series uses the legacy behavior of using a float64 data type and np.nan for the missing value." (PDA p. 225)

The consequences are all silent:

- `s.sum()` works, but `s.astype("int64")` raises `IntCastingNaNError: Cannot convert non-finite values (NA or inf) to integer`.
- IDs above `2**53` lose precision (`9007199254740993` becomes `9007199254740992.0`).
- A column that is logically an integer is stored as a float, so every comparison and hash goes through floating point.
- Equality with `NaN` is always `False`, so `s == s` can be false — the classic `NaN != NaN` trap.

And the conversion is not free: "Generally, with a conversion from integral to floating point types, you have to sacrifice some combination of performance, memory usage, and/or precision, so such conversions are not ideal." (PCB p. 54)

## Nullable extension types

The fix is a family of dtypes that carry their own missing-value sentinel, `pd.NA`:

```console
$ python3 -c "
import pandas as pd
i = pd.Series([1, 2, 3, None], dtype=pd.Int64Dtype())
print(i.tolist(), '| dtype:', i.dtype)
print('<NA> is pd.NA:', i[3] is pd.NA, '| isna:', i.isna().tolist())
print('sum:', i.sum(), '| mean:', i.mean())
"
[1, 2, 3, <NA>] | dtype: Int64
<NA> is pd.NA: True | isna: [False, False, False, True]
sum: 6 | mean: 2.0
```

"The output <NA> indicates that a value is missing for an extension type array. This uses the special pandas.NA sentinel value" (PDA p. 225). The cookbook draws the database parallel: "With respect to missing values, pandas uses the pd.NA sentinel as its indicator, much like a database uses NULL" (PCB p. 47).

| | legacy | nullable |
| --- | --- | --- |
| integer with a hole | `float64` + `nan` | `Int64` + `pd.NA` |
| boolean with a hole | `object` or `float64` | `boolean` + `pd.NA` |
| float with a hole | `float64` + `nan` | `Float64` + `pd.NA` |
| string | `object` (pointers) | `string` / `str` (Arrow) |

Note the capitalisation: `"Int64"` is pandas' nullable integer, `"int64"` is NumPy's. That capital letter is the entire difference between a column that can hold a missing value and one that cannot, and it has caused more silent upcasts than any other character in pandas.

```console
$ python3 -c "
import pandas as pd
i = pd.Series([1, 2, None], dtype='Int64')
print((i + 1).tolist(), (i + 1).dtype)
print((i > 1).tolist(), (i > 1).dtype)
print('mean:', i.mean())
"
[2, 3, <NA>] Int64
[False, True, <NA>] boolean
mean: 1.5
```

Arithmetic keeps `Int64` (no upcast to float), comparison keeps `boolean` (with `<NA>` where the input was missing), and `mean()` skips the missing value. The one sharp edge: `bool(pd.NA)` raises `TypeError: boolean value of NA is ambiguous`, so any `if` on a nullable value needs an explicit `pd.isna` check. That is a feature — the ambiguity is real — but it means nullable columns cannot be dropped into code written for `float64`/`object` without thought.

`pd.isna` is the universal test: it is `True` for `np.nan`, for `None`, for `pd.NaT` and for `pd.NA`. `np.nan is pd.NA` is `False` — they are different objects with the same meaning — so **never test `x is np.nan`**; call `pd.isna(x)`.

### Strings

> "pandas also has an extension type specialized for string data that does not use NumPy object arrays (it requires the pyarrow library, which you may need to install separately)" (PDA p. 226)

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['one', 'two', None, 'three'], dtype='string')
print(s.tolist(), '| dtype:', s.dtype)
"
['one', 'two', <NA>, 'three'] | dtype: string
```

"These string arrays generally use much less memory and are frequently computationally more efficient for doing operations on large datasets." (PDA p. 226)

In pandas 3 the string type is not opt-in — `read_csv` gives string columns this dtype by default. Here is `tips.csv` as read:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
print(tips.dtypes.to_string())
"
total_bill    float64
tip           float64
smoker            str
day               str
time              str
size            int64
```

Three `str` columns those would have been `object` in the book's pandas 1.4 — and the cookbook explains exactly why the change took so long: "while pandas 1.0 did introduce the pd.StringDtype(), it was not used by default by many construction and I/O methods until the 3.0 release. In effect, unless you told pandas otherwise, you would end up with dtype=object for all your string data in the 2.x series." (PCB p. 332) That changes several things you may have in old note:

- `s.str.upper()` still works (and is faster).
- `s.dtype == object` is **False** now, so any dtype check written against the book is wrong.
- `pd.api.types.is_string_dtype(s)` is the portable check.
- `.unique()` returns an Arrow string array, not a NumPy `object` array.

The accessor is documented as "the string accessor to help you unlock new methods that are tailored to strings" (PCB p. 52), and its return dtypes are worth a transcript because they are nullable:

```console
$ python3 -c "
import pandas as pd
ser = pd.Series(['xx', 'YyY', 'zZzZ'], dtype='string')
print(ser.str.len().tolist(), ser.str.len().dtype)
print(ser.str.upper().tolist(), ser.str.upper().dtype)
"
[2, 3, 4] Int64
['XX', 'YYY', 'ZZZZ'] string
```

`.str.len()` returns `Int64`, not `int64` — a string operation produced a nullable integer, because a missing string has no length and pandas refuses to invent one.

### Categoricals

A `Categorical` stores each distinct value once and keeps an integer code per row. For a low-cardinality column that is a large saving and a semantic improvement:

```console
$ python3 -c "
import pandas as pd
tips = pd.read_csv('tips.csv')
cat = tips.assign(day=tips['day'].astype('category'))
print('day memory as str:', tips['day'].memory_usage(deep=True))
print('day memory as category:', cat['day'].memory_usage(deep=True))
print('categories:', cat['day'].cat.categories.tolist())
"
day memory as str: 2878
day memory as category: 422
```

Seven times smaller on 244 rows; on ten million rows the ratio holds and the absolute number is the difference between fitting in memory and not. "Another important extension type is Categorical, which we discuss in more detail in Section 7.5" (PDA p. 226) — lesson 24 uses them for grouped aggregations, and lesson 23 for ordered categories.

Two gotchas: an ordered categorical can be sorted by its declared order (`cat.cat.set_categories([...], ordered=True)`), and `value_counts()` still sorts by count unless you ask otherwise; and casting a categorical back with `.astype(str)` is how you return to plain strings.

The book's Table 7-3 lists the full family (PDA p. 227): `BooleanDtype`, `CategoricalDtype`, `DatetimeTZDtype`, `Float32Dtype`, `Float64Dtype`, `Int8Dtype` … `Int64Dtype`, `StringDtype`, and the `UInt`/`period`/`interval` relatives. The string names are the portable spelling: `"boolean"`, `"category"`, `"Int64"`, `"string"`.

## Conversion, and its failure modes

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['1', '2', 'x', ''])
print(pd.to_numeric(s, errors='coerce').tolist())
try:
    s.astype('float64')
except ValueError as e:
    print('astype raises:', str(e)[:55])
"
[1.0, 2.0, nan, nan] float64
astype raises: could not convert string to float: 'x'
```

`astype` raises on the first bad value and tells you which one; `to_numeric(errors="coerce")` turns every bad value into `NaN` and tells you nothing. Both are correct, for different jobs:

| Intent | Call |
| --- | --- |
| "This column must be numeric; fail loudly" | `.astype("float64")` |
| "Parse what you can, flag the rest" | `pd.to_numeric(..., errors="coerce")` then check `isna()` |
| "Use the best dtype available" | `.convert_dtypes()` |
| "Use extension types everywhere" | `.convert_dtypes(dtype_backend="pyarrow")` |

```console
$ python3 -c "
import pandas as pd
d = pd.Series([1, 2, None]).convert_dtypes()
print(d.dtype, d.tolist())
"
Int64 [1, 2, <NA>]
```

`.convert_dtypes()` is the one-liner that fixes the legacy upcasts on a frame you just read — and it is the cheapest way to make an old script behave like modern pandas without rewriting it.

## The dtype decision, in order

When you load a frame and want it to be honest about itself:

1. **Numeric that fits in an integer** → `Int64`/`int64` (nullable if there are holes).
2. **Money and measurements** → `float64`, and know that equality tests on floats are approximate.
3. **Low-cardinality text** → `category`.
4. **Free text** → `string`, not `object`.
5. **Timestamps** → `datetime64[ns]` (lesson 19).
6. **True/false with holes** → `boolean`.

Two rules of thumb make this concrete: a column whose `describe()` shows `unique/top/freq` is not numeric, and a column whose `dtype` is `object` in pandas 3 is either genuinely heterogeneous or has not been converted yet.

## Limits and failure modes

- **`Int64` vs `int64`** differ by capitalisation and by whether they can hold a missing value; mixing them silently upcasts to `object` in some operations.
- **`bool(pd.NA)` raises.** Guard with `pd.isna`.
- **`np.nan is pd.NA` is `False`.** Use `pd.isna`, never `is`.
- **`astype("int64")` on a column with `NaN` raises `IntCastingNaNError`.**
- **`astype("boolean")` from `"Yes"/"No"` raises `TypeError: Need to pass bool-like values`** — map first.
- **`s.dtype == object` is no longer how you detect strings.**
- **`unique()` on a string column returns an Arrow array**, not a NumPy array.
- **PyArrow is a dependency of the string type.** It is installed here (27.0.0); without it, some conversions fall back or fail.
- **Changing dtypes can change results.** An `int64` sum and an `Int64` sum agree until one of them overflows or hits `NA`.
- **`convert_dtypes` is not free** — it scans columns and may copy. On a huge frame it is another full pass (lesson 34).
- **The book's Table 7-3 is a snapshot.** New extension types have been added since; `pandas.api.types` is the live answer.
- **Not every library accepts extension dtypes.** scikit-learn, statsmodels and NumPy-heavy code often require `float64`/`object`, so the last step before handing data to them is often `.to_numpy()` or an explicit downcast.

## Connections

- **Lesson 5** is the NumPy dtype model this lesson extends.
- **Lesson 8**'s `debt` column printed `object`; that is this lesson's starting point.
- **Lesson 10**'s `describe` switched vocabulary on string columns because of dtype.
- **Lesson 12** is missing data, where `pd.NA` and `np.nan` finally get compared properly.
- **Lesson 15**'s `read_csv` arguments (`dtype=`, `parse_dates=`, `converters=`) are dtype control at load time.
- **Lesson 19** is datetimes; **lesson 20** is time zones.
- **Lesson 24**'s `groupby` on categoricals is faster and keeps empty groups.
- **Lesson 34** measures the memory differences shown here.

## Check yourself

1. Why does an integer column with one missing value become `float64`?
2. What is the difference between `int64` and `Int64`?
3. What sentinel does a nullable type use, and how do you test for it?
4. Why does `bool(pd.NA)` raise?
5. What dtype does `read_csv` give a text column in pandas 3, and what did it give in the book's version?
6. When is `category` the right dtype?
7. What does `to_numeric(errors="coerce")` do that `astype` does not?
8. Why is `np.nan is pd.NA` false, and why does that matter?

### Answers

1. NumPy has one dtype per array and no integer missing-value sentinel, so pandas historically stored the hole as `NaN` — a float — which forced the whole column to float.
2. `int64` is NumPy's, cannot hold a missing value, and upcasts when it needs one; `Int64` is pandas' nullable integer, holds `pd.NA`, and stays an integer.
3. `pd.NA`; test with `pd.isna(x)` (which is also true for `np.nan` and `None`).
4. Because "is this unknown value true?" has no answer, and pandas refuses to guess rather than returning `False`.
5. `str` (an Arrow-backed `StringDtype`); the book's pandas 1.4 gave `object`.
6. When a text column has few distinct values relative to its length, especially if you group by it or need empty groups preserved.
7. It converts what it can and turns every unconvertible value into `NaN` instead of raising on the first one.
8. They are different objects serving the same role; identity testing therefore misses one of them. `pd.isna` checks the role, not the object.

## Exercises

1. Create a Series `[1, 2, 3, None]` and print `.dtype`, then the same with `dtype="Int64"`. Compare `tolist()`.
2. Try `.astype("int64")` on the float version and record the exception.
3. Build `Int64`, `Float64`, `boolean` and `string` Series each containing `None`, and print dtype and values.
4. Convert a `"Yes"/"No"` column to booleans by mapping, then to `"boolean"`, and show why a direct `astype` fails.
5. Read `tips.csv`, print `dtypes`, then apply `.convert_dtypes()` and print again. Explain each change.
6. Convert `day` to `category` and compare `memory_usage(deep=True)` before and after.
7. Take a column of numeric strings with one bad value; convert it with `astype` and with `to_numeric(errors="coerce")` and describe both outcomes.
8. Show that `np.nan is pd.NA` is `False` and that `pd.isna` returns `True` for both.
9. Build a large integer column as `int64` and as `Int64` and compare `memory_usage(deep=True)`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Scope of the topic | PDA p. 224 | "This is a newer and more advanced topic that many pandas users do not need to know a lot about, but I present it here for completeness since I will reference and use extension data types in various places in the upcoming chapters." |
| pandas grew out of NumPy | PDA p. 224 | "pandas was originally built upon the capabilities present in NumPy, an array computing library used primarily for working with numerical data. Many pandas concepts, such as missing data, were implemented using what was available in NumPy" |
| Legacy float64 behaviour | PDA p. 225 | "Mainly for backward compatibility reasons, Series uses the legacy behavior of using a float64 data type and np.nan for the missing value." |
| The NA sentinel | PDA p. 225 | "The output <NA> indicates that a value is missing for an extension type array. This uses the special pandas.NA sentinel value" |
| String extension type | PDA p. 226 | "pandas also has an extension type specialized for string data that does not use NumPy object arrays (it requires the pyarrow library, which you may need to install separately)" |
| String memory claim | PDA p. 226 | "These string arrays generally use much less memory and are frequently computationally more efficient for doing operations on large datasets." |
| Categorical pointer | PDA p. 226 | "Another important extension type is Categorical, which we discuss in more detail in Section 7.5" |
| The second book's policy | PCB p. 46 | "Despite support for pandas extension and Arrow data types, the default types from pandas were never changed, and in most cases still use NumPy. In the author’s opinion, this is very unfortunate" |
| Extension types first | PCB p. 46 | "Use pandas extension types, when available" |
| NA is like NULL | PCB p. 47 | "With respect to missing values, pandas uses the pd.NA sentinel as its indicator, much like a database uses NULL" |
| String accessor | PCB p. 52 | "the string accessor to help you unlock new methods that are tailored to strings" |
| Conversion costs | PCB p. 54 | "Generally, with a conversion from integral to floating point types, you have to sacrifice some combination of performance, memory usage, and/or precision, so such conversions are not ideal." |
| NumPy ints cannot hold NA | PCB p. 73 | "Try as hard as you might, you simply cannot mix missing values with the NumPy integer data type, which pandas returns by default" |
| fillna then cast changes data | PCB p. 73 | "solves the problem of getting us to a proper integer type, but it had to change the data to get us there" |
| When strings became the default | PCB p. 332 | "while pandas 1.0 did introduce the pd.StringDtype(), it was not used by default by many construction and I/O methods until the 3.0 release" |
| The extension table | PDA p. 227 | "Table 7-3. pandas extension data types" |
