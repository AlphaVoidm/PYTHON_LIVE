import keyword, sys, array, tracemalloc

print("== reserved words")
print("kwlist:", len(keyword.kwlist), "soft:", keyword.softkwlist)

print("\n== names are references")
a = [1, 2, 3]
b = a
b.append(4)
print("a after b.append(4):", a, "| same object:", a is b, "| id equal:", id(a) == id(b))
b = b + [5]
print("after rebinding b = b + [5]: a:", a, "| b:", b, "| same object:", a is b)

print("\n== identity vs equality")
print("1 == 1.0:", 1 == 1.0, "| 1 is 1.0:", 1 is 1.0)
x = 256
y = 256
print("256 cached:", x is y)
x = 257
y = 257
print("257 cached:", x is y)
print("small int cache bounds:", end=" ")
for v in (-6, -5, 0, 256, 257):
    p, q = int(str(v)), int(str(v))
    print(f"{v}:{p is q}", end="  ")
print()

print("\n== string interning")
print("literal literals:", "hello" is "hello")
print("built at runtime:", "".join(["hel", "lo"]) is "hello")
print("interned on request:", sys.intern("".join(["hel", "lo"])) is "hello")

print("\n== hashability")
print("hash((1,2)):", hash((1, 2)))
try:
    hash([1, 2])
except TypeError as e:
    print("hash([1,2]) ->", type(e).__name__, e)

print("\n== iterable vs iterator")
data = [1, 2, 4, 8]
try:
    next(data)
except TypeError as e:
    print("next(data) ->", type(e).__name__, e)
i = iter(data)
print("iter(data):", type(i).__name__, "| next:", next(i), next(i))
print("iter(i) is i:", iter(i) is i)

print("\n== laziness, measured")
n = 1_000_000
tracemalloc.start()
lst = [k * k for k in range(n)]
peak_list = tracemalloc.get_traced_memory()[1]
del lst
tracemalloc.reset_peak()
gen = (k * k for k in range(n))
total = sum(gen)
peak_gen = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"list comprehension peak: {peak_list / 1e6:.1f} MB")
print(f"generator peak: {peak_gen / 1e6:.3f} MB, sum = {total}")
print("getsizeof(generator):", sys.getsizeof((k for k in range(10))))

print("\n== pointers per element")
base = sys.getsizeof([])
print("empty list:", base, "| 100-element list:", sys.getsizeof([0] * 100),
      "| per slot:", (sys.getsizeof([0] * 100) - base) / 100)
arr = array.array("q", range(1000))
print("array('q', 1000):", sys.getsizeof(arr),
      "| per item:", (sys.getsizeof(arr) - 64) / 1000, "| itemsize:", arr.itemsize)
print("list of 1000 distinct ints:", sys.getsizeof([10**20 + k for k in range(1000)]))
print("bytearray(1000):", sys.getsizeof(bytearray(1000)))
