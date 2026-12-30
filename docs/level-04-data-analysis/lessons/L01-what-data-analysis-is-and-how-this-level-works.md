# What data analysis is, and how this level works

Level 02 taught you to version a project. Level 03 taught you to run a machine. This level is about the thing those two exist to serve: turning a file full of rows into a statement you can defend.

"This book is concerned with the nuts and bolts of manipulating, processing, cleaning, and crunching data in Python. My goal is to offer a guide to the parts of the Python programming language and its data-oriented library ecosystem and tools that will equip you to become an effective data analyst." (PDA p. 1). Note what the author says next, because it is the boundary of this level: "While "data analysis" is in the title of the book, the focus is specifically on Python programming, libraries, and tools as opposed to data analysis methodology. This is the Python programming you need for data analysis." (PDA p. 1). We are not going to teach you statistics. We are going to teach you the machinery that makes statistics possible on real data — and, just as importantly, the places where that machinery quietly lies to you.

The second book draws the same line from the other side: "The basic building block in pandas is a pd.Series, which is a one-dimensional array of data paired with a pd.Index." (PCB p. 2). Two objects, one idea — values plus labels — and every chapter after this one is a consequence of it.

## The artefact this level builds towards

Every level on this trail ends with something you can run. Level 03's was a deploy script. This level's is **`analysis.py`**: one script that takes a raw dataset from disk, cleans it, answers three questions about it, writes the answers to a file and a chart, and can be re-run by someone else to get the same numbers.

That is deliberately unglamorous. A "data analysis" that exists only as a sequence of notebook cells you no longer remember is not an artefact; it is a memory. The script is the artefact, and by lesson 37 you will write it.

## The workflow this level teaches

Seven stages, in this order, and every unit maps onto one of them:

| Stage | Question it answers | Where it is taught |
| --- | --- | --- |
| 1. Load | What is actually in this file? | Units 2, 5 |
| 2. Inspect | What shape, types and ranges? | Units 2, 3 |
| 3. Clean | What is missing, duplicated, mistyped? | Units 4, 6 |
| 4. Reshape | Long or wide? What is a row? | Unit 7 |
| 5. Aggregate | What does the data say, per group? | Unit 8, 9 |
| 6. Visualise | Does it look like what the numbers claim? | Unit 10 |
| 7. Model and report | What follows, and how sure are we? | Units 11, 12 |

The order is not a suggestion. Stage 6 exists because stage 5 is easy to get wrong, and stage 3 exists because stage 5 on uncleaned data is arithmetic on lies.

## What counts as "data" here

"The data" is not only spreadsheets. The book's own list is worth reading as a checklist of everything this level must handle (PDA p. 2):

- "Tabular or spreadsheet-like data in which each column may be a different type (string, numeric, date, or otherwise). This includes most kinds of data commonly stored in relational databases or tab- or comma-delimited text files."
- "Multidimensional arrays (matrices)."
- "Multiple tables of data interrelated by key columns (what would be primary or foreign keys for a SQL user)."
- "Evenly or unevenly spaced time series."

And the pragmatic claim that keeps an analyst employed: "Even though it may not always be obvious, a large percentage of datasets can be transformed into a structured form that is more suitable for analysis and modeling. If not, it may be possible to extract features from a dataset into a structured form." (PDA p. 2). A pile of news articles becomes a word-frequency table; the word-frequency table is analysable. Almost all of the craft in this level is that transformation.

## Why Python, and why *these* two libraries

The honest short version: NumPy gives you a fast array, pandas gives you labels on top of it, and everything else in the ecosystem plugs into those two. The book names the reason NumPy wins: "many numerical computing tools for Python either assume NumPy arrays as a primary data structure or else target interoperability with NumPy." (PDA p. 5).

pandas is the part you will spend your time in:

> "pandas provides high-level data structures and functions designed to make working with structured or tabular data intuitive and flexible. Since its emergence in 2010, it has helped enable Python to be a powerful and productive data analysis environment." (PDA p. 5)

> "The primary objects in pandas that will be used in this book are the DataFrame, a tabular, column-oriented data structure with both row and column labels, and the Series, a one-dimensional labeled array object." (PDA p. 5)

And the design intent, which explains nearly every surprising API decision you will meet: "pandas blends the array-computing ideas of NumPy with the kinds of data manipulation capabilities found in spreadsheets and relational databases (such as SQL). It provides convenient indexing functionality to enable you to reshape, slice and dice, perform aggregations, and select subsets of data." (PDA p. 5).

Three ancestors, three habits of mind. When you are confused by a pandas call, ask which of the three it came from: an array operation (vectorised, positional), a spreadsheet operation (labelled, aligned), or a SQL operation (grouped, joined).

## The version problem, stated before it bites

This level reads two books and runs one interpreter, and they disagree. That disagreement is not a footnote — it is most of the difficulty of learning pandas in 2026.

| Thing | PDA (2022) | PCB (2024–25) | This machine |
| --- | --- | --- | --- |
| pandas | 1.4.x | 2.x | **3.1.2** |
| NumPy | 1.21+ | 1.26/2.x | **2.4.6** |
| PyArrow | not required | "an optional dependency in the 2.x series of pandas" (PCB p. 2) | **27.0.0**, installed and used by default |
| Copy-on-write | opt-in | opt-in | always on, cannot be disabled |

The book even anticipates the gap: "This book uses Python 3.10 throughout, but if you're reading in the future, you are welcome to install a newer version of Python." (PDA p. 9). We are reading in the future, with Python 3.11 and pandas 3.

Every lesson in this level follows the same rule: **the book supplies the concept and the vocabulary; the machine supplies the transcript.** Where the two disagree, the lesson shows both and says so, because a reader who learns `df.append()` from a 2022 book and types it into pandas 3 deserves better than a `AttributeError` with no explanation.

## A first real session

Everything below was run in the sandbox that hosts this course, on Python 3.11.2. Start with what you have, not with what the book assumes:

```console
$ python3 -c "import sys, pandas as pd, numpy as np, pyarrow as pa; print(sys.version.split()[0], pd.__version__, np.__version__, pa.__version__)"
3.11.2 3.1.2 2.4.6 27.0.0
```

Now the two objects. A `Series` is values plus an index:

```console
$ python3 -c "
import pandas as pd
s = pd.Series([1, 2, 3], index=['a', 'b', 'c'])
print(s)
print('index:', s.index.tolist(), '| type:', type(s).__name__, '| dtype:', s.dtype)
"
a    1
b    2
c    3
dtype: int64
index: ['a', 'b', 'c'] | type: Series | dtype: int64
```

A `DataFrame` is a set of such columns sharing one index:

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'n': [1, 2, 3], 'label': ['x', 'y', 'z']})
print(df)
print('columns:', df.columns.tolist(), '| shape:', df.shape)
print(\"df['n'] type:\", type(df['n']).__name__)
print('shares index:', df['n'].index.equals(df.index))
print(df.dtypes)
"
   n label
0  1     x
1  2     y
2  3     z
columns: ['n', 'label'] | shape: (3, 2)
df['n'] type: Series
shares index: True
n        int64
label      str
dtype: object
```

Two things in that output are worth stopping on.

First, `df['n']` is a **Series**, and its index *is* the frame's index. That is what "a dict of Series sharing one index" means, and it is why selecting a column and then modifying it is a question about views and copies (lesson 9).

Second, the last line says `label str`. In the book's pandas 1.4 you would have seen `label object`, because a column of Python strings used to be stored as a NumPy array of `object` pointers. pandas 3 has a real string dtype, backed by Arrow in this install:

```console
$ python3 -c "
import pandas as pd
print('string array type:', type(pd.Series(['a', 'b']).array).__name__)
print('dtype of a string column:', pd.Series(['a']).dtype)
print('dtype of an int column:', pd.Series([1]).dtype)
print('nullable Int64:', pd.Series([1, None], dtype='Int64').dtype)
"
string array type: ArrowStringArray
dtype of a string column: str
dtype of an int column: int64
nullable Int64: Int64
```

That is not a cosmetic change. `object` dtype was the single largest source of slowness and wrong answers in pandas; PCB devotes a chapter to avoiding it (lesson 11 and lesson 34), and pandas 3 makes the good default the default.

### The first surprise: alignment

Nothing in this lesson matters more than this, and it takes six lines:

```console
$ python3 -c "
import pandas as pd
s1 = pd.Series([10, 20, 30], index=['a', 'b', 'c'])
s3 = pd.Series([100, 200], index=['b', 'd'])
print(pd.DataFrame({'count': s1, 'other': s3}))
"
   count  other
a   10.0    NaN
b   20.0  100.0
c   30.0    NaN
d    NaN  200.0
```

Two Series with different indexes were combined **by label, not by position**. `a` and `c` have no `other` value, so they got `NaN`; `d` has no `count`, so it got `NaN`; and because `NaN` is a float, `count` was silently promoted from `int64` to `float64`. One `print` produced three facts: labels align, missing values appear without an error, and a dtype changed underneath you.

Every "why did my numbers become NaN" question in this level comes back to those three lines.

## Installing the stack yourself

The book's installation route is conda: "I will be using Miniconda, a minimal installation of the conda package manager, along with conda-forge, a community-maintained software distribution based on conda." (PDA p. 9). That is still the right advice on a laptop, because conda manages the non-Python bits (BLAS, Arrow, compilers) that pip cannot.

On a Debian-family machine with a system Python, pip now refuses the obvious command. This is not an obstacle to work around; it is a rule that protects your operating system:

```console
$ pip3 install --user pandas
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.

    If you wish to install a non-Debian-packaged Python package,
    create a virtual environment using python3 -m venv path/to/venv.
    Then use path/to/venv/bin/python and path/to/venv/bin/pip. Make
    sure you have python3-full installed.

note: If you believe this is a mistake, please contact your Python installation or OS distribution provider.
```

Three legitimate answers, in order of preference:

1. **A virtual environment** — `python3 -m venv .venv && .venv/bin/pip install pandas`. This is what you should do in a project, and it is what lesson 24 of the Python level taught.
2. **Your distribution's packages** — `apt install python3-pandas`, which will be older but is managed by the OS.
3. **`--user --break-system-packages`** — what this sandbox did, because it is a disposable container and not your laptop:

```console
$ pip3 install --user --break-system-packages pandas pyarrow matplotlib seaborn openpyxl tables sqlalchemy ipython
$ python3 -c "import pandas, pyarrow, matplotlib, seaborn; print(pandas.__version__, pyarrow.__version__)"
3.1.2 27.0.0
```

The flag is named for what it does. On a machine you care about, use a venv.

## How each lesson in this level is built

Every lesson follows the level-03 shape, because it worked:

1. **The claim from the book**, quoted verbatim, with a page.
2. **The transcript**, run here, showing what the claim looks like on this version.
3. **The divergence**, where the book and pandas 3 disagree.
4. **The limits** — what could not be run, what was not tested, what the lesson is *not* telling you.
5. **A claims table** at the end, which a script checks against the PDFs. Every quote must appear on the page it names, every page named in the prose must appear in the table, and every row in the table must be used in the prose. `scripts/data/verify-lesson-citations.py` fails the build otherwise.

That last point is the level's honesty mechanism, and it is worth being blunt about what it does and does not prove: it proves the sentence exists on that page. It does not prove I understood it. You are still the reader.

## Units, in order

| Unit | Lessons | What it settles |
| --- | --- | --- |
| Foundations | 1–4 | the workflow, the interpreter, Python's own data structures |
| NumPy | 5–7 | the array under everything |
| pandas core | 8–10 | Series, DataFrame, selection, summary statistics |
| Types | 11–14 | dtypes, missing data, categories, time |
| Data in and out | 15–18 | CSV, spreadsheets, binary, SQL and HTTP |
| Cleaning | 19–20 | transformation and text |
| Wrangling | 21–23 | MultiIndex, merges, reshaping |
| Aggregation | 24–26 | groupby, apply/transform, pivot tables |
| Time series | 27–30 | frequencies, time zones, resampling, windows |
| Visualisation | 31–33 | matplotlib, pandas/seaborn, chart choice |
| Performance and craft | 34–36 | memory, tests, models |
| Capstone | 37–38 | the artefact, and what to learn next |
| Appendix A (optional) | A1–A2 | advanced NumPy, IPython in depth |

## Limits and failure modes

- **This lesson's transcripts are pandas 3.1.2.** The book's are 1.4. Anything the book prints with `object` dtype, `inplace=True` on a chained assignment, or `df.append()` will differ here, and later lessons show the difference rather than hiding it.
- **No Jupyter is installed** in this sandbox (`jupyter` is absent; `ipython` is present). Every transcript in this level is a script or a one-liner, never a notebook cell, so the "In [1]:" prompts you see in the book are quotes, not our output.
- **`--break-system-packages` was used here** and should not be used on a machine you depend on.
- **The books' example data is not bundled.** Notebooks and datasets from the books' GitHub repositories are not in this sandbox, so later lessons generate their own data or use files created in the lesson, and say so.
- **"Data analysis" here means the machinery, not the statistics.** No lesson teaches you which test to run; it teaches you how to get the data into a state where a test is meaningful.
- **The `.dtypes` output above is a single frame with two columns.** Do not generalise the `str` dtype to every column type; lesson 11 does dtypes properly.

## Connections

- **Level 03, lesson 04** is where you learned that a file is bytes with a name; this level is what happens when those bytes are a table.
- **Level 03, lesson 38**'s deploy script is the same shape as this level's `analysis.py`: strict mode, explicit inputs, a check before the expensive step, and output you can verify.
- **Python level, lesson 24** (scripts) and its module lessons are the prerequisites; if `python3 -c` and `pip` are unfamiliar, do those first.
- **Lesson 2** picks up IPython and the language features every later lesson assumes.
- **Lesson 9** is where the alignment surprise above becomes a rule you can state.
- **Lesson 37** is where all of it has to work at once.

## Check yourself

1. What are the three pandas objects this level is built on, and what does each add to a NumPy array?
2. Why did `count` become `float64` in the alignment example?
3. What does `dtype: object` mean for a column of strings, and what does pandas 3 do instead?
4. Why does `pip3 install pandas` fail on Debian, and what are the three ways forward?
5. Which stage of the workflow is skipped most often, and what does skipping it cost?
6. What does the citation verifier prove, and what does it not prove?

### Answers

1. `Series` (values + index), `DataFrame` (named columns of Series sharing one index), `Index` (the labels themselves). The array supplies speed; the labels supply meaning, alignment and lookup.
2. Because `NaN` is a float and a NumPy integer column cannot hold one, pandas promotes the whole column rather than dropping the missing value — alignment on labels created missing values.
3. It means the column is a NumPy array of Python object pointers: slow, memory-hungry, and happy to mix `"1"` and `1`. pandas 3 uses a dedicated `str` dtype, backed by Arrow in this installation.
4. PEP 668 marks the system Python as externally managed so that pip cannot break OS tooling with conflicting package versions. Use a venv, use your distro's packages, or override deliberately with `--break-system-packages`.
5. Cleaning. Skipping it means every later aggregate, join and chart is computed on data whose types and missing values were never checked — wrong in a way that looks plausible.
6. That the quoted sentence exists on the cited page. Not that the inference drawn from it is sound, or that the transcript proves the general case.

## Exercises

1. Reproduce the version one-liner in your environment. If your pandas is older than 3, note which of the later lessons' transcripts will differ and why.
2. Build a `Series` of five numbers with a non-default index, then build a `DataFrame` from two such Series with *deliberately different* indexes. Predict the output before you run it.
3. Take any CSV on your machine, load it with `pd.read_csv`, and print `.shape`, `.dtypes` and `.head()`. Write down three things you would have to fix before you trusted a mean of any column.
4. Change one column of that file from numeric-looking strings to numbers with `astype`, and see what happens to a value like `"1,234"`. Explain the result.
5. Make a venv, install pandas and pyarrow into it, and print the versions. Then delete it.
6. Find one row in the book's table of contents (chapter 4 or chapter 10) and predict, from its title alone, which stage of the workflow it belongs to.
7. Break the citation discipline on purpose: copy a sentence from any book page into a claims table with the wrong page number, and run `scripts/data/verify-lesson-citations.py` on it. Read the error message.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The book's scope | PDA p. 1 | "This book is concerned with the nuts and bolts of manipulating, processing, cleaning, and crunching data in Python. My goal is to offer a guide to the parts of the Python programming language and its data-oriented library ecosystem and tools that will equip you to become an effective data analyst." |
| Python, not methodology | PDA p. 1 | "While “data analysis” is in the title of the book, the focus is specifically on Python programming, libraries, and tools as opposed to data analysis methodology. This is the Python programming you need for data analysis." |
| Tabular data | PDA p. 2 | "Tabular or spreadsheet-like data in which each column may be a different type (string, numeric, date, or otherwise). This includes most kinds of data commonly stored in relational databases or tab- or comma-delimited text files." |
| Matrices | PDA p. 2 | "Multidimensional arrays (matrices)." |
| Related tables | PDA p. 2 | "Multiple tables of data interrelated by key columns (what would be primary or foreign keys for a SQL user)." |
| Time series | PDA p. 2 | "Evenly or unevenly spaced time series." |
| Most data can be structured | PDA p. 2 | "Even though it may not always be obvious, a large percentage of datasets can be transformed into a structured form that is more suitable for analysis and modeling. If not, it may be possible to extract features from a dataset into a structured form." |
| NumPy is the common currency | PDA p. 5 | "many numerical computing tools for Python either assume NumPy arrays as a primary data structure or else target interoperability with NumPy." |
| What pandas is | PDA p. 5 | "pandas provides high-level data structures and functions designed to make working with structured or tabular data intuitive and flexible. Since its emergence in 2010, it has helped enable Python to be a powerful and productive data analysis environment." |
| The two primary objects | PDA p. 5 | "The primary objects in pandas that will be used in this book are the DataFrame, a tabular, column-oriented data structure with both row and column labels, and the Series, a one-dimensional labeled array object." |
| pandas' ancestry | PDA p. 5 | "pandas blends the array-computing ideas of NumPy with the kinds of data manipulation capabilities found in spreadsheets and relational databases (such as SQL). It provides convenient indexing functionality to enable you to reshape, slice and dice, perform aggregations, and select subsets of data." |
| The book's install route | PDA p. 9 | "I will be using Miniconda, a minimal installation of the conda package manager, along with conda-forge, a community-maintained software distribution based on conda." |
| The book expects a newer Python | PDA p. 9 | "This book uses Python 3.10 throughout, but if you’re reading in the future, you are welcome to install a newer version of Python." |
| Series is values plus index | PCB p. 2 | "The basic building block in pandas is a pd.Series, which is a one-dimensional array of data paired with a pd.Index." |
| PyArrow in the 2.x series | PCB p. 2 | "While it is an optional dependency in the 2.x series of pandas, many examples in this book will also leverage the PyArrow library" |
