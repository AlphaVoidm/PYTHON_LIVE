# String manipulation with `.str`

Text columns are where data analysis actually happens — names, addresses, product descriptions, log lines, emails — and they are also where the tidy assumption "one value, one type" breaks down, because a single cell contains a whole little document that must be split, matched or normalised.

The book's opening paragraph names both the tools and the hard part:

> "Python has long been a popular raw data manipulation language in part due to its ease of use for string and text processing. Most text operations are made simple with the string object's built-in methods. For more complex pattern matching and text manipulations, regular expressions may be needed. pandas adds to the mix by enabling you to apply string and regular expressions concisely on whole arrays of data, additionally handling the annoyance of missing data." (PDA p. 227)

"Additionally handling the annoyance of missing data" is the sentence this lesson is built around, because in pandas 3 that handling changed.

## The scalar layer first

Everything in `.str` is a vectorised wrapper around Python's string methods, so the scalar versions must be automatic. The book runs through `split`, `join`, `in`, `index`, `find`, `count` and `replace` on one string:

```console
$ python3 -c "
val = 'a,b,  guido'
print(val.split(','))
print('::'.join(['a', 'b', 'guido']))
print('guido' in val, val.index(','), val.find(':'))
print(val.count(','), '|', val.replace(',', '::'), '|', val.replace(',', ''))
"
['a', 'b', '  guido']
a::b::guido
True 1 -1
2 | a::b::  guido | ab  guido
```

Two habits to take from that output:

- **`split` does not strip.** `'  guido'` keeps its spaces; `.strip()` is a separate step, and forgetting it is how `"google.com "` becomes a different string from `"google.com"`.
- **`index` raises, `find` returns `-1`.** "Note that the difference between find and index is that index raises an exception if the string isn’t found (versus returning –1)" (PDA p. 228). In pandas the vectorised `.str.find` follows `find` (no exception), which is why it is the safe one.

The full list of built-ins is the book's Table 7-4 (PDA p. 229): `count`, `endswith`, `startswith`, `join`, `index`, `find`, `rfind`, `replace`, `strip`, `lower`, `upper`, `title`, `split`, `zfill`, and friends. Every one of them exists on `.str` with the same name.

## Regular expressions, at the scalar layer

> "The regex describing one or more whitespace characters is \s+" (PDA p. 230)

```console
$ python3 -c "
import re
text = 'foo bar\t baz \tqux'
print(re.split(r'\s+', text))
print(re.compile(r'\s+').findall(text))
"
['foo', 'bar', 'baz', 'qux']
[' ', '\t ', ' \t']
```

`re.split` cleans and `re.findall` reports what it removed — the same pattern, two different questions. The three access patterns the book lists (Table 7-5, PDA p. 232) are worth pinning down:

| Function | Returns | Miss |
| --- | --- | --- |
| `re.findall(pat, text)` | list of strings (or tuples with groups) | `[]` |
| `re.finditer(pat, text)` | iterator of match objects (with `.start()`, `.end()`, `.group()`) | empty |
| `re.search(pat, text)` | first match object **anywhere** | `None` |
| `re.match(pat, text)` | match object **at the start** | `None` |
| `re.fullmatch(pat, text)` | match object only if the **whole** string matches | `None` |
| `re.sub(pat, repl, text)` | new string | input unchanged |

> "regex.match returns None, as it will match only if the pattern occurs at the start of the string" (PDA p. 231)

That distinction (`match` anchors at the start, `search` does not) is the single most common regex bug in data cleaning.

Groups make `sub` and `findall` far more useful:

```console
$ python3 -c "
import re
emails = 'Dave dave@google.com\nSteve steve@gmail.com'
pat = r'([A-Z0-9._%+-]+)@([A-Z0-9.-]+)\.([A-Z]{2,4})'
print(re.findall(pat, emails, flags=re.IGNORECASE))
print(re.sub(r'([A-Z0-9._%+-]+)@([A-Z0-9.-]+)\.([A-Z]{2,4})', r'Username: \1, Domain: \2, Suffix: \3', emails, flags=re.IGNORECASE).splitlines()[0])
"
[('dave', 'google', 'com'), ('steve', 'gmail', 'com')]
Dave Username: dave, Domain: google, Suffix: com
```

"sub also has access to groups in each match using special symbols like \1 and \2" (PDA p. 232) — which is how column values get reconstructed from a pattern instead of being thrown away.

## The `.str` accessor and missing data

> "String and regular expression methods can be applied (passing a lambda or other function) to each value using data.map, but it will fail on the NA (null) values. To cope with this, Series has array-oriented methods for string operations that skip over and propagate NA values. These are accessed through Series's str attribute" (PDA p. 233)

The `map` failure is real and worth reproducing, because the error message points nowhere useful:

```console
$ python3 -c "
import pandas as pd
data = pd.Series(['dave@google.com', 'steve@gmail.com', None])
try:
    data.map(lambda x: 'gmail' in x)
except TypeError as e:
    print('TypeError:', e)
"
TypeError: argument of type 'float' is not iterable
```

`nan` is a float, and `in` does not work on floats. `.str` exists precisely so that you do not have to write the `if pd.isna(x)` guard yourself.

### The divergence that matters: `False` is not "missing"

The book's pandas returned an `object` series with `NaN` for the missing row:

```
Dave      False
Steve      True
Rob        True
Wes         NaN
dtype: object
```

In pandas 3 the default string dtype is `str` — the one with **`NaN` semantics** — and `str.contains` returns a *plain `bool`* series, silently turning missing values into `False`:

```console
$ python3 -c "
import pandas as pd
d = pd.Series(['dave@google.com', 'steve@gmail.com', None])
print('dtype:', d.dtype, '| na_value:', d.dtype.na_value)
print('contains:', d.str.contains('gmail').tolist(), d.str.contains('gmail').dtype)
print('na=False:', d.str.contains('gmail', na=False).tolist())
print('na=True :', d.str.contains('gmail', na=True).tolist())
"
dtype: str | na_value: nan
contains: [False, True, False] bool
na=False: [False, True, False] bool
na=True : [False, True, True] bool
```

"The result of this operation has an object dtype" (PDA p. 233) no longer holds, and the consequence is worse than a dtype change: **a missing email address is indistinguishable from a non-Gmail one** unless you pass `na=`. That is the kind of silent error that survives review because the output looks reasonable.

If you want the NA to stay visible, convert to the NA-semantics dtype first:

```console
$ python3 -c "
import pandas as pd
d = pd.Series(['dave@google.com', 'steve@gmail.com', None]).astype('string')
print('dtype:', d.dtype, '| na_value:', d.dtype.na_value)
print('contains:', d.str.contains('gmail').tolist(), d.str.contains('gmail').dtype)
"
dtype: string | na_value: <NA>
contains: [False, True, <NA>] boolean
```

So there are two string dtypes in play, and they differ in exactly the way lesson 11 warned:

| dtype | missing value | `.str.contains` returns | missing row becomes |
| --- | --- | --- | --- |
| `str` (default in pandas 3) | `nan` | `bool` | `False` |
| `string` | `<NA>` | `boolean` | `<NA>` |
| `object` (the book's) | `NaN` | `object` | `NaN` |

**The rule:** for any boolean test on text, pass `na=` explicitly, or work in the `string` dtype. Never let a `False` stand in for "we don't know".

> "pandas has extension types that provide for specialized treatment of strings, integers, and Boolean data which until recently have had some rough edges when working with missing data" (PDA p. 233)

That is the book acknowledging the same mess, from the other side.

## The `.str` toolbox

The email example is the book's running case. `str.findall` returns lists of tuples, `str.get` or indexing reaches inside, and `str.extract` turns groups into columns:

```console
$ python3 -c "
import pandas as pd, re
data = pd.Series(['dave@google.com', 'steve@gmail.com', 'wes@yahoo.com', None])
pat = r'([A-Z0-9._%+-]+)@([A-Z0-9.-]+)\.([A-Z]{2,4})'
print('findall:', data.str.findall(pat, flags=re.IGNORECASE).tolist())
print(data.str.extract(pat, flags=re.IGNORECASE).to_string())
print('slice:', data.str[:5].tolist())
print('split/get:', data.str.split('@').str.get(1).tolist())
print('len:', data.str.len().tolist())
"
findall: [[('dave', 'google', 'com')], [('steve', 'gmail', 'com')], [('wes', 'yahoo', 'com')], nan]
       0       1    2
0   dave  google  com
1  steve   gmail  com
2    wes   yahoo  com
3    NaN     NaN  NaN
slice: ['dave@', 'steve', 'wes@y', nan]
split/get: ['google.com', 'gmail.com', 'yahoo.com', nan]
len: [15.0, 15.0, 13.0, nan]
```

Note the shape of `findall`: with groups, it returns a **list of tuples per row**, so the Series holds lists — one `.explode()` away from a tidy frame (lesson 21).

> "There are a couple of ways to do vectorized element retrieval. Either use str.get or index into the str attribute" (PDA p. 234)

> "The str.extract method will return the captured groups of a regular expression as a DataFrame" (PDA p. 234)

`str.extract` is the single most useful call in the lesson: **named groups become column names**:

```console
$ python3 -c "
import pandas as pd
print(pd.Series(['2011-01-07']).str.extract(r'(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})').to_string())
"
      y   m   d
0  2011  01  07
```

And the ones you will actually use weekly:

```console
$ python3 -c "
import pandas as pd
s = pd.Series(['foo', '  bar ', 'BAZ', None], dtype='string')
print('strip/lower:', s.str.strip().str.lower().tolist())
print('len:', s.str.len().tolist())
print('startswith:', s.str.startswith('f').tolist())
print('match  :', s.str.match(r'f').tolist())
print('fullmatch:', s.str.fullmatch(r'f.*').tolist())
print('zfill:', pd.Series(['7', '42']).str.zfill(3).tolist())
print('cat:', pd.Series(['a', 'b']).str.cat(sep='-'))
print('cat others:', pd.Series(['a', 'b']).str.cat(pd.Series(['x', 'y']), sep='-').tolist())
print('count:', pd.Series(['aaa', 'ab']).str.count('a').tolist())
"
strip/lower: ['foo', 'bar', 'baz', <NA>]
len: [3, 6, 3, <NA>]
startswith: [True, False, False, <NA>]
match  : [True, False, False, <NA>]
fullmatch: [True, False, False, <NA>]
zfill: ['007', '042']
cat: a-b
cat others: ['a-x', 'b-y']
count: [3, 1]
```

A working vocabulary, in the order you reach for them:

| Need | Call |
| --- | --- |
| Normalise case/space | `.str.strip().str.lower()` |
| Test a substring | `.str.contains(pat, na=...)` |
| Test the whole value against a pattern | `.str.fullmatch(pat)` |
| Test the start | `.str.startswith(...)` / `.str.match(...)` |
| Split and keep a part | `.str.split(sep).str[i]` or `.str.get(i)` |
| Split and keep all parts | `.str.split(sep, expand=True)` |
| Pull fields out with groups | `.str.extract(pat)` |
| Replace inside values | `.str.replace(old, new, regex=...)` |
| Left-pad identifiers | `.str.zfill(width)` |
| Join one column | `.str.cat(sep=...)` |
| Join two columns | `.str.cat(other, sep=...)` |
| Membership indicators | `.str.get_dummies(sep)` (lesson 19) |

`.str` is not available on non-text columns:

```console
$ python3 -c "
import pandas as pd
try:
    pd.Series([1, 2, 3]).str.upper()
except AttributeError as e:
    print('AttributeError:', e)
"
AttributeError: Can only use .str accessor with string values, not integer
```

## `str.replace` versus `replace`

Lesson 19 flagged this; here is the full version because text cleaning is where it bites:

| Call | Replaces | Example |
| --- | --- | --- |
| `s.replace("a", "b")` | whole values equal to `"a"` | `"a"` → `"b"`, `"aa"` unchanged |
| `s.str.replace("a", "b")` | every occurrence inside every value | `"aa"` → `"bb"` |
| `s.str.replace(pat, "b", regex=True)` | regex occurrences | `r"\s+"` → single space |

**Divergence:** in pandas 3 `str.replace`'s `regex` argument defaults to `False`; the book's pandas defaulted to `True`. So `s.str.replace(".", "!")` no longer means "replace any character" — it replaces literal dots. Pass `regex=True` when you mean a pattern, and enjoy the fact that the default is no longer a silent footgun.

## A text-cleaning workflow

Putting the pieces together, the standard sequence for a messy text column is:

```python
def clean_names(s: pd.Series) -> pd.Series:
    return (
        s.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
        .str.replace(r"[^\w\s'-]", "", regex=True)
    )
```

Four steps, each reversible in the sense that you can print the frame between them. The order matters: strip before collapsing whitespace, collapse before title-casing, and strip punctuation last so that you can see what it removed.

Two more text-specific traps:

- **Unicode is not ASCII.** `"José"` and `"Jose"` are different strings; `.str.normalize("NFKD")` plus a filter for `\w` is the honest way to fold accents, and doing it silently loses information (the name is not the same name).
- **Case folding is locale-dependent** (`"I"` lowercases to `"i"` in English and `"ı"` in Turkish); `.str.lower()` uses Unicode rules, not locale rules.
- **`str.len()` returns floats when there are missing values** in the `str` dtype — visible in the transcript above: `[15.0, 15.0, 13.0, nan]`. Length is not an integer column if a value is unknown.

## Limits and failure modes

- **The default `str` dtype turns missing values into `False` for `str.contains`** unless you pass `na=` — the biggest silent bug in this lesson.
- **`astype("string")` gives NA semantics**; the two dtypes behave differently and the difference is invisible in a printout.
- **`map` with a string function fails on `nan`**, which is what `.str` is for.
- **`str.replace`'s `regex` now defaults to `False`**; the book's default was `True`.
- **`str.match` anchors at the start only**; `str.contains` matches anywhere; `str.fullmatch` requires the whole value.
- **`str.split` without `expand=True` returns lists**, and `.str[i]` on it needs a second `.str`.
- **`str.extract` returns `NaN` rows when the pattern misses**, and a *different* number of columns if your groups change.
- **Regex performance is real:** a pathological pattern over a million rows can take minutes; `regex=False` is much faster when it is literal.
- **Case and Unicode folds are not locale-aware**, and accent folding is lossy.
- **`str.len()` upcasts to float** in the presence of missing values.
- **`.str` only exists on text dtypes**; an all-numeric column read as text by mistake fails here, which is a useful diagnostic (lesson 15).

## Connections

- **Lesson 5**'s Python string methods are the scalar layer beneath `.str`.
- **Lesson 11**'s dtype system explains `str` versus `string` and the `nan`/`<NA>` split.
- **Lesson 12**'s missing-data rules are why `na=` matters.
- **Lesson 14**'s `to_datetime` takes the same regex-extracted fields.
- **Lesson 15**'s `dtype=str` is how you keep text as text at load time.
- **Lesson 19**'s `str.get_dummies` turns membership text into indicators.
- **Lesson 21**'s `explode` is the alternative to `str.split(...).str[i]` when you need every token.
- **Lesson 29** applies this to real log and address cleaning.

## Check yourself

1. What does `.str` give you that `map` with a string function does not?
2. In the default pandas-3 string dtype, what does `str.contains` return for a missing value, and why is that dangerous?
3. How do you get `<NA>` back into a boolean text test?
4. What is the difference between `str.match`, `str.fullmatch` and `str.contains`?
5. What does `str.extract` return, and what makes its columns named?
6. Why does `str.len()` sometimes return floats?
7. How does `str.replace` differ from `replace`, and what changed about `regex`?
8. What is the difference between `str.split(sep).str[0]` and `str.split(sep, expand=True)`?
9. Why is `index` riskier than `find`?
10. Why is accent folding not free?

### Answers

1. It skips missing values instead of raising `TypeError: argument of type 'float' is not iterable`, and it is vectorised.
2. `False` in a plain `bool` series — a missing value becomes indistinguishable from a negative match.
3. `astype("string")` (NA semantics) or pass `na=` explicitly to the call.
4. `match` requires the pattern at the start, `fullmatch` requires the entire value to match, `contains` matches anywhere.
5. A DataFrame of the captured groups, one column per group; named groups (`(?P<name>...)`) become column names.
6. Because missing values are represented as `nan`, which forces the result to float in the default dtype.
7. `replace` substitutes whole values, `str.replace` substitutes inside values; `regex` now defaults to `False`.
8. The first gives one selected element per row as a Series; `expand=True` gives one column per element.
9. `index` raises `ValueError` when the substring is absent; `find` returns `-1`.
10. Because folding changes the stored name — `"José"` and `"Jose"` are distinct identities, so the transformation must be deliberate.

## Exercises

1. Run the scalar `split`/`join`/`index`/`find` example and explain the difference between `index` and `find`.
2. Show that `re.match` returns `None` while `re.search` finds the same pattern later in the string.
3. Use a three-group email pattern with `findall` and with `sub` using `\1`, `\2`, `\3`.
4. Reproduce the `TypeError` from `map` on a series containing `None`.
5. Compare `str.contains("gmail")` for the `str` and `string` dtypes, printing the dtypes.
6. Pass `na=False` and `na=True` and explain which is honest.
7. Extract dates from `"2011-01-07"` with a named-group pattern.
8. Clean a column of names: strip, collapse whitespace, title-case, remove punctuation.
9. Show the difference between `replace` and `str.replace` on `"banana"`.
10. Convert a `"A|B"` column into indicators and count how many rows have more than one.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Why strings matter | PDA p. 227 | "Python has long been a popular raw data manipulation language in part due to its ease of use for string and text processing. Most text operations are made simple with the string object’s built-in methods. For more complex pattern matching and text manipulations, regular expressions may be needed. pandas adds to the mix by enabling you to apply string and regular expressions concisely on whole arrays of data, additionally handling the annoyance of missing data." |
| index versus find | PDA p. 228 | "Note that the difference between find and index is that index raises an exception if the string isn’t found (versus returning –1)" |
| Built-in table | PDA p. 229 | "Table 7-4. Python built-in string methods" |
| Whitespace regex | PDA p. 230 | "The regex describing one or more whitespace characters is \s+" |
| match anchors | PDA p. 231 | "regex.match returns None, as it will match only if the pattern occurs at the start of the string" |
| Groups in sub | PDA p. 232 | "sub also has access to groups in each match using special symbols like \1 and \2" |
| Regex table | PDA p. 232 | "Table 7-5. Regular expression methods" |
| Why .str exists | PDA p. 233 | "String and regular expression methods can be applied (passing a lambda or other function) to each value using data.map, but it will fail on the NA (null) values. To cope with this, Series has array-oriented methods for string operations that skip over and propagate NA values." |
| The accessor | PDA p. 233 | "These are accessed through Series’s str attribute" |
| Object dtype result | PDA p. 233 | "Note that the result of this operation has an object dtype." |
| Extension types for strings | PDA p. 233 | "pandas has extension types that provide for specialized treatment of strings, integers, and Boolean data which until recently have had some rough edges when working with missing data" |
| get or index | PDA p. 234 | "There are a couple of ways to do vectorized element retrieval. Either use str.get or index into the str attribute" |
| extract returns a frame | PDA p. 234 | "The str.extract method will return the captured groups of a regular expression as a DataFrame" |
| String methods table | PDA p. 234 | "See Table 7-6 for more pandas string methods" |
| String extension needs pyarrow | PDA p. 226 | "pandas also has an extension type specialized for string data that does not use NumPy object arrays (it requires the pyarrow library, which you may need to install separately)" |
| Memory and speed of string dtype | PDA p. 226 | "These string arrays generally use much less memory and are frequently computationally more efficient for doing operations on large datasets." |
