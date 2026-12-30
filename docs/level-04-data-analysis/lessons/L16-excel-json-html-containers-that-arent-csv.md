# Excel, JSON and HTML: containers that aren't CSV

CSV is a grid with no types. The three formats this lesson covers are worse in different ways: JSON is a *tree* that has to be flattened before it can be a table, Excel is a grid that also carries formatting, formulas and several sheets, and HTML is a document where tables are an accident of layout. Each has a reader in pandas, and each reader has one failure mode you must know.

The book's framing of JSON is deliberately modest:

> "How you convert a JSON object or list of objects to a DataFrame or some other data structure for analysis will be up to you." (PDA p. 188)

That sentence is the whole lesson. There is no universal JSON-to-table function, because a tree has more shapes than a table.

## JSON: the shapes that map, and the ones that don't

Python's `json` module gives you the tree; pandas only helps once the tree is already tabular. The book's first move is to stop and look:

> "Conveniently, you can pass a list of dictionaries (which were previously JSON objects) to the DataFrame constructor and select a subset of the data fields" (PDA p. 188)

```console
$ python3 -c "
import pandas as pd, json
nested = json.loads('''{\"name\": \"Wes\", \"cities_lived\": [\"Akron\", \"Nashville\"], \"pet\": null,
  \"siblings\": [{\"name\": \"Scott\", \"age\": 34}, {\"name\": \"Katie\", \"age\": 42}]}''')
print(pd.DataFrame(nested['siblings'], columns=['name', 'age']).to_string())
print(pd.json_normalize(nested, record_path='siblings').to_string())
"
    name  age
0  Scott   34
1  Katie   42
    name  age
0  Scott   34
1  Katie   42
```

Two routes to the same table: the constructor with an explicit column list (which *drops* everything you did not name), or `json_normalize` with `record_path` (which walks into the nested list). `json_normalize(nested)` without `record_path` keeps the list as a single cell:

```console
$ python3 -c "
import pandas as pd, json
nested = json.loads(open('/dev/stdin').read())
print(pd.json_normalize(nested).to_string())
" <<'EOF'
{"name": "Wes", "cities_lived": ["Akron", "Nashville"], "pet": null, "siblings": [{"name": "Scott", "age": 34}]}
EOF
  name        cities_lived   pet                        siblings
0  Wes  [Akron, Nashville]  None  [{'name': 'Scott', 'age': 34}]
```

That cell is a Python list inside an object column — not a string, not a table. It is analysable (you can `.explode()` it, lesson 21) but it is not a column of values, and anything that expects a scalar will break on it.

When the JSON *is* already a table, `read_json` reads it directly, "The default options for pandas.read_json assume that each object in the JSON array is a row in the table" (PDA p. 188):

```console
$ cat example.json
[{"a": 1, "b": 2, "c": 3},
 {"a": 4, "b": 5, "c": 6},
 {"a": 7, "b": 8, "c": 9}]
$ python3 -c "
import pandas as pd
d = pd.read_json('example.json')
print(d.to_string()); print(d.dtypes.to_dict())
"
   a  b  c
0  1  2  3
1  4  5  6
2  7  8  9
{'a': dtype('int64'), 'b': dtype('int64'), 'c': dtype('int64')}
```

Inference happened again (lesson 15), and this time it got the types right because JSON has real numbers.

### `orient`, and the round trip that isn't

`to_json` has an `orient` argument and the default is not the one you want:

> "If you need to export data from pandas to JSON, one way is to use the to_json methods on Series and DataFrame" (PDA p. 189)

```console
$ python3 -c "
import pandas as pd
d = pd.DataFrame({'a': [1, 4, 7], 'b': [2, 5, 8]})
print('default :', d.to_json())
print('records :', d.to_json(orient='records'))
print('split   :', d.to_json(orient='split'))
print('index   :', d.to_json(orient='index'))
"
default : {"a":{"0":1,"1":4,"2":7},"b":{"0":2,"1":5,"2":8}}
records : [{"a":1,"b":2},{"a":4,"b":5},{"a":7,"b":8}]
split   : {"columns":["a","b"],"index":[0,1,2],"data":[[1,2],[4,5],[7,8]]}
index   : {"0":{"a":1,"b":2},"1":{"a":4,"b":5},"2":{"a":7,"b":8}}
```

The default is a *column-oriented* object with stringified row labels — `{"a": {"0": 1, ...}}`. It round-trips through `read_json`, but it is the shape no other tool expects. `orient="records"` produces the array-of-objects that every web API speaks; `orient="split"` preserves the index and the columns separately.

Small example, big consequence: the index labels became `"0"`, `"1"`, `"2"` — the string keys of a JSON object. Send that to another system and your integer index is now text (lesson 15's leading-zero problem in reverse).

### NDJSON

One JSON object per line is a different format, and `read_json` needs to be told:

```console
$ python3 -c "
import pandas as pd, io
nd = '{\"a\": 1, \"b\": 2}\n{\"a\": 3, \"b\": 4}\n'
print(pd.read_json(io.StringIO(nd), lines=True).to_string())
try:
    pd.read_json(io.StringIO(nd))
except ValueError as e:
    print('ValueError:', str(e)[:30])
"
   a  b
0  1  2
1  3  4
ValueError: Trailing data at position 16
```

`lines=True` is not optional for JSON Lines files. The error message mentions "trailing data" rather than "this is NDJSON", which is the kind of message that sends people looking in the wrong place.

## Excel: a grid with a hidden index

The book is explicit about what sits underneath:

> "Internally, these tools use the add-on packages xlrd and openpyxl to read old-style XLS and newer XLSX files, respectively." (PDA p. 194)

In this sandbox `openpyxl` is installed and `xlrd` is not, so `.xlsx` works and legacy `.xls` does not — the first of several honest limits below.

```console
$ python3 -c "
import pandas as pd
d = pd.DataFrame({'a': [1, 4, 7], 'b': [2, 5, 8]})
d.to_excel('idx.xlsx', sheet_name='Sheet1')
print(pd.read_excel('idx.xlsx').to_string())
"
   Unnamed: 0  a  b
0           0  1  2
1           1  4  5
2           2  7  8
```

Look at that: the frame that was written has gained an `Unnamed: 0` column holding the row numbers. `to_excel` writes the index by default (lesson 15's `index=False` lesson, one format over), and `read_excel` has no way to know the first column is not data. This exact artefact appears in the book:

> "In [106]: frame Out[106]: Unnamed: 0 a b c d message 0 0 1 2 3 4 hello" (PDA p. 195)

The fixes are symmetric: `to_excel(..., index=False)` when writing, `read_excel(..., index_col=0)` when reading.

```console
$ python3 -c "
import pandas as pd
print(pd.read_excel('idx.xlsx', index_col=0).to_string())
"
   a  b
0  1  2
1  4  5
2  7  8
```

### Sheets

An Excel file is a *book* of tables:

```console
$ python3 -c "
import pandas as pd
d = pd.DataFrame({'a': [1, 4, 7], 'b': [2, 5, 8]})
with pd.ExcelWriter('out.xlsx') as w:
    d.to_excel(w, sheet_name='Sheet1', index=False)
    d.to_excel(w, sheet_name='Other', index=False)
x = pd.ExcelFile('out.xlsx')
print('sheets:', x.sheet_names)
print('all at once:', list(pd.read_excel('out.xlsx', sheet_name=None)))
print('usecols:', pd.read_excel('out.xlsx', usecols='A:B').columns.tolist())
"
sheets: ['Sheet1', 'Other']
all at once: ['Sheet1', 'Other']
usecols: ['a', 'b']
```

- `sheet_name="Other"` reads one sheet; `sheet_name=0` reads the first by position (fragile — sheets get reordered); `sheet_name=None` returns a **dict** of all sheets, so you can inspect before choosing.
- `pd.ExcelFile` opens the workbook once so you can list sheets and read several without re-parsing; close it (or use it as a context manager) when you are on Windows.
- `usecols="A:B"` uses *spreadsheet* column letters, not names — the one place in pandas where that convention appears.
- "To write pandas data to Excel format, you must first create an ExcelWriter, then write data to it using the pandas object's to_excel method" (PDA p. 195) — although the book also notes you can "pass a file path to to_excel and avoid the ExcelWriter", which is what the code above does inside the `with` block.

The Cookbook's Excel recipe is about **offset tables**, which is what a real analyst's workbook looks like:

> "you can use a combination of the sheet_name=, skiprows=, and usecols= arguments to pd.read_excel" (PCB p. 96)

```python
pd.read_excel("data/beatles.xlsx", sheet_name="the_data", skiprows=4, usecols="C:E")
```

Three arguments because the table starts four rows down and the interesting columns are C through E. If your `read_excel` returns `NaN` columns called `Unnamed: 5`, the answer is almost always `skiprows=` and `usecols=`, not manual editing.

### What Excel cannot tell you

An `.xlsx` file is a zipped XML bundle. Reading it costs far more than reading a CSV of the same size, it stores formulas as formulas (pandas gets the last *computed* value, which may be stale if the file was never opened in Excel), dates are stored as floating-point serial numbers with a workbook-level epoch, and merged cells collapse to a value plus `NaN`s. None of that is visible in the DataFrame, which is why the Book treats Excel as an interchange format at the edge of a pipeline, never as storage.

## HTML: tables found by accident

> "pandas has a built-in function, pandas.read_html, which uses all of these libraries to automatically parse tables out of HTML files as DataFrame objects." (PDA p. 189)

> "The pandas.read_html function has a number of options, but by default it searches for and attempts to parse all tabular data contained within <table> tags. The result is a list of DataFrame objects" (PDA p. 189)

The return type is the point: **a list**, because a page may contain several tables and pandas will not guess which one you meant. The book then takes `tables[0]` — and if the site adds a layout table above the data table, `tables[0]` silently becomes the wrong table.

`read_html` is a *scraper*, not a reader: it delegates to `lxml`, `BeautifulSoup` or `html5lib`, and those are not part of pandas.

```console
$ python3 -c "
import io, pandas as pd
print(pd.read_html(io.StringIO('<table><tr><th>a</th></tr><tr><td>1</td></tr></table>')))
"
ImportError: `Import lxml` failed.  Use pip, conda, or your preferred package management tool to install the lxml package.
```

**Honest omission:** this sandbox has none of `lxml`, `bs4` or `html5lib`, so every `read_html` example in this lesson would fail and no transcript of one is shown. The error above is real and is what you will see on a machine without the extras. Everything else in the lesson was executed. Installing `lxml` and `beautifulsoup4` is the fix (`pip install lxml beautifulsoup4 html5lib`), and the book's own instruction is `conda install lxml beautifulsoup4 html5lib` (PDA p. 189).

When `read_html` does work, the workflow that survives contact with real pages is:

1. `tables = pd.read_html(url_or_file)`; print `len(tables)`.
2. Print each table's `.shape` and `.head(2)`; pick by content, not by position.
3. Pass `match=` (a string or regex on the table's text) to filter, and `header=` when the header spans two rows.
4. Prefer a file you saved over a URL you re-fetch, so the analysis is reproducible.

Its cousin, `read_xml`, does exist in pandas and takes `xpath` selectors; the book points at it directly: "For more complex XML documents, refer to the docstring for pandas.read_xml which describes how to do selections and filters to extract a particular table of interest." (PDA p. 193)

## Pickle: the shortcut with a security warning

> "Pickle files are in general readable only in Python." (PDA p. 193)

```console
$ python3 -c "
import pandas as pd
d = pd.DataFrame({'a': [1, 4, 7], 'b': [2, 5, 8]})
d.to_pickle('frame.pkl')
back = pd.read_pickle('frame.pkl')
print('equal:', back.equals(d), back.dtypes.to_dict())
"
equal: True {'a': dtype('int64'), 'b': dtype('int64')}
```

`to_pickle` is the only format in this lesson that round-trips **dtypes exactly**, including categories, time zones and extension arrays — because it serialises the objects themselves. That is why it is convenient and why it is dangerous:

- **Loading a pickle executes code.** A `.pkl` from an untrusted source is a program, not a data file. Never `read_pickle` a download.
- **Pickles are not portable.** They record pandas and NumPy versions; a file written by pandas 1.x may not load in pandas 3, and Python 2 pickles do not load in Python 3.
- **They are opaque.** You cannot grep them, diff them, or inspect them without Python.

Lesson 17 shows the format that keeps the type fidelity and drops the security problem: Parquet, which "stores both data and metadata" (PCB p. 105). The Cookbook is blunt about which to prefer: "As far as a generic storage format for a pd.DataFrame goes, Apache Parquet is the best option." (PCB p. 104)

## The decision table

| You have | Reader | The trap |
| --- | --- | --- |
| CSV/TSV | `read_csv` | everything in lesson 15 |
| JSON array of objects | `read_json` | `orient`, inference |
| Nested JSON | `json_normalize` | `record_path` decides what a row is |
| NDJSON | `read_json(lines=True)` | silent `ValueError` otherwise |
| `.xlsx` | `read_excel` | `Unnamed: 0`, `skiprows`/`usecols`, openpyxl |
| `.xls` | `read_excel(engine="xlrd")` | `xlrd` not installed here |
| HTML tables | `read_html` | needs lxml/bs4; returns a **list** |
| XML | `read_xml` | xpath selectors |
| Anything, fast | `to_parquet` / `read_parquet` | needs `pyarrow`; lesson 17 |
| Anything, quick and dirty | `to_pickle` | executes code on load |

## Limits and failure modes

- **JSON is a tree; a DataFrame is a grid.** Decide what a row is before you parse, or you will get list-valued cells.
- **`to_json`'s default orient is column-oriented** and stringifies the index; `orient="records"` is almost always what you want to send.
- **`read_json` needs `lines=True` for NDJSON**, and its error says "trailing data".
- **`read_excel` reads computed values, not formulas**; a workbook that was never recalculated can hold stale numbers.
- **`to_excel` writes the index by default**, producing `Unnamed: 0` on the way back in.
- **`sheet_name=0` is positional** and breaks when someone reorders sheets; use a name or `None`.
- **`read_html` needs extra libraries** and is not available in this sandbox (see the import error above).
- **`read_html` returns a list**; `tables[0]` is a guess, and layout tables break it.
- **`read_pickle` executes arbitrary code.** Only unpickle files you produced.
- **Pickles are version-bound** and not portable across pandas releases.
- **HTML/Excel scraping is not reproducible** if the source page changes; save the artefact and parse the saved copy.

## Connections

- **Lesson 4**'s file handling explains why Excel and gzip need libraries.
- **Lesson 11**'s dtype inference is the same machinery `read_json` and `read_excel` use.
- **Lesson 12**'s missing values appear in JSON as `null` and in Excel as blank cells.
- **Lesson 14**'s date parsing applies to Excel serial dates.
- **Lesson 15** is the CSV parent of this lesson; `index=False` and `usecols` recur here.
- **Lesson 17** covers Parquet, HDF5 and the type-preserving, fast path.
- **Lesson 18** covers databases, where the schema lives on the server.
- **Lesson 21** covers `explode` for the list-valued JSON columns.

## Check yourself

1. Why does `pd.DataFrame` need a column subset for a list of JSON objects, and what drops fields?
2. What does `json_normalize(record_path=...)` do that the constructor cannot?
3. Which `to_json` orient produces an array of objects, and what is the default?
4. Why does an NDJSON file need `lines=True`?
5. Where does `Unnamed: 0` come from?
6. Why is `sheet_name=None` useful?
7. What does `read_html` return, and why is that a design choice?
8. Why is `read_pickle` dangerous, and what does it buy you?
9. Name two things an `.xlsx` file knows that pandas does not see.
10. Which format keeps dtypes without executing code on load?

### Answers

1. The constructor only keeps the keys you name in `columns=`, so unnamed fields are silently dropped — deliberate, and easy to forget.
2. It walks into a nested list and produces one row per element, while keeping the parent's fields joinable.
3. `orient="records"`; the default is a column-oriented object with stringified index labels.
4. Because each line is a separate JSON document; without it the parser expects one array and reports trailing data.
5. `to_excel` (and `to_csv`) write the row index by default; `read_excel` names the unlabelled column `Unnamed: 0`.
6. It returns every sheet as a dict, so you can inspect shapes and pick a sheet by content instead of by position.
7. A list of DataFrames — because a page can contain several tables and pandas refuses to guess which one you meant.
8. Unpickling executes code, so a hostile file is a program; in exchange it round-trips dtypes exactly.
9. Formulas (not just values), number formats, merged cells, and the date epoch — none of which appear in the DataFrame.
10. Parquet (with `pyarrow`), which stores types as metadata.

## Exercises

1. Parse a nested JSON document with the `DataFrame` constructor and with `json_normalize(record_path=...)`; compare the columns.
2. Call `json_normalize` without `record_path` and describe the result.
3. Read `example.json`, then write it with all four `orient` values and read each back.
4. Build a two-line NDJSON file, read it with and without `lines=True`, and report both outcomes.
5. Write a frame to `.xlsx` with the default and with `index=False`; read both back and show the difference.
6. Create a workbook with three sheets and read one sheet by name, one by position, and all with `sheet_name=None`.
7. Reproduce the `ImportError` for `read_html` and explain what is missing.
8. Pickle a frame with a categorical and a datetime column, reload it, and verify the dtypes survive.
9. Write the decision table above from memory, then check it.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| JSON to table is up to you | PDA p. 188 | "How you convert a JSON object or list of objects to a DataFrame or some other data structure for analysis will be up to you." |
| List of dicts | PDA p. 188 | "Conveniently, you can pass a list of dictionaries (which were previously JSON objects) to the DataFrame constructor and select a subset of the data fields" |
| Default read_json | PDA p. 188 | "The default options for pandas.read_json assume that each object in the JSON array is a row in the table" |
| Exporting to JSON | PDA p. 189 | "If you need to export data from pandas to JSON, one way is to use the to_json methods on Series and DataFrame" |
| read_html exists | PDA p. 189 | "pandas has a built-in function, pandas.read_html, which uses all of these libraries to automatically parse tables out of HTML files as DataFrame objects." |
| read_html returns a list | PDA p. 189 | "The pandas.read_html function has a number of options, but by default it searches for and attempts to parse all tabular data contained within <table> tags. The result is a list of DataFrame objects" |
| HTML extras | PDA p. 189 | "First, you must install some additional libraries used by read_html" |
| read_xml | PDA p. 193 | "For more complex XML documents, refer to the docstring for pandas.read_xml which describes how to do selections and filters to extract a particular table of interest." |
| Pickle is Python-only | PDA p. 193 | "Pickle files are in general readable only in Python." |
| Excel engines | PDA p. 194 | "Internally, these tools use the add-on packages xlrd and openpyxl to read old-style XLS and newer XLSX files, respectively." |
| Unnamed index | PDA p. 195 | "In [106]: frame Out[106]: Unnamed: 0 a b c d message 0 0 1 2 3 4 hello" |
| ExcelWriter | PDA p. 195 | "To write pandas data to Excel format, you must first create an ExcelWriter, then write data to it using the pandas object’s to_excel method" |
| Offset workbooks | PCB p. 96 | "you can use a combination of the sheet_name=, skiprows=, and usecols= arguments to pd.read_excel" |
| Parquet is best | PCB p. 104 | "As far as a generic storage format for a pd.DataFrame goes, Apache Parquet is the best option." |
| Parquet keeps types | PCB p. 105 | "Unlike a format like CSV, which only stores data, the Apache Parquet format stores both data and metadata." |
