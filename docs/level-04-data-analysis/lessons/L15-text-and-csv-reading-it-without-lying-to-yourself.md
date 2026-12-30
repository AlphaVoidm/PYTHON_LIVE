# Text and CSV: reading it without lying to yourself

A CSV file contains no types. Every column is text, and every type you see in a DataFrame was **inferred** — by pandas, on your behalf, from a sample of the rows. This lesson is about the inference, because that is where data analyses go quietly wrong: an ID becomes a number, `NA` becomes missing, a date becomes a string, and the file you loaded is not the file that existed.

The Cookbook starts by admitting there is no spec to lean on:

> "While there is no official standard that defines what a CSV file is, most developers and users would loosely consider it to be a plain text file, where each line in the file represents a row of data, and within each row, there are delimiters between each field to indicate when one record ends and the next begins." (PCB p. 80)

And the book states the consequence of that freedom:

> "Some of these functions perform type inference, because the column data types are not part of the data format. That means you don't necessarily have to specify which columns are numeric, integer, Boolean, or string. Other data formats, like HDF5, ORC, and Parquet, have the data type information embedded in the format." (PDA p. 177)

Type inference is a convenience that you should verify, never assume. This lesson's stance: **read the file, then check the dtypes, then read it again with the dtypes you meant.**

## The smallest possible read

The book's running example is three rows:

```console
$ cat ex1.csv
a,b,c,d,message
1,2,3,4,hello
5,6,7,8,world
9,10,11,12,foo
$ python3 -c "
import pandas as pd
df = pd.read_csv('ex1.csv')
print(df.to_string())
print(df.dtypes.to_dict())
"
   a   b   c   d message
0  1   2   3   4   hello
1  5   6   7   8   world
2  9  10  11  12     foo
{'a': dtype('int64'), 'b': dtype('int64'), 'c': dtype('int64'), 'd': dtype('int64'), 'message': <StringDtype(na_value=nan)>}
```

Five columns, four integers and one string. Note the string dtype: `StringDtype`, because lesson 11 established that pandas 3 stopped using `object` for text.

The knobs that matter at this size:

```console
$ python3 -c "
import pandas as pd
print(pd.read_csv('ex1.csv', header=None).head(2).to_string())
print(pd.read_csv('ex2.csv', names=['a', 'b', 'c', 'd', 'message'], index_col='message').to_string())
"
   0  1  2  3        4
0  a  b  c  d  message
1  1  2  3  4    hello
         a  b   c   d
message
hello    1  2  3  4
world    5  6  7  8
foo      9 10 11 12
```

`header=None` says "there is no header, number the columns"; `names=` supplies the header; `index_col=` promotes a column to the index — which is how you get a DatetimeIndex or a keyed frame out of a file without a second step. "Suppose you wanted the message column to be the index of the returned DataFrame. You can either indicate you want the column at index 4 or named "message" using the index_col argument" (PDA p. 178) — both `index_col=4` and `index_col="message"` work, and the second survives a column reorder.

## What gets turned into missing data

"By default, pandas uses a set of commonly occurring sentinels, such as NA and NULL" (PDA p. 180).

```console
$ cat ex5.csv
something,a,b,c,d,message
one,1,2,3,4,NA
two,5,6,,8,world
three,9,10,11,12,foo
$ python3 -c "
import pandas as pd
d = pd.read_csv('ex5.csv')
print(d.to_string())
print(d.isna().sum().to_dict())
"
  something  a   b     c   d message
0       one  1   2   3.0   4     NaN
1       two  5   6   NaN   8   world
2     three  9  10  11.0  12     foo
{'something': 0, 'a': 0, 'b': 0, 'c': 1, 'd': 0, 'message': 1}
```

Two different things became missing:

- The **empty field** in column `c` became `NaN`, and column `c` became `float64` because of it (lesson 11's upcast, happening at parse time).
- The **literal text `NA`** in column `message` also became `NaN` — because `NA` is one of the default sentinels. A column of country codes, part numbers or initials can lose real data this way.

"Recall that pandas outputs missing values as NaN, so we have two null or missing values in result" (PDA p. 180).

The controls, in increasing order of precision:

```console
$ python3 -c "
import pandas as pd
r = pd.read_csv('ex5.csv', keep_default_na=False, na_values=[''])
print(r.to_string())
print(r.isna().sum().to_dict())
"
  something  a   b     c   d message
0       one  1   2   3.0   4      NA
1       two  5   6   NaN   8   world
2     three  9  10  11.0  12     foo
{'something': 0, 'a': 0, 'b': 0, 'c': 1, 'd': 0, 'message': 0}
```

`keep_default_na=False` turns off the built-in sentinel list; `na_values=['']` reinstates *only* the empty field. Now `message` keeps its literal `NA` and `isna().sum()` for that column is 0.

> "Different NA sentinels can be specified for each column in a dictionary" (PDA p. 181)

```console
$ python3 -c "
import pandas as pd
print(pd.read_csv('ex5.csv', na_values={'message': ['NA']}).isna().sum().to_dict())
"
{'something': 0, 'a': 0, 'b': 0, 'c': 1, 'd': 0, 'message': 1}
```

That is the safest spelling when one column legitimately contains a token that elsewhere means missing: name the sentinels per column instead of globally.

The full list of related arguments is the book's Table 6-2 area (PDA p. 182): `na_values`, `na_filter`, `keep_default_na`, `skiprows`, `comment`, `parse_dates`, `keep_date_col`, `converters`, `dayfirst`, `date_parser` (gone). `converters` is the escape hatch for a column that needs custom logic at parse time: `converters={"price": lambda s: float(s.replace("$", ""))}`.

## The inference traps

This is the part that no amount of `dtype=` documentation prepares you for, so here it is as a file and its two readings:

```console
$ cat tricky.csv
id,amount,when
007,"1,234.5",2011-01-07
008,"2,345.6",2011-01-08
$ python3 -c "
import pandas as pd
d = pd.read_csv('tricky.csv')
print(d.to_string())
print(d.dtypes.to_dict())
"
   id   amount        when
0   7  1,234.5  2011-01-07
1   8  2,345.6  2011-01-08
{'id': dtype('int64'), 'amount': <StringDtype(na_value=nan)>, 'when': <StringDtype(na_value=nan)>}
```

Four lies in one small file:

1. **`007` became `7`.** Leading zeros are data (postcodes, product codes, employee numbers) and integers cannot hold them.
2. **`"1,234.5"` stayed a string.** The thousands separator makes the field unparseable as a number, so the whole column stayed text.
3. **The date is a string.** Nothing told pandas to parse it.
4. Nothing raised. The frame printed, the dtypes printed, and every one of these would surface later as a join that misses or a sort that is wrong.

The honest read:

```console
$ python3 -c "
import pandas as pd
d = pd.read_csv('tricky.csv', dtype={'id': 'string'}, thousands=',', parse_dates=['when'])
print(d.to_string())
print(d.dtypes.to_dict())
print('ids:', d['id'].tolist())
"
    id   amount       when
0  007  1234.5 2011-01-07
1  008  2345.6 2011-01-08
{'id': <StringDtype(na_value=<NA>)>, 'amount': dtype('float64'), 'when': dtype('<M8[us]')}
ids: ['007', '008']
```

Three arguments, three fixes. `dtype={"id": "string"}` preserves the zeros, `thousands=","` makes `"1,234.5"` a float, and `parse_dates=["when"]` gives a real datetime. The rule to carry: **if the column is an identifier, its dtype is string, always.** You never add two postcodes.

## Reading large files without reading them all

The Cookbook's large-file recipe starts from a memory calculation:

> "The exact memory usage you see may depend on your version of pandas and operating system, but let's assume that the pd.DataFrame we are using requires around 85 KB of memory. If we had 1 billion rows instead of just 1,000, that would require 85 GB of memory just to store this pd.DataFrame." (PCB p. 86)

and then attacks the inference itself:

> "it is worth looking more closely at the data types that have been inferred. The price column may be one that immediately catches our attention; this was inferred to be a pd.Int64Dtype(), but chances are that we don't need 64 bits to store this information." (PCB p. 86)

The book's `ex6.csv` is 10,000 rows; here are the three ways to read less than all of it:

```console
$ python3 -c "
import pandas as pd
print('nrows=5:', pd.read_csv('ex6.csv', nrows=5).shape)
print('usecols:', pd.read_csv('ex6.csv', usecols=['one', 'key']).columns.tolist())
print('skiprows:', pd.read_csv('ex6.csv', skiprows=[1, 2]).shape)
print('dtype:', pd.read_csv('ex6.csv', dtype={'key': 'category'})['key'].dtype)
"
nrows=5: (5, 5)
usecols: ['one', 'key']
skiprows: (9998, 5)
dtype: category
```

- **`nrows`** is for looking: "If you want to read only a small number of rows (avoiding reading the entire file), specify that with nrows" (PDA p. 183).
- **`usecols`** is the biggest real win, because it skips parsing columns you never touch.
- **`dtype`** is the one that compounds: a low-cardinality text column as `category` (lesson 13) is often an order of magnitude smaller, and `Float32` instead of `Float64` halves a float column.

The Cookbook's version of the same argument chooses dtypes explicitly across the whole file: "One way to tell pd.read_csv that we want to use smaller data types would be to use the dtype= parameter, with a dictionary mapping column names to the desired types." (PCB p. 87)

### Chunks

For files that do not fit, parse them in pieces:

```console
$ python3 -c "
import pandas as pd
reader = pd.read_csv('ex6.csv', chunksize=2500)
print(type(reader).__name__)
print('rows:', sum(len(chunk) for chunk in reader))
r = pd.read_csv('ex6.csv', chunksize=1000)
print('get_chunk(5):', r.get_chunk(5).shape)
"
TextFileReader
rows: 10000
get_chunk(5): (5, 5)
```

`chunksize` returns a `TextFileReader`, not a DataFrame: it is an iterator of frames, and lesson 4's generator rules apply (one pass only). "TextFileReader is also equipped with a get_chunk method that enables you to read pieces of an arbitrary size" (PDA p. 184).

The pattern for a file too big for memory is: iterate, reduce each chunk to what you need, keep the reduction.

```python
totals = {}
for chunk in pd.read_csv("huge.csv", usecols=["key", "value"], chunksize=100_000):
    for key, part in chunk.groupby("key")["value"].sum().items():
        totals[key] = totals.get(key, 0) + part
```

That is lesson 3's dict accumulation, lesson 6's vectorised sum inside each chunk, and a fixed memory ceiling — regardless of file size.

## Compression

> "Using compression="gzip", we can produce a file with far less storage … The trade-off here is that while compressed files require less disk storage, they require more work from the CPU to compress or decompress the file contents." (PCB p. 84)

```console
$ python3 -c "
import pandas as pd, gzip
raw = open('ex1.csv', 'rb').read()
with gzip.open('ex1.csv.gz', 'wb') as f: f.write(raw)
print('magic:', open('ex1.csv.gz', 'rb').read(2))
print('read_csv handles it:', pd.read_csv('ex1.csv.gz').shape)
pd.DataFrame({'a': [1, 2]}).to_csv('out.csv.gz', index=False, compression='gzip')
print('written magic:', open('out.csv.gz', 'rb').read(2))
"
magic: b'\x1f\x8b'
read_csv handles it: (3, 5)
written magic: b'\x1f\x8b'
```

`read_csv` infers compression from the extension, and `to_csv(compression=...)` writes it. The trap is that inference is **by extension, not by content**:

```console
$ python3 -c "
import pandas as pd
try:
    pd.read_csv('liar.csv.gz')   # a plain-text file with a .gz name
except Exception as e:
    print(type(e).__name__, str(e)[:45])
print('compression=None:', pd.read_csv('liar.csv.gz', compression=None).shape)
"
BadGzipFile Not a gzipped file (b'a,')
compression=None: (3, 5)
```

A file mislabelled `.gz` fails with `BadGzipFile` — a clear error and a good outcome. The reverse (a gzip file named `.csv`) is more annoying, and `compression="gzip"` fixes it explicitly.

## Bad lines, and what "skip" costs you

Real exports have ragged rows. By default pandas raises:

```console
$ printf 'a,b\n1,2\n3\n4,5,6\n' > bad.csv
$ python3 -c "
import pandas as pd
try:
    pd.read_csv('bad.csv')
except Exception as e:
    print(type(e).__name__, str(e)[:60])
print(pd.read_csv('bad.csv', on_bad_lines='skip').to_string())
"
ParserError Error tokenizing data. C error: Expected 2 fields in line 4, saw 3
   a    b
0  1  2.0
1  3  NaN
```

Read the second output carefully: `on_bad_lines="skip"` dropped the row with three fields, but **kept the row with one field** as `a=3, b=NaN`. So "skip bad lines" is not "keep only good rows" — it removes lines the parser cannot tokenise, and silently pads the ones it can. If row 4 was a footer, great; if it was a merged record, you have just lost a row and gained a fake one, with no warning at either step.

`on_bad_lines="warn"` is the compromise: it keeps going and tells you. Filtering, quoting and `engine="python"` handle other flavours; the book's own line is that "you'll rarely have to parse files by hand" (PDA p. 187) — but only because you pass the right options.

## Writing

```console
$ python3 -c "
import pandas as pd
d = pd.read_csv('ex5.csv')
print(d.to_csv(index=False, na_rep='MISSING'))
"
something,a,b,c,d,message
one,1,2,3.0,4,MISSING
two,5,6,MISSING,8,world
three,9,10,11.0,12,foo
```

"With no other options specified, both the row and column labels are written. Both of these can be disabled" (PDA p. 185) — and **you almost always want `index=False`**, because the default writes an unnamed index column that will come back as `Unnamed: 0` the next time somebody reads it (lesson 16 has that story).

Useful arguments:

| Argument | Effect |
| --- | --- |
| `index=False` | do not write the row labels |
| `columns=[...]` | write a subset, in that order |
| `na_rep="MISSING"` | make missing values explicit rather than empty |
| `float_format="%.2f"` | round on the way out |
| `sep="\t"` | change the delimiter |
| `compression="gzip"` | write compressed |

`na_rep` deserves a sentence: an empty field is ambiguous (missing? empty string? zero?), while `MISSING` is a documented sentinel you can tell `read_csv` to recognise. That is round-trip integrity, and it is the difference between a file that can be re-analysed and one that has to be re-exported.

## Reading arbitrary delimiters

```console
$ printf 'A         B         C\nAAA        -0.264438 -1.026059\nBBB        0.927272  0.302904\n' > ex3.txt
$ python3 -c "
import pandas as pd
print(pd.read_csv('ex3.txt', sep=r'\s+', skiprows=[0], names=['A', 'B', 'C']).to_string())
"
     A         B         C
0  AAA -0.264438 -1.026059
1  BBB  0.927272  0.302904
```

"the fields here are separated by a variable amount of whitespace. In these cases, you can pass a regular expression as a delimiter for pandas.read_csv" (PDA p. 179). For fixed-width files, `read_fwf` exists; for exotic delimiters, the answer is still `read_csv` with `sep=` or `engine="python"`, not hand-rolled splitting.

## Limits and failure modes

- **No types in the file.** Every dtype is an inference; print them and check.
- **Leading zeros are destroyed** by integer inference — force `dtype="string"` for identifiers.
- **`NA`, `NULL`, `NaN`, `n/a`, `-1.#IND` and more are missing by default.** Use `keep_default_na=False` plus explicit `na_values` when a column legitimately contains them.
- **One bad value un-types a whole column** (the `"1,234.5"` case); `thousands=`, `decimal=`, or a `converter` fixes it.
- **Dates are strings unless you ask.** `parse_dates=` at load time, or lesson 14's `to_datetime` with an explicit format.
- **Inference is sample-based** for large files, so a dtype can differ depending on where the sample fell; `low_memory=False` reads in one pass at a memory cost.
- **`on_bad_lines="skip"` silently pads short rows** and drops long ones; there is no "tell me which rows you changed" mode beyond `warn`.
- **Compression is inferred from the filename**, not the magic bytes.
- **`chunksize` gives you an iterator**, exhausted after one pass.
- **`to_csv` writes the index by default**, which is how `Unnamed: 0` gets into the world.
- **CSV has no schema, no types and no standard** (PCB p. 80), so a "clean" file is one you have verified, not one that parsed.

## Connections

- **Lesson 4**'s file objects and encodings are what `read_csv` wraps; `encoding=` is still the argument to get right.
- **Lesson 11**'s dtypes are the language you use to correct the inference.
- **Lesson 12**'s missing-data rules are decided *at parse time* by `na_values`.
- **Lesson 14**'s date parsing is the `parse_dates=` argument.
- **Lesson 13**'s categoricals are the cheapest large-file optimisation available.
- **Lesson 16** covers Excel, JSON and HTML — same inference problem, different containers.
- **Lesson 17** covers formats that *do* carry types (Parquet, HDF5), and the reason to prefer them.
- **Lesson 34** measures the memory effects of dtype choices.

## Check yourself

1. Why can a CSV never tell you what type a column is?
2. What does `header=None` do, and what do you usually pass alongside it?
3. Which two things in `ex5.csv` became missing, and why?
4. How do you stop pandas treating a literal `NA` as missing while still treating an empty field as missing?
5. Why did `007` become `7`, and what fixes it?
6. Why did the `amount` column stay a string?
7. What does `chunksize` return, and what can you do with it?
8. Why is `on_bad_lines="skip"` risky?
9. Why must you write `index=False`?
10. What makes `na_rep` worth using?

### Answers

1. Because the format stores text; every type is inferred by the parser, from a sample of rows.
2. It says there is no header row, so columns are numbered; you usually pass `names=[...]` to supply the header yourself.
3. The empty field in `c` (becoming `NaN`, upcasting the column to float) and the literal `NA` in `message` (a default sentinel).
4. `keep_default_na=False` with `na_values=[""]`, or a per-column `na_values={"message": [...]}`.
5. Integer inference strips leading zeros; `dtype={"id": "string"}` keeps the column as text.
6. The thousands separators inside the quoted fields made every value unparseable as a number; `thousands=","` fixes it.
7. A `TextFileReader` iterator of DataFrames; you reduce each chunk and keep the reduction, or call `get_chunk`.
8. It drops rows the parser cannot tokenise but pads short rows with `NaN`, so you can lose a real row and gain a fake one without a warning.
9. Otherwise the row labels are written as an unnamed first column, which comes back as `Unnamed: 0` on the next read.
10. It makes missing values explicit in the output, so the file can be read back with a documented sentinel instead of ambiguous empty fields.

## Exercises

1. Read `ex1.csv` with and without `header=None` and compare the columns.
2. Read `ex2.csv` with `names=` and `index_col="message"`, then with `index_col=4`, and confirm they match.
3. Read `ex5.csv` three ways: defaults, `keep_default_na=False`, and per-column `na_values`. Print `isna().sum()` for each.
4. Build a CSV with a leading-zero ID, a thousands-separated amount and a date; read it naively, then with the three arguments that fix it.
5. Read a 10,000-row file with `nrows`, `usecols`, `skiprows` and `dtype="category"`, and report the shapes and dtypes.
6. Iterate a file with `chunksize=2500`, sum a column chunk by chunk, and compare with the whole-file sum.
7. Compress a file with `gzip`, read it with `read_csv`, and then mislabel a plain file as `.gz` and read the error.
8. Create a CSV with a short row and a long row; read it with the default, with `on_bad_lines="warn"` and with `"skip"`; describe the differences.
9. Write a frame with `index=False`, `na_rep="MISSING"` and `float_format="%.2f"`, then read it back and check nothing is lost.
10. Read a whitespace-delimited file with `sep=r"\s+"`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| No CSV standard | PCB p. 80 | "While there is no official standard that defines what a CSV file is, most developers and users would loosely consider it to be a plain text file, where each line in the file represents a row of data, and within each row, there are delimiters between each field to indicate when one record ends and the next begins." |
| Inference, because types are absent | PDA p. 177 | "Some of these functions perform type inference, because the column data types are not part of the data format. That means you don’t necessarily have to specify which columns are numeric, integer, Boolean, or string. Other data formats, like HDF5, ORC, and Parquet, have the data type information embedded in the format." |
| index_col | PDA p. 178 | "Suppose you wanted the message column to be the index of the returned DataFrame. You can either indicate you want the column at index 4 or named "message" using the index_col argument" |
| Default sentinels | PDA p. 180 | "By default, pandas uses a set of commonly occurring sentinels, such as NA and NULL" |
| Missing values out | PDA p. 180 | "Recall that pandas outputs missing values as NaN, so we have two null or missing values in result" |
| Per-column sentinels | PDA p. 181 | "Different NA sentinels can be specified for each column in a dictionary" |
| Table 6-2 arguments | PDA p. 182 | "Argument Description comment Character(s) to split comments off the end of lines." |
| nrows | PDA p. 183 | "If you want to read only a small number of rows (avoiding reading the entire file), specify that with nrows" |
| get_chunk | PDA p. 184 | "TextFileReader is also equipped with a get_chunk method that enables you to read pieces of an arbitrary size." |
| Writing labels | PDA p. 185 | "With no other options specified, both the row and column labels are written. Both of these can be disabled" |
| Whitespace delimiters | PDA p. 179 | "the fields here are separated by a variable amount of whitespace. In these cases, you can pass a regular expression as a delimiter for pandas.read_csv" |
| Rarely by hand | PDA p. 187 | "Thankfully, pandas.read_csv is capable of doing almost anything you need if you pass the necessary options" |
| Memory arithmetic | PCB p. 86 | "If we had 1 billion rows instead of just 1,000, that would require 85 GB of memory just to store this pd.DataFrame." |
| Inferred dtypes are too wide | PCB p. 86 | "it is worth looking more closely at the data types that have been inferred. The price column may be one that immediately catches our attention; this was inferred to be a pd.Int64Dtype(), but chances are that we don’t need 64 bits to store this information." |
| dtype= for the whole file | PCB p. 87 | "One way to tell pd.read_csv that we want to use smaller data types would be to use the dtype= parameter, with a dictionary mapping column names to the desired types." |
| Compression trade-off | PCB p. 84 | "The trade-off here is that while compressed files require less disk storage, they require more work from the CPU to compress or decompress the file contents." |
