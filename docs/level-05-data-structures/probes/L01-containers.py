print("== hashability is recursive")
try:
    hash((1, [2]))
except TypeError as e:
    print("hash((1, [2])) ->", type(e).__name__, e)
print("tuple as dict key:", {(1, 2): "ok"}[(1, 2)])
d = {}
try:
    d[[1]] = "no"
except TypeError as e:
    print("d[[1]] = ... ->", type(e).__name__, e)

print("\n== equality and hash decide membership")
weird = {1: "int", 1.0: "float", True: "bool"}
print("dict with 1, 1.0, True:", weird, "| it kept", len(weird), "key")
print("1 in weird:", 1 in weird, "| 1.0 in weird:", 1.0 in weird, "| True in weird:", True in weird)
print("hash(1) == hash(1.0) == hash(True):", hash(1) == hash(1.0) == hash(True))

print("\n== the for-loop protocol, by hand")
data = [1, 2, 4, 8]
it = iter(data)
while True:
    try:
        item = next(it)
    except StopIteration:
        break
    print("consumed", item, end="; ")
print("done")

print("\n== views are live")
stock = {"apples": 3, "pears": 1}
keys, values = stock.keys(), stock.values()
print("before:", list(keys), list(values), "| type:", type(keys).__name__)
stock["plums"] = 7
print("after mutating the dict:", list(keys), list(values))

print("\n== comprehension flavours")
n = 5
print("list:", [k * k for k in range(n)])
print("set:", {k * k for k in range(n)})
print("dict:", {k: k * k for k in range(n)})
print("generator:", (k * k for k in range(n)))
print("types:", type([k for k in range(n)]).__name__,
      type({k for k in range(n)}).__name__,
      type({k: k for k in range(n)}).__name__,
      type((k for k in range(n))).__name__)

print("\n== the same objects reachable twice")
rows = [[0] * 3] * 2
rows[0][0] = 99
print("rows built by repetition:", rows, "| shared row:", rows[0] is rows[1])
rows2 = [[0] * 3 for _ in range(2)]
rows2[0][0] = 99
print("rows built by comprehension:", rows2, "| shared row:", rows2[0] is rows2[1])

print("\n== copy depth")
import copy
inner = [1, 2]
shallow = copy.copy([inner])
deep = copy.deepcopy([inner])
inner.append(3)
print("shallow sees the change:", shallow, "| deep does not:", deep)
