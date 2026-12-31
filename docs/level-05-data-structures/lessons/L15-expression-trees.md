# Expression trees: one structure, three traversals, and a stack

GTG spends the rest of Chapter 8 turning traversals into machinery. The chapter's observation is that the same tree can be *written* in several orders, which is why a traversal is not just a way of visiting nodes but a way of encoding meaning:

> "It is not possible to reconstruct a general tree, given only the preorder sequence of elements" (GTG p. 339)

— and the repair is to make the structure explicit: "The parenthetic string representation P(T) of tree T is recursively defined as follows." (GTG p. 339) Once parentheses are in the string, a traversal can rebuild the tree; without them, information is lost. Every format question in this lesson is a question about which traversal the format preserves.

The same idea applied to a file system gives the chapter's canonical postorder example: "The recursive computation of disk space is emblematic of a postorder traversal" (GTG p. 340) — you cannot total a directory until its children are totalled.

And the general mechanism that unifies all of it is the Euler tour template, where "hook previsit and hook postvisit may be overridden by subclasses" (GTG p. 343). Every order in L14 is an Euler tour that prints at a different moment.

## The expression tree

> "Each internal node must store a string that defines a binary operator" (GTG p. 348)

and each leaf holds a value. The structure *is* the parenthesisation: `(((3 + 1) * 4) / ((9 - 5) + 2))` is a tree whose shape encodes the order of operations, with no precedence rules needed anywhere.

Evaluation is postorder:

> "The numeric evaluation of an expression tree can be accomplished with a simple application of a postorder traversal." (GTG p. 350)

> "If we know the values represented by the two subtrees of an internal position, we can calculate the result of the computation that position designates." (GTG p. 350)

```console
$ python3 docs/level-05-data-structures/probes/L15-expression-trees.py
== the book's running example
   source    : (((3 + 1) * 4) / ((9 - 5) + 2))
   rebuilt   : (((3 + 1) * 4) / ((9 - 5) + 2))
   prefix    : (/ (* (+ 3 1) 4) (+ (- 9 5) 2))
   evaluates to 2.666667
   Python says  2.666667
   postorder of the tokens: 3 1 + 4 * 9 5 - 2 + /
```

Three things to notice. The rebuilt string is **identical** to the input, so the tree lost nothing. The prefix form is the same tree read preorder — Polish notation is just a traversal. And the postorder token sequence `3 1 + 4 * 9 5 - 2 + /` is reverse Polish notation: it can be evaluated with a value stack and no recursion at all, which is what makes RPN the format of choice for stack machines.

## The parser is a stack

> "we rely on a bottom-up construction algorithm" (GTG p. 351)

> "The algorithm uses a stack S while scanning tokens of the input expression E" (GTG p. 351)

The rule is three lines: push values, push operators, and on `)` pop three items, build a node, push it back. Left parentheses are ignored, which is the trick that makes it work on fully parenthesised input only.

```console
== the stack is the parser
   '(' ignored, operators pushed, values pushed, ')' pops three items
   the parse of the example never uses more than 5 stack entries
   measured maximum stack depth: 5
```

**Five** entries, for a nested expression: the stack depth measures the *breadth* of pending work, not the depth of the tree. This is L09's stack doing structural work rather than arithmetic.

The precondition is not decorative:

```console
== fully parenthesised input is a precondition, not a detail
   '1 + 2 * 3'      failed: AssertionError: left 5 items on the stack
   '((1 + 2) * 3)'  parsed and evaluated to 9.0
   '(1 + 2) * 3'    failed: AssertionError: left 3 items on the stack
```

Unparenthesised input does not silently evaluate to the wrong answer — it leaves five items on the stack and the assertion fires. That is the good failure mode: the parser refuses to guess what precedence would have meant. Adding precedence means adding precedence *parsing* (a shunting-yard or a recursive-descent stage), which is a different algorithm, not a patch to this one.

## Round trips: 200 for 200

A structure that can be printed and re-parsed has to be exactly faithful, so the probe tests it as a property rather than on one example:

```console
== round trip: parse, print, re-parse, compare
   200 of 200 random expressions survived parse -> print -> parse -> evaluate
```

Two hundred random expressions, four levels deep, each parsed, printed fully parenthesised, re-parsed and re-evaluated to a matching float. This is the cheapest correctness net in the level: it catches every error in the printer, the tokenizer and the parser at once, and it is why the parenthetic representation is specified recursively in the book.

## The recursion limit, one operator at a time

```console
== depth is the recursion limit again
   deepest left-deep chain evaluate() survives: 997 operators (limit 1000)
   the tree is 2n+1 nodes, but only n frames deep, because each operator costs one frame
```

**997** — the same ceiling L04 measured at 995 for plain recursion, with the difference being how many frames the interpreter has already spent. A left-deep chain of n operators is 2n+1 nodes but only n frames deep, and the size of the tree is irrelevant: a *balanced* expression with a million operators would evaluate in about 40 frames.

The consequence is practical, because left-deep chains are what naive parsers produce for `1+1+1+...`:

```console
== the iterative evaluator handles what the recursive one cannot
     2000 operators: iterative    0.78 ms -> 2001, recursive raised RecursionError
     8000 operators: iterative    4.28 ms -> 8001, recursive raised RecursionError
    16000 operators: iterative    5.38 ms -> 16001, recursive raised RecursionError
```

The iterative evaluator — reverse a preorder list, then fold with a value stack — handles 16,000 operators in 5.4 ms while the recursive version dies at 998. That is the difference between a teaching implementation and one that can read a generated source file.

## The surprise: the tree walk is faster than `eval()`

```console
== evaluation cost: postorder recursion versus Python's eval
     250 operators: tree walk   0.095 ms | eval()   0.140 ms | tree is   0.7x slower
     500 operators: tree walk   0.231 ms | eval()   0.302 ms | tree is   0.8x slower
     900 operators: tree walk   0.446 ms | eval()   0.636 ms | tree is   0.7x slower
```

The ratio is below 1 — the tree walk is *faster* than `eval()` on the equivalent string, at every size. The column heading says "tree is Xx slower" and the numbers contradict it, which is worth keeping rather than tidying away: the probe's arithmetic is float addition through a dict lookup, while `eval()` pays a compile step and then executes bytecode for a chain of additions.

The lesson is not "don't use `eval`" — it is that the complexity comparison is not the whole comparison. Both are linear; one has a larger constant. And for real use, neither this tree nor `eval()` is the right tool: `ast.parse` plus a visitor gives you the tree without writing the parser, which is exactly the trade this lesson has just made explicit.

## Divergences and caveats

| The book | Here |
| --- | --- |
| `×` and `−` in the example expression | `*` and `-` used so the probe's tokenizer stays ASCII |
| The book's `ExpressionTree` uses `LinkedBinaryTree` positions | A standalone `Node` with `left`/`right`, so the measurement is not confounded by position objects |
| `evaluate` described as postorder | Implemented recursively *and* iteratively, with the recursion ceiling measured |
| Fully parenthesised input assumed | Tested: the parse fails loudly on `1 + 2 * 3` |
| The book's `parenthesize` prints during traversal | The probe builds the string and re-parses it, which is a stronger check |

## Limits of this lesson

- **No precedence parsing.** Shunting-yard and recursive descent are described but not implemented; the parser handles fully parenthesised input only.
- **Numeric tokens only**, with no unary minus, exponentiation or variables.
- **No `ast`/`sympy` comparison** — the lesson notes `ast.parse` as the practical alternative but does not measure against it.
- **Euler tour is cited, not re-measured**; L14 verified the 2n−1 count.
- **Recursion ceiling measured in CPython 3.11**; the constant 997 is machine-specific, the phenomenon is not.

## Connections

- **L09** provides the stack that parses; this is its most natural application so far.
- **L14** established the four orders; here preorder is the string format, postorder is evaluation, and inorder is the fully parenthesised print.
- **L13** established the recursion ceiling; this lesson shows it truncating a working evaluator.
- **L17** generalises the Euler-tour template to cursor-based traversal.
- **L22–L24** use the same parse/evaluate discipline for search trees.
- **L31** revisits `eval()` as a security problem rather than a performance one.

## Questions this lesson should let you answer

1. Why does an expression tree need no precedence rules?
2. Which traversal evaluates an expression, and why?
3. Which traversal produces prefix notation, and which produces postfix?
4. What role does the stack play in the parser, and how deep does it get?
5. Why must the input be fully parenthesised, and how does the parser fail otherwise?
6. What does a 200-of-200 round-trip test prove that one example does not?
7. Why does a left-deep chain of n operators cost n stack frames?
8. How would you evaluate an expression too deep to recurse on?
9. Why was the tree walk faster than `eval()` here?
10. What would you need to add to support `1 + 2 * 3`?

## Exercises

1. Build the tree for `(((3+1)*4)/((9-5)+2))` by hand and by the stack parser; compare.
2. Print it in fully parenthesised infix, prefix and postfix.
3. Evaluate it and check against `eval`.
4. Measure the parser's maximum stack depth on three expressions.
5. Generate 200 random expressions and confirm the round trip.
6. Build a left-deep chain and find where `evaluate` raises.
7. Write the iterative evaluator and run it on 16,000 operators.
8. Make the parser reject `1 + 2 * 3` with a clear message.
9. Extend the parser with a precedence table and test `1 + 2 * 3`.
10. Measure the tree walk against `ast.parse` on a 10,000-operator expression.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Preorder alone cannot rebuild | GTG p. 339 | "It is not possible to reconstruct a general tree, given only the preorder sequence of elements" |
| Parenthetic representation | GTG p. 339 | "The parenthetic string representation P(T) of tree T is recursively defined as follows." |
| Postorder for totals | GTG p. 340 | "The recursive computation of disk space is emblematic of a postorder traversal" |
| Euler tour hooks | GTG p. 343 | "hook previsit and hook postvisit may be overridden by subclasses" |
| Operators at internal nodes | GTG p. 348 | "Each internal node must store a string that defines a binary operator" |
| Postorder evaluates | GTG p. 350 | "The numeric evaluation of an expression tree can be accomplished with a simple application of a postorder traversal." |
| Why postorder works | GTG p. 350 | "If we know the values represented by the two subtrees of an internal position, we can calculate the result of the computation that position designates." |
| Bottom-up parse | GTG p. 351 | "we rely on a bottom-up construction algorithm" |
| The stack in the parser | GTG p. 351 | "The algorithm uses a stack S while scanning tokens of the input expression E" |

All nine quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L15-expression-trees.py`.
