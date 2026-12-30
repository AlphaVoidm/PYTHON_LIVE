# Testing data code

Data code fails differently from ordinary code. A function can return a `Series` with the right values, the right order, the right index and the **wrong dtype** — and every naive equality check will pass or crash depending on what "equality" means for that type. This lesson is the Cookbook's testing recipe, run against real `pytest` here.

The book opens with why a test is worth the keystrokes:

> "Tests are often the first thing code reviewers look at when considering code changes (when contributing to pandas, tests are a must!). After a change with an accompanying test has been accepted, that same test will be re-run for any subsequent code changes, ensuring that your code base continues to work as expected over time. Generally, properly constructed tests can help your code base scale out, while mitigating the risk of regressions as you develop new features." (PCB p. 341)

and names the tool:

> "The pandas library exposes utilities that make writing tests for your pd.Series and pd.DataFrame objects possible through the pd.testing module" (PCB p. 341)

## Why `assertEqual` cannot work

```console
$ python3 -c "
import pandas as pd
def numbers(): return pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
r = numbers(); e = pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
print('elementwise =='); print(r == e)
print('bool() of that:', end=' ')
try:
    print(bool(r == e))
except Exception as ex:
    print(type(ex).__name__, str(ex)[:60])
"
elementwise ==
0    True
1    True
2    <NA>
dtype: boolean
bool() of that: ValueError The truth value of a Series is ambiguous. Use a.empty, a.ite
```

`==` on a Series is **element-wise**, and with a nullable dtype the result is a `boolean` Series containing `<NA>`. `unittest`'s `assertEqual` wants a single truth value; a Series cannot give one:

> "However, pandas overloads the equality operator for a pd.Series, so that instead of returning True or False, you actually get back another pd.Series with an element-wise comparison." (PCB p. 343)

> "Since testing frameworks don't know what to make of this, you will have to reach for custom functions in the pd.testing namespace." (PCB p. 343)

## The four assertions you need

| Call | Compares | Fails on |
| --- | --- | --- |
| `tm.assert_series_equal(a, b)` | values, index, dtype, name | any of them, and reports which |
| `tm.assert_frame_equal(a, b)` | values, row index, column index, dtypes | any of them |
| `Series.equals(other)` | values and index, dtype-aware | returns `False`, no message |
| `assert (a == b).all()` | values | crashes on `NA`, ignores dtype |

`equals` is for control flow (it returns a bool); `assert_*` is for tests (it raises with a diagnosis). Never use `.all()` on a nullable comparison — `<NA>.all()` propagates uncertainty into a silent pass or a confusing error.

## A working test file

```console
$ python3 -m pytest -q test_calc.py
.....                                                                    [100%]
5 passed in 0.31s
```

The file behind that output:

```python
import pandas as pd
import pandas.testing as tm
import pytest
from calc import some_cool_numbers

def test_series_equal():
    result = some_cool_numbers()
    expected = pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
    tm.assert_series_equal(result, expected)

def test_dtype_mismatch_fails():
    with pytest.raises(AssertionError) as exc:
        tm.assert_series_equal(some_cool_numbers(),
                               pd.Series([42, 555, pd.NA], dtype=pd.Int32Dtype()))
    assert "dtype" in str(exc.value)

def test_index_mismatch():
    a = pd.DataFrame({"x": [1, 2]}, index=["a", "b"])
    b = pd.DataFrame({"x": [1, 2]}, index=["a", "c"])
    with pytest.raises(AssertionError):
        tm.assert_frame_equal(a, b)

def test_float_tolerance():
    a = pd.Series([0.1 + 0.2]); b = pd.Series([0.3])
    with pytest.raises(AssertionError):
        tm.assert_series_equal(a, b, check_exact=True)
    tm.assert_series_equal(a, b, rtol=1e-9)
```

Two of those tests are *negative* tests: they assert that the comparison tool detects a difference. Tests of your data code should include those, because a test helper that always passes is worse than no test.

**Divergence:** the book writes these tests with `unittest.TestCase` and a `suite()`/`TextTestRunner` harness (PCB p. 342). `pytest` is installed here (9.2.0) and is the modern default: plain functions, `assert` statements, `pytest.raises` for expected failures. The assertion functions are identical; only the harness differs.

## What the failures tell you

A dtype mismatch is the failure that ordinary `assertEqual` would have reported as a mystery. Here pandas names it:

```console
$ python3 -c "
import pandas as pd, pandas.testing as tm
r = pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
try:
    tm.assert_series_equal(r, pd.Series([42, 555, pd.NA], dtype=pd.Int32Dtype()))
except AssertionError as ex:
    print('\n'.join(str(ex).splitlines()[:4]))
"
Attributes of Series are different

Attribute "dtype" are different
[left]:  Int64
```

A value mismatch is reported with the percentage differing and the offending positions:

```console
$ python3 -c "
import pandas as pd, pandas.testing as tm
r = pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
try:
    tm.assert_series_equal(r, pd.Series([42, 556, pd.NA], dtype=pd.Int64Dtype()))
except AssertionError as ex:
    print('\n'.join(str(ex).splitlines()[:5]))
"
Series are different

Series values are different (50.0 %)
[index]: [0, 1, 2]
[left]:  [42, 555]
```

The book walks through exactly this diagnostic:

> "Within the test failure traceback, pandas is telling us that the data types of the compared objects are not the same." (PCB p. 345)

> "Both of these functions know how to handle potentially different row indexes, column indexes, values, and missing value semantics, and will report back informative errors to the test runner if expectations are not met." (PCB p. 345)

An index mismatch is a first-class failure, not a value failure:

```console
$ python3 -c "
import pandas as pd, pandas.testing as tm
a = pd.DataFrame({'x':[1,2]}, index=['a','b'])
b = pd.DataFrame({'x':[1,2]}, index=['a','c'])
try:
    tm.assert_frame_equal(a, b)
except AssertionError as ex:
    print(str(ex).splitlines()[0])
"
DataFrame.index are different
```

That distinction matters enormously in data work: the same numbers under different labels are *different data*, and a test that ignores labels would pass while the join silently misaligns.

### The knobs, and when each is legitimate

```console
$ python3 -c "
import pandas as pd, pandas.testing as tm
r = pd.Series([42, 555, pd.NA], dtype=pd.Int64Dtype())
a = pd.DataFrame({'x':[1,2],'y':[3,4]}, index=['a','b'])
b = pd.DataFrame({'y':[3,4],'x':[1,2]}, index=['a','b'])
print('check_like (column order ignored):', tm.assert_frame_equal(a, b, check_like=True) is None)
print('row order ignored too:', tm.assert_frame_equal(a, a.iloc[::-1], check_like=True) is None)
print('check_dtype=False:', tm.assert_series_equal(r, pd.Series([42,555,pd.NA], dtype='Int32'), check_dtype=False) is None)
print('check_names=False:', tm.assert_series_equal(r, pd.Series([42,555,pd.NA], dtype='Int64', name='other'), check_names=False) is None)
print('rtol/atol on floats:', tm.assert_series_equal(pd.Series([0.1+0.2]), pd.Series([0.3]), rtol=1e-9) is None)
"
check_like (column order ignored): True
row order ignored too: True
check_dtype=False: True
check_names=False: True
rtol/atol on floats: True
```

Each knob is a statement about what your contract is:

- **`check_like=True`** means "the order of rows and columns is not part of the contract" — right for a set-like result, wrong for a time series.
- **`check_dtype=False`** means "the numeric type is not part of the contract" — usually wrong, because dtype changes propagate (`int8` overflow, `Int64` vs `int64` nullability).
- **`check_names=False`** means "the label is not part of the contract" — fine for intermediate values, never for outputs.
- **`rtol`/`atol`** means "floating-point equality is impossible" — the correct default for any computed float, and the reason `0.1 + 0.2` should never be compared with `check_exact=True` in real code.

**Rule of thumb:** start with the strictest call and relax a knob only with a comment saying why. The failure messages are good enough that a strict test tells you exactly what drifted.

## Testing the things data code gets wrong

Ordinary unit tests check return values. Data code needs four more categories, and each is a one-liner with `pd.testing`:

1. **Shape and columns** — `assert_frame_equal(result[["a","b"]], expected)` fails loudly if a column vanished.
2. **Index integrity** — compare against an expected index, or assert `result.index.is_monotonic_increasing` and `is_unique`.
3. **Nullability** — assert the dtype explicitly; a silent cast from `Int64` to `float64` (because one `NA` crept in) is a classic production bug.
4. **Determinism** — run the function twice and `assert_frame_equal(run1, run2)`; a groupby that depends on dict ordering or a sample without a seed will fail this and nowhere else.

A test suite that covers those four catches most of what actually breaks in a data pipeline, and it costs about ten lines per function.

## Limits and failure modes

- **`==` is element-wise**; never use it in an `assert` without reduction.
- **`.all()` on a nullable comparison can hide `NA`**, and `bool(Series)` raises.
- **`Series.equals` returns a bool with no diagnosis**; fine for control flow, poor for tests.
- **`assert_series_equal` checks dtype and name by default** — that is a feature.
- **`check_dtype=False` hides nullability changes**, which are usually bugs.
- **`check_like=True` ignores row and column order**, so it cannot catch ordering regressions.
- **Float comparisons need `rtol`/`atol`**; `check_exact=True` on computed floats is a false-negative factory.
- **`pytest.raises` is required to test failures**; a test helper that cannot fail is not a test.
- **The book's `unittest` harness still works**, but `pytest` is installed and simpler.
- **`hypothesis` is not installed**, so property-based testing is described, not demonstrated.
- **A test on synthetic data proves the code, not the data**; still test the real fixture at least once.

## Connections

- **Lesson 23**'s macrodata pipeline is exactly the kind of code this lesson tests: parsing, indexing, alignment.
- **Lesson 26**'s pivot tables are the common source of column-order churn — `check_like` territory.
- **Lesson 29**'s resampling changes index type (timestamps versus periods), which `assert_*_equal` catches.
- **Lesson 34**'s dtype discipline is what makes `check_dtype=True` a useful test rather than an obstacle.
- **Lesson 36**'s model inputs must be stable across runs; determinism tests are the guard.
- **Lesson 37**'s capstone applies this suite to a whole pipeline.

## Check yourself

1. Why does `unittest.assertEqual` fail on two equal Series?
2. What does `==` return for a nullable Series, and why does that break `assert`?
3. Which function compares two Series and reports the difference?
4. What four things does `assert_series_equal` check by default?
5. What does `check_like=True` ignore?
6. When is `check_dtype=False` defensible?
7. Why is `rtol=` needed for float columns?
8. What does `Series.equals` give you that `assert_series_equal` does not?
9. Why should a data test suite include a negative test?
10. What does a determinism test protect against?
11. What does an index mismatch failure look like?
12. What replaces `unittest`'s suite runner here, and does the assertion API change?

### Answers

1. Because `==` returns an element-wise Series, and a Series has no single truth value.
2. A `boolean` Series that may contain `<NA>`; `bool()` then raises "truth value is ambiguous".
3. `pandas.testing.assert_series_equal`.
4. Values, index, dtype and name (for frames: values, row index, column index, dtypes).
5. The order of the index and of the columns.
6. Only when the numeric type genuinely is not part of the contract — rarely, because dtype changes propagate.
7. Because binary floats cannot represent most decimals exactly, so `0.1 + 0.2 != 0.3`.
8. A plain boolean for control flow, with no exception and no message.
9. Because a test helper that never fails gives false confidence; you must prove it detects drift.
10. Non-deterministic ordering, unseeded sampling, or hash-order dependence in a groupby.
11. `DataFrame.index are different` — a first-class failure, not a value comparison.
12. `pytest`; the `pd.testing` assertion functions are unchanged.

## Exercises

1. Show `==` returning a boolean Series and `bool()` raising.
2. Write `test_series_equal` for a function returning an `Int64` Series and run it.
3. Add a test that expects a dtype mismatch and asserts the message mentions `dtype`.
4. Compare two frames whose only difference is column order, with and without `check_like`.
5. Compare two frames whose row order differs and state what `check_like` did.
6. Show `check_names=False` passing where the default fails.
7. Show `0.1 + 0.2` failing `check_exact=True` and passing with `rtol=1e-9`.
8. Write an index-integrity test using `is_monotonic_increasing` and `is_unique`.
9. Write a determinism test that runs your function twice and compares the frames.
10. Convert one `unittest` test from the book's style into a `pytest` function.
11. Test a function that returns an empty frame and say which knobs you needed.
12. Write the four-category checklist for a new data function.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Why tests matter | PCB p. 341 | "Tests are often the first thing code reviewers look at when considering code changes" |
| Regression protection | PCB p. 341 | "Generally, properly constructed tests can help your code base scale out, while mitigating the risk of regressions as you develop new features." |
| pd.testing module | PCB p. 341 | "The pandas library exposes utilities that make writing tests for your pd.Series and pd.DataFrame objects possible through the pd.testing module" |
| unittest example | PCB p. 342 | "class MyTests(unittest.TestCase):" |
| Elementwise equality | PCB p. 343 | "pandas overloads the equality operator for a pd.Series, so that instead of returning True or False, you actually get back another pd.Series with an element-wise comparison." |
| Frameworks confused | PCB p. 343 | "Since testing frameworks don’t know what to make of this, you will have to reach for custom functions in the pd.testing namespace." |
| assert_series_equal | PCB p. 343 | "For pd.Series comparison, pd.testing.assert_series_equal is the right tool for the job" |
| Intentional failure | PCB p. 344 | "For completeness, let’s trigger an intentional failure and review the output" |
| Dtype diagnosis | PCB p. 345 | "Within the test failure traceback, pandas is telling us that the data types of the compared objects are not the same." |
| assert_frame_equal | PCB p. 345 | "the equivalent method for a pd.DataFrame is pd.testing.assert_frame_equal" |
| What the asserters handle | PCB p. 345 | "Both of these functions know how to handle potentially different row indexes, column indexes, values, and missing value semantics, and will report back informative errors to the test runner if expectations are not met." |
