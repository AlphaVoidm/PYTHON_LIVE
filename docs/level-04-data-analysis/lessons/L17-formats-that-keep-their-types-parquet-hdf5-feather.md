# Formats that keep their types: Parquet, HDF5, Feather

Lessons 15 and 16 ended the same way: the file had no types, pandas inferred them, and you spent effort putting back what the format threw away. This lesson is the other half — formats that store the dtypes, so what you write is what you read.

The Cookbook names its favourite immediately:

> "As far as a generic storage format for a pd.DataFrame goes, Apache Parquet is the best option. Apache Parquet allows: • Metadata storage – this allows the format to track data types, among other features • Partitioning – not everything needs to be in one file • Query support – Parquet files can be queried on disk, so you don't have to bring all data into memory • Parallelization – reading data can be parallelized for higher throughput • Compactness – data" (PCB p. 104)

Five properties, and each one corresponds to a problem you have already met:

| Property | The problem it solves |
| --- | --- |
| Metadata / types | lesson 15's re-inference and lesson 16's `Unnamed: 0` |
| Partitioning | reading 40 GB when you need one month |
| Query on disk | loading a file larger than memory |
| Parallel reads | single-threaded parsing of a big CSV |
| Compactness | CSV's 626 KB for 10,000 rows |

The reason is stated plainly:

> "Unlike a format like CSV, which only stores data, the Apache Parquet format stores both data and metadata. Within the metadata, Apache Parquet is able to keep track of the data types in use, so whatever data type you write should be exactly what you get back." (PCB p. 105)

## The round trip that survives

That claim is testable, so here is the test with the four dtypes that CSV reliably destroys — a categorical, a datetime, an Arrow string and a nullable integer:

```console
$ python3 -c "
import pandas as pd, os
df = pd.read_csv('ex6.csv')
df['key'] = df['key'].astype('category')
df['when'] = pd.date_range('2020-01-01', periods=len(df), freq='h')
df['label'] = pd.Series(['a'] * len(df), dtype='string')
df['n'] = pd.array([1] * len(df), dtype='Int64')
print('before:', {k: str(v) for k, v in df.dtypes.items()})
df.to_parquet('d.parquet', index=False)
back = pd.read_parquet('d.parquet')
print('after :', {k: str(v) for k, v in back.dtypes.items()})
print('sizes csv/parquet:', os.path.getsize('ex6.csv'), os.path.getsize('d.parquet'))
"
before: {'one': 'float64', 'two': 'float64', 'three': 'float64', 'four': 'float64', 'key': 'category', 'when': 'datetime64[us]', 'label': 'string', 'n': 'Int64'}
after : {'one': 'float64', 'two': 'float64', 'three': 'float64', 'four': 'float64', 'key': 'category', 'when': 'datetime64[us]', 'label': 'string', 'n': 'Int64'}
sizes csv/parquet: 626863 138625
```

Every dtype survived, including the two that CSV cannot represent at all (`category`'s mapping, `Int64`'s nullability), and the file is **4.5× smaller** than the CSV. Compare with compressing the CSV:

```console
$ python3 -c "
import pandas as pd, os
df = pd.read_csv('ex6.csv')
df.to_csv('d.csv.gz', index=False, compression='gzip')
print('csv.gz:', os.path.getsize('d.csv.gz'))
"
csv.gz: 336649
```

gzip gets the CSV to 337 KB; Parquet is 139 KB, and it still has to be decompressed *and parsed and re-inferred* on the way in. Compressing a bad format does not make it a good format.

**Divergence:** the `category` came back with its categories as `str` and a `categories_dtype=str` field — pandas 3's vocabulary. Parquet stores the category codes and the category list, but *ordering* has to be recorded separately; an ordered categorical is worth checking explicitly after a round trip (lesson 13).

## Partitioning

"not everything needs to be in one file" is the property that changes how you work with data you cannot load:

```console
$ python3 -c "
import pandas as pd, os
big = pd.DataFrame({'year': [2022, 2022, 2023, 2023], 'quarter': ['Q1', 'Q2', 'Q1', 'Q2'],
                    'region': ['America', 'Europe', 'America', 'Europe'], 'sales': [1, 2, 4, 8]})
big.to_parquet('partitions/', partition_cols=['year', 'quarter'], index=False)
print(sorted(os.listdir('partitions')))
print(pd.read_parquet('partitions/').to_string())
print(pd.read_parquet('partitions/', filters=[('year', '==', 2023)]).to_string())
"
['year=2022', 'year=2023']
   region  sales  year quarter
0  America      1  2022      Q1
1   Europe      2  2022      Q2
2  America      4  2023      Q1
3   Europe      8  2023      Q2
   region  sales  year quarter
0  America      4  2023      Q1
1   Europe      8  2023      Q2
```

`partition_cols` writes a **hive-style directory tree** (`year=2022/quarter=Q1/...`), and the partition values are not stored in the files — they are in the path and are re-attached on read. Then `filters=` skips directories entirely: the second read never touches `year=2022`. That is the "query support – Parquet files can be queried on disk" line doing real work.

The Cookbook's example shows the same idea on its tiny dataset: reading `"data/partitions/"` yields the frame back with `year` and `quarter` restored as columns (PCB p. 107). Two practical rules:

- **Partition on the columns you filter by**, and keep the number of distinct values modest (thousands of directories is fine; millions is not).
- **Always pass `index=False`** when writing a partitioned dataset; a RangeIndex per file is meaningless once concatenated.

## HDF5: the local, hierarchical alternative

> "HDF5 is a respected file format intended for storing large quantities of scientific array data. … The "HDF" in HDF5 stands for hierarchical data format. Each HDF5 file can store multiple datasets and supporting metadata." (PDA p. 195)

An HDF5 file is a filesystem of arrays, and pandas exposes it as a dict:

```console
$ python3 -c "
import pandas as pd, numpy as np, os
frame = pd.DataFrame({'a': np.random.standard_normal(100)})
store = pd.HDFStore('mydata.h5')
store['obj1'] = frame
store['obj1_col'] = frame['a']
print('keys:', store.keys())
store.put('obj2', frame, format='table')
print('where:', len(store.select('obj2', where=['index >= 10 and index <= 15'])))
store.close()
print('size:', os.path.getsize('mydata.h5'))
"
keys: ['/obj1', '/obj1_col']
where: 6
size: 175966
```

"HDFStore supports two storage schemas, "fixed" and "table" (the default is "fixed"). The latter is generally slower, but it supports query operations using a special syntax" (PDA p. 196). That is the whole design decision:

- **`format="fixed"`** — write once, read whole. Fastest, no queries, no appends.
- **`format="table"`** — slower, but supports `where=` queries and `append=True`.

The shortcut form is `read_hdf`, and here pandas 3 breaks the book's syntax:

```console
$ python3 -c "
import pandas as pd, numpy as np
frame = pd.DataFrame({'a': np.random.standard_normal(100)})
try:
    frame.to_hdf('mydata.h5', 'obj3', format='table')
except TypeError as e:
    print('TypeError:', str(e)[:95])
frame.to_hdf('mydata.h5', key='obj3', format='table')
print('read_hdf where:', pd.read_hdf('mydata.h5', key='obj3', where=['index < 5']).shape)
"
TypeError: NDFrame.to_hdf() takes 2 positional arguments but 3 positional arguments (and 1 keyword-only ar
read_hdf where: (5, 1)
```

The book writes `frame.to_hdf("examples/mydata.h5", "obj3", format="table")` (PDA p. 197) — path and key positionally. In pandas 3 the key is keyword-only, so **`key="obj3"`**. The same applies to `read_hdf(path, key=...)`, where the book passes it positionally and it still works.

The warning noise is part of the experience. Writing to an HDF5 store in this sandbox emits:

```
Pandas4Warning: The default value of 'track_times' in HDFStore.put will change from True to False
PickleSecurityWarning: serializing objects with pickle creates data that requires unpickling to read;
only unpickle data from trusted sources
```

The second one is not incidental: PyTables stores pandas metadata (the dtype of each block) as pickled attributes. HDF5 is a binary container that is *partly* a pickle, which means an HDF5 file from an untrusted source inherits lesson 16's pickle warning.

The book is careful about what HDF5 is not:

> "If you work with large quantities of data locally, I would encourage you to explore PyTables and h5py to see how they can suit your needs. Since many data analysis problems are I/O-bound (rather than CPU-bound), using a tool like HDF5 can massively accelerate your applications. HDF5 is not a database." (PDA p. 197)

### HDF5's honest limits

- **Concurrent writers corrupt files.** HDF5 has no multi-writer story (unless built with MPI); two processes writing the same file is data loss.
- **Not cloud-friendly.** It needs random access over a real file handle, so streaming from S3 is painful — which is exactly the gap Parquet fills.
- **The pandas metadata is pickled**, so version pinning and the security warning both apply.
- **`append=True` only works on `format="table"`**, and the schema must match.
- **`where=` is not SQL.** It supports comparisons on the index and on data columns with a restricted syntax; PyTables has a `where`/`expr` string parser per column type.

## Feather and Arrow

`to_feather` writes the Arrow IPC format — same columnar layout as Parquet, no compression by default, and designed for **speed within a machine** rather than for sharing:

```console
$ python3 -c "
import pandas as pd
df = pd.DataFrame({'x': [1, 2], 'y': ['a', 'b']})
df.to_feather('d.feather')
print(pd.read_feather('d.feather').to_dict('list'))
"
{'x': [1, 2], 'y': ['a', 'b']}
```

Same type fidelity as Parquet, faster still, but no partitioning and no on-disk filtering. Use it for intermediate artefacts inside one analysis (or between processes), and Parquet for anything that leaves the machine.

The practical hierarchy for a level-04 project:

| Need | Format |
| --- | --- |
| Sharing with a human / another tool | CSV (lesson 15) |
| Large, typed, filtered, on disk or in S3 | **Parquet** |
| Local typed store, queried by range | HDF5 `format="table"` |
| Temporary intermediate in one process | Feather, or just pickle |
| Archival of exact Python objects | pickle (trusted only) |

## The measurement that decides it

The numbers from the probes, all on the book's 10,000-row `ex6.csv` with four extra typed columns:

| Format | Size | Types preserved | Query on disk |
| --- | --- | --- | --- |
| CSV | 626,863 B | no | no |
| CSV + gzip | 336,649 B | no | no |
| Parquet | 138,625 B | **yes** | **yes** |

Tabular formats are columnar: reading two columns of a fifty-column Parquet file reads two columns. A CSV must be parsed end to end. That asymmetry is why "just use CSV" stops being acceptable somewhere around a few hundred megabytes, and why every serious warehouse speaks Parquet.

## Limits and failure modes

- **Parquet needs `pyarrow`** (or `fastparquet`); neither is part of pandas. This sandbox has `pyarrow` 27.0.0.
- **Parquet is immutable.** You do not append to a file; you write a new one or a new partition.
- **Partition directories multiply.** Partition on low-cardinality, filterable columns only.
- **`index=False` is mandatory for partitioned writes**, and advisable everywhere else.
- **Categorical ordering may not survive** a Parquet round trip; re-apply `as_ordered()` if you rely on it.
- **`to_hdf`'s key is keyword-only now** — the book's positional example raises `TypeError`.
- **HDF5 has one writer at a time**, and an interrupted write can leave a file that will not open.
- **`format="fixed"` cannot be queried or appended**; `format="table"` is the one you can slice.
- **HDF5 stores pandas metadata as pickles**, so it carries pickle's security and version problems.
- **Feather has no partitioning and no predicate pushdown**; it is a fast local format, not a distribution format.
- **None of these formats is a database.** HDF5's own book says so, and Parquet has no transactions, no concurrency control and no indexes beyond zone maps.

## Connections

- **Lesson 11**'s dtypes are what these formats preserve and CSV destroys.
- **Lesson 12**'s nullable types are why `Int64` needs Parquet: CSV turns `NA` into an empty field and back into `float64`.
- **Lesson 13**'s categoricals survive as codes plus a dictionary.
- **Lesson 14**'s timestamps survive with their unit; time zones survive if the zones are recorded (lesson 27).
- **Lesson 15**'s `chunksize` is the CSV workaround that Parquet's partitioning replaces.
- **Lesson 16**'s pickle warning applies to HDF5's metadata too.
- **Lesson 18** pushes the comparison further: a database keeps the schema, the indexes and the concurrency that no file format has.
- **Lesson 34** measures the memory and speed consequences.

## Check yourself

1. Which two things does Parquet store that CSV does not?
2. Why does the same frame write 4.5× smaller as Parquet than as CSV, and why is gzip-CSV still worse?
3. What does `partition_cols=` produce on disk, and what makes reads faster?
4. What does `filters=` do that a `df[df.year == 2023]` after loading cannot?
5. What is the difference between HDF5's `"fixed"` and `"table"` formats?
6. Why does the book's `to_hdf(path, "obj3")` fail now?
7. Why does writing an HDF5 file print a pickle warning?
8. When would you choose Feather over Parquet?
9. What is the one thing all four formats lack compared with a database?

### Answers

1. The data types (metadata) and the layout that allows selective reads; CSV stores only text.
2. Parquet is columnar and compressed per column, with dictionary encoding for repeated values; gzip-CSV still has to be fully decompressed and re-parsed, and still loses the types.
3. A hive-style directory tree (`year=2022/quarter=Q1/`); reads skip directories that fail the filter and never touch their files.
4. It pushes the filter into the read, so the excluded partitions are never opened or decompressed at all.
5. `"fixed"` is fast, write-once, read-whole; `"table"` supports `where=` queries and appends at a performance cost.
6. In pandas 3 the `key` argument is keyword-only, so it must be `key="obj3"`.
7. PyTables stores pandas metadata (block dtypes) as pickled attributes.
8. For fast local intermediates inside one machine or process, when you do not need partitioning or filtering.
9. Transactions and concurrent writers — all of these are files, not databases.

## Exercises

1. Write a frame with a categorical, a datetime, an `Int64` and a `string` column to CSV and to Parquet; read both back and diff the dtypes.
2. Compare the file sizes of the same frame as CSV, gzipped CSV, Parquet and Feather.
3. Write a partitioned Parquet dataset with two partition columns; list the directory tree and read one partition with `filters=`.
4. Write the same frame to HDF5 with `format="fixed"` and `format="table"`; try `where=` on both and report the errors.
5. Reproduce the `to_hdf` `TypeError` and fix it.
6. Round-trip an ordered categorical through Parquet and check whether it is still ordered.
7. Write a Feather file and read it back; note which dtype information survives.
8. Time `read_csv` and `read_parquet` on the same data and report both.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Parquet is the best generic format | PCB p. 104 | "As far as a generic storage format for a pd.DataFrame goes, Apache Parquet is the best option." |
| Parquet's five properties | PCB p. 104 | "Apache Parquet allows:" |
| Parquet's advantages listed | PCB p. 104 | "Metadata storage – this allows the format to track data types, among other features" |
| Types survive | PCB p. 105 | "Unlike a format like CSV, which only stores data, the Apache Parquet format stores both data and metadata." |
| Round trip is exact | PCB p. 105 | "Within the metadata, Apache Parquet is able to keep track of the data types in use, so whatever data type you write should be exactly what you get back." |
| Reading a partitioned dataset | PCB p. 107 | "pd.read_parquet("data/partitions/")" |
| What HDF5 is | PDA p. 195 | "HDF5 is a respected file format intended for storing large quantities of scientific array data." |
| Hierarchical | PDA p. 195 | "The “HDF” in HDF5 stands for hierarchical data format. Each HDF5 file can store multiple datasets and supporting metadata." |
| Two schemas | PDA p. 196 | "HDFStore supports two storage schemas, "fixed" and "table" (the default is "fixed"). The latter is generally slower, but it supports query operations using a special syntax" |
| to_hdf shortcut | PDA p. 197 | "In [122]: frame.to_hdf("examples/mydata.h5", "obj3", format="table")" |
| read_hdf with where | PDA p. 197 | "In [123]: pd.read_hdf("examples/mydata.h5", "obj3", where=["index < 5"])" |
| Not a database | PDA p. 197 | "HDF5 is not a database." |
| I/O-bound argument | PDA p. 197 | "Since many data analysis problems are I/O-bound (rather than CPU-bound), using a tool like HDF5 can massively accelerate your applications." |
| Parquet for remote storage | PDA p. 197 | "If you are processing data that is stored on remote servers, like Amazon S3 or HDFS, using a different binary format designed for distributed storage like Apache Parquet may be more suitable." |
