# IPython, Jupyter and the Python the books assume

Data analysis is an *interactive* activity. You load something, look at it, form a hypothesis, poke it, and repeat — hundreds of times an hour. The tool you do that in shapes how fast you learn, which is why the book spends a chapter on the interpreter before it touches a single DataFrame.

"Python is an interpreted language. The Python interpreter runs a program by executing one statement at a time." (PDA p. 18). That sentence describes both the limitation and the opportunity: because statements run as you write them, the shell is a laboratory, not a compiler pipeline.

## The three ways to run Python

| Route | What it is | When to use it |
| --- | --- | --- |
| `python3 script.py` | batch: the whole file, top to bottom | anything you want to keep |
| `python3 -c "..."` | one statement string | checks, one-liners, reproducible transcripts |
| `ipython` | an enhanced interactive shell | exploring data |
| Jupyter notebook | a browser document of cells | sharing an exploration with a human |

"While some Python programmers execute all of their Python code in this way, those doing data analysis or scientific computing make use of IPython, an enhanced Python interpreter, or Jupyter notebooks, web-based code notebooks originally created within the IPython project." (PDA p. 19).

The distinction that matters for this level: **the first two are reproducible, the last two are not.** A notebook that was run out of order is a document that lies about how it got its numbers. Every lesson here therefore shows you scripts and one-liners, and uses IPython only for the things it is genuinely better at (timing, introspection, tracebacks).

### Exit status is part of the interface

A script tells the shell whether it worked through its exit status, exactly as the Linux lessons taught:

```console
$ python3 -c 'import sys; sys.exit(3)'
$ echo "rc=$?"
rc=3
```

That is the mechanism `make`, CI and lesson 37's analysis script all depend on. `sys.exit(3)` with no message and an uncaught exception are very different failures: the first is a decision, the second is an accident.

## IPython: what it adds

### Running a file in your session

> "When you use the %run command, IPython executes the code in the specified file in the same process, enabling you to explore the results interactively when it's done" (PDA p. 19)

```console
$ cat hello_world.py
print("Hello world")
$ ipython --quiet --no-banner --colors=NoColor -c '%run hello_world.py'
Hello world
```

In a real terminal you would see the numbered prompt the book shows: "The default IPython prompt adopts the numbered In [2]: style, compared with the standard >>> prompt." (PDA p. 19). We are driving IPython non-interactively here (there is no terminal in this sandbox), so `--quiet --no-banner -c` replaces the prompt; the semantics of `%run` are unchanged.

The `%run` behaviour is the one to internalise: **the file's variables land in your namespace**, so you can inspect what a script computed without editing the script to add `print` calls. This is the single biggest reason analysts use IPython, and it is why lesson 37's artefact is a script that can be `%run` and poked at.

### Pretty-printing

> "Many kinds of Python objects are formatted to be more readable, or pretty-printed, which is distinct from normal printing with print." (PDA p. 20)

The book demonstrates this with a list of random floats; the difference is that IPython shows you a structure, while `print` shows you `str()` of it. For a two-column DataFrame the difference is the difference between reading a table and reading a wall of text.

### Introspection: the `?` operator

> "Using a question mark (?) before or after a variable will display some general information about the object" (PDA p. 25)

```console
$ ipython --quiet --no-banner --colors=NoColor -c 'b = [1,2,3]
b?'
Type:        list
String form: [1, 2, 3]
Length:      3
Docstring:  
Built-in mutable sequence.

If no argument is given, the constructor creates a new empty list.
The argument must be an iterable if specified.
```

"This is referred to as object introspection." (PDA p. 25). It is the fastest documentation lookup that exists, because it is bounded to the object in front of you, and pandas' docstrings are unusually good — `df.pivot_table?` in a real terminal answers most of the questions you would otherwise search for.

`?` also does wildcard searches of a namespace. The book shows:

> `In [10]: np.*load*?` → `np.__loader__ np.load np.loads np.loadtxt` (PDA p. 26)

Here is the same search on this machine:

```console
$ ipython --quiet --no-banner --colors=NoColor -c 'import numpy as np
np.*load*?'
np.__loader__
np.load
np.loadtxt
```

`np.loads` is gone. NumPy 2 removed several long-deprecated aliases, and this is your first concrete reminder that the book was written against NumPy 1.21. Nothing in the book's argument depends on `np.loads`; plenty of code in the wild does, and that is what a version pin is for.

### Tab completion

> "One of the major improvements over the standard Python shell is tab completion, found in many IDEs or other interactive computing analysis environments." (PDA p. 23)

Tab completion cannot be demonstrated through piped stdin — it is a terminal feature, and pressing <kbd>Tab</kbd> in a non-interactive shell sends a literal tab. Read the book's transcript as the documentation it is: type `an<Tab>` and IPython shows `an_apple an_example any`; type `datetime.<Tab>` and it lists the module's attributes; type a partial path and it completes filenames. In pandas work this is not a convenience, it is how you discover the 400-odd methods of a DataFrame.

### Magics and timing

IPython's `%`-commands are its own verbs. The one you will use most is `%timeit`, because data code is judged on time as well as correctness:

```console
$ ipython --quiet --no-banner --colors=NoColor -c '%timeit sum(range(1000))'
7.33 μs ± 166 ns per loop (mean ± std. dev. of 7 runs, 100,000 loops each)
```

Read it as a statistic, not a number: a mean, a standard deviation, and the run count that produced them. A single `time.time()` difference is one sample and will mislead you; `%timeit` repeats until it has enough. Lesson 34 uses this to decide whether a dtype change is worth making.

`%pwd` shows the working directory, and in IPython 9 it returns a value rather than printing one:

```console
$ ipython --quiet --no-banner --colors=NoColor -c '%pwd'
Out[0]: '/tmp/s401'
```

That `Out[0]` is a small, real divergence from the book's IPython 7 output, which printed the path bare. It does not change a single line of your analysis code, and it is exactly the sort of difference that makes a beginner think they have broken something.

### Where a notebook differs

A notebook is a JSON file (`.ipynb`) containing cells and their saved outputs; the book describes starting a server, opening a browser and executing a cell with Shift-Enter: "To create a new notebook, click the New button and select the "Python 3" option." (PDA p. 22). None of that is available here — `jupyter` is not installed in this sandbox — so this level never asks you to run one.

What you lose by skipping notebooks: nothing about pandas. What you gain: every transcript in this level is reproducible from a shell, and the artefact is a script rather than an ordered set of cells whose order you cannot see.

## The Python the books assume

### Indentation is the syntax

> "Python uses whitespace (tabs or spaces) to structure code instead of using braces" (PDA p. 26)

Get it wrong and Python refuses to run rather than guessing:

```console
$ cat bad.py
def f():
return 1
$ python3 bad.py
    return 1
    ^
IndentationError: expected an indented block after function definition on line 1
```

The book's advice is the industry's: "I strongly recommend using four spaces as your default indentation and replacing tabs with four spaces." (PDA p. 27).

### Everything is an object, so assignment is a reference

> "An important characteristic of the Python language is the consistency of its object model. Every number, string, data structure, function, class, module, and so on exists in the Python interpreter in its own "box," which is referred to as a Python object." (PDA p. 27)

The consequence is the one that bites every analyst exactly once:

```console
$ python3 -c "
a = [1, 2, 3]
b = a
b.append(4)
print('a =', a, '| a is b:', a is b)
c = a[:]
c.append(5)
print('a =', a, '| c =', c)
"
a = [1, 2, 3, 4] | a is b: True
a = [1, 2, 3, 4] | c = [1, 2, 3, 4, 5]
```

`b = a` did not copy the list; it created a second name for the same object, so `b.append(4)` was visible through `a`. `c = a[:]` did copy. "Assignment is also referred to as binding, as we are binding a name to an object." (PDA p. 29).

This is not a Python quirk to memorise — it is the exact mechanism behind pandas' copy-on-write rules in lesson 9, and behind the `SettingWithCopyWarning` that pandas 1.4 raised and pandas 3 removed by making the semantics strict.

The same rule explains the classic mutable-default bug:

```console
$ python3 -c "
def add(item, bucket=[]):
    bucket.append(item)
    return bucket
print(add(1)); print(add(2))
"
[1]
[1, 2]
```

The default argument was evaluated once, when the function was defined. Every call appended to the same list. Pass `bucket=None` and create the list inside if you need a fresh one.

And it explains why mutating an argument inside a function is visible to the caller: "It is therefore possible to alter the internals of a mutable argument." (PDA p. 29).

### Strong typing means no silent coercion

> "In this regard we say that Python is a strongly typed language, which means that every object has a specific type (or class), and implicit conversions will occur only in certain permitted circumstances" (PDA p. 30)

```console
$ python3 -c "print(5 + '5')"
Traceback (most recent call last):
  File "<string>", line 2, in <module>
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

Compare that with what a spreadsheet does when you add text to a number, and you have the reason this level insists on `dtypes` in lesson 11: pandas will happily accept a column of mixed types and call it `object`, and then every aggregate over it is a coin flip.

### Numbers

"The primary Python types for numbers are int and float." (PDA p. 35). Python integers are arbitrary precision — they grow until memory runs out:

```console
$ python3 -c "print(17239871 ** 6)"
26254519291092456596965462913230729701102721
$ python3 -c "print((2**63) - 1, 2**63, 2**64)"
9223372036854775807 9223372036854775808 18446744073709551616
```

That last line matters later: NumPy `int64` stops at `9223372036854775807` and *wraps* past it, while Python `int` does not. A column of IDs that are large may be fine in Python and silently wrong in NumPy — unless the dtype carries it. Floats are IEEE-754 doubles, which is why:

```console
$ python3 -c "print(0.1 + 0.2); print(repr(0.1)); print(round(2.675, 2))"
0.30000000000000004
0.1
2.67
```

`round(2.675, 2)` returning `2.67` is not a bug; `2.675` is not exactly representable. Every financial analysis in this level has to decide what to do about that, and pandas' answer is the `Decimal`-backed Arrow type in lesson 11.

### Strings are Unicode; bytes are bytes

```console
$ python3 -c "
val='español'
print(val.encode('utf-8')); print(val.encode('utf-8').decode('utf-8')); print(len(val))
"
b'espa\xc3\xb1ol'
español
7
```

Seven characters, eight UTF-8 bytes. The book's warning is the one that costs the most debugging time in real datasets: "While it is now preferable to use UTF-8 for any encoding, for historical reasons you may encounter data in any number of different encodings" (PDA p. 39). Lesson 15 is where that becomes `encoding="latin-1"` on a `read_csv` call and a column of `Ã±` that used to be `ñ`.

### Time

```console
$ python3 -c "
from datetime import datetime
dt = datetime(2011, 10, 29, 20, 30, 21)
dt2 = datetime(2011, 11, 15, 22, 30)
delta = dt2 - dt
print(repr(delta), '|', type(delta).__name__)
print(dt + delta)
"
datetime.timedelta(days=17, seconds=7179) | timedelta
2011-11-15 22:30:00
```

"The output timedelta(17, 7179) indicates that the timedelta encodes an offset of 17 days and 7,179 seconds. Adding a timedelta to a datetime produces a new shifted datetime" (PDA p. 42). Note what these datetimes do **not** have: a time zone. Naive datetimes are the default, and lesson 28 shows exactly what that costs you when a logfile crosses a DST boundary.

### Control flow, in the forms data code uses

```console
$ python3 -c "
print(list(range(5, 0, -1)))
for i, ch in enumerate('abc'):
    print(i, ch)
print(list(zip([1,2],[3,4])))
"
[5, 4, 3, 2, 1]
0 a
1 b
2 c
[(1, 3), (2, 4)]
```

> "As you can see, range produces integers up to but not including the endpoint." (PDA p. 45)

`enumerate` and `zip` are here because they are the loop idioms you will still use after pandas replaces most of your `for` loops: pandas' `apply` passes values, not indices, and the moment you need the index too, `enumerate` is the answer.

`pass` exists because blocks cannot be empty:

> "pass is the "no-op" (or "do nothing") statement in Python." (PDA p. 44)

### Exceptions are part of the API

```console
$ python3 -c "
def mean(values):
    try:
        return sum(values)/len(values)
    except ZeroDivisionError:
        return float('nan')
print(mean([]), mean([1,2,3]))
"
nan 2.0
```

Catching an exception is a *decision about missing data*, and it should be visible. `mean([])` returning `nan` is a choice; letting `ZeroDivisionError` escape is another; pandas' `mean()` returning `nan` on an empty Series is the third, and lesson 12 is where those choices get compared.

Tracebacks from `%run` are the debugging interface, and IPython's are better than the plain interpreter's because they show the source line at each frame:

```console
$ ipython --quiet --no-banner --colors=NoColor -c '%run broken.py' 2>&1 | tail -6
File /tmp/s401/broken.py:2, in mean(values)
      1 def mean(values):
----> 2     return sum(values) / len(values)

ZeroDivisionError: division by zero
```

The arrow points at the failing statement, not at the call site; in a 300-line script that is the difference between two seconds and two minutes.

### Modules

> "In Python, a module is simply a file with the .py extension containing Python code." (PDA p. 32)

```console
$ cat some_module.py
PI = 3.14159
def f(x):
    return x + 2
$ python3 -c "import some_module as sm; print(sm.f(5), sm.PI)"
7 3.14159
```

Lesson 37's artefact is `analysis.py`, and if it needs to be reused it becomes a module with a `main()` guard — the Python level taught the mechanics; this level uses them.

## Divergences you will hit in this chapter

| Book (PDA, 2022) | This machine (2026) | Consequence |
| --- | --- | --- |
| IPython 7.31 | IPython 9.19.1 | prompt/magic output formatting; `%pwd` returns `Out[0]` |
| NumPy 1.21 with `np.loads` | NumPy 2.4.6 without it | deprecated aliases removed |
| Python 3.10 | Python 3.11.2 | tracebacks now show the exact expression (`----> 2`) |
| pandas 1.4 warnings | pandas 3 has no `SettingWithCopyWarning` | lesson 9 |
| Jupyter assumed available | not installed | we use `ipython -c` and scripts |

## Limits and failure modes

- **Tab completion and the interactive prompt are not demonstrated**, because this sandbox has no tty: pressing Tab in a piped shell inserts a literal tab. The book's transcripts are the reference for those.
- **No Jupyter**, so no `.ipynb` artifact is produced anywhere in this level. If you are following along in a notebook, everything still works — the code is identical — but your file will not be re-runnable top to bottom unless you run it that way.
- **`%timeit` numbers are machine-specific.** The absolute values here mean nothing on your laptop; only comparisons made in the same session, on the same data, are meaningful.
- **The chapter is a survey, and this lesson keeps that shape.** It does not teach classes, decorators, generators or typing; the Python level covers those, and the next lesson covers the data structures the book does introduce.
- **IPython's `--colors=NoColor`** is used throughout so transcripts stay readable; a real terminal will colour tracebacks differently.

## Connections

- **Lesson 1** established the workflow; this lesson establishes the tool you do it in.
- **Python level, lesson 24** (scripts and `sys.exit`) is the prerequisite for the exit-status section.
- **Lesson 3** picks up the data structures this chapter only touches (tuples, lists, dicts, sets).
- **Lesson 9** is where the aliasing behaviour above becomes `loc`/`iloc` and copy-on-write.
- **Lesson 34** turns `%timeit` into a performance method.
- **Lesson 37**'s script is designed to be `%run`-able and importable.

## Check yourself

1. What does `%run` do that `python3 script.py` does not?
2. Why can `ipython -c` not demonstrate tab completion?
3. What does `b?` print, and why is it usually faster than searching the web?
4. What is the difference between `b = a` and `b = a[:]` for a list?
5. Why does `add(2)` print `[1, 2]` in the mutable-default example?
6. What does "strongly typed" mean here, and which pandas dtype hides a violation of it?
7. Why does `round(2.675, 2)` give `2.67`?
8. What does an exit status of 3 from a script mean to the shell?

### Answers

1. It executes the file **in the same process and namespace**, so its variables survive and can be inspected afterwards. `python3 script.py` runs in a child process and leaves you with nothing but output and an exit status.
2. Completion is a readline/terminal interaction; with stdin piped there is no terminal to send the Tab keystroke to, and IPython receives a literal tab character.
3. The object's type, string form, length and docstring. It is bounded to the object you already have in scope, which is usually the exact one you are confused about.
4. `b = a` binds a second name to the same list object; `b = a[:]` creates a new list with the same elements (a shallow copy).
5. Because the default list was created once, at definition time, and every call appended to that same object.
6. Every object has a type and implicit conversions only happen in permitted cases (`int`→`float` in division, for example). pandas' `object` dtype hides violations by storing arbitrary Python objects in one column.
7. `2.675` is not exactly representable in binary floating point; the nearest double is slightly below `2.675`, so rounding to two places gives `2.67`.
8. It is a non-zero exit status: the script is reporting failure, and `&&`, `set -e` and CI will all treat it as such.

## Exercises

1. Run `python3 -c 'import sys; sys.exit(0)'` and then with `sys.exit(3)`, checking `$?` after each. Then do the same with a script that raises an exception, and compare the status.
2. Write `hello_world.py`, `%run` it in IPython, then edit a variable from the shell and `%run` again. Does your edit survive?
3. Use `?` on three pandas objects (`pd.Series?`, `pd.DataFrame?`, `pd.read_csv?`) and note which one answers a question you actually had.
4. Time two ways of summing a million numbers: a `for` loop and `sum()`. Compare with `%timeit`, and explain the ratio.
5. Predict the output of the aliasing example if `c = a` instead of `c = a[:]`, then run it.
6. Write a function whose default argument is a list, call it twice, then fix the bug.
7. Take a string with a non-ASCII character, encode it as UTF-8 and as latin-1, and print `len()` of each. Explain the difference.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Python is interpreted | PDA p. 18 | "Python is an interpreted language. The Python interpreter runs a program by executing one statement at a time." |
| Analysts use IPython or Jupyter | PDA p. 19 | "While some Python programmers execute all of their Python code in this way, those doing data analysis or scientific computing make use of IPython, an enhanced Python interpreter, or Jupyter notebooks, web-based code notebooks originally created within the IPython project." |
| What %run does | PDA p. 19 | "When you use the %run command, IPython executes the code in the specified file in the same process, enabling you to explore the results interactively when it’s done" |
| The numbered prompt | PDA p. 19 | "The default IPython prompt adopts the numbered In [2]: style, compared with the standard >>> prompt." |
| Pretty-printing | PDA p. 20 | "Many kinds of Python objects are formatted to be more readable, or pretty-printed, which is distinct from normal printing with print." |
| Tab completion | PDA p. 23 | "One of the major improvements over the standard Python shell is tab completion, found in many IDEs or other interactive computing analysis environments." |
| The ? operator | PDA p. 25 | "Using a question mark (?) before or after a variable will display some general information about the object" |
| Introspection | PDA p. 25 | "This is referred to as object introspection." |
| Wildcard search | PDA p. 26 | "np.*load*?" |
| Whitespace as syntax | PDA p. 26 | "Python uses whitespace (tabs or spaces) to structure code instead of using braces" |
| Four spaces | PDA p. 27 | "I strongly recommend using four spaces as your default indentation and replacing tabs with four spaces." |
| Everything is an object | PDA p. 27 | "An important characteristic of the Python language is the consistency of its object model. Every number, string, data structure, function, class, module, and so on exists in the Python interpreter in its own “box,” which is referred to as a Python object." |
| Binding, not copying | PDA p. 29 | "Assignment is also referred to as binding, as we are binding a name to an object." |
| Mutable arguments | PDA p. 29 | "It is therefore possible to alter the internals of a mutable argument." |
| Strong typing | PDA p. 30 | "In this regard we say that Python is a strongly typed language, which means that every object has a specific type (or class), and implicit conversions will occur only in certain permitted circumstances" |
| The number types | PDA p. 35 | "The primary Python types for numbers are int and float." |
| Encodings in the wild | PDA p. 39 | "While it is now preferable to use UTF-8 for any encoding, for historical reasons you may encounter data in any number of different encodings" |
| timedelta arithmetic | PDA p. 42 | "The output timedelta(17, 7179) indicates that the timedelta encodes an offset of 17 days and 7,179 seconds. Adding a timedelta to a datetime produces a new shifted datetime" |
| pass | PDA p. 44 | "pass is the “no-op” (or “do nothing”) statement in Python." |
| range is half-open | PDA p. 45 | "As you can see, range produces integers up to but not including the endpoint." |
| Starting a notebook | PDA p. 22 | "To create a new notebook, click the New button and select the “Python 3” option." |
| Modules are files | PDA p. 32 | "In Python, a module is simply a file with the .py extension containing Python code." |
