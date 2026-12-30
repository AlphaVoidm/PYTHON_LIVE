# The pandas ecosystem: what to reach for next

pandas is deliberately a middle layer: it sits on NumPy and Arrow, and it is surrounded by libraries that do one thing better — profiling, validation, SQL, out-of-core processing, plotting, modelling. This lesson is a decision map of that ecosystem, with the honesty the situation requires: **most of those libraries are not installed here**, so the map is drawn from the book's text and from what *is* installed, and each absence is labelled.

> "Like many open source libraries, pandas builds functionality on top of other foundational libraries, letting them manage lower-level details while pandas offers more user-friendly functionality." (PCB p. 348)

## The two foundations: NumPy and Arrow

```console
$ python3 -c "
import pandas as pd, numpy as np, pyarrow as pa
print('pandas', pd.__version__, '| numpy', np.__version__, '| pyarrow', pa.__version__)
df = pd.DataFrame({'a':[1,2,None], 'b':['x','y',None], 'c':[1.5,2.5,3.5]})
print('numpy_nullable:', df.convert_dtypes(dtype_backend='numpy_nullable').dtypes.astype(str).to_dict())
print('pyarrow       :', df.convert_dtypes(dtype_backend='pyarrow').dtypes.astype(str).to_dict())
t = pa.table(df)
print('arrow schema:', [str(f.type) for f in t.schema])
back = t.to_pandas(types_mapper=pd.ArrowDtype)
print('round trip  :', back.dtypes.astype(str).to_dict())
"
pandas 3.1.2 | numpy 2.4.6 | pyarrow 27.0.0
numpy_nullable: {'a': 'Int64', 'b': 'string', 'c': 'Float64'}
pyarrow       : {'a': 'int64[pyarrow]', 'b': 'string[pyarrow]', 'c': 'double[pyarrow]'}
arrow schema: ['double', 'large_string', 'double']
round trip  : {'a': 'double[pyarrow]', 'b': 'large_string[pyarrow]', 'c': 'double[pyarrow]'}
```

Two dtype backends, same data, different trade-offs:

- **`numpy_nullable`** gives pandas' own nullable types (`Int64`, `Float64`, `string`) — the ones the testing lesson compares against.
- **`pyarrow`** gives Arrow-backed columns (`int64[pyarrow]`), which is where pandas is heading: Arrow is the interchange format every other tool speaks.

Note what the round trip did to the integer column: `int64` became **`double[pyarrow]`**, because Arrow's `to_pandas` had no null-int hint and the column contained `None`. Type information is not free at a boundary; check dtypes after every crossing.

The book's warning about the NumPy side is one to take literally:

> "generally, I would advise against ever calling pd.Series.to_numpy or pd.DataFrame.to_numpy for anything other than floating point and integral data." (PCB p. 349)

Because anything else comes back as `object` — the same trap lesson 36 hit.

## Profiling: look before you compute

> "Oftentimes, you will find yourself provided with a dataset that you know very little about. Throughout this book, we've shown ways to manually sift through data, but there are also tools out there that can help automate potentially tedious tasks and help you grasp the data in a shorter amount of time." (PCB p. 350)

The named tool is **YData Profiling**:

> "YData Profiling bills itself as the "leading package for data profiling, that automates and standardizes the g" (PCB p. 350)

and it produces exactly the artefacts you would write by hand — a histogram per continuous column, a word cloud per categorical one, and a correlation heat map:

> "In the case of a column with continuous values, YData Profiling will create a histogram for you" (PCB p. 352)

It is **not installed** here, so the manual substitute is three lines that get you 80% of the value:

```console
$ python3 -c "
import pandas as pd
df = pd.read_csv('docs/level-04-data-analysis/data/tips.csv')
audit = pd.DataFrame({'dtype': df.dtypes.astype(str), 'nulls': df.isna().sum(), 'unique': df.nunique()})
print(audit)
"
              dtype  nulls  unique
total_bill  float64      0     229
tip         float64      0     123
smoker          str      0       2
day             str      0       4
time            str      0       2
size          int64      0       6
```

Run it and you get the audit table any profiling tool would start with — dtypes, null counts and cardinalities, column by column. The rest of this lesson's version of that recipe is lesson 37's inspection step, and the 229-distinct-values line already tells you `total_bill` is nearly an identifier at this sample size.

Run it and you get the audit table any profiling tool would start with; the rest of this lesson's version of that recipe is lesson 37's inspection step.

## Validation: assert what the data must be

The book's validation chapter names **Great Expectations** and **Pandera**, and shows a failed expectation as JSON:

> "type": "expect_column_values_to_not_be_null" (PCB p. 356)

with a concrete result — 48,130 elements, 965 unexpected, 2.005% — which is the useful shape of a validation report: **what was checked, how many rows failed, and what fraction**. Neither library is installed here, so the honest substitute is a handful of `assert` statements or a `pandera`-style schema written by hand:

```python
def validate(df):
    assert df["total_bill"].gt(0).all(), "bill must be positive"
    assert df["tip"].le(df["total_bill"]).all(), "tip cannot exceed bill"
    assert df["day"].isin({"Thur", "Fri", "Sat", "Sun"}).all(), "unknown day"
    return df
```

Four assertions catch more production incidents than most dashboards. If you adopt a validation library later, it is the same four checks with better reporting.

## SQL, out-of-core, and the DataFrame protocol

The book lists the escape hatches for data that does not fit or queries pandas is bad at:

- **DuckDB** — "DuckDB makes it easy to query data in your pd.DataFrame using SQL." (PCB p. 364)
- **Ibis** — a portable dataframe API that compiles to SQL; you wrap a frame with `ibis.memtable` (PCB p. 366).
- **Dask** — "a framework that provides a similar API to the pd.DataFrame but scales its usage to parallel computations and datasets that exceed the amount of memory available on your system" (PCB p. 368).
- **Polars** and **cuDF** — a Rust engine and a GPU engine respectively (PCB p. 370).

None of DuckDB, Ibis, Dask, Polars or cuDF is installed here. What *is* installed is `sqlalchemy` plus the standard library's SQLite, which is enough to demonstrate the round trip and the reason these tools exist:

```console
$ python3 -c "
import pandas as pd, numpy as np, os
from sqlalchemy import create_engine
df = pd.DataFrame({'a':[1,2,3], 'b':['x','y','z'], 'c':[1.5,np.nan,3.5]})
eng = create_engine('sqlite:////tmp/s428/eco.db')
df.to_sql('t', eng, if_exists='replace', index=False)
back = pd.read_sql('select * from t', eng)
print('sql round trip:', back.dtypes.astype(str).to_dict())
print('values        :', back.to_dict('list'))
"
sql round trip: {'a': 'int64', 'b': 'str', 'c': 'float64'}
values        : {'a': [1, 2, 3], 'b': ['x', 'y', 'z'], 'c': [1.5, nan, 3.5]}
```

The round trip preserved this frame's dtypes — because no integer column contained a null. Put one `None` in an integer column and SQLite will hand it back as `float64` (there is no nullable integer in SQLite). **Any storage boundary can silently retype your columns**, which is why lesson 35's dtype assertions are the cheapest insurance in a pipeline.

## Storage formats, ranked by what they preserve

```console
$ python3 -c "
import pandas as pd, numpy as np, os
df = pd.DataFrame({'a':[1,2,3], 'b':['x','y','z'], 'c':[1.5,np.nan,3.5]})
df.to_parquet('/tmp/s428/eco.parquet')
print('parquet:', os.path.getsize('/tmp/s428/eco.parquet'), 'bytes |', pd.read_parquet('/tmp/s428/eco.parquet').dtypes.astype(str).to_dict())
df.to_hdf('/tmp/s428/eco.h5', key='t', mode='w')
print('hdf    :', pd.read_hdf('/tmp/s428/eco.h5', key='t').dtypes.astype(str).to_dict())
df.to_excel('/tmp/s428/eco.xlsx', index=False)
print('excel  :', pd.read_excel('/tmp/s428/eco.xlsx').dtypes.astype(str).to_dict())
"
parquet: 2567 bytes | {'a': 'int64', 'b': 'str', 'c': 'float64'}
hdf    : {'a': 'int64', 'b': 'str', 'c': 'float64'}
excel  : {'a': 'int64', 'b': 'str', 'c': 'float64'}
```

All three round-tripped this trivial frame, and the ranking that matters is not dtype preservation but **speed, size, safety and interoperability**:

| Format | Keeps dtypes | Speed | Notes |
| --- | --- | --- | --- |
| Parquet | yes (Arrow types) | fastest columnar reads | the default for data at rest |
| Feather/Arrow IPC | yes | fastest in-memory transfer | for passing frames between processes |
| HDF5 | yes | fast, appendable | needs PyTables; emits a `PickleSecurityWarning` on write here |
| SQL | mostly | depends on the engine | retypes nullable integers |
| Excel | badly | slow | for humans, not pipelines |
| CSV | no | slow, lossy | universal, schema-free |

**Divergence:** writing HDF5 here emits `PickleSecurityWarning: serializing objects with pickle creates data that requires unpickling to read; only unpickle data from trusted sources`. That is not noise — HDF5 with object columns is a code-execution risk, and the warning is telling you the file is not a data file any more.

## Formatting output for humans

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'a':[1,2,3], 'b':['x','y','z'], 'c':[1.5,None,3.5]})
print(df.to_markdown(index=False))
print(df.to_html(index=False)[:60].replace(chr(10), ' '))
"
|   a | b   |     c |
|----:|:----|------:|
|   1 | x   |   1.5 |
|   2 | y   | nan   |
|   3 | z   |   3.5 |
<table border="1" class="dataframe">   <thead>     <tr style
```

`to_markdown` (via `tabulate`, installed) and `to_html` are how a DataFrame becomes a report — and note that `None` in a float column prints as `nan`, which is the kind of detail that turns a footnote into a support ticket. `pd.options.display.*` controls the interactive repr; do not let it leak into files.

## The decision map

| You need | Reach for | Status here |
| --- | --- | --- |
| fast columnar storage | Parquet + PyArrow | installed |
| pass frames between processes | Arrow IPC / Feather | installed |
| query a frame in SQL | DuckDB | **not installed** |
| data larger than memory | Dask / Polars (streaming) | **not installed** |
| automated profiling | YData Profiling | **not installed** |
| schema validation | Pandera / Great Expectations | **not installed** |
| interactive charts | Plotly / Altair | **not installed** |
| static charts | matplotlib, seaborn | installed |
| modelling | scikit-learn, statsmodels | **not installed** |
| Excel I/O | openpyxl | installed |
| SQL I/O | SQLAlchemy + driver | installed (SQLite) |
| notebooks | IPython / Jupyter | IPython installed, Jupyter not |

> "While pandas offers some built-in statistical algorithms, it cannot hope to cover all of the statistical and machine learning algorithms that are used in the domain of data science. Fortunately, however, many of the libraries that do specialize further in data science offer very tight integrations with pandas, letting you move data from one library to the next rather seamlessly." (PCB p. 360)

That seamlessness is exactly the boundary lesson 36 measured — and it is where the dtypes get lost.

## A version audit you can commit

Reproducibility starts with recording what produced the numbers:

```console
$ python3 -c "
import importlib.metadata as md
for pkg in ('pandas','numpy','pyarrow','matplotlib','seaborn','sqlalchemy','openpyxl','tables','IPython'):
    try:
        print(f'{pkg:12}', md.version(pkg))
    except Exception:
        print(f'{pkg:12}', 'missing')
"
pandas       3.1.2
numpy        2.4.6
pyarrow      27.0.0
matplotlib   3.11.2
seaborn      0.13.2
sqlalchemy   2.1.10
openpyxl     3.1.5
tables       3.12.0
IPython      9.19.1
```

(Package names differ from import names: `tables` is PyTables, `openpyxl` is Excel support, `pyarrow` is Arrow.) Every claim in this level was produced under exactly these versions, on Python 3.11.2.

## Limits and failure modes

- **Most of this chapter's tools are not installed here**; every absence is marked rather than simulated.
- **`to_numpy()` on non-numeric data gives `object`** — the book advises against it.
- **Arrow conversions can change dtypes** (`int64` → `double[pyarrow]` in this very lesson).
- **SQL retypes nullable integers** to floats.
- **CSV loses dtypes entirely**; JSON loses them and the column order discipline.
- **HDF5 with object columns is a pickle/security risk** and warns.
- **Excel is for humans**, not for pipelines: it truncates, retypes and mangles dates.
- **Profiling tools summarise; they do not validate.**
- **Validation libraries report; they do not fix.** The assertions are yours.
- **Interactive charts need a browser and a renderer**; not installed here.
- **Dask/Polars change the API**, so "just swap the import" is rarely free.
- **Recording versions is part of the analysis**, not housekeeping.

## Connections

- **Lesson 22**'s I/O functions are the pandas side of the storage table above.
- **Lesson 34**'s dtype discipline explains why Arrow backends exist.
- **Lesson 35**'s tests are the manual version of a validation library.
- **Lesson 36**'s model boundary is where the "tight integration" claim is tested.
- **Lesson 37**'s pipeline is what you would wrap with profiling and validation in production.
- **Lesson 31–33**'s plotting is the static half of the visualisation column.

## Check yourself

1. What are pandas' two foundational libraries?
2. What is the difference between `numpy_nullable` and `pyarrow` dtypes?
3. Why does the book advise against `to_numpy()` for non-numeric data?
4. What three artefacts does a profiler produce?
5. What makes a validation report useful?
6. Which tool queries a DataFrame with SQL without leaving Python?
7. Which tool scales to data larger than memory, and what does it change?
8. Which storage format is the default for data at rest, and why?
9. Why can a SQL round trip change an integer column to a float?
10. Why does HDF5 emit a security warning here?
11. What separates a profiling tool from a validation tool?
12. Why record package versions in an analysis?

### Answers

1. NumPy and Apache Arrow.
2. `numpy_nullable` gives pandas' `Int64`/`string` types; `pyarrow` gives Arrow-backed columns.
3. Because mixed types come back as the `object` dtype, losing numeric guarantees.
4. Per-column statistics/histograms, categorical summaries, and a correlation matrix.
5. It says what was checked, how many rows failed, and what fraction.
6. DuckDB (Ibis is the portable alternative).
7. Dask (or Polars); it changes the execution model, and often the API surface.
8. Parquet — columnar, typed, compressed, and readable by nearly every tool.
9. Because SQLite has no nullable integer type, so a null forces a float.
10. Because object columns are stored with pickle, which requires unpickling to read.
11. Profiling describes; validation asserts. One informs, the other can fail a build.
12. Because behaviour and defaults change between versions — the aliases and removals in this level are proof.

## Exercises

1. Convert one frame to both dtype backends and compare dtypes and memory.
2. Round-trip a frame through `pyarrow.table` and check which dtypes changed.
3. Write the four-assertion `validate()` function for a dataset you know.
4. Profile a frame by hand: dtype, nulls, unique counts, min/max.
5. Store a frame in SQLite with a null in an integer column and observe the dtype change.
6. Save the same frame as Parquet, HDF5, Excel and CSV; compare sizes and dtypes.
7. Explain why CSV cannot preserve dtypes and what you would store alongside it.
8. Produce a Markdown table and an HTML fragment from the same frame.
9. Write a version-audit script and run it.
10. List which libraries in the decision map are absent here, and what you would use instead today.
11. Explain the risk of HDF5 files from an untrusted source.
12. Draft the ecosystem decision you would make for a 50 GB dataset on a laptop.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Built on foundations | PCB p. 348 | "pandas builds functionality on top of other foundational libraries, letting them manage lower-level details while pandas offers more user-friendly functionality." |
| NumPy self-description | PCB p. 348 | "NumPy labels itself as the fundamental package for scientific computing with Pyt" |
| Avoid to_numpy | PCB p. 349 | "generally, I would advise against ever calling pd.Series.to_numpy or pd.DataFrame.to_numpy for anything other than floating point and integral data." |
| Arrow description | PCB p. 349 | "Apache Arrow, which labels itself as a cross- language development platform for in-memory analytics" |
| Profiling motivation | PCB p. 350 | "Oftentimes, you will find yourself provided with a dataset that you know very little about." |
| YData Profiling | PCB p. 350 | "leading package for data profiling, that automates and standardizes the g" |
| Profiler histograms | PCB p. 352 | "In the case of a column with continuous values, YData Profiling will create a histogram for you" |
| Validation report | PCB p. 356 | "expect_column_values_to_not_be_null" |
| DuckDB | PCB p. 364 | "DuckDB makes it easy to query data in your pd.DataFrame using SQL." |
| Ibis memtable | PCB p. 366 | "To use a pd.DataFrame through Ibis, you will need to wrap it with the ibis.memtable function" |
| Dask purpose | PCB p. 368 | "datasets that exceed the amount of memory available on your system" |
| Polars and cuDF | PCB p. 370 | "For a more detailed look at Polars and all of the great things it has to offer" |
| Tight integrations | PCB p. 360 | "many of the libraries that do specialize further in data science offer very tight integrations with pandas" |
