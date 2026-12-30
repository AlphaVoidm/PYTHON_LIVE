/**
 * The authored curriculum arc for each level — the part the roadmap does not contain.
 *
 * The roadmap's "What you learn" list is a *wishlist*, not a syllabus: it starts at
 * "SELECT" and never says what SQL is, what a database is, or why a table has keys. So
 * every level here is designed in three chapters, in this order:
 *
 *   1. Orientation  — what the thing is, why it exists, where it fits in a shipped AI
 *                     product (`intro`), written before any technique.
 *   2. Ground       — the prerequisites and neighbours the roadmap omits but that the
 *                     deep dive is meaningless without (`musts`): databases before
 *                     queries, memory before data structures, metrics before models.
 *   3. Deep dive    — the roadmap's own topic list (`topics` in world.ts), treated as
 *                     the minimum to cover, never as the whole level.
 *
 * These fields are authored for this site; they are not quoted from the roadmap.
 */

export interface LevelArc {
  /** Chapter 0: what it is, why it exists, where it sits in the product you are building. */
  intro: { title: string; body: string };
  /** Chapter 1: the ground the roadmap does not list. */
  musts: string[];
}

export const LEVEL_ARC: Record<number, LevelArc> = {
  1: {
    intro: {
      title: "What Python is, and why this whole trail is written in it",
      body: "Python is a small language wrapped around a very large standard library, and it is the working language of data and AI: every later level — Spark, PyTorch, FastAPI, dbt-adjacent tooling — is driven from it. Orientation means understanding what a program is, how CPython turns text into running objects, and where Python stops being the right tool.",
    },
    musts: [
      "What a program, an interpreter and a script actually are",
      "How CPython runs a file: source → bytecode → frames → names and objects",
      "The standard library tour: os, sys, pathlib, json, csv, datetime, collections, itertools",
      "Reading and writing real data files (CSV, JSON) before touching a framework",
      "NumPy and pandas — the libraries that make Python a data language",
      "Debugging as a skill: reading tracebacks, breakpoints, profiling",
    ],
  },
  2: {
    intro: {
      title: "What version control is, and what a commit really is",
      body: "Git is a content-addressed store of snapshots, not a pile of diffs; once that clicks, every command becomes predictable. Orientation is the object model — blob, tree, commit, ref, HEAD — plus the idea of history as something you can rewrite deliberately and safely.",
    },
    musts: [
      "What problem version control solves; the commit graph and what a ref points at",
      "The three trees: working directory, index, repository",
      "Undoing safely: restore, revert, reset, and the reflog as the safety net",
      "Team conventions: trunk-based flow, reviewable commits, protected branches",
    ],
  },
  3: {
    intro: {
      title: "What an operating system gives a program, and what a shell is",
      body: "Production is a Linux process with file descriptors, environment variables, signals and a filesystem. Orientation is that model, plus why servers are driven from a shell rather than a desktop: every deploy, container entrypoint and cron job is this layer.",
    },
    musts: [
      "Processes, PIDs, signals, exit codes, and stdin/stdout/stderr as plumbing",
      "The filesystem as a tree: permissions, ownership, mounts, inodes",
      "Users, sudo, and why least privilege starts at the operating system",
      "How software is installed: package managers, repositories, and what they write",
      "Services and scheduling: systemd, journalctl, cron",
    ],
  },
  4: {
    intro: {
      title: "What data analysis is, and why it comes before machine learning",
      body: "Analysis is the work of turning a messy table into an answer you can defend: load it, understand its types and gaps, reshape it, and measure. It is the step before modelling, and the step that decides whether modelling is possible at all.",
    },
    musts: [
      "The shape of data: rows as observations, columns as variables, dtypes as meaning",
      "Reading data honestly: encodings, delimiters, missing markers, duplicates",
      "Why vectorised code exists, and what a Python loop costs",
      "Tidy data: one row per observation, one column per variable",
      "Notebooks vs scripts: reproducibility as a habit from day one",
    ],
  },
  5: {
    intro: {
      title: "What a data structure is, and how memory shapes the choice",
      body: "A data structure is a promise about cost: given this access pattern, how many steps does an operation take? Orientation means seeing the machine underneath — contiguous memory, pointers, cache lines — because a Python dict and a C array are different answers to the same question.",
    },
    musts: [
      "The memory frame: arrays, pointers, allocation, locality",
      "Cost trade-offs before implementations: which operation dominates your workload",
      "Python's built-in shapes and when they are enough (list, dict, set, deque, heapq, bisect)",
      "Iterators and lazy structures: generators, views, streaming over data",
      "When to implement from scratch and when to profile instead",
    ],
  },
  6: {
    intro: {
      title: "What an algorithm is, and what makes one good",
      body: "Algorithms are the discipline of picking a procedure with the right growth curve, then arguing that it terminates and is correct. Orientation is asymptotic analysis, invariants, and the fact that almost every problem has a brute-force answer and a clever one — the skill is knowing which one your constraints allow.",
    },
    musts: [
      "Correctness before speed: invariants, induction, edge cases",
      "Big-O as a model, including hidden constants and cache behaviour",
      "Recursion and the call stack; memoisation vs tabulation",
      "Practising on real problems, and measuring instead of guessing",
    ],
  },
  7: {
    intro: {
      title: "What SQL is, and what a database is before it is a query",
      body: "SQL is a declarative language for describing the shape of an answer: you state which rows you want and the engine's planner decides how to get them. That only makes sense on top of a data model — tables, keys, relationships, constraints that someone designed. So the level opens with databases and schema design, not with SELECT.",
    },
    musts: [
      "What a database, a DBMS and the relational model are, and why they exist (integrity, concurrency, durability)",
      "Schema design first: tables, column types, primary and foreign keys, normalisation, ER diagrams",
      "How a table is stored: pages, rows, and indexes as separate structures",
      "Set thinking: rows as sets, NULL and three-valued logic",
      "How the client talks to the server: connections, transactions, isolation levels",
      "Reading EXPLAIN output, and what an index actually makes fast",
    ],
  },
  8: {
    intro: {
      title: "What linear algebra is doing inside a neural network",
      body: "Vectors and matrices are how a model holds numbers, and matrix multiplication is what a GPU spends its life on. This level exists so that the shapes in PyTorch become obvious: an embedding is a row in a matrix, attention is a handful of products and a softmax, and a layer maps one vector space into another.",
    },
    musts: [
      "What a vector space is and what a matrix means geometrically (a transformation)",
      "Notation and shape rules — the first bug in every ML codebase is a shape bug",
      "Numerical stability: float32 vs float64, conditioning, why norms appear everywhere",
      "How BLAS and GPU kernels turn these operations into speed",
    ],
  },
  9: {
    intro: {
      title: "What calculus is, and why a model that learns needs it",
      body: "Calculus is the mathematics of change: how much one quantity moves when another moves slightly. A model learns by nudging thousands of numbers to make an error smaller, so the whole of training is one question — in which direction, and how far? Derivatives answer the first; the learning rate answers the second.",
    },
    musts: [
      "Slope as a limit, and why the derivative is a function of its own",
      "The chain rule: composition is what a neural network is",
      "The gradient as the direction of steepest increase — so descend the negative",
      "Local approximation: a derivative only tells you about a small neighbourhood",
    ],
  },
  10: {
    intro: {
      title: "Why every model is a probability statement",
      body: "A model's output is not a fact; it is a distribution, an estimate with an error bar. Orientation here is randomness, sampling and inference: what a p-value does and does not tell you, why a confidence interval describes a procedure rather than a number, and how a likelihood turns data into parameters.",
    },
    musts: [
      "Descriptive statistics before inferential ones: centre, spread, distributions, plots",
      "Sampling, bias and variance — the difference between a sample and a population",
      "Random variables, joint and conditional distributions, independence",
      "How statistics becomes a loss: likelihood → cross-entropy → what training minimises",
    ],
  },
  11: {
    intro: {
      title: "What a test is for, and what it can never tell you",
      body: "A test is an executable claim about behaviour; it buys you the right to change code. Orientation is the shape of a suite — what belongs in a unit, an integration, an end-to-end test — and where tests become worse than useless, as brittle mirrors of implementation.",
    },
    musts: [
      "What makes a test good: determinism, isolation, a failure message that explains itself",
      "The test pyramid in a data/AI project, where fixtures and seeds do the real work",
      "Fakes vs stubs vs mocks, and testing against a real database or object store",
      "Coverage as a diagnostic rather than a target; property-based thinking",
    ],
  },
  12: {
    intro: {
      title: "What software architecture is, and what it is deciding",
      body: "Architecture is the set of decisions that are expensive to reverse: where the boundaries are, which direction dependencies point, and what can change without a rewrite. It exists because software is read and modified far more often than it is written.",
    },
    musts: [
      "The difference between design (local) and architecture (structural)",
      "Change as the only constant: what makes a decision expensive to undo",
      "Reading an existing codebase to find its real boundaries",
      "How deployment and team structure shape design (and vice versa)",
      "Coupling and cohesion: what actually makes a module hard to change",
      "Abstraction boundaries in Python: Protocols, duck typing, duck-typed seams",
      "The anti-pattern catalogue, and the cost of speculative abstraction",
      "Reading large codebases to recognise shapes in the wild",
    ],
  },
  13: {
    intro: {
      title: "What concurrency is for, and what is actually slow",
      body: "Almost all waiting in a service is I/O — a socket, a disk, another API. Async is one way to overlap that waiting, not a way to make one CPU faster. Orientation is the difference between blocking, threading and an event loop, and knowing which one your bottleneck needs.",
    },
    musts: [
      "The GIL: what it prevents and what it does not",
      "Blocking vs non-blocking I/O; the event loop as a scheduler",
      "Cancellation, timeouts and backpressure — the failure modes of concurrency",
      "Processes and queues for CPU-bound work, which is the shape of a model server",
    ],
  },
  14: {
    intro: {
      title: "What happens between a click and a database row",
      body: "A web framework is a thin, opinionated layer over HTTP: parse the request, route it, run a handler, serialise a response. Orientation is HTTP itself — methods, status codes, headers, cookies — and the server contract underneath FastAPI or Django (WSGI vs ASGI).",
    },
    musts: [
      "HTTP/1.1 and HTTP/2 fundamentals: what a request and response actually contain",
      "The request lifecycle, middleware, error handling and status semantics",
      "Modelling data before endpoints: the database, the ORM, migrations",
      "Serving it for real: process model, workers, reverse proxy, static assets",
    ],
  },
  15: {
    intro: {
      title: "What the web platform is, and why TypeScript is the frontend language",
      body: "The browser is a runtime with its own concurrency model, rendering pipeline and network rules; TypeScript is the type layer that keeps a growing client honest. Orientation means knowing where code executes and why a blocking call freezes the page.",
    },
    musts: [
      "How a page is fetched, parsed, rendered and hydrated",
      "The event loop, and why one slow function freezes the UI",
      "Where types exist (compile time) and where they vanish (runtime)",
      "The network boundary: CORS, cookies, auth headers, streaming responses",
    ],
  },
  16: {
    intro: {
      title: "What an API is, and why the contract matters more than the code",
      body: "An API is a promise to callers you do not control: other services, a UI, an agent. The design work is deciding what that promise is — resources, operations, errors, versions — because a contract that changes under people's feet breaks them, not you.",
    },
    musts: [
      "What a contract is, and why additive change is the only cheap change",
      "The consumer's view: what a client needs to know to use you safely",
      "HTTP as a protocol with semantics, not a transport for JSON",
      "Auth, rate limits and abuse as part of the design, not afterwards",
    ],
  },
  17: {
    intro: {
      title: "What a container is, and which problem images solve",
      body: "A container is a process with a private view of the filesystem, network and users, assembled from layers. Orientation is that model plus the deployment problem it answers: how do you get identical software running on a laptop, in CI, and on a cluster?",
    },
    musts: [
      "Namespaces and cgroups, and why a container is not a VM",
      "Image anatomy: layers, build cache, multi-stage builds, image size and attack surface",
      "Twelve-factor configuration: environment variables, secrets, health checks, graceful shutdown",
      "Compose as a deployment unit: services, networks, volumes, and the point where it stops being enough",
    ],
  },
  18: {
    intro: {
      title: "What the cloud is, and what you are actually renting",
      body: "The cloud is someone else's data centre exposed as APIs: compute, storage, network, identity, managed services. Orientation is that abstraction and its bill — you are renting time, bytes and requests, and the architecture follows from those three meters.",
    },
    musts: [
      "Regions, zones and what a failure domain means for your design",
      "Identity as the real security model: roles, policies, service accounts",
      "Networking basics: VPCs, subnets, routes, security groups, private vs public",
      "Cost as a design input, with billing alerts from day one",
    ],
  },
  19: {
    intro: {
      title: "What automation replaces, and why the pipeline is the team's heartbeat",
      body: "CI/CD is the machinery that turns a commit into a verified, deployable artefact, then into a running deployment. Orientation is the shape of a pipeline and its failure modes: flaky tests, leaked secrets, deploys that cannot be undone.",
    },
    musts: [
      "What a CI runner is: checkout, cache, matrix, container, artefact",
      "Build once, promote the same image: provenance and immutability",
      "Environments, approvals, and configuration drift between them",
      "The pipeline as a product: duration, flake rate, cost, who gets paged",
    ],
  },
  20: {
    intro: {
      title: "What monitoring misses, and what a system's signals are",
      body: "Observability is the ability to answer questions you did not anticipate from what the system emits: logs, metrics, traces — and for AI, the model's own behaviour. Orientation is the three pillars plus the SLI/SLO loop that makes an alert mean something.",
    },
    musts: [
      "Instrumentation before dashboards: what to measure and why",
      "Metrics cardinality and cost; histograms vs averages, and why averages lie",
      "Distributed tracing across services, queues and model calls",
      "Model monitoring: drift, quality degradation, delayed ground truth, feedback loops",
    ],
  },
  21: {
    intro: {
      title: "What 'secure' means for a system, and what an attacker tries first",
      body: "Security is about what data crosses a trust boundary and who is allowed to cross it. Orientation is threat modelling — assets, actors, entry points — before a single mitigation. In AI products the boundary now includes prompts, models and retrieved documents, all of which are untrusted input.",
    },
    musts: [
      "Threat modelling and the trust boundaries of a web service",
      "Identity: authentication vs authorisation, sessions, tokens, API keys",
      "Secure defaults: least privilege, secret management, dependency supply chain",
      "AI-specific risks: prompt injection, tool-driven data exfiltration, model and data leakage",
    ],
  },
  22: {
    intro: {
      title: "What 'distributed' costs, and why the network is never free",
      body: "Once a system spans machines, the failure modes change: partial failure, reordering, clocks that disagree. Orientation is the impossibility results — you cannot have all three of consistency, availability and partition tolerance — and the practical patterns that trade against them.",
    },
    musts: [
      "Failure models: crash, partition, byzantine — and which ones you design for",
      "Time and ordering: clocks, causality, idempotency keys",
      "Replication and consistency choices, and their user-visible effects",
      "Operational reality: retries, timeouts, circuit breakers, backoff with jitter",
    ],
  },
  23: {
    intro: {
      title: "What a system design is, and what question it answers",
      body: "System design is the practice of connecting components — storage, compute, queues, caches — so that the whole meets a stated requirement for latency, throughput and cost. Orientation is estimating and naming trade-offs before drawing any boxes.",
    },
    musts: [
      "Requirements first: SLOs, workload shape, read/write ratio, data size",
      "Back-of-envelope estimation as a design tool",
      "Failure thinking: what breaks, how far the blast radius reaches",
      "Cost and operational burden as first-class constraints",
    ],
  },
  24: {
    intro: {
      title: "What a coding agent is, and what it is not",
      body: "A coding agent is a model in a loop with tools: it reads files, runs commands, writes diffs. It is fast and confidently wrong, so the engineering skill is not prompting — it is decomposition, verification and review.",
    },
    musts: [
      "How the loop works: context, tool calls, edits, observations",
      "Why generated code needs the same review as a junior's pull request",
      "Tests as the contract that constrains what an agent may change",
      "The blast radius of giving an agent shell access",
    ],
  },
  25: {
    intro: {
      title: "What a data warehouse is for, and why it is not your app database",
      body: "A warehouse is a columnar, analytical store built for scanning and aggregating large tables, kept separate from the transactional database that runs the product. Orientation is why that split exists (OLTP vs OLAP) and how the cloud separated storage from compute.",
    },
    musts: [
      "OLTP vs OLAP workloads, and why one engine cannot serve both well",
      "Columnar storage, compression, and why scans stay cheap",
      "Clusters, virtual warehouses, pruning and the cost model",
      "Getting data in: stages, file formats, incremental loads",
    ],
  },
  26: {
    intro: {
      title: "What a data model is for analysis, and why Kimball still wins",
      body: "Dimensional modelling shapes tables so business questions become simple queries: facts measure events, dimensions describe them. Orientation is the grain — 'what does one row mean?' — because every later modelling decision follows from that one answer.",
    },
    musts: [
      "The grain question, and how to defend it in review",
      "Business process first: the events, then the questions asked of them",
      "Conformed dimensions and reuse across marts",
      "History: what 'as of' means to the business, and why SCD2 exists",
    ],
  },
  27: {
    intro: {
      title: "What dbt is, and why SQL needs a build tool",
      body: "dbt turns a directory of SELECT statements into a dependency graph of models, tests and docs that it builds in order. Orientation is the shift from 'a query I ran once' to 'a versioned, tested, documented transformation in a repository'.",
    },
    musts: [
      "Why analytics needs version control, tests and documentation at all",
      "Model layering (staging → intermediate → marts) and naming that survives",
      "Tests and docs as part of the build, not a separate chore",
      "Jinja and macros: power, and the failure modes of generated SQL",
    ],
  },
  28: {
    intro: {
      title: "What a data pipeline is, and why it is mostly about failure",
      body: "Pipelines move and reshape data between systems on a schedule; the hard part is never the happy path but idempotency, late data and recovery. Orientation is the life of one record from source to warehouse, and every place it can be lost, duplicated or silently altered.",
    },
    musts: [
      "The pipeline as a contract: owners, SLAs, schema, quality expectations",
      "Batch vs streaming, full vs incremental, change data capture",
      "Idempotent writes and re-runnable jobs",
      "Observability: freshness, volume, lineage, alerting",
    ],
  },
  29: {
    intro: {
      title: "What a workflow orchestrator is, and what a DAG means",
      body: "Airflow schedules and monitors tasks and expresses their dependencies as a DAG. Orientation is the separation of orchestration from execution: the scheduler decides when, the workers do what, and the DAG is a specification you can test and version.",
    },
    musts: [
      "Idempotency and catchup as scheduling concepts",
      "The DAG as a spec: parameterisation, backfills, date logic, timezones",
      "Where orchestration ends and transformation begins (why dbt exists)",
      "Operating Airflow: scheduler health, queues, testing DAGs before deploy",
    ],
  },
  30: {
    intro: {
      title: "What an event log is, and why services talk through one",
      body: "Kafka is an append-only, replayable log that decouples producers from consumers. Orientation is the log abstraction itself — partitions, offsets, ordering guarantees and retention — because every later streaming property derives from it.",
    },
    musts: [
      "The log as a data structure: ordering, replication, retention, replay",
      "Contract design: schemas, compatibility, and the cost of changing an event",
      "Delivery semantics: at-most-once, at-least-once, exactly-once, consumer offsets",
      "Operating it: rebalancing, lag, monitoring, disaster recovery",
    ],
  },
  31: {
    intro: {
      title: "What Spark is, and what 'big data' changes about a program",
      body: "Spark is a distributed execution engine for data too large for one machine. Orientation is its architecture (driver, executors, shuffles) and the mental shift it demands: your code is a plan that the engine rewrites, splits and schedules, so performance is a property of that plan.",
    },
    musts: [
      "Why single-node pandas stops working: memory, shuffle, stragglers",
      "Cluster anatomy and how data is partitioned across machines",
      "Reading a physical plan before tuning anything",
      "The cost model: the shuffle is almost always the bill",
    ],
  },
  32: {
    intro: {
      title: "What 'NoSQL' actually means, and what you give up for it",
      body: "NoSQL is a family — document, key-value, wide-column, graph — that relaxes the relational model to buy scale or shape flexibility. Orientation is the consistency trade behind that choice, and the access-pattern-first design that replaces normalisation.",
    },
    musts: [
      "Access patterns before data model: write down the queries first",
      "Partitioning, hot keys, and the consistency guarantee each engine gives",
      "Modelling without joins: denormalisation, duplication, materialised views",
      "Choosing an engine: the decision table that stops the wrong database being picked",
    ],
  },
  33: {
    intro: {
      title: "What 'correct' data means, and who is accountable for it",
      body: "Data quality is not a property of a dataset; it is a set of expectations agreed with the people who use it. Orientation is defining those expectations — completeness, accuracy, timeliness, uniqueness, validity — and placing gates where they can actually stop bad data.",
    },
    musts: [
      "Contracts and ownership between producers and consumers",
      "Rule-based vs statistical checks, and anomaly detection on volume and distribution",
      "Where to gate: pipeline, warehouse, or the model's input",
      "Alerting that survives on-call reality without alert fatigue",
    ],
  },
  34: {
    intro: {
      title: "What a lakehouse is, and why it needed a new file format",
      body: "A lakehouse puts warehouse semantics — tables, transactions, schema, time travel — on top of cheap object storage, using an open table format. Orientation is the metadata layer: a table is a manifest of files with a log of commits, not a directory of Parquet.",
    },
    musts: [
      "Object storage as a filesystem: eventual listing, atomicity, the rename problem",
      "Table formats (Iceberg/Delta/Hudi): snapshots, manifests, commits",
      "Schema evolution, partition evolution, compaction and small files",
      "Catalogues and governance: one table, many engines (Spark, Trino, Flink)",
    ],
  },
  35: {
    intro: {
      title: "What machine learning is, and what a model actually is",
      body: "A model is a function whose parameters are fitted to data by minimising a loss; classical ML is the family of methods that does this well on structured problems. Orientation is problem framing — label, features, metric, decision — and the discipline of beating a baseline you can explain.",
    },
    musts: [
      "Framing before algorithm: what decision does this model feed, and what does an error cost?",
      "Why the simplest model that works beats fashion, and how to prove it",
      "Leakage: how a model looks excellent offline and fails in production",
      "Tabular models are still the baseline to beat in most real products",
    ],
  },
  36: {
    intro: {
      title: "What a neural network is, and why depth helps",
      body: "A neural network is a stack of differentiable functions trained by gradient descent; everything else is engineering detail. Orientation is the forward pass, the loss, and backpropagation as the chain rule applied to a graph.",
    },
    musts: [
      "Gradients and optimisation intuition before any framework",
      "Initialisation and normalisation, and why training collapses without them",
      "Overfitting and underfitting as diagnosis, not as tuning knobs",
      "The numerics: precision, exploding and vanishing gradients, stability tricks",
    ],
  },
  37: {
    intro: {
      title: "What a tensor framework does for you",
      body: "PyTorch gives you arrays that live on a GPU, an autograd engine that records operations, and modules that hold parameters. Orientation is the computational graph and the training-loop contract: forward, loss, backward, step, zero.",
    },
    musts: [
      "Tensor shapes as the primary debugging tool",
      "Autograd mechanics: the graph, detach, no_grad, and why a loss sometimes vanishes",
      "The data pipeline: datasets, loaders, workers, augmentation",
      "Device placement, memory and reproducibility (seeds, mixed precision)",
    ],
  },
  38: {
    intro: {
      title: "Why images get convolutions, and what a convolution sees",
      body: "Images have spatial structure; a convolution is a small learned filter applied everywhere, which is how a network exploits that structure. Orientation is the inductive bias (locality, translation) and the pipeline: pixels → edges → parts → objects.",
    },
    musts: [
      "An image as a tensor: channels, normalisation, colour spaces",
      "The task taxonomy — classification, detection, segmentation — and the metric each one needs",
      "Transfer learning as the default: when to freeze and when to fine-tune",
      "Label quality and dataset bias, the usual bottleneck in vision work",
    ],
  },
  39: {
    intro: {
      title: "What a transformer is, and why attention replaced recurrence",
      body: "Attention lets every position look at every other position, so context is built in one step instead of by walking a sequence. Orientation is tokens and embeddings first, then attention, then the encoder/decoder families and what each is actually good for.",
    },
    musts: [
      "Text → tokens: tokenisation, vocabularies, subwords, and why token counts are your bill",
      "Embeddings as geometry: similarity, analogy, and the limits of both",
      "Context length and the quadratic cost of attention",
      "The pretrain → fine-tune → prompt ladder, and when each is appropriate",
      "Reading a model card critically: data, licence, intended use, evaluation numbers",
      "Tokenisers and configs as the contract between model and code",
      "PEFT/LoRA as the cheap path to customisation",
      "Deployment reality: memory, quantisation, latency, batching",
    ],
  },
  40: {
    intro: {
      title: "What 'the model works' means, and who decided",
      body: "Evaluation turns a product requirement into a measurable claim: which metric, on which slice, against which baseline, with how much noise. Orientation is that a metric is a decision rule — and that most model failures in production are evaluation failures first.",
    },
    musts: [
      "Choosing a metric from the cost of each error type, not from habit",
      "Slicing: per-segment evaluation that shows where the model breaks",
      "Statistical honesty: confidence intervals, significance, seed variance",
      "LLM-era evaluation: golden sets, model-as-judge, human review loops",
    ],
  },
  41: {
    intro: {
      title: "What a feature is, and why the value usually lives there",
      body: "A feature is a measurable property that makes the target learnable; for tabular AI it matters more than the algorithm. Orientation is the journey from raw event to feature — and the danger of doing it twice, once in training and once in serving. ",
    },
    musts: [
      "Raw data → events → features: the temporal structure of a real dataset",
      "Point-in-time correctness, and how look-ahead leakage gets in",
      "Encoding, scaling and missing values: the boring parts that decide results",
      "Training/serving skew, and the feature-store answer to it",
    ],
  },
  42: {
    intro: {
      title: "What happens to a model after it ships",
      body: "MLOps is the engineering that keeps a model correct over time: packaging, serving, monitoring, retraining, rolling back. Orientation is treating the model as a component of a product with a schema, an SLA and a failure mode, rather than as a file on a laptop.",
    },
    musts: [
      "Serving patterns: batch, real-time, streaming; latency vs throughput",
      "Packaging and runtime: ONNX/TorchScript, containers, GPU scheduling",
      "Monitoring: input drift, prediction drift, delayed labels, business metrics",
      "Release strategies for models: shadow, canary, A/B, rollback",
      "Exactly what must be recorded for a run to be reproducible",
      "Comparing runs honestly: same data, same seed policy, same metric code",
      "Artefacts and the model registry: lineage from data to deployed model",
      "Team workflow: naming, tags, pruning, and avoiding experiment sprawl",
    ],
  },
  43: {
    intro: {
      title: "What an LLM is, and what fine-tuning can and cannot fix",
      body: "A large language model is a next-token predictor trained on a very large corpus; fine-tuning adapts that base behaviour to yours. Orientation is the training stack (pretraining → supervised fine-tuning → preference tuning) plus an honest decision tree: prompt, retrieve, or fine-tune.",
    },
    musts: [
      "How the base model was made, and what that implies for your data and your licence",
      "Dataset construction for SFT: format, deduplication, quality, provenance",
      "Parameter-efficient methods (LoRA/QLoRA) and their real limits",
      "Before/after evaluation: one golden set, human review, regression checks",
    ],
  },
  44: {
    intro: {
      title: "What a prompt is, and what context engineering replaced",
      body: "A prompt is not a sentence; it is the entire payload a model receives: system instructions, tool definitions, retrieved documents, conversation history and the token budget that decides how much of each fits. This level is about engineering that payload.",
    },
    musts: [
      "How a chat model actually consumes a request (roles, tokens, sampling)",
      "What the model can and cannot know without retrieval or tools",
      "Cost and latency as first-class constraints on context size",
      "Why deterministic outputs require schemas, not wishes",
    ],
  },
  45: {
    intro: {
      title: "What search is, and why ranking is a separate problem from matching",
      body: "Search has two jobs: find the documents that could answer the query, then order them so the best is first. Matching is an index problem; ranking is a relevance problem, and relevance is measured with people or with judged queries.",
    },
    musts: [
      "How text becomes terms: analysis, stemming, stop words, languages",
      "Why an inverted index makes lookup sub-linear",
      "Relevance as a measurable quantity, not a feeling",
      "The difference between recall (did we find it) and ranking (is it first)",
    ],
  },
  46: {
    intro: {
      title: "What a recommender does, and why ranking people is not ranking queries",
      body: "A recommender predicts what a specific person will engage with, from their history and everyone else's. That pulls in retrieval, ranking, feedback data and evaluation — plus a bias problem, because the system's own past choices shape the data it learns from.",
    },
    musts: [
      "The candidate → rank pipeline, and why two stages exist",
      "Implicit signals (clicks, dwell) versus explicit ratings",
      "Offline metrics that are not accuracy",
      "Why logged data is biased by the previous model",
    ],
  },
  47: {
    intro: {
      title: "What it means for an LLM feature to be correct",
      body: "There is no single expected output to assert against, so correctness becomes a distribution you sample and grade: golden cases, rubrics, judges, traces. This level builds the machinery that lets you change a prompt or a model and know whether the product got better or worse.",
    },
    musts: [
      "Why unit tests cannot decide if an answer is good",
      "Statistics of sampling: variance, sample size, what a score means",
      "The trust boundary of an LLM feature: prompts, retrieved text and tool output as untrusted input",
      "Human review as the ground truth everything else is calibrated against",
    ],
  },
  48: {
    intro: {
      title: "What retrieval-augmented generation is solving",
      body: "RAG grounds an answer in documents the model never memorised: retrieve the relevant chunks, place them in the context, generate with citations. Orientation is that most of the quality is the retrieval problem — chunking, embedding and ranking — not the prompt.",
    },
    musts: [
      "Chunking strategy, and why fixed-size windows fail on real documents",
      "Embedding model choice, dimensionality, and similarity metrics",
      "Ranking: BM25 plus vectors, rerankers, metadata filters",
      "Evaluating retrieval recall and generation faithfulness separately",
    ],
  },
  49: {
    intro: {
      title: "What document AI is, and where text actually comes from",
      body: "A document is a visual artefact before it is text: pages, layout, tables, stamps, handwriting. Document AI is the pipeline that turns that surface into structured, trustworthy data — and its weak points decide whether retrieval or extraction fails later.",
    },
    musts: [
      "PDF as a container of drawing instructions, not text",
      "Why OCR confuses characters and reading order",
      "Layout as meaning: headers, tables, multi-column pages",
      "The economics: escalate to a vision model only where it pays",
    ],
  },
  50: {
    intro: {
      title: "What an agent is, and what it changes about failure",
      body: "An agent is a loop: the model chooses a tool, the system runs it, the result returns to the model, and it decides again. That loop turns a single prediction into a sequence of actions with state — which is why the hard questions become permissions, budgets, recovery and evaluation.",
    },
    musts: [
      "The loop: plan, act, observe, repeat (ReAct and its relatives)",
      "Tools as the model's only way to touch the world",
      "Failure modes: loops, wrong tools, confident lies, silent partial work",
      "Safety: what must never be allowed without a human",
    ],
  },
  51: {
    intro: {
      title: "What a realtime voice system is, and why latency changes the design",
      body: "A voice agent is a pipeline of streaming stages: audio in, speech to text, a model turn, speech out. Each stage adds latency and can stall the others, so the architecture is dominated by one budget: how long silence may last before a user thinks the system died.",
    },
    musts: [
      "How streaming audio differs from a recorded file",
      "Perceptual latency: what a user experiences as a pause",
      "Where interruptions break naive pipelines",
      "Cost accounting for minutes of audio",
    ],
  },
  52: {
    intro: {
      title: "What 'secure' means once a model has tools",
      body: "Traditional web security secures the code path; an LLM system also executes natural language. The attack surface now includes everything the model reads and every tool it may call, which turns a stray sentence in a PDF into a potential action.",
    },
    musts: [
      "Trust boundaries: prompts, retrieved text, tool output, user input",
      "Confidentiality, integrity and availability applied to prompts and memory",
      "Least privilege for tools and data access",
      "Why a prompt-level 'do not' is not a control",
    ],
  },
  53: {
    intro: {
      title: "What happens between a token request and a token out",
      body: "Serving an LLM is a systems problem: memory bandwidth, cache, batching and scheduling. Understanding the machine — how weights and KV cache occupy GPU memory, how batching trades latency for throughput — is what makes cost and p95 controllable.",
    },
    musts: [
      "GPU memory arithmetic: weights, activations, KV cache",
      "Why generation is memory-bandwidth bound, not FLOP bound",
      "Latency as a distribution: TTFT, tokens/s, p50 vs p95",
      "The economics: GPU-hour cost divided by useful requests",
    ],
  },
  54: {
    intro: {
      title: "What streaming changes about a computation",
      body: "Streaming processes unbounded data as it arrives, so correctness now depends on time. Orientation is event time versus processing time, and the watermark as the mechanism that decides when a window is allowed to fire.",
    },
    musts: [
      "Unbounded data and the windowing taxonomy: tumbling, sliding, session",
      "Late and out-of-order events; watermark policy and allowed lateness",
      "State: checkpoints, exactly-once sinks, reprocessing",
      "When streaming is the wrong tool (batch is cheaper and easier to operate)",
    ],
  },
  55: {
    intro: {
      title: "What a production cluster needs beyond a working deployment",
      body: "Kubernetes gives you a desired-state API; production is everything around it — packaging, identity, policy, autoscaling, upgrades. Orientation is the control-plane model and reconciliation, then the operational concerns layered on top of it.",
    },
    musts: [
      "Declarative reconciliation: controllers, custom resources, operators",
      "Packaging and release: Helm/Kustomize, versioning, rollback",
      "Policy and security: RBAC, network policy, admission control, pod security",
      "Capacity: requests and limits, autoscaling, disruption budgets, multi-tenancy",
    ],
  },
  56: {
    intro: {
      title: "What the user actually experiences, and why AI breaks UI patterns",
      body: "An AI feature is slow, streaming, probabilistic and sometimes refuses. The interface has to make that feel intentional: show progress, show sources, allow retry and edit, and never pretend a failed call succeeded.",
    },
    musts: [
      "Rendering models: server-rendered vs client-rendered vs streamed",
      "The interaction contract of a slow, partial, cancellable result",
      "Accessibility and keyboard paths as a product requirement",
      "Trust surfaces: citations, confidence and what the system did",
    ],
  },
  57: {
    intro: {
      title: "What makes an AI product a business, and not a demo",
      body: "A product is a problem someone pays to have removed, delivered at a cost that leaves margin. With AI, both halves are non-obvious: inference has a real per-request price, and quality is a distribution you must price risk against.",
    },
    musts: [
      "The economics of inference: cost per request, margin, scaling",
      "Discovery: finding pain that is frequent and expensive enough",
      "Legal reality: data licensing, privacy, and model terms",
      "Metrics that reflect model failure, not just engagement",
    ],
  },
  58: {
    intro: {
      title: "What AI governance actually requires, and why engineers own most of it",
      body: "Governance is the set of obligations attached to a system: which risk tier it falls in, what must be disclosed, which data may be used and what must be provable. Most of the evidence is engineering artefact, so the work lands on the team that builds.",
    },
    musts: [
      "The legal vocabulary: controller and processor, lawful basis, DPIA",
      "Risk tiers and what changes when a system is high-risk",
      "Licences: code, weights, datasets, and what 'open' actually means",
      "Where obligations live in the codebase and the pipeline",
    ],
  },
  59: {
    intro: {
      title: "What a causal question is, and why a moving metric is not an answer",
      body: "Experimentation turns 'the number went up' into 'the change caused the number to go up'. It exists because products, seasons and users all move at once — and because model behaviour is non-deterministic, so comparisons need design rather than eyeballing.",
    },
    musts: [
      "Correlation, causation, and the counterfactual",
      "Why randomisation is what licenses inference",
      "The cost of a false positive in a product decision",
      "Where AI features break the standard assumptions",
    ],
  },
};
