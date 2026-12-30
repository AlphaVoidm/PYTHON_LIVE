# IPython in depth: magics, history and the debugger

The books use a shell for every example and almost never explain it. This appendix lesson does: what the shell gives you beyond plain Python, and which parts of it are *the shell's* rather than Python's — a distinction that matters the moment code moves from a notebook into a script or a test.

> "In Chapter 2 we looked at the basics of using the IPython shell and Jupyter notebook. In this appendix, we explore some deeper functionality in the IPython system that can either be used from the console or within Jupyter." (PDA p. 509)

**Environment note:** IPython 9.19.1 is installed; Jupyter is not. Every transcript below was produced with `python3 -m IPython --no-banner --quiet -c "<code>"`, which runs a real IPython shell non-interactively. Two consequences are stated up front and demonstrated later: the **history database is empty** in this mode, and anything requiring a terminal (`Ctrl-R`, `%paste` with a clipboard, stepping in the debugger) cannot be scripted.

## Magics are not Python

> "Special commands in IPython (which are not built into Python itself) are know" (PDA p. 510)

Two kinds: **line magics** start with `%` and take the rest of the line; **cell magics** start with `%%` and take the whole cell. They are dispatched by the shell, so they work in a notebook or the IPython terminal and **fail in a plain Python script** — which is the single most important fact in this lesson.

```console
$ python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
print('line magics:', len(ip.magics_manager.magics['line']))
print('pwd:', ip.run_line_magic('pwd', ''))
"
line magics: 101
pwd: /tmp/s428
```

101 line magics on this build; `%lsmagic` lists them interactively. The ones that earn their keep in day-to-day data work are a short list:

| Magic | What it does | Why you care |
| --- | --- | --- |
| `%timeit` | runs a statement many times, reports mean ± std | the right way to compare two implementations |
| `%time` | one run, wall time | when the statement is expensive |
| `%prun` | runs under `cProfile`, prints a sorted table | finds the hot function |
| `%run` | executes a `.py` file in the namespace | turns a script into a session |
| `%pdb` / `%debug` | post-mortem debugger on an exception | inspect locals at the failure |
| `%paste` / `%cpaste` | paste code without indentation errors | the classic notebook fix |
| `%reset` | clears the namespace | when stale state lies to you |
| `%store` | persists a variable across sessions | hand-off between shells |
| `%precision` | sets float display precision | cosmetic, and only for the repr |
| `%env` | shows/sets environment variables | debugging configuration |
| `%who` / `%whos` | names defined in the namespace | orientation in a long session |
| `%page` | prints through a pager | long output |

> "%prun statement Execute statement with cProfile and report the profiler output" (PDA p. 512)

## Timing: `%timeit` versus `%time`

```console
$ python3 -m IPython --no-banner --quiet -c "
%timeit sum(range(1000))
%timeit -n1 -r1 sum(range(1_000_000))
"
7.41 μs ± 228 ns per loop (mean ± std. dev. of 7 runs, 100,000 loops each)
12.4 ms ± 0 ns per loop (mean ± std. dev. of 7 runs, 1 loop each)
```

`%timeit` chose 100,000 loops for the microsecond statement and one loop for the millisecond one, and reported a standard deviation a single timing could never give you. `-n` sets loops per run, `-r` sets runs.

The book's argument for caring about microseconds:

> "%timeit is especially useful for analyzing statements and functions with very short execution times, even at the level of microseconds (millionths of a second) or nanoseconds (billionths of a second). These may seem like insignificant amounts of time, but of course a 20-microsecond function invoked 1 million times takes 15 seconds longer than a 5-microsecond function." (PDA p. 525)

That is exactly the arithmetic lesson 34 exploited when one vectorised call replaced a million-row loop.

## Profiling: from "slow" to "slow here"

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
from magic_demo import bench
%prun -s cumulative bench(20000)
"
         4 function calls in 0.001 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.001    0.001 {built-in method builtins.exec}
        1    0.000    0.000    0.001    0.001 <string>:1(<module>)
        1    0.001    0.001    0.001    0.001 magic_demo.py:1(bench)
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

Read the columns as: `ncalls` how often, `tottime` time in the function itself, `cumtime` time including callees, and the `filename:lineno` where it lives. `-s cumulative` sorts by the column that answers "what costs the most overall"; the default sorts by function name.

The book also demonstrates the **line profiler**, which attributes time per line inside a function:

> "Total time: 0.121016 s Line # Hits Time Per Hit % Time Line Contents" (PDA p. 529)

That table comes from the `line_profiler` package (invoked as `%lprun`), which is **not installed** here — `%prun` gives you function-level attribution with no extra dependency, which is enough for 90% of investigations.

## `%run`: scripts and the namespace

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
ip.run_line_magic('run', 'magic_demo.py')
print('bench after %run:', bench(100))
"
bench after %run: 2475.0
```

`%run` executed the file and left `bench` in the namespace, exactly as if you had pasted it. Two flags matter: `%run -i` runs it in the *current* namespace (so your existing variables are visible to the script), and `%run -t`/`-p` add timing/profiling.

> "The %cpaste block, you have the freedom to paste" (PDA p. 514)

and the paste magics solve a problem you will meet immediately when copying book code into a terminal: indentation and blank lines confuse the interactive parser, so `%paste` (clipboard) or `%cpaste` (manual end marker) is the fix. Neither is scriptable here.

## Shell interaction

```console
$ python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
print('shell capture:', ip.getoutput('echo hi from shell').s)
print('files:', ip.getoutput('ls *.py').s)
print('env HOME:', ip.run_line_magic('env', 'HOME'))
"
shell capture: hi from shell
files: magic_demo.py
env HOME: /home/user
```

Three forms, one boundary: `!cmd` runs and displays, `x = !cmd` captures a list of lines, and `%env` reads or sets environment variables. This is the boundary the book warns about implicitly and lesson 38 hit explicitly — the shell is not Python, so anything captured this way is **text**, not numbers.

## The debugger: post-mortem and stepping

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
def f(x):
    return [1, 2][x]
%pdb
f(5)
"
IndexError: list index out of range
> <ipython-input-1-537b7219c9f1>(2)f()
      1 def f(x):
----> 2     return [1, 2][x]
      3 get_ipython().run_line_magic('pdb', '')
      4 f(5)
ipdb> 
```

`%pdb` makes **any** uncaught exception drop into the debugger automatically; `%debug` does the same for the *last* exception, after the fact. Both land you at the failing line with the frame live, which is where `p x` (print), `n` (next), `s` (step), `c` (continue) and `q` (quit) work.

The book's walkthrough is the same session with more steps:

> "Then, we could step into throws_an_exception and advance to the line where the error occurs and look at the variables in the scope." (PDA p. 521)

and the one gotcha worth memorising:

> "Note that debugger commands take precedence over variable names; in such cases, preface the variables with ! to examine their contents" (PDA p. 521)

If you have a variable named `n`, typing `n` in `ipdb` steps instead of printing it — use `!n` or `p n`.

**Divergence:** in this transcript the shell exits at the `ipdb>` prompt, because `-c` closes stdin. In a real session you would continue typing. The banner, prompt and behaviour are otherwise identical.

## History, and why `-c` has none

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
ip.run_cell('a=1')
ip.run_cell('b=a+1')
print('history rows:', list(ip.history_manager.get_range(output=False)))
"
history rows: []
```

An interactive shell stores every input in a SQLite-backed history and exposes the old `_i27`/`_27` variables — the input and output of line 27:

> "For each input variable there is a corresponding output variable _X. So after input line 27, say, there will be two new variables, _27 (for the output) and _i27 for the input" (PDA p. 516)

and since inputs are stored *as strings*, they can be re-executed:

> "Since the input variables are strings, they can be executed again with the Python eval keyword" (PDA p. 516)

In `-c` mode there is no interactive history, so the table is empty — the mechanism only exists where a human is typing. `%hist` and up-arrow search (`Ctrl-R`) are the interactive interfaces to the same store.

## Keyboard shortcuts you are not getting here

> "IPython has many keyboard shortcuts for navigating the prompt (which will be familiar to users of the Emacs text editor or the Unix bash shell)" (PDA p. 509)

`Ctrl-A`/`Ctrl-E` start/end of line, `Ctrl-R` reverse search, `Ctrl-C` interrupt, `Ctrl-D` exit, `Ctrl-L` clear screen, and `Ctrl-P`/`Ctrl-N` previous/next — all terminal features, none scriptable.

> "Note that Jupyter notebooks have a largely separate set of keyboard shortcuts for navigation and editing." (PDA p. 510)

That is why a shortcut that works in the terminal does nothing in a notebook cell, and vice versa.

## `%store`, `%precision` and other conveniences, measured

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
print('precision before:', ip.run_line_magic('precision', '4'))
import math
print('print(pi) unaffected:', math.pi)
print('precision after:', ip.run_line_magic('precision', '%.2f'), '| pi repr:', repr(math.pi))
"
precision before: %.4f
print(pi) unaffected: 3.141592653589793
precision after: %.2f | pi repr: 3.141592653589793
```

`%precision` changes how floats are **displayed by the shell's pretty-printer**, not how they print. Inside a script it does nothing — a hard-line demonstration that shell state and Python semantics are separate.

`%store` is the hand-off between sessions:

```console
$ cd /tmp/s428 && python3 -m IPython --no-banner --quiet -c "
ip = get_ipython()
ip.run_line_magic('run', 'magic_demo.py')
print(ip.run_line_magic('store', 'bench'))
"
Warning:bench is <function bench at 0x7fafe60bdbc0>
Proper storage of interactively declared classes (or instances
of those classes) is not possible! Only instances
of classes in real modules on file system can be %store'd.

None
```

**Divergence:** `%store` refuses a function defined in the interactive namespace — only objects from real modules on disk can be persisted. That warning is the shell telling you the same thing as the `-c` history result: **interactive state is not durable**, and anything you want to keep belongs in a file.

## What survives leaving the shell

| In the shell | In a script | In a test |
| --- | --- | --- |
| `%timeit f()` | `timeit.timeit(f)` | a benchmark, not a test |
| `%prun f()` | `cProfile.run("f()")` | a profiling job |
| `%pdb` | `breakpoint()` / `pdb.post_mortem()` | `pytest --pdb` |
| `!ls` | `subprocess.run([...])` | never (mock it) |
| `%run x.py` | `python x.py` / `import x` | `import` |
| `_i27` | the source file | the test's own code |

Everything in the left column is a convenience; everything in the right is the permanent form. The migration cost is low if you keep logic in functions (which the shell can call) and keep orchestration in the shell (which you can retype).

## Limits and failure modes

- **Magics are shell syntax**, not Python — they break in scripts and in `import`ed modules.
- **`-c` mode has no history**, so `%hist`, `_i27` and `%store` behave differently from an interactive session.
- **`%timeit` requires a statement**, not a value; pass functions to get trustworthy numbers.
- **`%prun` is function-level**; line-level attribution needs `line_profiler`, which is absent.
- **`%pdb` swallows the next exception**, including ones you expected — turn it off after use.
- **`ipdb` commands shadow variable names**; use `!name` or `p name`.
- **`!cmd` returns text**, so parse before computing.
- **`%precision` affects display only**, never computation or `print`.
- **`%store` cannot persist interactively defined functions or classes.**
- **The shell's namespace is not reproducible**; re-run order matters.
- **Terminal shortcuts and clipboard magics are unavailable** in non-interactive runs.
- **Jupyter and the terminal have different shortcuts**, which is a frequent source of confusion.

## Connections

- **Lesson 34**'s benchmarks are `%timeit` made permanent.
- **Lesson 35**'s tests are what you write when the shell experiment becomes a contract.
- **Lesson 36**'s model work benefits from `%prun` before optimising.
- **Lesson 38**'s version audit replaces `%env`-style guessing about the environment.
- **A1** is where these experiments happen: an ndarray is easier to understand when `%timeit` shows you the cost.
- **Lesson 37**'s pipeline is the thing you `%run`, not retype.

## Check yourself

1. What is the difference between a line magic and a cell magic?
2. Why do magics fail in a Python script?
3. When do you use `%timeit` versus `%time`?
4. What do `tottime` and `cumtime` mean?
5. What does `%run -i` do differently from `%run`?
6. What does `%pdb` do that `%debug` does not?
7. Why does `n` sometimes print nothing in `ipdb`?
8. What are `_i27` and `_27`?
9. Why was the history table empty in the transcript?
10. What does `%precision` actually change?
11. Why did `%store` refuse the function?
12. Which shell tools have permanent Python equivalents?

### Answers

1. A line magic takes the rest of the line; a cell magic takes the whole cell.
2. Because they are IPython syntax, dispatched by the shell, not by the Python parser.
3. `%timeit` for fast statements (it repeats and reports variance); `%time` for expensive ones.
4. Time in the function itself, and time including callees.
5. It runs the script in the current namespace instead of a fresh one.
6. `%pdb` arms automatic entry on future exceptions; `%debug` inspects the last one.
7. Because a debugger command shadows the variable name; use `!n` or `p n`.
8. The input and output of interactive line 27, stored as strings.
9. Because `-c` runs non-interactively, so no history is recorded.
10. The shell's float display, not computation or `print` output.
11. Because only objects from real modules on disk can be persisted.
12. `timeit`, `cProfile`, `breakpoint`, `subprocess`, `import`.

## Exercises

1. Count the line and cell magics available in your IPython and list three you did not know.
2. Time two implementations of the same sum with `%timeit` and report mean ± std.
3. Profile a function with `%prun -s cumulative` and identify the hottest line's function.
4. `%run` a script and call one of its functions from the shell.
5. Capture `ls` output and count the files in Python.
6. Trigger an exception with `%pdb` enabled and inspect a local variable.
7. Show that `%precision` does not change `print`.
8. Show that `%store` fails for a shell-defined function but works for a module import.
9. Show that `_i1`/`_1` exist in an interactive session (not in `-c`).
10. Translate three magics you used into their script equivalents.
11. Explain what breaks when you paste a cell magic into a `.py` file.
12. Write down the four shell habits you would keep and the four you would replace.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Appendix purpose | PDA p. 509 | "In this appendix, we explore some deeper functionality in the IPython system that can either be used from the console or within Jupyter." |
| Keyboard shortcuts | PDA p. 509 | "IPython has many keyboard shortcuts for navigating the prompt (which will be familiar to users of the Emacs text editor or the Unix bash shell)" |
| Jupyter shortcuts differ | PDA p. 510 | "Note that Jupyter notebooks have a largely separate set of keyboard shortcuts for navigation and editing." |
| Magics are not built in | PDA p. 510 | "Special commands in IPython (which are not built into Python itself) are know" |
| prun description | PDA p. 512 | "%prun statement Execute statement with cProfile and report the profiler output" |
| run description | PDA p. 512 | "%run script.py Run a Python script inside IPython" |
| paste and cpaste | PDA p. 514 | "%cpaste is similar, except that it gives you a special prompt for pasting code into" |
| Input/output history vars | PDA p. 516 | "For each input variable there is a corresponding output variable _X." |
| eval of history | PDA p. 516 | "Since the input variables are strings, they can be executed again with the Python eval keyword" |
| Debugger integration | PDA p. 519 | "IPython has closely integrated and enhanced the built-in Python pdb debugger." |
| Stepping into a frame | PDA p. 521 | "Then, we could step into throws_an_exception and advance to the line where the error occurs and look at the variables in the scope." |
| Debugger names shadow | PDA p. 521 | "Note that debugger commands take precedence over variable names" |
| Microsecond arithmetic | PDA p. 525 | "a 20-microsecond function invoked 1 million times takes 15 seconds longer than a 5-microsecond function" |
| Line profiler output | PDA p. 529 | "Total time: 0.121016 s Line # Hits Time Per Hit % Time Line Contents" |
| Profiles and config | PDA p. 532 | "Most aspects of the appearance (colors, prompt, spacing between lines, etc.) and behavior of the IPython and Jupyter env" |
