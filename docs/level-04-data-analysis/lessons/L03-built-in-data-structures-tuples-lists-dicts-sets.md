# Built-in data structures: tuples, lists, dicts, sets

You could learn pandas without ever writing a dictionary. You would not get far, because a DataFrame is made of them: columns are a dict of arrays, a record is a dict of values, `groupby` keys are tuples, and every `read_csv` argument you pass is a keyword dict. The book says why this chapter exists before the library chapters do: "While add-on libraries like pandas and NumPy add advanced computational functionality for larger datasets, they are designed to be used together with Python's built-in data manipulation tools." (PDA p. 47).

"Python's data structures are simple but powerful. Mastering their use is a critical part of becoming a proficient Python programmer." (PDA p. 47). This lesson is that mastery, at the depth the rest of the level needs — and with the costs measured, because "simple" is not the same as "free".

## Tuples: the immutable sequence

"A tuple is a fixed-length, immutable sequence of Python objects which, once assigned, cannot be changed." (PDA p. 47).

```console
$ python3 -c "
tup = tuple(['foo', [1, 2], True])
print('tuple:', tup)
try:
    tup[1] = 5
except TypeError as e:
    print('assignment:', type(e).__name__, '-', e)
tup[1].append(3)
print('inner list mutated:', tup)
"
tuple: ('foo', [1, 2], True)
assignment: TypeError - 'tuple' object does not support item assignment
inner list mutated: ('foo', [1, 2, 3], True)
```

Read that twice. The tuple refused to have a new object placed in slot 1, yet the object *in* slot 1 changed. Immutability is shallow, and the book warns about exactly this: "While the objects stored in a tuple may be mutable themselves, once the tuple is created it's not possible to modify which object is stored in each slot" (PDA p. 48).

This matters later for a boring, practical reason: **a tuple can be a dictionary key and a set element; a list cannot** — because its hash would change under you. MultiIndex levels in lesson 21 are tuples for the same reason.

### Building and combining

```console
$ python3 -c "
print('concat:', (4, None, 'foo') + (6, 0) + ('bar',))
print('repeat:', ('foo', 'bar') * 3)
"
concat: (4, None, 'foo', 6, 0, 'bar')
repeat: ('foo', 'bar', 'foo', 'bar', 'foo', 'bar')
```

Note the trailing comma in `('bar',)`: `('bar')` is a string in parentheses, `('bar',)` is a one-element tuple. That comma has cost every Python programmer an afternoon at least once.

"Note that the objects themselves are not copied, only the references to them." (PDA p. 49) — so `('foo', 'bar') * 3` gives six references to two strings, not six new strings.

### Unpacking, which you will use constantly

```console
$ python3 -c "
values = 1, 2, 3, 4, 5
a, b, *rest = values
print('a,b,rest:', a, b, rest)
a, b = 1, 2
a, b = b, a
print('swap:', a, b)
print('count/index:', (1, 2, 2, 3).count(2), (1, 2, 2, 3).index(2))
"
a,b,rest: 1 2 [3, 4, 5]
swap: 2 1
count/index: 2 1
```

Three things worth naming:

- `a, b = b, a` swaps without a temporary variable, because the right-hand side is packed into a tuple first.
- `*rest` collects "everything else" as a **list**, not a tuple.
- "This rest bit is sometimes something you want to discard; there is nothing special about the rest name." (PDA p. 50) — hence the convention `a, b, *_ = values`, which says "I do not care about the rest" to the next reader.

Iterating over pairs of pairs is the form you will meet in pandas-adjacent code, because that is what `.items()` yields:

```console
$ python3 -c "
seq = [(1, 2, 3), (4, 5, 6), (7, 8, 9)]
for a, b, c in seq:
    print(f'a={a}, b={b}, c={c}')
"
a=1, b=2, c=3
a=4, b=5, c=6
a=7, b=8, c=9
```

`count` and `index` are the only two methods tuples have, and they are the two you need for lookups by value (`index` returns the *first* match and raises `ValueError` if there is none — the same trap pandas' `.index` avoids by never raising).

## Lists: the mutable sequence

"In contrast with tuples, lists are variable length and their contents can be modified in place. Lists are mutable." (PDA p. 51).

```console
$ python3 -c "
b_list = ['foo', 'peekaboo', 'baz']
b_list.insert(1, 'red')
print('insert:', b_list)
print('pop(2):', b_list.pop(2), '->', b_list)
b_list.append('foo')
b_list.remove('foo')
print('remove first \'foo\':', b_list)
x = [4, None, 'foo']
x.extend([7, 8, (2, 3)])
print('extend:', x)
"
insert: ['foo', 'red', 'peekaboo', 'baz']
pop(2): peekaboo -> ['foo', 'red', 'baz']
remove first 'foo': ['red', 'baz', 'foo']
extend: [4, None, 'foo', 7, 8, (2, 3)]
```

`pop` takes an **index** and returns the value; `remove` takes a **value** and returns `None`, deleting the first match. Mixing them up is a classic:

```console
$ python3 -c "print([10, 20, 30].remove(20))"
None
```

That printed nothing useful and yet the list changed. If you need to know what was deleted, use `pop` with the index.

### The costs, measured

> "insert is computationally expensive compared with append, because references to subsequent elements have to be shifted internally to make room for the new element." (PDA p. 52)

How expensive, on this machine?

```console
$ python3 -c "
import time
n = 20000
t = time.perf_counter()
x = []
for i in range(n): x.append(i)
print('append:', round((time.perf_counter()-t)*1000, 1), 'ms')
t = time.perf_counter()
y = []
for i in range(n): y.insert(0, i)
print('insert(0):', round((time.perf_counter()-t)*1000, 1), 'ms')
"
append: 1.2 ms
insert(0): 66.0 ms
```

Fifty-five times slower for the same 20,000 elements — and that ratio grows with `n`, because `append` is amortised O(1) and `insert(0)` is O(n). The book's remedy is a library one: "If you need to insert elements at both the beginning and end of a sequence, you may wish to explore collections.deque, a double-ended queue, which is optimized for this purpose and found in the Python Standard Library." (PDA p. 52).

The same measurement kills the other habit:

> "Note that list concatenation by addition is a comparatively expensive operation since a new list must be created and the objects copied over." (PDA p. 53)

```console
$ python3 -c "
import time
chunks = [list(range(1000)) for _ in range(300)]
t = time.perf_counter()
everything = []
for c in chunks: everything.extend(c)
print('extend:', round((time.perf_counter()-t)*1000, 1), 'ms', len(everything))
t = time.perf_counter()
out = []
for c in chunks: out = out + c
print('concat:', round((time.perf_counter()-t)*1000, 1), 'ms', len(out))
"
extend: 1.8 ms 300000
concat: 202.8 ms 300000
```

A hundred times slower, doing the same thing, because every `+` allocates a new 300,000-element list. "Using extend to append elements to an existing list, especially if you are building up a large list, is usually preferable." (PDA p. 53).

This is the first performance lesson of the level, and it is the one that generalises: **in a loop, prefer a method that grows a buffer to an expression that builds a new object.** Lesson 34 will say the same thing about `apply` versus vectorised operations.

### Slicing, and one transcript trap

> "While the element at the start index is included, the stop index is not included, so that the number of elements in the result is stop - start." (PDA p. 54)

```console
$ python3 -c "
seq = [7, 2, 3, 7, 5, 6, 0, 1]
print('seq[1:5]:', seq[1:5])
print('seq[-4:]:', seq[-4:])
print('seq[::2]:', seq[::2])
print('seq[::-1]:', seq[::-1])
seq2 = [7, 2, 3, 7, 5, 6, 0, 1]
seq2[3:5] = [6, 3]
print('slice assignment:', seq2)
"
seq[1:5]: [2, 3, 7, 5]
seq[-4:]: [5, 6, 0, 1]
seq[::2]: [7, 3, 5, 0]
seq[::-1]: [1, 0, 6, 5, 7, 3, 2, 7]
slice assignment: [7, 2, 3, 6, 3, 6, 0, 1]
```

Compare `seq[::2]` here with the book's `[7, 3, 3, 0]`: **different, because the book mutated `seq` first** with `seq[3:5] = [6, 3]` before printing. Same code, same interpreter, different state. This is the smallest possible demonstration of why a transcript without its preceding context is worthless — and why lesson 37's script will be re-runnable rather than a list of remembered steps.

Slice *assignment* is the sharp edge: `seq2[3:5] = [6, 3]` replaces two elements with two, but it does not have to. Assigning a longer list grows the list; assigning to a step (`seq[::2] = [...]`) requires an exact length match or raises.

### Sorting: `sort` mutates, `sorted` copies

```console
$ python3 -c "
a = [7, 2, 5, 1, 3]
a.sort()
print('sorted in place:', a)
print('sorted() copy:', sorted([7, 1, 2, 6, 0, 3, 2]))
"
sorted in place: [1, 2, 3, 5, 7]
sorted() copy: [0, 1, 2, 2, 3, 6, 7]
```

`list.sort()` returns `None` — deliberately, so that `x = a.sort()` fails loudly instead of silently binding `None`. And sorting is **stable**, which is a property you can rely on to do multi-key ordering in two passes:

```console
$ python3 -c "
rows = [('b', 2), ('a', 2), ('c', 1)]
print(sorted(rows))
print(sorted(rows, key=lambda r: r[1]))
print(sorted(rows, key=lambda r: (r[1], r[0])))
"
[('a', 2), ('b', 2), ('c', 1)]
[('c', 1), ('b', 2), ('a', 2)]
[('c', 1), ('a', 2), ('b', 2)]
```

The second line is the stability proof: sorting by the second element left `('b', 2)` before `('a', 2)`, because that was their input order. pandas' `sort_values` is stable in the same way, and lesson 10 uses it.

## Dictionaries: the structure everything is built on

"The dictionary or dict may be the most important built-in Python data structure." (PDA p. 55). It is also the literal model of a DataFrame: column name → column data.

```console
$ python3 -c "
d1 = {'a': 'some value', 'b': [1, 2, 3, 4]}
d1[7] = 'an integer'
print('dict:', d1)
print(\"'b' in d1:\", 'b' in d1, \"| 'z' in d1:\", 'z' in d1)
print('pop returns:', d1.pop('b'), '->', d1)
d1.update({'a': 'changed', 'c': 12})
print('after update:', d1)
print('get missing:', d1.get('nope'), '| get default:', d1.get('nope', 0))
"
dict: {'a': 'some value', 'b': [1, 2, 3, 4], 7: 'an integer'}
'b' in d1: True | 'z' in d1: False
pop returns: [1, 2, 3, 4] -> {'a': 'some value', 7: 'an integer'}
after update: {'a': 'changed', 7: 'an integer', 'c': 12}
get missing: None | get default: 0
```

Three habits from those six lines:

1. **`in` on the dict checks keys**, not values.
2. "You can merge one dictionary into another using the update method" (PDA p. 57) — and it mutates in place, overwriting existing keys.
3. "get by default will return None if the key is not present, while pop will raise an exception." (PDA p. 58). `d[k]` raises `KeyError`; `d.get(k)` returns `None`; `d.get(k, default)` returns your default. Choosing between them is choosing whether a missing key is an error or an expected case — the same decision pandas forces on you with `.loc` versus `.get`/`reindex` in lesson 9.

### Grouping with `setdefault`, the four-line `groupby`

```console
$ python3 -c "
by_letter = {}
for word in ['apple', 'bat', 'bar', 'atom', 'book']:
    by_letter.setdefault(word[0], []).append(word)
print('setdefault grouping:', by_letter)
print('zip -> dict:', dict(zip(['one', 'two'], [1, 2])))
"
setdefault grouping: {'a': ['apple', 'atom'], 'b': ['bat', 'bar', 'book']}
zip -> dict: {'one': 1, 'two': 2}
```

That is lesson 24's `groupby` in miniature: a dict of lists keyed by a derived value. pandas does it in one call, with the same result — and when you understand the four lines, you understand what `groupby` is doing underneath and why its output is an index made of those keys.

### Keys must be hashable

> "While the values of a dictionary can be any Python object, the keys generally have to be immutable objects like scalar types (int, float, string) or tuples" (PDA p. 59)

```console
$ python3 -c "
try:
    hash((1, 2, [2, 3]))
except TypeError as e:
    print('unhashable:', e)
print('insertion order kept:', list({3: 'c', 1: 'a', 2: 'b'}))
"
unhashable: unhashable type: 'list'
insertion order kept: [3, 1, 2]
```

The book's `hash("string")` and `hash((1, 2, (2, 3)))` examples show numeric values that differ between runs and Python builds — hash randomisation for strings exists to stop denial-of-service attacks. Never persist or compare a `hash()` value.

The second line is the more useful fact: **dicts preserve insertion order** (guaranteed since Python 3.7). That is why `list(df.columns)` and `df.columns.tolist()` are the same order you created, and why reordering a dict is a real operation rather than a no-op.

## Sets: uniqueness with algebra

```console
$ python3 -c "
a = {1, 2, 3, 4, 5}; b = {3, 4, 5, 6, 7, 8}
print('union:', a | b)
print('intersection:', a & b)
print('difference:', a - b)
print('symmetric:', a ^ b)
print('subset:', {1, 2} <= a, '| superset:', a >= {1, 2})
print('dedupe:', set([1, 1, 2, 3, 3, 3]))
"
union: {1, 2, 3, 4, 5, 6, 7, 8}
intersection: {3, 4, 5}
difference: {1, 2}
symmetric: {1, 2, 6, 7, 8}
subset: True | superset: True
dedupe: {1, 2, 3}
```

"The union of these two sets is the set of distinct elements occurring in either set." (PDA p. 60). The set's real job in data work is not algebra but **membership at speed**:

```console
$ python3 -c "
import time
data_list = list(range(100000)); data_set = set(data_list)
t = time.perf_counter(); 99999 in data_list
print('list:', round((time.perf_counter()-t)*1e6, 1), 'us')
t = time.perf_counter(); 99999 in data_set
print('set: ', round((time.perf_counter()-t)*1e6, 1), 'us')
"
list: 536.5 us
set:  1.1 us
```

Two orders of magnitude, on 100,000 elements. Every "filter rows whose ID is in this list of 50,000 IDs" job should be a set, not a list — pandas' `.isin()` accepts a set for exactly this reason (lesson 9).

"Like dictionary keys, set elements generally must be immutable, and they must be hashable" (PDA p. 61) — so `set` of lists fails, and `frozenset` exists for the case where you need a set that can itself be a key:

```console
$ python3 -c "print('frozenset hashable:', hash(frozenset([1, 2])) == hash(frozenset([2, 1])))"
frozenset hashable: True
```

### In-place set operations

```console
$ python3 -c "
a = {1, 2, 3, 4, 5}; b = {3, 4, 5, 6, 7, 8}
c = a.copy(); c |= b
print('in-place union:', c)
"
in-place union: {1, 2, 3, 4, 5, 6, 7, 8}
```

`|=`, `&=`, `-=` mutate the left set instead of building a new one. For the size of sets you meet in data cleaning this is irrelevant; for a million-element set in a loop it is not.

## The sequence functions

```console
$ python3 -c "
print('enumerate:', list(enumerate(['a', 'b'])))
print('enumerate start=1:', list(enumerate(['a', 'b'], start=1)))
print('zip:', list(zip([1, 2, 3], ['one', 'two'])))
print('reversed:', list(reversed(range(5))))
"
enumerate: [(0, 'a'), (1, 'b')]
enumerate start=1: [(1, 'a'), (2, 'b')]
zip: [(1, 'one'), (2, 'two')]
reversed: [4, 3, 2, 1, 0]
```

Two sharp edges hide in that output:

- **`zip` stops at the shortest input.** Three names and two values gives two pairs, silently. `itertools.zip_longest` is the fix when the mismatch is a bug you want to see.
- "Keep in mind that reversed is a generator (to be discussed in some more detail later), so it does not create the reversed sequence until materialized (e.g., with list or a for loop)." (PDA p. 63) — which is why `list(...)` is wrapped around it here.

"The sorted function returns a new sorted list from the elements of any sequence" (PDA p. 62), and unlike `list.sort` it works on anything iterable, including a string, a dict's keys, or a pandas Index.

## Comprehensions

"List comprehensions are a convenient and widely used Python language feature." (PDA p. 63). They are also the syntax you will read most often in other people's data code:

```console
$ python3 -c "
words = ['apple', 'bat', 'bar', 'atom', 'book']
print('comprehension:', [w.upper() for w in words if len(w) > 3])
print('dict comprehension:', {w: len(w) for w in words})
print('set comprehension:', {len(w) for w in words})
print('nested:', [[len(w) for w in group] for group in [['a', 'bb'], ['ccc']]])
"
comprehension: ['APPLE', 'ATOM', 'BOOK']
dict comprehension: {'apple': 5, 'bat': 3, 'bar': 3, 'atom': 4, 'book': 4}
set comprehension: {3, 4, 5}
nested: [[1, 2], [3]]
```

The set form is the one the book uses to answer a real question — "how many distinct word lengths are there?" — and it offers the functional alternative too:

```console
$ python3 -c "
strings = ['a', 'as', 'bat', 'car', 'dove', 'python']
print('map(len):', set(map(len, strings)))
"
map(len): {1, 2, 3, 4, 6}
```

`set(map(f, xs))` and `{f(x) for x in xs}` are the same computation. Prefer the comprehension: it reads left to right, it can filter inline, and it does not require you to remember that `map` returns an iterator.

## Where pandas inherits all of this

| Built-in | pandas descendant | What is preserved |
| --- | --- | --- |
| `dict` | `Series`, `DataFrame` columns | key → values, insertion order |
| `list` of `dict` | `pd.DataFrame(...)` | each dict is a row |
| `tuple` | MultiIndex level values | hashability, so it can be an index key |
| `set` | `.unique()`, `.isin()` | membership at speed, no duplicates |
| `sorted(key=...)` | `sort_values(by=...)` | stability |

```console
$ python3 -c "
import pandas as pd
s = pd.Series({'a': 10, 'b': 20})
print(s)
print('index from dict keys:', s.index.tolist())
df = pd.DataFrame([{'name': 'apple', 'n': 1}, {'name': 'bat', 'n': 2}])
print(df)
u = pd.Series(['a', 'a', 'b']).unique()
print('unique returns:', type(u).__name__, list(u))
"
a    10
b    20
dtype: int64
index from dict keys: ['a', 'b']
    name  n
0  apple  1
1    bat  2
unique returns: ArrowStringArray ['a', 'b']
```

The dict's keys became the Series index, with the same order — alignment in lesson 9 is built on that. The list of dicts became rows, with a new integer index, because the dicts did not share keys in a meaningful order.

And there is a divergence in the last line: in pandas 1.4 (the book's version), `.unique()` returns a NumPy array, so `type(u).__name__` would be `ndarray`. pandas 3 returns the column's own array type — here `ArrowStringArray`. The values are the same; the object is not. If your code does `u.tolist()` you are fine either way, and if it does `u.dtype` you are not.

## Limits and failure modes

- **`tuple` immutability is shallow.** A tuple holding a list can have that list mutated; only the slot is frozen.
- **`a, b = b, a` is not atomic** in any concurrency sense; it is just tuple packing, and Python threads can interleave between bytecodes.
- **`remove` returns `None`**, `pop` returns the value, and `list.sort()` returns `None`. Three APIs that look alike and are not.
- **Slices copy**; on a 10-million-element list, `x[1:]` is a 10-million-element allocation. Use an index or an iterator if you only need to read.
- **`zip` silently truncates** to the shortest input.
- **`hash()` of a string changes between processes** (hash randomisation); never persist it.
- **Set iteration order is not insertion order**, and looks arbitrary across runs. If order matters, sort it.
- **Dict/set membership is fast; list membership is linear.** The measurement above is the reason, not a micro-optimisation.
- **This lesson does not cover `collections`** beyond mentioning `deque`; the Python level did, and `defaultdict`, `Counter` and `namedtuple` are what you reach for before writing your own.

## Connections

- **Lesson 2**'s aliasing section is the same object model seen from the other side: mutability is what makes `b = a` dangerous.
- **Lesson 8** builds `Series` and `DataFrame` out of exactly these two structures (dict and list of dicts).
- **Lesson 9** turns `in` versus `get` into `.loc` versus `.reindex`.
- **Lesson 10** uses `sorted`'s stability for multi-key ordering.
- **Lesson 21** needs tuples to be hashable, because MultiIndex levels are keys.
- **Lesson 24**'s `groupby` is the four-line `setdefault` loop, vectorised.

## Check yourself

1. Why can a tuple hold a list, and what happens when you mutate that list?
2. What does `*rest` collect, and what type is it?
3. Why is `list.insert(0, x)` in a loop a performance bug, and what is the fix?
4. What is the difference between `pop` and `remove` on a list?
5. Why does `x = a.sort()` leave `x` as `None`?
6. What does `d.get(k)` return when `k` is missing, and what does `d[k]` do?
7. Why can't a list be a dict key, and what can you use instead?
8. Why is `set` membership so much faster than `list` membership?
9. What does `zip([1,2,3], ['a','b'])` return, and why is that worth knowing?

### Answers

1. The tuple freezes the slots (which object is in each position), not the objects themselves; the list inside can be mutated in place, and that change is visible through the tuple.
2. The remaining elements as a **list**, after the explicitly named ones.
3. Every insert at position 0 shifts all existing elements right, so the loop is O(n²); use `append` plus a reverse at the end, or `collections.deque`.
4. `pop(i)` takes an index, removes and returns the element. `remove(v)` takes a value, removes the first match, returns `None`.
5. Because `list.sort()` sorts in place and returns `None` on purpose, so the mistake fails immediately rather than silently producing a second list.
6. `None`. `d[k]` raises `KeyError`.
7. Because its hash would change when it is mutated, and dict lookup depends on the hash being stable. Use a tuple, or a `frozenset` for a set-like key.
8. A set is a hash table: membership is a hash lookup, roughly constant time. A list is scanned linearly from the front.
9. A list of two pairs; `zip` stops at the shortest input, which hides length mismatches instead of raising them.

## Exercises

1. Build a tuple containing a list, mutate the list, and explain why the tuple "changed".
2. Time `append` versus `insert(0)` at n = 10,000, 20,000 and 40,000. Does the ratio stay constant? What does that tell you about the complexity?
3. Write the four-line `setdefault` grouping, then produce the same result with a dict comprehension and with `collections.defaultdict`.
4. Turn a list of 100,000 integers into a list and a set, and measure `in` for an element at the end. Then measure for an element that is not present.
5. Sort a list of `(name, score)` tuples by score descending, keeping ties in name order, using a single `key=` function.
6. Explain, without running it, what `seq[1:5]` is for `seq = [7, 2, 3, 7, 5, 6, 0, 1]`, then check. Then explain why the book's transcript shows something different.
7. Build a `DataFrame` from a dict of lists and from a list of dicts, and compare the index of each. Which one preserved your keys, and why?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Built-ins are still the substrate | PDA p. 47 | "While add-on libraries like pandas and NumPy add advanced computational functionality for larger datasets, they are designed to be used together with Python’s built-in data manipulation tools." |
| Why learn them | PDA p. 47 | "Python’s data structures are simple but powerful. Mastering their use is a critical part of becoming a proficient Python programmer." |
| Tuples are immutable | PDA p. 47 | "A tuple is a fixed-length, immutable sequence of Python objects which, once assigned, cannot be changed." |
| Immutability is shallow | PDA p. 48 | "While the objects stored in a tuple may be mutable themselves, once the tuple is created it’s not possible to modify which object is stored in each slot" |
| Repetition copies references | PDA p. 49 | "Note that the objects themselves are not copied, only the references to them." |
| The rest name is arbitrary | PDA p. 50 | "This rest bit is sometimes something you want to discard; there is nothing special about the rest name." |
| Lists are mutable | PDA p. 51 | "In contrast with tuples, lists are variable length and their contents can be modified in place. Lists are mutable." |
| insert is expensive | PDA p. 52 | "insert is computationally expensive compared with append, because references to subsequent elements have to be shifted internally to make room for the new element." |
| deque for both ends | PDA p. 52 | "If you need to insert elements at both the beginning and end of a sequence, you may wish to explore collections.deque, a double-ended queue, which is optimized for this purpose and found in the Python Standard Library." |
| Concatenation copies | PDA p. 53 | "Note that list concatenation by addition is a comparatively expensive operation since a new list must be created and the objects copied over." |
| extend beats plus | PDA p. 53 | "Using extend to append elements to an existing list, especially if you are building up a large list, is usually preferable." |
| Half-open slicing | PDA p. 54 | "While the element at the start index is included, the stop index is not included, so that the number of elements in the result is stop - start." |
| Dicts are the important one | PDA p. 55 | "The dictionary or dict may be the most important built-in Python data structure." |
| update merges in place | PDA p. 57 | "You can merge one dictionary into another using the update method" |
| get versus pop | PDA p. 58 | "get by default will return None if the key is not present, while pop will raise an exception." |
| Keys must be hashable | PDA p. 59 | "While the values of a dictionary can be any Python object, the keys generally have to be immutable objects like scalar types (int, float, string) or tuples" |
| Union semantics | PDA p. 60 | "The union of these two sets is the set of distinct elements occurring in either set." |
| Set elements must be hashable | PDA p. 61 | "Like dictionary keys, set elements generally must be immutable, and they must be hashable" |
| sorted returns a new list | PDA p. 62 | "The sorted function returns a new sorted list from the elements of any sequence" |
| reversed is lazy | PDA p. 63 | "Keep in mind that reversed is a generator (to be discussed in some more detail later), so it does not create the reversed sequence until materialized (e.g., with list or a for loop)." |
| Comprehensions | PDA p. 63 | "List comprehensions are a convenient and widely used Python language feature." |
