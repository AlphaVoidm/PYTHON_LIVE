import sys, array

print("== shallow size vs real memory")
ints = [10**20 + k for k in range(1000)]
print("list slots:", sys.getsizeof(ints), "| one int:", sys.getsizeof(ints[0]),
      "| slots + ints:", sys.getsizeof(ints) + 1000 * sys.getsizeof(ints[0]))
empty = array.array("q")
full = array.array("q", bytes(8000))
small = array.array("q", range(1000))
print("empty array:", sys.getsizeof(empty), "| 1000 via bytes:", sys.getsizeof(full),
      "| 1000 appended:", sys.getsizeof(small), "| itemsize:", small.itemsize)
print("list of 1000 small ints:", sys.getsizeof([7] * 1000), " (slots only; the int is shared)")

print("\n== scopes")
x = "global"


def reads_global():
    return x


def rebinds_locally():
    x = "local"
    return x


def declares_global():
    global x
    x = "changed"
    return x


print("reads_global:", reads_global())
print("rebinds_locally:", rebinds_locally(), "| global still:", x)
print("declares_global:", declares_global(), "| global now:", x)

try:
    def unbound():
        return x + x  # reads x before any local assignment exists
    del_me = None
except Exception as e:
    print("unexpected:", e)


def before_assignment():
    print("x is", x)   # this line reads the global
    x = 1               # ...but this makes x local for the whole function


try:
    before_assignment()
except UnboundLocalError as e:
    print("before_assignment ->", type(e).__name__, e)

try:
    undefined_name
except NameError as e:
    print("undefined ->", type(e).__name__, e)

print("\n== closures and nonlocal")
def counter():
    n = 0
    def bump():
        nonlocal n
        n += 1
        return n
    return bump

c = counter()
print("closure cells:", [cell.cell_contents for cell in c.__closure__])
print("bump three times:", c(), c(), c())
print("freevars:", c.__code__.co_freevars, "| varnames:", c.__code__.co_varnames)

print("\n== the class-body scope quirk")
class Box:
    values = [1, 2, 3]
    doubled = [v * 2 for v in values]        # works: iterable is resolved in class scope
    try:
        squares = [v * v for v in values]     # works too
    except NameError:
        squares = None

class Box2:
    size = 3
    try:
        bad = [size for _ in range(3)]        # comprehension body cannot see class scope
    except NameError as exc:
        bad = f"NameError: {exc}"

print("Box.doubled:", Box.doubled, "| Box2.bad:", Box2.bad)

print("\n== namespaces are dictionaries")
import math
naive = {"pi": 3}
print("globals() is a dict:", type(globals()).__name__, "| 'math' in globals():", "math" in globals())
print("vars(math) has pi:", "pi" in vars(math), "| locals() of a function:", end=" ")
def local_view():
    a_local = 1
    return sorted(locals())
print(local_view())
