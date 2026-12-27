# Project Vision: An Interactive Python Learning Codex

> **Status:** Master vision received 2026-12-27. This document is the
> project's governing context. **No implementation has been started.**
> Development proceeds in gated phases (see `PHASE_PLAN.md`); each phase
> requires explicit user review and approval before the next begins.
> The technology stack in §7 is a *proposal*, not an approved decision.

## 1. Project Overview

Build a comprehensive, interactive educational platform dedicated to teaching
Python programming — a personal learning environment that takes the learner
from Python fundamentals to advanced proficiency, including its underlying
logic, internal behaviour, advanced concepts, and practical applications.

This is **not** another conventional tutorial website, documentation viewer,
or collection of copied programming lessons.

It combines:

- the depth of a well-written programming textbook,
- the accuracy of official technical documentation,
- the engagement of an interactive learning application, and
- the flexibility of an AI-powered educational assistant.

The platform should teach how Python works, why it behaves the way it does,
how its concepts relate to one another, and how to apply that knowledge when
writing real programs. The ultimate objective is genuine Python proficiency,
not memorising syntax or reproducing examples.

## 2. Educational Philosophy

The quality of teaching is the most important aspect of this project. The AI
must act as an actual technical educator — not retrieve paragraphs from books,
shorten them, and present them as lessons. It must synthesise reliable sources
into original explanations that make difficult concepts understandable.

Every concept should be explained sufficiently without overwhelming the
learner. Principles:

### Conceptual understanding
Explain the underlying logic behind every important concept. Not just what a
feature does, but: why it exists, what problem it solves, how it works, what
happens when it is executed, how it relates to other Python concepts, and
when/why programmers should use it.

### Appropriate depth
Detailed enough for complete understanding, without unnecessary length.
Avoid superficial explanations, unexplained terminology, unnecessary
repetition, and information overload. Introduce advanced details when they
contribute to understanding; establish prerequisites before using unfamiliar
concepts.

### Technical accuracy
Factual correctness is a fundamental requirement. Explanations must be
verified against authoritative documentation and reliable references.
Examples must be tested whenever possible. Version-dependent behaviour must
be identified. The platform must never invent Python behaviour, APIs,
technical rules, or unsupported explanations.

### Practical understanding
Theory connected to programming through meaningful examples, experiments,
code tracing, debugging, and exercises.

### Knowledge retention
Help the learner understand, remember, apply, and independently reason about
concepts — not merely recognise them.

## 3. Knowledge Sources and Research Methodology

The knowledge base is constructed from multiple high-quality books, the
official Python documentation, and carefully selected technical references.

**Primary references**

1. *Python Crash Course*, 3rd Edition — Eric Matthes.
2. *Fluent Python*, 2nd Edition — Luciano Ramalho.
3. *Effective Python*, 3rd Edition — Brett Slatkin.
4. *Python Cookbook*, 3rd Edition — David Beazley & Brian K. Jones.
5. *The Quick Python Book*, 4th Edition — Naomi Ceder.
6. *Learning Scientific Programming with Python*, 2nd Edition — Christian Hill.

**Supplementary references**

7. *Automate the Boring Stuff with Python*, 2nd Edition — Al Sweigart.
8. *Python Programming for the Absolute Beginner*, 3rd Edition — Michael Dawson.

**Official technical sources**

- Official Python documentation; Python Tutorial; Python Language Reference;
  Python Standard Library documentation; Python Data Model documentation;
  Python Developer's Guide; CPython implementation documentation and source
  code when necessary.

The AI may research topics online to supplement the references, following a
source-quality hierarchy: official documentation and authoritative technical
references take priority over blogs, forums, and informal tutorials. Books
provide conceptual explanations, alternative teaching approaches, practical
examples, and deeper insights.

The AI must **synthesise** information into original educational material
rather than copy and paste source content. All sources must be legally
accessible and used according to their licensing and copyright restrictions
(this applies in particular to PDFs held in this repository: they are
references for synthesis and traceability, not material to reproduce or
redistribute in lessons). Traceability between educational claims and their
supporting references must be maintained.

## 4. Curriculum Scope

Python, comprehensively, from fundamentals to advanced proficiency,
including (initial scope, not a limitation):

- Python philosophy, history, interpreter, and execution model.
- Variables, names, objects, references, and memory concepts.
- Built-in data types; numbers, strings, booleans, and operators.
- Expressions and evaluation.
- Conditional statements and loops.
- Lists, tuples, sets, dictionaries, and ranges.
- Mutability, immutability, identity, equality, and hashing.
- Functions, arguments, scopes, closures, and recursion.
- Comprehensions, iterables, iterators, and generators.
- Modules, packages, imports, and environments.
- Exception handling and debugging.
- Filesystem operations and file handling.
- Object-oriented programming; classes, inheritance, composition,
  properties, and descriptors.
- Python's data model and special methods.
- Decorators and context managers.
- Functional programming.
- Type annotations and static type checking.
- Advanced iteration and metaprogramming.
- Concurrency, threading, multiprocessing, and asynchronous programming.
- Standard library and essential modules.
- Testing, logging, debugging, and code quality.
- Performance, profiling, and memory management.
- Packaging, dependency management, and project architecture.
- Networking, APIs, and database integration.
- CPython internals and implementation details.
- Python C API and alternative Python implementations.

The curriculum must establish prerequisites and relationships between topics
instead of treating every concept as an isolated lesson, and must be able to
expand systematically.

## 5. Interactive Learning Experience

Interactivity is one of the highest priorities. The platform must not feel
like reading a static textbook. The learner should explore concepts,
manipulate examples, observe execution, and discover how Python behaves.

- **Interactive Code Laboratory** — write and execute Python code; modify
  examples; experiment with inputs; predict outputs before execution;
  observe errors and understand their causes; compare alternative
  implementations.
- **Visual Code Execution** — where appropriate, demonstrate variable
  assignments, object references, memory relationships, function calls and
  stack frames, scope and namespaces, iteration, recursion, object mutation,
  and execution flow.
- **Interactive Diagrams** — visual representations of complex relationships,
  algorithms, data structures, and execution behaviour.
- **Knowledge Challenges** — multiple-choice questions, code tracing,
  predict-the-output exercises, debugging challenges, conceptual questions,
  practical programming tasks, and advanced problem-solving exercises.
  Exercises test actual understanding, not memorisation.
- **Progressive Learning** — adapt based on demonstrated understanding:
  concepts the learner struggles with receive additional explanation and
  practice; previously learned concepts reappear in appropriate revision.

## 6. Visual Identity and Design Direction

A distinctive **pixel-art** visual identity: visually appealing, immersive,
interactive, and memorable — inspired by carefully designed pixel-art games
and sophisticated creative web experiences, with a coherent identity across
the whole experience (not merely pixelated icons on an ordinary dashboard).

Possible elements: pixel-art environments and illustrations, custom
characters, interactive environments and exploration, animated transitions,
carefully designed visual feedback, interactive concept maps, rich code
visualisations, creative navigation and learning progression, subtle visual
effects and lighting, responsive layouts.

Pixel art must not compromise readability of technical content or usability
of the code laboratory. Avoid generic AI-generated website aesthetics,
unnecessary visual clutter, excessive glassmorphism, and decorative effects
that do not contribute to the experience. Balance creativity with
readability, usability, accessibility, and performance.

## 7. Technical Direction (Proposed — Not Yet Approved)

Initial proposed stack, to be confirmed or revised in the technology-stack
phase based on actual requirements, compatibility, security, performance,
and maintainability. It is **not** an instruction to install everything:

- Next.js (App Router), React, TypeScript (strict), Tailwind CSS + custom CSS
- shadcn/ui for reusable accessible components
- GSAP + ScrollTrigger; Lenis for optional smooth scrolling
- Three.js / React Three Fiber / Drei for selected 3D experiences; GLSL when appropriate
- Next.js Image for image optimisation
- Monaco Editor for interactive code editing
- Pyodide for browser-based Python execution; a secure isolated execution
  environment for exercises beyond browser capabilities
- Vitest and Playwright for testing
- MDX for structured educational content
- Mermaid, React Flow, and KaTeX for diagrams, concept maps, and maths

## 8. AI Educational System

An educational intelligence layer capable of researching concepts, consulting
the approved reference collection, comparing explanations across sources,
verifying technical claims, creating original lessons, generating examples
and exercises, identifying missing prerequisites, detecting contradictions
and outdated information, providing references for important claims, and
updating content as Python evolves.

It must distinguish verified facts, implementation-specific behaviour, and
uncertain information. It must not fabricate citations or pretend an
unverified claim has been tested. Educational content is structured and
stored independently from the website's visual presentation, so lessons can
be improved without redesigning the application.

## 9. Quality Standards

- **Educational:** every lesson has a clear learning objective, sufficient
  explanation, meaningful examples, and appropriate exercises.
- **Technical:** code examples are executable and verified whenever possible.
- **Documentation:** important claims are traceable to reliable references.
- **Design:** cohesive, polished, responsive, accessible, visually distinctive.
- **Performance:** animations/visualisations must not compromise responsiveness.
- **Security:** code execution is appropriately isolated; never expose the
  main application server to unrestricted arbitrary code execution.
- **Maintainability:** curriculum, content system, visual components, and AI
  functionality are modular.

## 10. Long-Term Vision

A complete personal Python knowledge environment: start at fundamentals,
progress to deeper understanding, explore advanced topics, practise, and
revisit everything when necessary. A reliable personal reference for learning
new concepts, revising, understanding unfamiliar code, exploring advanced
behaviour, developing professional practices, and discovering new features —
going beyond existing knowledge and encouraging independent reasoning and
investigation rather than reliance on AI explanations alone.

## 11. Development Workflow and Current Instructions

Development proceeds in clearly defined, **gated** phases (see
`PHASE_PLAN.md`). The user reviews and approves each phase before proceeding.
Phases must not be skipped, and major architectural decisions must not be
made without approval.

**Current instruction:** this document is the master vision and context.
*Do not begin implementation. Wait for the user's next instructions.*
