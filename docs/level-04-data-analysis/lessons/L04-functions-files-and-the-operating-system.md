# Functions, files and the operating system

Two skills decide whether your analysis is reproducible. The first is writing functions that do one thing and can be tested; the second is reading and writing files without corrupting them. Everything pandas does goes through both: `read_csv` is a file-reading loop with a parser attached, and every transform you apply is a function someone passes in.

The book's framing: "Finally, we'll look at the mechanics of Python file objects and interacting with your local hard drive." (PDA p. 47). The chapter actually spends its length on functions, because in data work a function is the unit of reuse and the unit of blame.

## Functions

"Functions are declared with the def keyword. A function contains a block of code with an optional use of the return keyword" (PDA p. 66).

```console
$ python3 -c "
def my_function(x, y):
    return x + y
print(my_function(1, 2))
"
3
```

### The silent `None`

> "There is no issue with having multiple return statements. If Python reaches the end of a function without encountering a return statement, None is returned automatically." (PDA p. 66)

```console
$ python3 -c "
def no_return(x):
    print(x)
r = no_return('hello!')
print('returned:', r)
"
hello!
returned: None
```

This is the most common source of `NoneType object is not subscriptable` in data code: a helper that prints instead of returning, used inside a comprehension. The fix is always the same — return the value, let the caller decide whether to print it.

### Arguments: positional, keyword, and the two star forms

"Each function can have positional arguments and keyword arguments." (PDA p. 66), and "The main restriction on function arguments is that the keyword arguments must follow the positional arguments (if any)." (PDA p. 67).

```console
$ python3 -c "
def f(a, b=10, *args, **kwargs):
    return a, b, args, kwargs
print(f(1, 2, 3, 4, mode='fast'))
"
(1, 2, (3, 4), {'mode': 'fast'})
```

The four kinds, in the only order Python allows:

| Position | Collects | Called with |
| --- | --- | --- |
| `a` | one value | `f(1, ...)` |
| `b=10` | one value, optional | `f(1, 2)` or omitted |
| `*args` | extra positionals as a **tuple** | `f(1, 2, 3, 4)` |
| `**kwargs` | extra keywords as a **dict** | `f(1, mode="fast")` |

This signature is not academic: it is `pd.read_csv(filepath, sep=",", *args, **kwargs)` in miniature. Understanding it is what lets you read pandas' documentation and see which parameters are "the real ones" and which are pass-through.

Remember lesson 2's mutable-default trap here: `b=[]` is evaluated **once**, at definition time. `b=None` plus `b = [] if b is None else b` inside the function is the standard fix.

### Returning several values

> "When I first programmed in Python after having programmed in Java and C++, one of my favorite features was the ability to return multiple values from a function with simple syntax." (PDA p. 68)

```console
$ python3 -c "
def returns_three():
    return 5, 6, 7
a, b, c = returns_three()
print('unpacked:', a, b, c)
print('as tuple:', returns_three())
"
unpacked: 5 6 7
as tuple: (5, 6, 7)
```

It is one tuple, not three values — which is why `x = returns_three()` gives you `(5, 6, 7)` and why `a, b = returns_three()` raises `ValueError: too many values to unpack`. Lesson 3's unpacking is the other half of this feature.

### Functions are objects

> "Since Python functions are objects, many constructs can be easily expressed that are difficult to do in other languages." (PDA p. 69)

The book's example is a data-cleaning one, and worth reproducing exactly because it is the pattern behind `apply`:

```console
$ cat f2.py
import re
states = [" Alabama ", "Georgia!", "Georgia", "georgia", "FlOrIda",
          "south carolina##", "West virginia?"]

def remove_punctuation(value):
    return re.sub("[!#?]", "", value)

clean_ops = [str.strip, remove_punctuation, str.title]

def clean_strings(strings, ops):
    result = []
    for value in strings:
        for func in ops:
            value = func(value)
        result.append(value)
    return result

print(clean_strings(states, clean_ops))
$ python3 f2.py
['Alabama', 'Georgia', 'Georgia', 'Georgia', 'Florida', 'South Carolina', 'West Virginia']
```

"A more functional pattern like this enables you to easily modify how the strings are transformed at a very high level. The clean_strings function is also now more reusable and generic." (PDA p. 70). Notice what is *not* in the function: the list of operations. That is the whole trick — pass behaviour as a value, and the loop becomes generic. pandas' `agg([...])` in lesson 24 takes a list of functions for exactly this reason, and `apply` takes one.

### Lambdas

"Python has support for so-called anonymous or lambda functions, which are a way of writing functions consisting of a single statement, the result of which is the return value." (PDA p. 70).

```console
$ python3 -c "
square = lambda x: x ** 2
print('lambda:', square(9))
ints = [4, 0, 1, 5, 6]
print('map+lambda:', list(map(lambda x: x * 2, ints)))
"
lambda: 81
map+lambda: [8, 0, 2, 10, 12]
```

You could write `[x * 2 for x in ints]` instead, and usually should. The lambda earns its place when the function is an *argument* — the sort key is the canonical case:

```console
$ python3 -c "
strings = ['foo', 'card', 'bar', 'aaaa', 'abab']
strings.sort(key=lambda x: len(set(x)))
print(strings)
"
['aaaa', 'foo', 'abab', 'bar', 'card']
```

Sorted by the number of **distinct letters**: `aaaa` has one, `foo` has two, `card` has four. A lambda cannot hold a statement or a docstring; if your key needs either, write a `def` and give it a name.

### Namespaces and scope, in one paragraph

> "Any variables that are assigned within a function by default are assigned to the local namespace." (PDA p. 67)

So assignment inside a function does not touch a same-named global, and reading an outer variable works until you assign to it (then it becomes local and the read fails with `UnboundLocalError`). The `global` keyword overrides this, and the book is blunt about it: "I generally discourage use of the global keyword." (PDA p. 68). In data work, the symptom of getting this wrong is a function that mutates your DataFrame from three call sites away — invisible until it is expensive.

## Generators: lazy sequences

> "A generator is a convenient way, similar to writing a normal function, to construct a new iterable object. Whereas normal functions execute and return a single result at a time, generators can return a sequence of multiple values by pausing and resuming execution each time the generator is used." (PDA p. 72)

```console
$ cat f3.py
def squares(n=10):
    print(f"Generating squares from 1 to {n ** 2}")
    for i in range(1, n + 1):
        yield i ** 2
gen = squares()
print("called, nothing ran yet:", type(gen).__name__)
print("first three:", next(gen), next(gen), next(gen))
print("the rest:", list(gen))
$ python3 f3.py
called, nothing ran yet: generator
Generating squares from 1 to 100
first three: 1 4 9
the rest: [16, 25, 36, 49, 64, 81, 100]
```

The first `print` proves the laziness: calling `squares()` ran nothing. The `Generating...` line appears only when `next()` is called, and it appears **once** — the generator resumes where it paused. Two consequences you will meet in data work:

1. **A generator is exhausted after one pass.** Iterating it twice gives nothing the second time, silently.
2. **It holds no data.** A generator over a 10 GB file uses constant memory; that is the entire point, and it is how `read_csv(..., chunksize=...)` works in lesson 15.

Generator expressions are the same thing without a function:

```console
$ python3 -c "print(sum(x ** 2 for x in range(100)))"
328350
```

That is O(1) memory where `sum([x ** 2 for x in range(100)])` allocates a 100-element list. For a hundred elements it does not matter; for a hundred million it is the difference between running and being killed by the OOM killer.

### `itertools.groupby`, and the trap inside it

> "For example, groupby takes any sequence and a function, grouping consecutive elements in the sequence by return value of the function." (PDA p. 73)

```console
$ cat f4.py
import itertools
def first_letter(x):
    return x[0]
names = ["Alan", "Adam", "Wes", "Will", "Albert", "Steven"]
for letter, group in itertools.groupby(names, first_letter):
    print(letter, list(group))
$ python3 f4.py
A ['Alan', 'Adam']
W ['Wes', 'Will']
A ['Albert']
S ['Steven']
```

`A` appears **twice**. `itertools.groupby` groups *consecutive* runs, not all equal keys — the words "consecutive elements" in that sentence are load-bearing. Sort first and you get what you probably meant:

```console
$ python3 -c "
import itertools
for letter, group in itertools.groupby(sorted(['Alan','Adam','Wes','Will','Albert','Steven']), lambda x: x[0]):
    print(letter, list(group))
"
A ['Adam', 'Alan', 'Albert']
S ['Steven']
W ['Wes', 'Will']
```

This is worth remembering because pandas' `groupby` does **not** work this way: `df.groupby('letter')` collects every matching row regardless of order. Two functions with the same name and different semantics is a classic Python trap, and lesson 24 will lean on the pandas version.

## Errors and exceptions

> "Handling Python errors or exceptions gracefully is an important part of building robust programs. In data analysis applications, many functions work only on certain kinds of input." (PDA p. 74)

The book's running example is `float()` on a bad string:

```console
$ python3 -c "
def attempt_float(x):
    try:
        return float(x)
    except ValueError:
        return x
print(attempt_float('1.2345'), attempt_float('something'))
"
1.2345 something
```

That catches `ValueError` only. Feed it a tuple and a different exception escapes:

```console
$ python3 -c "
def attempt_float(x):
    try:
        return float(x)
    except ValueError:
        return x
try:
    attempt_float((1, 2))
except TypeError as e:
    print('TypeError escapes:', e)
"
TypeError escapes: float() argument must be a string or a real number, not 'tuple'
```

"You can catch multiple exception types by writing a tuple of exception types instead (the parentheses are required)" (PDA p. 75):

```console
$ python3 -c "
def attempt_float2(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x
print('both caught:', attempt_float2((1, 2)))
"
both caught: (1, 2)
```

Two rules that the book implies and this level enforces:

- **Catch the narrowest exception that means what you think it means.** `except Exception` around a data-cleaning step turns a typo in your code into a silently wrong dataset.
- **Catching is a data decision.** `attempt_float("something")` returning the string means the column is now mixed types — the exact condition lesson 11 warns about. Either raise, or convert to a missing value deliberately.

`finally` runs whether the block succeeded or not, which is how file handles were closed before `with`:

```console
$ python3 -c "
def write_it(path):
    f = open(path, mode='w')
    try:
        f.write('one line\n')
        raise RuntimeError('boom')
    finally:
        f.close()
        print('finally ran, closed:', f.closed)
try:
    write_it('finally.txt')
except RuntimeError as e:
    print('propagated:', e)
print('content:', open('finally.txt').read().strip())
"
finally ran, closed: True
propagated: boom
content: one line
```

The file was closed *and* the exception still propagated to the caller. That combination — clean up, do not swallow — is the correct default.

## Files

### Always name the encoding

> "Here, I pass encoding="utf-8" as a best practice because the default Unicode encoding for reading files varies from platform to platform." (PDA p. 77)

That sentence is the single most valuable line in the section. Without it, your code reads a file correctly on your laptop (UTF-8 by default on Linux and macOS) and corrupts it on a Windows machine (cp1252 by default). In this level every `open` names its encoding, and so does every `read_csv`.

### Reading: iterate, or read a chunk

```console
$ python3 -c "
path = 'segismundo.txt'
f = open(path, encoding='utf-8')
print('first 10 chars:', repr(f.read(10)))
print('tell:', f.tell())
print('seek(3) ->', f.seek(3))
print('read(1):', repr(f.read(1)), 'tell:', f.tell())
f.close()
lines = [x.rstrip() for x in open(path, encoding='utf-8')]
print('lines:', lines[:4], '| count:', len(lines))
"
first 10 chars: 'Sueña el r'
tell: 11
seek(3) -> 3
read(1): 'ñ' tell: 5
lines: ['Sueña el rico en su riqueza,', 'que más cuidados le ofrece;', '', 'sueña el pobre que padece'] | count: 6
```

Three details:

- `read(10)` returned **ten characters**, not ten bytes: `Sueña el r` is 10 characters but 11 bytes, which is why `tell()` says 11.
- `seek(3)` then `read(1)` returned `ñ` — in text mode, `seek` takes a byte offset, and this one happened to land on a character boundary.
- The list comprehension over the open file relies on the file object being iterable line by line. That is the same protocol as lesson 3's `for a, b in pairs`, and it is what makes large-file processing possible.

> "The lines come out of the file with the end-of-line (EOL) markers intact" (PDA p. 77), hence `.rstrip()`.

### Closing: `with` is not optional style

> "One of the ways to make it easier to clean up open files is to use the with statement" (PDA p. 77)

```console
$ python3 -c "
with open('segismundo.txt', encoding='utf-8') as handle:
    head = [next(handle).rstrip() for _ in range(2)]
print('with-block:', head)
"
with-block: ['Sueña el rico en su riqueza,', 'que más cuidados le ofrece;']
```

`with` calls `__exit__` even if the block raises — a `finally` you cannot forget. A file left open leaks a descriptor, and on a pipeline that opens thousands of files you will hit `OSError: Too many open files` before you hit any logic bug.

### Modes

From the book's table of modes (PDA p. 78) — "Table 3-3. Python file modes" — `r` read-only, `w` write (truncates), `x` write but fail if the file exists, `a` append, `r+` read and write, `b` binary, `t` text (the default). The two that protect you:

```console
$ python3 -c "
try:
    open('tmp.txt', 'x')
except FileExistsError as e:
    print(type(e).__name__, '-', e)
"
FileExistsError - [Errno 17] File exists: 'tmp.txt'
```

`x` refuses to overwrite; `w` would have silently destroyed the file. For anything you generate, prefer `x`, and for anything you regenerate, write to a temporary file and rename (the deploy script in level 03 did exactly that).

### Writing

```console
$ python3 -c "
with open('segismundo.txt', encoding='utf-8') as source:
    with open('tmp.txt', mode='w', encoding='utf-8') as sink:
        sink.writelines(line for line in source if len(line) > 1)
print([line.rstrip() for line in open('tmp.txt', encoding='utf-8')])
"
['Sueña el rico en su riqueza,', 'que más cuidados le ofrece;', 'sueña el pobre que padece', 'su miseria y su pobreza;']
```

`writelines` takes an iterable of strings; the generator filters the blank lines as they stream through, so the whole file is never in memory — even though the book's version of this example reads and writes the same small poem.

### Bytes versus text, and the error that teaches it

"The default behavior for Python files (whether readable or writable) is text mode, which means that you intend to work with Python strings (i.e., Unicode). This contrasts with binary mode, which you can obtain by appending b to the file mode." (PDA p. 80)

```console
$ python3 -c "
raw = open('binary.bin', 'rb').read()
print('binary:', raw, '| len:', len(raw))
try:
    print(raw[:4].decode('utf-8'))
except UnicodeDecodeError as e:
    print('decode error:', e)
print('whole file decodes:', raw.decode('utf-8'))
"
binary: b'Sue\xc3\xb1a' | len: 6
decode error: 'utf-8' codec can't decode byte 0xc3 in position 3: unexpected end of data
whole file decodes: Sueña
```

Six bytes for five characters, and cutting at `[:4]` split the two-byte `ñ` in half. That is exactly the book's `data[:4].decode("utf-8")` failure (PDA p. 81), and it is the mechanism behind every mojibake column you have ever seen in a CSV.

### Seeking in text mode is dangerous

> "Beware using seek when opening files in any mode other than binary. If the file position falls in the middle of the bytes defining a Unicode character, then subsequent reads will result in an error" (PDA p. 81)

```console
$ python3 -c "
f = open('segismundo.txt', encoding='utf-8')
print('read(5):', repr(f.read(5)))
print('seek(4) ->', f.seek(4))
try:
    print(repr(f.read(1)))
except UnicodeDecodeError as e:
    print('UnicodeDecodeError:', e)
"
read(5): 'Sueña'
seek(4) -> 4
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xb1 in position 0: invalid start byte
```

`Sueña` is 5 characters and 6 bytes; seeking to byte 4 lands inside the `ñ`. The rule: **seek in binary mode, decode after slicing**, or seek only to offsets you computed from bytes.

## The operating system, in the two lines you need

`os` and `pathlib` are the standard way to ask the filesystem questions without shelling out. (In this edition the `os`-module tour lives in Appendix B.4, PDA p. 516, which the optional appendix A2 covers; here is the working subset.)

```console
$ python3 -c "
from pathlib import Path
p = Path('segismundo.txt')
print('exists:', p.exists(), '| size:', p.stat().st_size, 'bytes')
print('name:', p.name, '| suffix:', p.suffix, '| parent:', p.parent.name or '.')
print('files here:', sorted(q.name for q in Path.cwd().glob('*.txt')))
print('join:', Path('data') / 'raw' / 'sales.csv')
print('with_suffix:', p.with_suffix('.bak').name)
"
exists: True | size: 113 bytes
name: segismundo.txt | suffix: .txt | parent: .
files here: ['finally.txt', 'poem.txt', 'segismundo.txt', 'tmp.txt']
join: data/raw/sales.csv
with_suffix: segismundo.bak
```

The `/` operator is the reason to prefer `pathlib` over string concatenation: it joins correctly on every platform, and `p.parent`, `p.suffix`, `p.stem` are properties instead of `os.path` function calls you have to remember.

## Where pandas picks all of this up

| Here | In pandas |
| --- | --- |
| `open(path, encoding="utf-8")` | `pd.read_csv(path, encoding="utf-8")` |
| line-by-line iteration | `chunksize=...` (lesson 15) |
| a list of functions | `agg([...])`, `apply` (lessons 24–25) |
| `try/except ValueError` | `errors="coerce"` (lesson 15) |
| `Path.glob("*.csv")` | `pd.concat([pd.read_csv(p) for p in paths])` |
| the tuple from `return a, b` | `.shape`, `.name`, `groupby` results |

And a file written by hand is read by pandas with one call:

```console
$ printf 'name,score\nAlice,10\nBob,20\n' > scores.csv
$ python3 -c "
import pandas as pd
df = pd.read_csv('scores.csv')
print(df)
print(df.dtypes.to_dict())
"
    name  score
0  Alice     10
1    Bob     20
{'name': <StringDtype(na_value=nan)>, 'score': dtype('int64')}
```

Two columns, two dtypes, decided by inference — the subject of lessons 11 and 15. Note that the string column's dtype prints as `<StringDtype(na_value=nan)>` here; the book's pandas 1.4 would say `object`. Same divergence as lesson 1, now attached to a real file.

## Limits and failure modes

- **`open` without an encoding is platform-dependent.** That is not a theoretical risk; it is the most common cause of a corrupted column in a pipeline that moves between machines.
- **`w` truncates.** If a script writes its output to the same path it read, a crash mid-write destroys the input. Write to `tmp` and rename.
- **`seek` in text mode is byte-based**, as demonstrated; use binary mode for random access.
- **A generator cannot be reused.** Materialise it with `list` if you need two passes, and accept the memory cost.
- **`itertools.groupby` needs sorted input**; pandas' `groupby` does not. Same name, different contract.
- **The `os`-module material for this edition is in Appendix B.4**, not in the assigned pages of this lesson; the appendix lesson A2 covers it, and the working subset shown here is `pathlib`.
- **No test framework is used in this lesson.** Lesson 35 turns these functions into tested ones.
- **`float()` narrowing**: catching `ValueError` and returning the original value turns a type error into a mixed-type column. That is a data decision, and it belongs in the lesson on dtypes rather than buried in a helper.

## Connections

- **Lesson 3**'s functions-as-objects section is the same idea one level down.
- **Lesson 2**'s mutable defaults and `finally` are prerequisites.
- **Lesson 11** decides what `dtype: object` versus `StringDtype` means.
- **Lesson 15** is `read_csv` doing all of this with a parser, `chunksize` and `encoding`.
- **Lesson 24** is `groupby` doing what `itertools.groupby` does, but collecting all matches.
- **Lesson 34**'s performance work starts from generators and laziness.
- **Lesson 37**'s `analysis.py` is a set of small functions like `clean_strings`, plus file I/O with explicit encodings.

## Check yourself

1. What does a function return if it has no `return` statement?
2. What do `*args` and `**kwargs` collect, and what types are they?
3. Why is passing a list of functions better than hard-coding the transformations?
4. What is printed by `itertools.groupby` on unsorted names, and why?
5. Why does `read(10)` advance `tell()` by 11?
6. What happens if you `seek(4)` into a UTF-8 file containing `Sueña`?
7. Why prefer mode `x` over `w` when writing a report?
8. What does `with` do that `try/finally` also does, and why is it better?
9. What does `pathlib`'s `/` operator give you that string concatenation does not?

### Answers

1. `None`.
2. Extra positional arguments as a tuple, and extra keyword arguments as a dict.
3. The loop becomes generic and the transformations become data: you can reorder, add or remove a step without editing the function, and each step stays a named, testable function.
4. Each letter appears once per consecutive run — so `A` can appear twice, because groupby only merges adjacent equal keys. Sorting first merges all of them.
5. `read(10)` reads ten characters; the `ñ` is two bytes in UTF-8, so the byte position advanced by eleven.
6. The next read raises `UnicodeDecodeError`, because byte 4 is in the middle of a multi-byte character.
7. `w` truncates an existing file; `x` raises `FileExistsError` instead of silently destroying a previous report.
8. Nothing — `with` is implemented in terms of `try/finally`. It is better because it cannot be forgotten, and because the cleanup lives in the object that owns the resource.
9. Correct, platform-independent path joining, plus properties (`name`, `suffix`, `parent`) instead of string surgery.

## Exercises

1. Write a function `clean(s)` that strips whitespace, removes punctuation and title-cases, then rewrite it as a list of operations passed to a generic `apply_all(s, ops)`.
2. Write a generator that yields the squares of the numbers in a file, one per line, without reading the file into memory.
3. Reproduce the `itertools.groupby` double-`A` result, then fix it by sorting.
4. Deliberately `seek` into the middle of a multi-byte character in a UTF-8 file and read the error.
5. Write a CSV with `open(..., "x", encoding="utf-8")` and a deliberate `ValueError` halfway through; make sure the file is closed and empty or renamed.
6. Time `sum(x**2 for x in range(10**6))` against `sum([x**2 for x in range(10**6)])` and report memory as well as time.
7. Use `pathlib` to list every `.csv` under the current directory recursively, then read them all with `pd.concat([pd.read_csv(p) for p in paths])`.
8. Write a function that reads a file and returns `(lines, error)` instead of raising, then argue for or against that design.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The chapter's scope | PDA p. 47 | "Finally, we’ll look at the mechanics of Python file objects and interacting with your local hard drive." |
| Declaring functions | PDA p. 66 | "Functions are declared with the def keyword. A function contains a block of code with an optional use of the return keyword" |
| Implicit None | PDA p. 66 | "There is no issue with having multiple return statements. If Python reaches the end of a function without encountering a return statement, None is returned automatically." |
| Positional and keyword | PDA p. 66 | "Each function can have positional arguments and keyword arguments." |
| Argument order | PDA p. 67 | "The main restriction on function arguments is that the keyword arguments must follow the positional arguments (if any)." |
| Local namespace | PDA p. 67 | "Any variables that are assigned within a function by default are assigned to the local namespace." |
| Avoid global | PDA p. 68 | "I generally discourage use of the global keyword." |
| Multiple returns | PDA p. 68 | "When I first programmed in Python after having programmed in Java and C++, one of my favorite features was the ability to return multiple values from a function with simple syntax." |
| Functions are objects | PDA p. 69 | "Since Python functions are objects, many constructs can be easily expressed that are difficult to do in other languages." |
| Why pass functions | PDA p. 70 | "A more functional pattern like this enables you to easily modify how the strings are transformed at a very high level. The clean_strings function is also now more reusable and generic." |
| Lambdas | PDA p. 70 | "Python has support for so-called anonymous or lambda functions, which are a way of writing functions consisting of a single statement, the result of which is the return value." |
| Generators | PDA p. 72 | "A generator is a convenient way, similar to writing a normal function, to construct a new iterable object. Whereas normal functions execute and return a single result at a time, generators can return a sequence of multiple values by pausing and resuming execution each time the generator is used." |
| itertools.groupby is consecutive | PDA p. 73 | "For example, groupby takes any sequence and a function, grouping consecutive elements in the sequence by return value of the function." |
| Exceptions matter | PDA p. 74 | "Handling Python errors or exceptions gracefully is an important part of building robust programs. In data analysis applications, many functions work only on certain kinds of input." |
| Catching several types | PDA p. 75 | "You can catch multiple exception types by writing a tuple of exception types instead (the parentheses are required)" |
| Name the encoding | PDA p. 77 | "Here, I pass encoding=“utf-8” as a best practice because the default Unicode encoding for reading files varies from platform to platform." |
| EOL markers are kept | PDA p. 77 | "The lines come out of the file with the end-of-line (EOL) markers intact" |
| Use with | PDA p. 77 | "One of the ways to make it easier to clean up open files is to use the with statement" |
| Text is the default | PDA p. 80 | "The default behavior for Python files (whether readable or writable) is text mode, which means that you intend to work with Python strings (i.e., Unicode). This contrasts with binary mode, which you can obtain by appending b to the file mode." |
| The modes table | PDA p. 78 | "Table 3-3. Python file modes" |
| The os tour is in the appendix | PDA p. 516 | "B.4 Interacting with the Operating System" |
| Seeking in text mode | PDA p. 81 | "Beware using seek when opening files in any mode other than binary. If the file position falls in the middle of the bytes defining a Unicode character, then subsequent reads will result in an error" |
