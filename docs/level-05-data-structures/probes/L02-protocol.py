"""What the interpreter actually calls, and in what order, for a container class."""

print("== __len__ drives len(), bool() and truthiness")
class Bag:
    def __init__(self, items):
        self._items = list(items)

    def __len__(self):
        return len(self._items)

    def __getitem__(self, k):
        return self._items[k]

bag = Bag(["a", "b", "c"])
print("len(bag):", len(bag), "| bool(bag):", bool(bag), "| bool(Bag([])):", bool(Bag([])))
print("no __iter__, yet the for-loop works:", end=" ")
for item in bag:
    print(item, end=" ")
print()

print("\n== membership without __contains__ iterates")
class Loud(Bag):
    def __getitem__(self, k):
        print(f"   __getitem__({k})", end=" ")
        return super().__getitem__(k)

print("result:", "b" in Loud(["a", "b", "c"]))

print("\n== __len__ must return an int")
class BadLen:
    def __len__(self):
        return 3.0

try:
    len(BadLen())
except TypeError as e:
    print("len(BadLen()) ->", type(e).__name__, e)

print("\n== __eq__ silently removes __hash__")
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        return isinstance(other, Point) and (self.x, self.y) == (other.x, other.y)

print("Point.__hash__ is None:", Point.__hash__ is None)
try:
    hash(Point(1, 2))
except TypeError as e:
    print("hash(Point(1,2)) ->", type(e).__name__, e)
print("in a set:", end=" ")
try:
    {Point(1, 2)}
except TypeError as e:
    print(type(e).__name__, e)

class FrozenPoint(Point):
    def __hash__(self):
        return hash((self.x, self.y))

print("reinstated hash:", hash(FrozenPoint(1, 2)) == hash((1, 2)),
      "| set size:", len({FrozenPoint(1, 2), FrozenPoint(1, 2)}))

print("\n== repr, str and the fallback between them")
class Silent:
    def __repr__(self):
        return "Silent()"

class Chatty(Silent):
    def __str__(self):
        return "chatty"

print("repr(Silent()):", repr(Silent()), "| str(Silent()):", str(Silent()), "(fell back to __repr__)")
print("str(Chatty()):", str(Chatty()), "| repr(Chatty()):", repr(Chatty()))
