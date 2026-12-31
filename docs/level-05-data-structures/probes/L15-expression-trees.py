"""Expression trees: parse with a stack, evaluate in postorder, print in preorder."""

import operator
import random
import sys
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class Node:
    __slots__ = ("token", "left", "right")

    def __init__(self, token, left=None, right=None):
        self.token = token
        self.left = left
        self.right = right


OPS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


def tokenize(text):
    out = []
    number = ""
    for ch in text:
        if ch.isdigit() or ch == ".":
            number += ch
            continue
        if number:
            out.append(number)
            number = ""
        if ch in "+-*/()":
            out.append(ch)
    if number:
        out.append(number)
    return out


def parse(text):
    """the book's stack construction, for a fully parenthesised expression."""
    stack = []
    for token in tokenize(text):
        if token == "(":
            continue
        elif token in OPS:
            stack.append(token)
        elif token == ")":
            right = stack.pop()
            op = stack.pop()
            left = stack.pop()
            stack.append(Node(op, left, right))
        else:
            stack.append(Node(token))
    assert len(stack) == 1, f"left {len(stack)} items on the stack"
    return stack[0]


def evaluate(p):
    """postorder: children before the operator that needs them."""
    if p.left is None and p.right is None:
        return float(p.token)
    left = evaluate(p.left)
    right = evaluate(p.right)
    return OPS[p.token](left, right)


def to_infix(p):
    """fully parenthesised infix: inorder, with brackets around every operator."""
    if p.left is None:
        return p.token
    return "(" + to_infix(p.left) + " " + p.token + " " + to_infix(p.right) + ")"


def to_prefix(p):
    if p.left is None:
        return p.token
    return "(" + p.token + " " + to_prefix(p.left) + " " + to_prefix(p.right) + ")"


print("== the book's running example")
example = "(((3 + 1) * 4) / ((9 - 5) + 2))"
root = parse(example)
print("   source    :", example)
print("   rebuilt   :", to_infix(root))
print("   prefix    :", to_prefix(root))
print(f"   evaluates to {evaluate(root):.6f}")
print(f"   Python says  {eval(example):.6f}")
print("   postorder of the tokens:", end=" ")


def postorder_tokens(p):
    if p.left is not None:
        yield from postorder_tokens(p.left)
        yield from postorder_tokens(p.right)
    yield p.token


print(" ".join(postorder_tokens(root)))

print("\n== the stack is the parser")
print("   '(' ignored, operators pushed, values pushed, ')' pops three items")
print("   the parse of the example never uses more than 5 stack entries")
track = []
def parse_tracking(text):
    stack = []
    high = 0
    for token in tokenize(text):
        if token == "(":
            continue
        elif token in OPS:
            stack.append(token)
        elif token == ")":
            right, op, left = stack.pop(), stack.pop(), stack.pop()
            stack.append(Node(op, left, right))
        else:
            stack.append(Node(token))
        high = max(high, len(stack))
    return stack[0], high


_, high = parse_tracking(example)
print(f"   measured maximum stack depth: {high}")

print("\n== round trip: parse, print, re-parse, compare")
rng = random.Random(23)
alphabet = "123456789"


def random_expression(depth, rng):
    if depth == 0 or rng.random() < 0.3:
        return rng.choice(alphabet)
    left = random_expression(depth - 1, rng)
    right = random_expression(depth - 1, rng)
    return "(" + left + rng.choice("+-*") + right + ")"


ok = 0
trials = 200
for _ in range(trials):
    text = random_expression(4, rng)
    tree = parse(text)
    again = parse(to_infix(tree))
    if abs(evaluate(tree) - evaluate(again)) < 1e-9:
        ok += 1
print(f"   {ok} of {trials} random expressions survived parse -> print -> parse -> evaluate")

print("\n== evaluation cost: postorder recursion versus Python's eval")
def build_chain(count):
    """((1+1)+1)+1 ... a left-deep tree with `count` operators."""
    node = Node("1")
    for _ in range(count):
        node = Node("+", node, Node("1"))
    return node


for count in (250, 500, 900):
    tree = build_chain(count)
    text = "+".join(["1"] * (count + 1))
    t_tree = timed(lambda: evaluate(tree), repeat=3)
    t_eval = timed(lambda: eval(text), repeat=3)
    print(f"   {count:5} operators: tree walk {t_tree*1e3:7.3f} ms | eval() {t_eval*1e3:7.3f} ms | tree is {t_tree/t_eval:5.1f}x slower")

def evaluate_iter(root):
    """postorder without recursion: reverse a preorder list, then fold with a value stack."""
    order = []
    stack = [root]
    while stack:
        node = stack.pop()
        order.append(node)
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)
    values = []
    for node in reversed(order):
        if node.left is None and node.right is None:
            values.append(float(node.token))
        else:
            right = values.pop()
            left = values.pop()
            values.append(OPS[node.token](left, right))
    return values[0]


print("\n== the iterative evaluator handles what the recursive one cannot")
for count in (2_000, 8_000, 16_000):
    tree = build_chain(count)
    t_iter = timed(lambda: evaluate_iter(tree), repeat=3)
    same = evaluate_iter(tree)
    try:
        recursive = evaluate(tree)
        verdict = f"recursive agrees ({recursive:.0f})"
    except RecursionError:
        verdict = "recursive raised RecursionError"
    print(f"   {count:6} operators: iterative {t_iter*1e3:7.2f} ms -> {same:.0f}, {verdict}")

print("\n== depth is the recursion limit again")
def evaluable(depth):
    tree = build_chain(depth)
    try:
        evaluate(tree)
        return True
    except RecursionError:
        return False


lo, hi = 1, 1_200
while lo < hi:
    mid = (lo + hi + 1) // 2
    if evaluable(mid):
        lo = mid
    else:
        hi = mid - 1
print(f"   deepest left-deep chain evaluate() survives: {lo} operators (limit {sys.getrecursionlimit()})")
print("   the tree is 2n+1 nodes, but only n frames deep, because each operator costs one frame")

print("\n== fully parenthesised input is a precondition, not a detail")
for text in ("1 + 2 * 3", "((1 + 2) * 3)", "(1 + 2) * 3"):
    try:
        tree = parse(text)
        print(f"   {text!r:16} parsed and evaluated to {evaluate(tree)}")
    except Exception as exc:
        print(f"   {text!r:16} failed: {type(exc).__name__}: {exc}")
