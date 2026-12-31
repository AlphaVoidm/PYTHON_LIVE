"""Overloading, inheritance and the method resolution order, as the interpreter applies them."""

print("== __add__, __radd__, __iadd__")
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        print("   __add__ called", end=" ")
        if isinstance(other, Money):
            return Money(self.cents + other.cents)
        return NotImplemented

    def __radd__(self, other):
        print("   __radd__ called", end=" ")
        return Money(self.cents + int(other))

    def __iadd__(self, other):
        print("   __iadd__ called", end=" ")
        self.cents += other.cents
        return self

    def __repr__(self):
        return f"Money({self.cents})"

a, b = Money(100), Money(250)
print("\na + b:", a + b)
print("0 + a:", 0 + a)
print("unsupported a + 5:", end=" ")
try:
    a + 5
except TypeError as e:
    print("->", type(e).__name__, e)
original = Money(100)
alias = original
alias += Money(50)
print("\nafter alias += Money(50):", original, "| same object:", original is alias)

print("\n== the MRO decides which method wins")
class Node:
    def describe(self):
        return "Node"

class Tagged(Node):
    def describe(self):
        return "Tagged(" + super().describe() + ")"

class Cached(Node):
    def describe(self):
        return "Cached(" + super().describe() + ")"

class Both(Tagged, Cached):
    def describe(self):
        return "Both(" + super().describe() + ")"

print("MRO:", [c.__name__ for c in Both.__mro__])
print("Both().describe():", Both().describe())
print("super() inside Both goes to:", Both.__mro__[1].__name__)

print("\n== isinstance follows the MRO, and ABCs check structure")
from collections.abc import Sequence, MutableSequence

print("Both() is a Node:", isinstance(Both(), Node), "| both bases:", issubclass(Both, (Tagged, Cached)))

class Deck:
    def __len__(self):
        return 3

    def __getitem__(self, k):
        return ["a", "b", "c"][k]

print("a plain class registered as Sequence? ", isinstance(Deck(), Sequence))
Sequence.register(Deck)
print("after Sequence.register(Deck):       ", isinstance(Deck(), Sequence))
print("but issubclass(Deck, list):", issubclass(Deck, list))

class RealDeck(MutableSequence):
    def __init__(self, items):
        self._items = list(items)

    def __getitem__(self, k):
        return self._items[k]

    def __setitem__(self, k, v):
        self._items[k] = v

    def __delitem__(self, k):
        del self._items[k]

    def __len__(self):
        return len(self._items)

    def insert(self, k, v):
        self._items.insert(k, v)

real = RealDeck([1, 2, 3])
real.append(4)
print("MutableSequence gave append/remove/__contains__ for free:", list(real), "| 3 in real:", 3 in real)

print("\n== attributes an instance does not have cost a class lookup")
class Config:
    retries = 3

    def __init__(self):
        self.name = "prod"

c = Config()
print("c.__dict__ before any lookup:", c.__dict__, "| vars(c):", vars(c))
print("c.retries:", c.retries, "| 'retries' in c.__dict__:", "retries" in c.__dict__)
c.retries = 5
print("after c.retries = 5 -> c.__dict__:", c.__dict__, "| class value intact:", Config.retries)
print("namespace types: instance", type(c.__dict__).__name__, "| class", type(vars(Config)).__name__)
