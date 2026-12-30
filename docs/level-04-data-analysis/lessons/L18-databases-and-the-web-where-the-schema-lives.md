# Databases and the web: where the schema lives

Every file format in this unit is a container. Neither of the two sources in this lesson is a container at all: a database is a *server* that holds the schema, the types and the indexes, and the web is a *protocol* that hands you JSON you must shape yourself. Both change the question from "how do I parse this file" to "what subset do I ask for".

The book's opening is about cost:

> "Getting access to data is frequently the first step in the data analysis process." (PDA p. 201)

And the Cookbook is blunt about why SQL is worth the setup:

> "SQLAlchemy supports all major databases, like MySQL, PostgreSQL, MS SQL Server, etc., but setting up and properly configuring those databases is an effort in its own right, which cannot be covered within the scope of this book. To make things as simple as possible, we will focus on using SQLite as our database, as it requires no setup and can operate entirely within memory on" (PCB p. 99)

That is exactly what this lesson does too: SQLite from the standard library, plus SQLAlchemy for the pandas side.

## The driver gives you tuples, not a table

The book builds a table the long way first, so you can see what pandas is actually hiding. Its `sqlite3` recipe creates, populates and queries a table by hand:

```console
$ python3 -c "
import sqlite3, pandas as pd
con = sqlite3.connect('mydata.sqlite')
con.execute('DROP TABLE IF EXISTS test')
con.execute('CREATE TABLE test (a VARCHAR(20), b VARCHAR(20), c REAL NOT NULL, d INTEGER NOT NULL)')
con.executemany('INSERT INTO test VALUES(?, ?, ?, ?)',
                [('Atlanta','Georgia',1.25,6), ('Tallahassee','Florida',2.6,3), ('Sacramento','California',1.7,5)])
con.commit()
cur = con.execute('SELECT * FROM test')
print(cur.fetchall())
print(cur.description)
"
[('Atlanta', 'Georgia', 1.25, 6), ('Tallahassee', 'Florida', 2.6, 3), ('Sacramento', 'California', 1.7, 5)]
(('a', None, None, None, None, None, None), ('b', None, None, None, None, None, None), ('c', None, None, None, None, None, None), ('d', None, None, None, None, None, None))
```

> "Most Python SQL drivers return a list of tuples when selecting data from a table" (PDA p. 200)

> "You can pass the list of tuples to the DataFrame constructor, but you also need the column names, contained in the cursor's description attribute." (PDA p. 200)

So the manual route is always the same three steps — execute, `fetchall`, read names out of `cursor.description` — and the book notes that "for SQLite3, the cursor description only provides column names (the other fields, which are part of Python's Database API specification, are None), but for some other database drivers, more column information is provided" (PDA p. 200). You can see that in the output: every entry is a 7-tuple with a name and six `None`s.

```console
$ python3 -c "
import sqlite3, pandas as pd
con = sqlite3.connect('mydata.sqlite')
cur = con.execute('SELECT * FROM test')
print(pd.DataFrame(cur.fetchall(), columns=[x[0] for x in cur.description]).to_dict('records')[:1])
"
[{'a': 'Atlanta', 'b': 'Georgia', 'c': 1.25, 'd': 6}]
```

Five lines of ceremony, repeated on every query. That is the pain `read_sql` removes.

## `read_sql` with a real engine

> "The SQLAlchemy project is a popular Python SQL toolkit that abstracts away many of the common differences between SQL databases. pandas has a read_sql function that enables you to read data easily from a general SQLAlchemy connection." (PDA p. 201)

```console
$ python3 -c "
import pandas as pd, sqlalchemy as sa
db = sa.create_engine('sqlite:///mydata.sqlite')
print(pd.read_sql('SELECT * FROM test', db).to_dict('records'))
print(pd.read_sql('SELECT * FROM test', db).dtypes.to_dict())
"
[{'a': 'Atlanta', 'b': 'Georgia', 'c': 1.25, 'd': 6}, {'a': 'Tallahassee', 'b': 'Florida', 'c': 2.6, 'd': 3}, {'a': 'Sacramento', 'b': 'California', 'c': 1.7, 'd': 5}]
{'a': <StringDtype(na_value=nan)>, 'b': <StringDtype(na_value=nan)>, 'c': dtype('float64'), 'd': dtype('int64')}
```

Two things to notice. First, **the types came from the schema**: `c REAL` → `float64`, `d INTEGER` → `int64`, `a VARCHAR` → the Arrow string dtype. There was no inference; SQLite told pandas what the columns are. That is lesson 17's advantage of typed formats, now enforced by a server. Second, `NOT NULL` in the schema is the only reason the `int` column did not become `float64` through a missing value — the lesson 11 upcast cannot happen here, because the database would reject the row.

### Parameters, not f-strings

```console
$ python3 -c "
import pandas as pd, sqlalchemy as sa
db = sa.create_engine('sqlite:///mydata.sqlite')
print(pd.read_sql(sa.text('SELECT * FROM test WHERE d > :n'), db, params={'n': 3}).to_dict('records'))
"
[{'a': 'Atlanta', 'b': 'Georgia', 'c': 1.25, 'd': 6}, {'a': 'Sacramento', 'b': 'California', 'c': 1.7, 'd': 5}]
```

Bound parameters are the difference between a query and a **SQL injection**: `f"SELECT * FROM test WHERE d > {n}"` works fine until `n` is a string built from user input. `sqlalchemy.text(...)` plus `params=` (or a list of tuples with `%s`/`?` placeholders on a raw driver) is the only acceptable spelling.

## Writing a DataFrame into a table

```console
$ python3 -c "
import pandas as pd, sqlite3
df = pd.DataFrame([['dog', 4], ['cat', 4], ['human', 2]], columns=['animal', 'num_legs'])
con = sqlite3.connect('zoo.db')
df.to_sql('animals', con, index=False)
print(pd.read_sql('SELECT * FROM animals', con).to_dict('records'))
try:
    df.to_sql('animals', con, index=False)
except ValueError as e:
    print('second write:', type(e).__name__, str(e))
"
[{'animal': 'dog', 'num_legs': 4}, {'animal': 'cat', 'num_legs': 4}, {'animal': 'human', 'num_legs': 2}]
second write: ValueError Table 'animals' already exists.
```

> "When a table already exists in a database, trying to write to the same table again will raise an error. You can pass if_exists="replace" to override this behavior and replace the table" (PCB p. 100)

`if_exists` has three values and they mean what they say:

| `if_exists=` | Effect | Use when |
| --- | --- | --- |
| `"fail"` (default) | raise if the table exists | you want to be told |
| `"replace"` | drop the table, then write | rebuilding a derived table |
| `"append"` | insert rows into the existing table | accumulating history |

```console
$ python3 -c "
import pandas as pd, sqlite3
df = pd.DataFrame([['dog', 4], ['cat', 4], ['human', 2]], columns=['animal', 'num_legs'])
con = sqlite3.connect('zoo.db')
df.to_sql('animals', con, index=False, if_exists='replace')
print(pd.read_sql('SELECT animal, num_legs FROM animals WHERE num_legs = 4', con).to_dict('records'))
"
[{'animal': 'dog', 'num_legs': 4}, {'animal': 'cat', 'num_legs': 4}]
```

`"replace"` **drops the table**, which means it also drops the indexes, the constraints and anything else someone attached to it. `"append"` is the safe incremental choice, but it needs the column types to agree — appending a `float64` column to an `INTEGER` column will either coerce or fail depending on the driver.

Two more `to_sql` arguments worth knowing: `index=False` (because the RangeIndex is not data, and writing it creates a column you must then drop) and `chunksize=` (for large frames, which otherwise build one enormous multi-row INSERT).

## When the schema fights you

A database can reject what a DataFrame accepts, and that is a feature:

- **Type coercion.** SQLite is dynamically typed and will happily store `'abc'` in an `INTEGER` column; PostgreSQL will not. Porting a pipeline from SQLite to Postgres is where dtype bugs surface.
- **`NOT NULL`** turns lesson 12's missing data into an insert error, at write time, instead of a `NaN` you discover three steps later.
- **`UNIQUE`** turns a `duplicated()` bug into an integrity error.
- **Column names** are identifiers: spaces, capitals and reserved words need quoting, and pandas will not do it for you.
- **Time zones** are not a SQLite concept; a `DATETIME` column is text or a number and you are back to lesson 14's parsing on read.

That is the trade the whole unit has been building toward: files are permissive and silently wrong, databases are strict and loudly right.

## The web, honestly

The book's web example uses GitHub's issues API, and its advice about failure is still the best line in the section:

> "It's a good practice to always call raise_for_status after using requests.get to check for HTTP errors." (PDA p. 198)

> "Since the results retrieved are based on real-time data, what you see when you run this code will almost definitely be different." (PDA p. 198)

**Honest omission:** `requests` is not installed in this sandbox, and `pip install` needs `--break-system-packages` (lesson 3's note). So the transcript below uses the standard library's `urllib.request` instead. The pattern is identical — fetch, parse JSON, pick fields — and the same reproducibility warning applies.

```console
$ python3 -c "
import urllib.request, json, pandas as pd
with urllib.request.urlopen('https://api.github.com/repos/pandas-dev/pandas/issues?per_page=3', timeout=15) as r:
    data = json.load(r)
issues = pd.DataFrame(data, columns=['number', 'title', 'state'])
print(issues.to_string())
"
   number                                                                                                                                title state
0   73405  BUG: ArrowKeyError \"A type extension with name pandas.period already defined\" on repeated to_parquet with pytest's pytester fixture  open
1   73404                                                                                PERF: Avoid quadratic `list.pop` calls in `read_html`  open
2   73403                                                                                       ENH: allow passing a list of functions to pipe  open
```

The book's version of this step is `pd.DataFrame(data, columns=["number", "title", "labels", "state"])` (PDA p. 198) — the constructor with an explicit subset, exactly as in lesson 16. Its `labels` column then arrives as **lists of dictionaries**, and the book's printout shows cells like `[{'id': 106935113, 'node_id': 'MDU6…'}]` (PDA p. 199). That is the nested-JSON problem again: a live API's rows are trees, and you either flatten them (`json_normalize`), explode them, or ignore them.

Three rules for API data, learned from the book's own warning:

1. **Save the payload first.** Write the raw JSON to disk, then build the analysis on the file. Otherwise "what you see when you run this code will almost definitely be different" — and your report becomes unreproducible.
2. **Check the status, then the shape.** `raise_for_status()` catches 4xx/5xx; a length check catches the 200 with an error body that some APIs return.
3. **Expect pagination.** Three items because of `per_page=3`; a real pull is a loop with `page=` or a `Link` header, plus rate limits (60 requests per hour unauthenticated on GitHub).

## What a database gives you that a file cannot

| Property | Parquet (lesson 17) | SQLite/Postgres |
| --- | --- | --- |
| Types | in metadata | in the schema, enforced |
| Constraints | none | `NOT NULL`, `UNIQUE`, `FOREIGN KEY` |
| Query | column pruning + filters | full SQL, joins, aggregates, indexes |
| Concurrent writers | no | yes (with locking/transactions) |
| Transactions | no | yes |
| Partial update | rewrite the file | `UPDATE` one row |
| Fits in git | sort of | no (binary, and it changes on every write) |

"Query support" in the Parquet list means column pruning and predicate pushdown; it does not mean joins, and it does not mean you can change one cell. The moment your workflow needs "update this row" or "two people write at once", you need a database, and no file format will substitute.

## Limits and failure modes

- **`read_sql` needs a connection object**, not a path; SQLAlchemy's `create_engine` is the portable way to make one.
- **`to_sql` writes the index by default** — `index=False`, always.
- **`if_exists="replace"` drops the table and its indexes**, not just the rows.
- **SQLite's dynamic typing accepts almost anything**, so a pipeline that is type-safe on SQLite can fail on Postgres.
- **String interpolation in SQL is an injection hole**; use `params=`/`text()`.
- **Live API data is not reproducible**; save the payload before analysing it.
- **`requests` is not installed here**; the transcript uses `urllib.request` (documented above).
- **ADBC is not installed**, so the Cookbook's faster Arrow-native path (PCB p. 101) is described, not executed.
- **`duckdb` is not installed**, so no DataFrame-to-SQL-in-process demo.
- **No pagination, retries, auth headers or rate-limit handling** were exercised against a real API; this is a three-item demonstration, not a scraper.
- **Concurrency and transactions are described, not demonstrated.** One process, autocommit, no `BEGIN`/`COMMIT` beyond the explicit commit above.

## Connections

- **Lesson 4**'s reasoning about processes and files matches the connection/commit model here.
- **Lesson 11**'s dtypes are supplied by the schema instead of inferred.
- **Lesson 12**'s `NOT NULL` is a missing-value policy enforced at write time.
- **Lesson 14**'s timestamps are just text in SQLite and must be parsed on read.
- **Lesson 15**'s `usecols` becomes a `SELECT` column list.
- **Lesson 16**'s `json_normalize` is how the API's nested rows become columns.
- **Lesson 17**'s Parquet is the file-format alternative for read-heavy, write-once data.
- **Lesson 21** covers `explode` for API list columns.
- **Lesson 35** covers querying with SQL from pandas at analysis scale.

## Check yourself

1. What does a DB-API cursor give you, and what does `cursor.description` add?
2. Why does `read_sql` produce a `int64` column where `read_csv` would give `float64`?
3. What are the three `if_exists` values and what does each do?
4. Why is `index=False` necessary on `to_sql`?
5. What is the security argument for `params=` over f-strings?
6. What does `"replace"` destroy besides the rows?
7. Why must you save an API payload before analysing it?
8. Name three things a database has that Parquet does not.
9. Why can a pipeline that works on SQLite fail on PostgreSQL?

### Answers

1. A list of tuples (one per row); `description` adds the column names, from which you can build the DataFrame.
2. The schema declares `INTEGER NOT NULL`, so no missing values can upcast the column; inference never happens.
3. `"fail"` (raise if present), `"replace"` (drop and recreate), `"append"` (insert into the existing table).
4. Otherwise the RangeIndex is written as a data column, which you must then drop or accidentally analyse.
5. Bound parameters are escaped by the driver, so user input cannot become SQL; f-strings interpolate raw text into the statement.
6. The table's indexes, constraints, triggers and any dependent views — it is a drop, not a truncate.
7. Because live APIs return different data each call; without a saved copy the analysis cannot be reproduced or debugged.
8. Constraints, transactions/partial updates, and concurrent writers (also indexes and joins in the query engine).
9. SQLite's dynamic typing accepts values that a strict engine rejects, so type bugs stay hidden until you port.

## Exercises

1. Create a SQLite table with `CREATE TABLE`, insert three rows with `executemany`, and build a DataFrame from `fetchall()` plus `description`.
2. Do the same query with `read_sql` and an engine, and compare the two approaches' line counts.
3. Run a parameterised query with `sqlalchemy.text(...)` and `params=`.
4. Write a DataFrame with `to_sql`, try to write it again, then use `if_exists="append"` and `"replace"` and report the row counts.
5. Create a table with a `NOT NULL` column and try to insert a `None`; paste the error.
6. Fetch three items from the GitHub issues API with `urllib`, save the JSON to disk, and rebuild the DataFrame from the file.
7. Explain what `labels` would contain if you had included it, and how you would flatten it.
8. Write the table above comparing Parquet and a database, from memory.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Data access is step one | PDA p. 201 | "Getting access to data is frequently the first step in the data analysis process." |
| SQLAlchemy abstracts drivers | PDA p. 201 | "The SQLAlchemy project is a popular Python SQL toolkit that abstracts away many of the common differences between SQL databases." |
| read_sql | PDA p. 201 | "pandas has a read_sql function that enables you to read data easily from a general SQLAlchemy connection." |
| Engine example | PDA p. 201 | "db = sqla.create_engine("sqlite:///mydata.sqlite")" |
| Drivers return tuples | PDA p. 200 | "Most Python SQL drivers return a list of tuples when selecting data from a table" |
| Description attribute | PDA p. 200 | "You can pass the list of tuples to the DataFrame constructor, but you also need the column names, contained in the cursor’s description attribute." |
| SQLite description is thin | PDA p. 200 | "Note that for SQLite3, the cursor description only provides column names (the other fields, which are part of Python’s Database API specification, are None), but for some other database drivers, more column information is provided" |
| if_exists | PCB p. 100 | "When a table already exists in a database, trying to write to the same table again will raise an error. You can pass if_exists="replace" to override this behavior and replace the table" |
| SQLite needs no setup | PCB p. 99 | "we will focus on using SQLite as our database, as it requires no setup and can operate entirely within memory on" |
| raise_for_status | PDA p. 198 | "It’s a good practice to always call raise_for_status after using requests.get to check for HTTP errors." |
| Live data differs | PDA p. 198 | "Since the results retrieved are based on real-time data, what you see when you run this code will almost definitely be different." |
| Selecting fields | PDA p. 198 | "We can pass data directly to pandas.DataFrame and extract fields of interest" |
| Nested labels | PDA p. 199 | "labels \\ 0 [] 1 [{'id': 106935113, 'node_id': 'MDU6TGFiZWwxMDY5MzUxMTM=', 'url': 'https..." |
| ADBC path | PCB p. 101 | "This new technology is called Arrow Database Connectivity, or ADBC for short." |
