"""Round 56: ONE-SHOT rewrite of lib/world.ts + lib/world-arc.ts.

Already applied (commit "round 56"). Kept as the record of exactly what the outside
audit changed: renumber to 58 levels, merges, the eval/security split, the cut, the six
new levels, and the researched book sets. It reads /tmp/levels.json (from
dump-levels.py) and overwrites both files, so do not run it casually.
"""
"""Round 56: apply the external curriculum audit (merges, splits, cuts, 6 additions),
renumber the trail to 58 levels, and attach the researched book sets."""
import json
import pathlib
import re

ROOT = pathlib.Path("/home/user/PYTHON_LIVE")
data = json.loads(pathlib.Path("/tmp/levels.json").read_text())
OLD = {l["num"]: l for l in data["levels"]}
OLDARC = {int(k): v for k, v in data["arcs"].items()}

# --------------------------------------------------------------------- helpers
def esc(s: str) -> str:
    return (s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def uniq(xs):
    seen, out = set(), []
    for x in xs:
        if x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    return out


class L:
    """A level in the new trail."""

    def __init__(self, num, slug, title, phase, what, topics, why, project, *, intro, musts,
                 books, rejected=None, no_good=False, market=None, status="locked",
                 href=None, lessons=None):
        self.num, self.slug, self.title, self.phase = num, slug, title, phase
        self.what, self.topics, self.why, self.project = what, topics, why, project
        self.intro, self.musts = intro, musts
        self.books, self.rejected, self.no_good = books, rejected or [], no_good
        self.market, self.status, self.href, self.lessons = market, status, href, lessons


def candidate(old_num, role="Candidate from the roadmap — not yet vetted against a table of contents"):
    b = OLD[old_num]["book"]
    return [{
        "title": b.get("title") or "To be chosen from the books you send",
        "authors": b.get("author") or "not decided",
        "publisher": b.get("publisher") or "—",
        "year": 0,
        "edition": "—",
        "role": role,
        "why": b.get("why") or "This level's book still has to be researched and confirmed.",
        "weaknesses": [],
        "availability": "",
        "verified": False,
    }]


def book(title, authors, publisher, year, edition, role, why, *, isbn=None, pages=None,
         weaknesses=None, availability="", verified=False):
    return {
        "title": title, "authors": authors, "publisher": publisher, "year": year,
        "edition": edition, "isbn": isbn, "pages": pages, "role": role, "why": why,
        "weaknesses": weaknesses or [], "availability": availability, "verified": verified,
    }


def _without_books(d):
    d = dict(d)
    d.pop("books", None)
    return d


def from_old(num, **over):
    o, a = OLD[num], OLDARC[num]
    base = dict(
        slug=o["slug"], title=o["title"], phase=o["phase"], what=o["what"],
        topics=o["topics"], why=o["why"], project=o["project"], intro=a["intro"],
        musts=a["musts"], market=o["market"],
        status=o["status"], href=o["href"], lessons=o["lessons"],
    )
    base.update(over)
    return base


REJ = {
    "pcc": {"title": "Python Crash Course", "reason": "Too shallow for a level"},
    "ep": {"title": "Effective Python", "reason": "Tips, not a course"},
    "pdsh": {"title": "Python Data Science Handbook", "reason": "Spreads into ML"},
    "pia": {"title": "Pandas in Action", "reason": "Introductory"},
    "ls": {"title": "Learning SQL", "reason": "Weak on performance"},
    "sqlc": {"title": "SQL Cookbook", "reason": "Recipes, no model"},
    "ladr": {"title": "Linear Algebra Done Right", "reason": "Proof-first, no practice"},
    "emds": {"title": "Essential Math for Data Science", "reason": "Survey"},
    "aos": {"title": "All of Statistics", "reason": "Very compressed"},
    "ts": {"title": "Think Stats", "reason": "Too light"},
    "hfg": {"title": "Head First Git", "reason": "Slow and repetitive"},
    "vcg": {"title": "Version Control with Git", "reason": "Reference style"},
    "lb": {"title": "Linux Bible", "reason": "Broad survey"},
    "lbh": {"title": "Linux Basics for Hackers", "reason": "Security tour, not the system"},
    "csg": {"title": "A Common-Sense Guide to Data Structures and Algorithms", "reason": "Too gentle"},
    "gds": {"title": "Grokking Data Structures", "reason": "Overview"},
    "ita": {"title": "Introduction to Algorithms", "reason": "Better as a reference"},
    "ga": {"title": "Grokking Algorithms", "reason": "Overview"},
    "tddbe": {"title": "Test Driven Development: By Example", "reason": "Short, Java"},
    "utp": {"title": "Unit Testing Principles, Practices, and Patterns", "reason": "C# examples"},
    "ca": {"title": "Clean Architecture", "reason": "Argument more than practice"},
    "gof": {"title": "Design Patterns (GoF)", "reason": "Reference with dated examples"},
    "flask": {"title": "Flask Web Development", "reason": "Wrong framework"},
    "dfb": {"title": "Django for Beginners", "reason": "Wrong framework, introductory"},
    "rwa": {"title": "RESTful Web APIs", "reason": "Dated"},
    "rip": {"title": "REST in Practice", "reason": "Dated"},
    "dia": {"title": "Docker in Action", "reason": "Dated"},
    "bok": {"title": "The Book of Kubernetes", "reason": "Belongs to the Kubernetes level"},
    "lgha": {"title": "Learning GitHub Actions", "reason": "Overlaps the chosen book"},
    "devops": {"title": "The DevOps Handbook", "reason": "Organisational, not a skill"},
    "wahh": {"title": "The Web Application Hacker's Handbook", "reason": "Dated"},
    "fsps": {"title": "Full Stack Python Security", "reason": "Narrower"},
    "uap": {"title": "Using Asyncio in Python", "reason": "Too brief"},
    "hpp": {"title": "High Performance Python", "reason": "Mostly other topics"},
    "sdi": {"title": "System Design Interview", "reason": "Interview recipes"},
    "uds": {"title": "Understanding Distributed Systems", "reason": "Belongs to the distributed systems level"},
    "accc": {"title": "Agentic Coding with Claude Code", "reason": "Single vendor"},
    "ccur": {"title": "Claude Code: Up and Running", "reason": "Single vendor, unreleased"},
}
def rej(*keys):
    return [REJ[k] for k in keys]


# ------------------------------------------------------------------ the new trail
levels: list[L] = []

# Foundation ---------------------------------------------------------------
levels.append(L(1, **_without_books(from_old(1)),
                books=[
                    book("Learning Python", "Mark Lutz", "O'Reilly", 2025, "6th",
                         "Ground: the language end to end",
                         "Thorough, systematic ground in the language — long, but complete.",
                         isbn="9781098171308", pages=1172, weaknesses=["Long and repetitive"],
                         availability="Print, ebook, O'Reilly subscription", verified=True),
                    book("Fluent Python", "Luciano Ramalho", "O'Reilly", 2022, "2nd",
                         "Depth: data model, typing, concurrency, metaprogramming",
                         "The depth book: why Python behaves as it does, and how to write idiomatic code.",
                         isbn="9781492056355", weaknesses=["Behind current Python", "Not an introduction"],
                         availability="Print, ebook, O'Reilly subscription"),
                ], rejected=rej("pcc", "ep")))

levels.append(L(2, **from_old(6), books=[
    book("Pro Git", "Scott Chacon, Ben Straub", "Apress", 2014, "2nd",
         "Deep dive: branching, workflows, internals",
         "Complete treatment of the object model and workflows; free online and updated there.",
         isbn="9781484200773", pages=419, weaknesses=["Print edition is dated", "Few exercises"],
         availability="Print, ebook, free online", verified=True),
    book("Learning Git", "Anna Skoulikari", "O'Reilly", 2023, "1st",
         "Ground: command line, commits, branches",
         "Visual, careful introduction that gets a beginner to working safely.",
         weaknesses=["Basics only"], availability="Print, ebook, O'Reilly subscription"),
], rejected=rej("hfg", "vcg")))

levels.append(L(3, **from_old(7), books=[
    book("The Linux Command Line", "William Shotts", "No Starch Press", 2026, "3rd",
         "Orientation + deep dive: shell, files, permissions, scripting",
         "Current, practical, and written for people who will actually live in a shell.",
         isbn="9781718504523", pages=544, weaknesses=["Light on services and systemd"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
    book("How Linux Works", "Brian Ward", "No Starch Press", 2021, "3rd",
         "Deep dive: processes, boot, services, networking",
         "Explains the machine under the shell: what a process, a service and a mount really are.",
         isbn="9781718500402", pages=464, weaknesses=["Few exercises"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
], rejected=rej("lb", "lbh")))

levels.append(L(4, **from_old(2), books=[
    book("Python for Data Analysis", "Wes McKinney", "O'Reilly", 2022, "3rd",
         "Orientation + deep dive: NumPy, pandas, cleaning, joins, groupby, time series",
         "By the creator of pandas: the design model, not just the API. The spine of this level.",
         isbn="9781098104030", pages=582, weaknesses=["Predates pandas 3"],
         availability="Print, ebook, O'Reilly subscription, free online", verified=True),
    book("Pandas Cookbook", "William Ayd, Matthew Harrison", "Packt", 2024, "3rd",
         "Practice: recipes and repetition",
         "Fills the practice gap with modern pandas patterns.",
         weaknesses=["Recipe format, less explanation"], availability="Print, ebook"),
], rejected=rej("pdsh", "pia")))

levels.append(L(5, **from_old(8), books=[
    book("Data Structures and Algorithms in Python", "Michael T. Goodrich, Roberto Tamassia, "
         "Michael H. Goldwasser", "Wiley", 2013, "1st",
         "Orientation + deep dive: ADTs, complexity, arrays to graphs, exercises",
         "Memory-to-container depth with Python implementations and real exercises.",
         isbn="9781118290279", pages=748, weaknesses=["Dated Python idioms"],
         availability="Print, ebook, O'Reilly subscription, library", verified=True),
], rejected=rej("csg", "gds")))

levels.append(L(6, **from_old(9), books=[
    book("The Algorithm Design Manual", "Steven S. Skiena", "Springer", 2020, "3rd",
         "Deep dive: analysis, sorting, graphs, dynamic programming, exercises",
         "Design-focused and readable; the war stories teach judgement, not just technique.",
         isbn="9783030542559", pages=793, weaknesses=["C, not Python"],
         availability="Print, ebook, library", verified=True),
], rejected=rej("ita", "ga")))

levels.append(L(7, **from_old(3), books=[
    book("Practical SQL", "Anthony DeBarros", "No Starch Press", 2022, "2nd",
         "Orientation + practice: databases, SELECT, joins, real datasets",
         "Practice-led and honest about what a database is before it queries one.",
         isbn="9781718501065", pages=464, weaknesses=["Light on schema design and tuning"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
    book("PostgreSQL Query Optimization", "Henrietta Dombrovskaya, Boris Novikov, "
         "Anna Bailliekova", "Apress", 2024, "2nd",
         "Deep dive: plans, indexes, tuning",
         "The EXPLAIN and index material the first book leaves thin.",
         isbn="9798868800689", pages=360, weaknesses=["PostgreSQL only"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
    book("Database Design for Mere Mortals", "Michael J. Hernandez", "Pearson", 0,
         "25th Anniversary edition",
         "Ground: tables, keys, relationships, normalisation",
         "Vendor-neutral schema design, written slowly but completely.",
         weaknesses=["Slow", "No tuning"], availability="Print, ebook"),
], rejected=rej("ls", "sqlc")))

levels.append(L(8, **from_old(4), books=[
    book("Introduction to Linear Algebra", "Gilbert Strang", "Wellesley-Cambridge", 2023, "6th",
         "Deep dive: vectors, matrices, factorisations, SVD, exercises",
         "Depth on the decompositions that explain embeddings and PCA.",
         isbn="9781733146678", pages=440, weaknesses=["Little code"],
         availability="Print, library", verified=True),
    book("Practical Linear Algebra for Data Science", "Mike X Cohen", "O'Reilly", 2022, "1st",
         "Practice: implementing in NumPy",
         "Turns each idea into NumPy code, which is how it sticks.",
         weaknesses=["Less rigorous"], availability="Print, ebook, O'Reilly subscription"),
], rejected=rej("ladr", "emds")))

levels.append(L(9, **from_old(5), books=[
    book("Introduction to Probability", "Joseph K. Blitzstein, Jessica Hwang", "CRC Press", 2019,
         "2nd", "Deep dive: probability, distributions, exercises",
         "Builds real probabilistic intuition instead of formula recall.",
         isbn="9781138369917", pages=620, weaknesses=["Little statistical inference"],
         availability="Print, ebook, library"),
    book("Practical Statistics for Data Scientists", "Peter Bruce, Andrew Bruce, Peter Gedeck",
         "O'Reilly", 2020, "2nd", "Ground + applied: sampling, inference, regression",
         "The applied half: what to actually compute and how to read it.",
         weaknesses=["Shallow theory"], availability="Print, ebook, O'Reilly subscription"),
], rejected=rej("aos", "ts")))

# Software engineering ------------------------------------------------------
levels.append(L(10, **from_old(14), books=[
    book("Test-Driven Development with Python", "Harry Percival", "O'Reilly", 2025, "3rd",
         "Orientation + practice: TDD, unit and functional tests, mocks, CI",
         "End-to-end practice with a real application, updated for current Python.",
         isbn="9781098148713", pages=712, weaknesses=["Django, not FastAPI"],
         availability="Print, ebook, O'Reilly subscription, free online", verified=True),
    book("Python Testing with pytest", "Brian Okken", "Pragmatic Bookshelf", 2022, "2nd",
         "Deep dive: fixtures, parametrisation, plugins",
         "The fixture and parametrisation depth the level needs.",
         isbn="9781680508604", pages=274, weaknesses=["Tool-focused"],
         availability="Print, ebook"),
], rejected=rej("tddbe", "utp")))

merged_what = (
    OLD[10]["what"].rstrip(".") + ". On top of that: SOLID principles and the GoF patterns "
    "(Factory, Strategy, Observer, Decorator, Singleton, Command, Adapter, Facade) — and when to "
    "apply each, or deliberately avoid it."
)
levels.append(L(11, from_old(10)["slug"], "Software Design, Architecture & Patterns", "swe",
                merged_what, uniq(OLD[10]["topics"] + OLD[11]["topics"]), OLD[10]["why"],
                OLD[10]["project"], intro=OLDARC[10]["intro"],
                musts=uniq(OLDARC[10]["musts"] + OLDARC[11]["musts"]),
                books=[
                    book("Fundamentals of Software Architecture", "Mark Richards, Neal Ford",
                         "O'Reilly", 2025, "2nd",
                         "Ground: modularity, architecture characteristics, styles, decisions",
                         "The clearest treatment of architecture as trade-offs rather than religion.",
                         isbn="9781098175511", pages=546, weaknesses=["Little code"],
                         availability="Print, ebook, O'Reilly subscription", verified=True),
                    book("Architecture Patterns with Python", "Harry Percival, Bob Gregory",
                         "O'Reilly", 2020, "1st",
                         "Deep dive: repository, unit of work, events, dependency inversion",
                         "Shows the patterns working in Python, which is the whole point here.",
                         isbn="9781492052203", weaknesses=["Dated library versions"],
                         availability="Print, ebook, free online", verified=True),
                    book("Head First Design Patterns", "Eric Freeman, Elisabeth Robson", "O'Reilly",
                         2020, "2nd", "Deep dive: GoF patterns and why each exists",
                         "Teaches the reasoning behind each pattern, not the class diagram.",
                         isbn="9781492078005", pages=672,
                         weaknesses=["Java examples", "Not every GoF pattern in depth"],
                         availability="Print, ebook, O'Reilly subscription, library", verified=True),
                ], rejected=rej("ca", "gof"), market=OLD[10]["market"]))

levels.append(L(12, **from_old(18), books=[
    book("Python Concurrency with asyncio", "Matthew Fowler", "Manning", 2022, "1st",
         "Orientation + deep dive: event loop, I/O, threads, processes, queues",
         "One continuous progression from blocking code to real asyncio patterns.",
         isbn="9781617298660", pages=376, weaknesses=["Predates task groups"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
], rejected=rej("uap", "hpp")))

levels.append(L(13, **from_old(12, title="Web Backends with FastAPI"), books=[
    book("FastAPI", "Bill Lubanovic", "O'Reilly", 2023, "1st",
         "Ground: web basics, routing, request handling",
         "Gets the framework fundamentals in place.",
         weaknesses=["Limited depth"], availability="Print, ebook"),
    book("Building Generative AI Services with FastAPI", "Alireza Parandeh", "O'Reilly", 2025, "1st",
         "Deep dive: auth, concurrency, streaming, databases, testing",
         "The AI-service half: streaming, auth and deployment of a real service.",
         isbn="9781098160302", pages=528,
         weaknesses=["Overlaps the RAG levels", "ORM is not the focus"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
], rejected=rej("flask", "dfb")))

levels.append(L(14, "typescript-and-the-web-platform", "TypeScript & the Web Platform", "swe",
                "How the browser and Node actually run JavaScript: the event loop and async/await, "
                "the DOM and the rendering pipeline, client HTTP (fetch, streaming responses, CORS, "
                "caching), module systems and bundlers, TypeScript in practice (structural typing, "
                "generics, narrowing, strict mode), and the tooling that ships a client.",
                ["The JavaScript runtime: event loop, tasks, microtasks, async/await",
                 "TypeScript in practice: structural typing, generics, narrowing, strict mode",
                 "The DOM and the rendering pipeline",
                 "Client HTTP: fetch, streaming bodies, CORS, caching, cookies",
                 "Modules, bundlers and the npm/pnpm workspace model",
                 "Testing the client: unit tests and browser tests",
                 "Semantic HTML and accessibility basics",
                 "Client performance: bundle size, hydration cost, measuring real users"],
                "The UI of an AI product is a TypeScript program: streaming tokens, cancellations and "
                "citations all happen in the client. The interface level assumes this language — this "
                "is where it is learned.",
                "A typed, tested client for a streaming API: typed responses, cancellation, error "
                "states, and a bundle that stays inside a stated budget.",
                intro={"title": "What the web platform is, and why TypeScript is the frontend language",
                       "body": "The browser is a runtime with its own concurrency model, rendering "
                               "pipeline and network rules; TypeScript is the type layer that keeps a "
                               "growing client honest. Orientation means knowing where code executes and "
                               "why a blocking call freezes the page."},
                musts=["How a page is fetched, parsed, rendered and hydrated",
                       "The event loop, and why one slow function freezes the UI",
                       "Where types exist (compile time) and where they vanish (runtime)",
                       "The network boundary: CORS, cookies, auth headers, streaming responses"],
                books=candidate(54, "Candidate — needs research for this level"),
                market="TypeScript appears in roughly one in five AI-engineer postings across two "
                       "independent 2026 datasets (27% of 834; 16.8% of 898)."))

levels.append(L(15, **from_old(13), books=[
    book("The Design of Web APIs", "Arnaud Lauret", "Manning", 2025, "2nd",
         "Orientation + deep dive: HTTP, OpenAPI, JSON Schema, security, versioning",
         "Complete design treatment, current on OpenAPI and security.",
         isbn="9781633438149", pages=536, weaknesses=["REST-centred"],
         availability="Print, ebook, subscription", verified=True),
    book("API Design Patterns", "JJ Geewax", "Manning", 2021, "1st",
         "Deep dive: pagination, idempotency, long-running operations",
         "Pattern catalogue for the hard parts of a real contract.",
         weaknesses=["Catalogue format"], availability="Print, ebook"),
    book("gRPC: Up and Running", "Kasun Indrasiri, Danesh Kuruppu", "O'Reilly", 2020, "1st",
         "Deep dive: gRPC and Protocol Buffers",
         "Fills the gRPC half that REST books ignore.",
         weaknesses=["Dated", "No Python focus"], availability="Print, ebook, O'Reilly subscription"),
], rejected=rej("rwa", "rip")))

docker_topics = [t for t in OLD[15]["topics"] if "ubernetes" not in t.lower() and "kubectl" not in t.lower()]
k8s_topic_15 = [t for t in OLD[15]["topics"] if "ubernetes" in t.lower() or "kubectl" in t.lower()]
levels.append(L(16, **from_old(15, title="Docker & Compose", topics=docker_topics,
                              what="Dockerfile authoring, image layers and build cache, multi-stage "
                                   "builds, docker-compose for multi-service apps, container "
                                   "networking, volumes and storage, environment and secret handling, "
                                   "health checks, and running containers in production."),
                books=[
                    book("Docker Deep Dive", "Nigel Poulton", "Packt", 2025, "5th",
                         "Orientation + deep dive: containers, images, Compose, networking, storage",
                         "Current and hands-on; the fastest route to a correct mental model.",
                         isbn="9781806024032", pages=308,
                         weaknesses=["Includes Swarm and Wasm, outside this level's scope"],
                         availability="Print, ebook, O'Reilly subscription", verified=True),
                    book("Docker: Up & Running", "Sean P. Kane, Karl Matthias", "O'Reilly", 2023, "3rd",
                         "Deep dive: production operation and debugging",
                         "The operational half: what breaks in production and how to look at it.",
                         weaknesses=["Overlaps the first book"],
                         availability="Print, ebook, O'Reilly subscription"),
                ], rejected=rej("dia", "bok")))

levels.append(L(17, **from_old(30), books=candidate(
    30, "Candidate — needs research for this level (cloud picks one provider deeply)")))

levels.append(L(18, **from_old(16), books=[
    book("GitHub Actions in Action", "Michael Kaufmann, Rob Bos, Marcel de Vries", "Manning",
         2024, "1st", "Orientation + deep dive: workflows, CI/CD, environments, security, runners",
         "Hands-on pipeline building with the platform this trail actually uses.",
         isbn="9781633437302", pages=256, weaknesses=["Single platform"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
    book("Continuous Delivery", "Jez Humble, David Farley", "Addison-Wesley", 2010, "1st",
         "Ground: deployment pipeline principles",
         "The principles that outlive any tool: build once, gates, rollback.",
         weaknesses=["Tooling is obsolete"], availability="Print, ebook, library"),
], rejected=rej("lgha", "devops")))

levels.append(L(19, **from_old(52), books=candidate(
    52, "Candidate — needs research for this level")))

levels.append(L(20, **from_old(17), books=[
    book("Web Application Security", "Andrew Hoffman", "O'Reilly", 2024, "2nd",
         "Orientation + deep dive: attacks, defences, threat modelling",
         "Attack and defence in one place, current on the modern web stack.",
         isbn="9781098143930", pages=444, weaknesses=["JavaScript emphasis"],
         availability="Print, ebook, O'Reilly subscription"),
    book("API Security in Action", "Neil Madden", "Manning", 2020, "1st",
         "Deep dive: authn, authz, tokens, secrets",
         "The auth depth that OWASP checklists do not give you.",
         weaknesses=["Java examples"], availability="Print, ebook"),
    book("Threat Modeling: Designing for Security", "Adam Shostack", "Wiley", 2014, "1st",
         "Ground: STRIDE and mitigations",
         "Teaches the method, which transfers to AI systems once you extend the boundary.",
         weaknesses=["Predates AI-specific threats"], availability="Print, ebook, library"),
], rejected=rej("wahh", "fsps")))

levels.append(L(21, **from_old(49), books=candidate(
    49, "Candidate — the audit suggests level 22's book covers part of this; to confirm")))

levels.append(L(22, **from_old(19), books=[
    book("Designing Data-Intensive Applications", "Martin Kleppmann, Chris Riccomini", "O'Reilly",
         2026, "2nd", "Deep dive: storage, replication, partitioning, consistency, streams",
         "The reference on data-system trade-offs, updated for the current landscape.",
         isbn="9781098119065", pages=672, weaknesses=["Weak on estimation practice"],
         availability="Print, ebook, O'Reilly subscription, library", verified=True),
    book("Release It!", "Michael T. Nygard", "Pragmatic Bookshelf", 2018, "2nd",
         "Ground: failure modes, stability patterns, capacity",
         "Production reality: what actually takes a system down.",
         weaknesses=["Dated examples"], availability="Print, ebook"),
], rejected=rej("sdi", "uds")))

levels.append(L(23, **from_old(20), books=[
    book("Beyond Vibe Coding", "Addy Osmani", "O'Reilly", 2025, "1st",
         "Orientation + practice: prompting, review, debugging, multi-agent overview",
         "The best stopgap found; honest about the gap it leaves.",
         isbn="9798341634749", pages=254, weaknesses=["Fast-dating", "Only a partial fit"],
         availability="Print, ebook, O'Reilly subscription", verified=True),
], rejected=rej("accc", "ccur"), no_good=True))

# Data engineering ----------------------------------------------------------
for new_num, old_num in [(24, 23), (25, 27), (26, 26), (27, 24), (28, 25), (29, 22), (30, 21),
                         (31, 28), (32, 29), (33, 51)]:
    levels.append(L(new_num, **from_old(old_num), books=candidate(old_num)))

# AI / ML -------------------------------------------------------------------
for new_num, old_num in [(34, 31), (35, 32), (36, 33)]:
    levels.append(L(new_num, **from_old(old_num), books=candidate(old_num)))

levels.append(L(37, **from_old(34, title="Computer Vision & Multimodal Foundations"), books=candidate(34)))

merged_llm_what = (
    OLD[35]["what"].rstrip(".") + ". Plus the HuggingFace ecosystem: the Transformers and Datasets "
    "libraries (pipeline, AutoModel/AutoTokenizer, Trainer), model and dataset hubs, model cards, "
    "PEFT for cheap customisation, Accelerate, and Spaces for demos."
)
levels.append(L(38, from_old(35)["slug"], "Transformers, NLP & HuggingFace", "ml",
                merged_llm_what, uniq(OLD[35]["topics"] + OLD[39]["topics"]), OLD[35]["why"],
                OLD[35]["project"], intro=OLDARC[35]["intro"],
                musts=uniq(OLDARC[35]["musts"] + OLDARC[39]["musts"]),
                books=candidate(35, "Candidate — needs research; the ecosystem moves fast")))

levels.append(L(39, **from_old(36), books=candidate(36)))
levels.append(L(40, **from_old(37), books=candidate(37)))

merged_mlops_what = (
    OLD[40]["what"].rstrip(".") + ". And experiment tracking: logging parameters, metrics and "
    "artefacts, run comparison, model registry and lineage, hyperparameter sweeps, and a "
    "self-hosted tracking server."
)
levels.append(L(41, from_old(40)["slug"], "MLOps, Experiment Tracking & Deployment", "ml",
                merged_mlops_what, uniq(OLD[40]["topics"] + OLD[38]["topics"]), OLD[40]["why"],
                OLD[40]["project"], intro=OLDARC[40]["intro"],
                musts=uniq(OLDARC[40]["musts"] + OLDARC[38]["musts"]),
                books=candidate(40)))

# LLM engineering -----------------------------------------------------------
levels.append(L(42, **from_old(45), books=candidate(45)))
levels.append(L(43, **from_old(42, title="Context Engineering & Structured Output"), books=candidate(42)))
levels.append(L(44, **from_old(41), books=candidate(41)))

levels.append(L(45, "recommender-systems", "Recommender Systems & Personalisation", "llm",
                "Candidate generation and retrieval, feature-based ranking, matrix factorisation, "
                "learning-to-rank (pointwise, pairwise, listwise), implicit feedback and negative "
                "sampling, evaluation beyond accuracy (coverage, novelty, diversity), cold start, "
                "feedback loops and popularity bias, and offline/online experiment design.",
                ["Problem framing: candidates → ranking → re-ranking",
                 "Collaborative filtering, matrix factorisation, embeddings",
                 "Implicit feedback, negative sampling, exposure bias",
                 "Learning-to-rank and feature-based ranking",
                 "Evaluation: recall@k, nDCG, coverage, novelty, diversity",
                 "Cold start and exploration/exploitation",
                 "Feedback loops and popularity bias",
                 "Logging policy data for counterfactual evaluation"],
                "Recommendation is the pattern behind feeds, suggestions and 'related items' — and the "
                "clearest case of ranking for a person rather than for a query.",
                "A two-stage recommender (candidate generator plus ranker) trained on logged feedback, "
                "with offline metrics and a documented cold-start strategy.",
                intro={"title": "What a recommender does, and why ranking people is not ranking queries",
                       "body": "A recommender predicts what a specific person will engage with, from "
                               "their history and everyone else's. That pulls in retrieval, ranking, "
                               "feedback data and evaluation — plus a bias problem, because the system's "
                               "own past choices shape the data it learns from."},
                musts=["The candidate → rank pipeline, and why two stages exist",
                       "Implicit signals (clicks, dwell) versus explicit ratings",
                       "Offline metrics that are not accuracy",
                       "Why logged data is biased by the previous model"],
                books=candidate(52, "Candidate — needs research for this level")))

# split of old 46: evaluation half
eval_topics = [t for t in OLD[46]["topics"] if not any(k in t.lower() for k in ("injection", "pii", "guardrail", "jailbreak"))]
levels.append(L(46, **from_old(46, title="LLM Evaluation & Error Analysis", topics=eval_topics,
                               what="Building golden datasets from real failures, LLM-as-judge and its "
                                    "biases, pairwise and rubric evaluation, regression suites in CI, "
                                    "tracing and transcript review, hallucination and faithfulness "
                                    "metrics, error analysis, and measuring variance in a "
                                    "non-deterministic system."),
                books=candidate(46)))

levels.append(L(47, **from_old(43), books=candidate(43)))

levels.append(L(48, "document-ai-and-multimodal-ingestion", "Document AI & Multimodal Ingestion", "llm",
                "Document pipelines for PDFs, scans and images: OCR engines and quality, layout "
                "analysis, table and form extraction, structure-aware chunking, vision-language models "
                "for extraction, confidence scoring, human review queues, and the cost/accuracy "
                "trade-off per page.",
                ["Document formats: PDF internals, scans, images, handwriting",
                 "OCR: engines, languages, quality, post-correction",
                 "Layout and reading order; tables and forms",
                 "Structure-aware chunking for retrieval",
                 "Vision-language models for extraction and their failure modes",
                 "Confidence gating and human review queues",
                 "Evaluation: field accuracy, page-level precision and recall",
                 "Cost per page and the OCR → VLM escalation ladder"],
                "Most enterprise knowledge is still PDFs. RAG over clean text is easy; getting clean "
                "text out of a scanned contract is the actual job.",
                "An extraction pipeline over a real document set with measured field accuracy, a review "
                "queue for low-confidence pages and a cost-per-page number.",
                intro={"title": "What document AI is, and where text actually comes from",
                       "body": "A document is a visual artefact before it is text: pages, layout, "
                               "tables, stamps, handwriting. Document AI is the pipeline that turns that "
                               "surface into structured, trustworthy data — and its weak points decide "
                               "whether retrieval or extraction fails later."},
                musts=["PDF as a container of drawing instructions, not text",
                       "Why OCR confuses characters and reading order",
                       "Layout as meaning: headers, tables, multi-column pages",
                       "The economics: escalate to a vision model only where it pays"],
                books=candidate(46, "Candidate — needs research for this level"),
                market="Enterprise document pipelines are the most commonly named source of RAG "
                       "failures in 2026 engineering write-ups."))

levels.append(L(49, **from_old(44), books=candidate(44)))

levels.append(L(50, "realtime-voice-agents", "Realtime Voice Agents", "llm",
                "Streaming audio (capture, VAD, codecs, transport), streaming speech-to-text, turn "
                "detection and barge-in, text-to-speech latency and prosody, full-duplex realtime "
                "models, telephony and WebRTC integration, end-to-end latency budgeting, and "
                "evaluating a conversation rather than a single response.",
                ["Audio fundamentals: frames, sample rates, codecs, transport",
                 "Voice activity detection, endpointing and turn detection",
                 "Streaming speech-to-text and partial results",
                 "Text-to-speech: latency, voices, prosody",
                 "Full-duplex realtime model APIs",
                 "Barge-in and interruption handling",
                 "Telephony and WebRTC integration",
                 "Latency budget end to end, and perceived responsiveness",
                 "Evaluating conversations: task success, interruptions, dead air"],
                "Voice is the fastest-growing surface for agents — support lines, in-car, accessibility "
                "— and the hardest latency problem in the product.",
                "An interruptible voice agent that meets a stated end-to-end latency target, with a "
                "transcript-based evaluation of turn-taking and task success.",
                intro={"title": "What a realtime voice system is, and why latency changes the design",
                       "body": "A voice agent is a pipeline of streaming stages: audio in, speech to "
                               "text, a model turn, speech out. Each stage adds latency and can stall the "
                               "others, so the architecture is dominated by one budget: how long "
                               "silence may last before a user thinks the system died."},
                musts=["How streaming audio differs from a recorded file",
                       "Perceptual latency: what a user experiences as a pause",
                       "Where interruptions break naive pipelines",
                       "Cost accounting for minutes of audio"],
                books=candidate(44, "Candidate — needs research for this level"),
                market="Voice roles grew 64% in a 2026 recruiting dataset, and realtime speech APIs "
                       "went generally available in 2025-2026."))

levels.append(L(51, "ai-security-and-red-teaming", "AI Security & Red-Teaming", "llm",
                "Threat models for LLM systems: prompt injection (direct and indirect), tool-driven "
                "data exfiltration, insecure output handling, data poisoning, model and prompt "
                "extraction, supply-chain risk in models and datasets, PII and secret leakage, "
                "guardrail design, red-team methodology, and incident response for AI features.",
                ["Threat modelling an LLM feature: assets, entry points, trust boundaries",
                 "Direct and indirect prompt injection",
                 "Injection through retrieved content and tool output",
                 "Tool abuse: over-broad permissions, destructive actions, exfiltration channels",
                 "Insecure output handling downstream (XSS, SQL, shell)",
                 "Data poisoning and backdoors in fine-tunes and datasets",
                 "Model, prompt and system-prompt extraction",
                 "PII, secrets and retention; redaction that survives retrieval",
                 "Guardrail design, and where it must not be the only control",
                 "Red-team methodology and an attack suite in CI",
                 "Incident response and fallbacks for AI features"],
                "Once a model can call tools, an injected sentence in a document becomes an action in "
                "your infrastructure. Security is the difference between a feature and a liability.",
                "A threat model plus a red-team suite: documented injection attempts against your own "
                "agent, the guardrails that stop them, and the ones that still get through.",
                intro={"title": "What 'secure' means once a model has tools",
                       "body": "Traditional web security secures the code path; an LLM system also "
                               "executes natural language. The attack surface now includes everything "
                               "the model reads and every tool it may call, which turns a stray "
                               "sentence in a PDF into a potential action."},
                musts=["Trust boundaries: prompts, retrieved text, tool output, user input",
                       "Confidentiality, integrity and availability applied to prompts and memory",
                       "Least privilege for tools and data access",
                       "Why a prompt-level 'do not' is not a control"],
                books=candidate(46, "Candidate — needs research for this level"),
                market="Security is now its own interview round: explaining how a hidden instruction in "
                       "tool output could leak data."))

levels.append(L(52, **from_old(47), books=candidate(47)))

# Scale & ship --------------------------------------------------------------
levels.append(L(53, **from_old(50), books=candidate(50)))

k8s_topics = OLD[53]["topics"] + [t for t in k8s_topic_15 if "ubernetes" in t.lower()]
levels.append(L(54, **from_old(53, title="Kubernetes & Helm", topics=uniq(k8s_topics),
                               what=(OLD[53]["what"].rstrip(".") + ", plus the deployment side that "
                                     "Docker leaves open: pods, deployments, services, ConfigMaps and "
                                     "Secrets, ingress, resource limits and basic cluster operations "
                                     "with kubectl.")),
                books=candidate(53)))

levels.append(L(55, **from_old(54), books=candidate(54)))
levels.append(L(56, **from_old(55), books=candidate(55)))

levels.append(L(57, "ai-governance-privacy-licensing", "AI Governance, Privacy & Licensing", "spec",
                "Regulatory duties for AI systems (EU AI Act risk tiers, transparency and "
                "documentation), data protection (lawful basis, minimisation, DPIAs, data-subject "
                "rights), dataset and model licences, provenance and attribution, vendor terms, model "
                "cards and system documentation, audit trails, and building a compliance posture that "
                "does not stop delivery.",
                ["Risk classification: what makes a system high-risk",
                 "Transparency and disclosure duties; AI interaction notices",
                 "Records: technical documentation, logging, model cards",
                 "Data protection: lawful basis, minimisation, DPIA, subject access",
                 "Training-data licensing and open-weights terms",
                 "Vendor and model-provider contracts; data residency",
                 "Provenance and watermarking; synthetic-content disclosure",
                 "Audit trails and evidence you can show a regulator",
                 "Governance that fits an engineering workflow"],
                "Compliance is now a shipping gate: which data you may train on, what you must disclose, "
                "and what you must be able to prove. Ignoring it means a launch that cannot happen in "
                "the EU, or a customer that cannot sign.",
                "A governance pack for a real feature: risk classification, data map, licence inventory, "
                "disclosure text and an audit-trail plan.",
                intro={"title": "What AI governance actually requires, and why engineers own most of it",
                       "body": "Governance is the set of obligations attached to a system: which risk "
                               "tier it falls in, what must be disclosed, which data may be used and what "
                               "must be provable. Most of the evidence is engineering artefact, so the "
                               "work lands on the team that builds."},
                musts=["The legal vocabulary: controller and processor, lawful basis, DPIA",
                       "Risk tiers and what changes when a system is high-risk",
                       "Licences: code, weights, datasets, and what 'open' actually means",
                       "Where obligations live in the codebase and the pipeline"],
                books=candidate(55, "Candidate — needs research for this level"),
                market="EU AI Act duties phase in through 2026-2027; transparency obligations apply "
                       "before the high-risk timeline does."))

levels.append(L(58, "online-experimentation", "Online Experimentation & Causal Inference", "spec",
                "Designing experiments: hypotheses, randomisation units, sample size and power, "
                "guardrail metrics, sequential testing, A/B and interleaving for ranking, "
                "quasi-experiments when randomisation is impossible (difference-in-differences, "
                "propensity scores, regression discontinuity), confounding and selection bias, and "
                "turning a result into a decision.",
                ["Hypothesis, metric and decision before the test",
                 "Randomisation units, assignment and interference",
                 "Power, sample size, minimum detectable effect",
                 "Guardrails, novelty effects and long-term metrics",
                 "Sequential testing and the peeking problem",
                 "Quasi-experiments: difference-in-differences, propensity scores, RDD",
                 "Confounding, colliders and Simpson's paradox",
                 "Experiment platforms and logging you can reproduce",
                 "Writing the decision memo"],
                "Offline metrics lie about production. The only honest answer to 'did the new model "
                "help?' is an experiment with a pre-registered decision rule.",
                "A pre-registered experiment on a real feature: power analysis, assignment, guardrail "
                "metrics and a decision memo that says ship or kill.",
                intro={"title": "What a causal question is, and why a moving metric is not an answer",
                       "body": "Experimentation turns 'the number went up' into 'the change caused the "
                               "number to go up'. It exists because products, seasons and users all move "
                               "at once — and because model behaviour is non-deterministic, so "
                               "comparisons need design rather than eyeballing."},
                musts=["Correlation, causation, and the counterfactual",
                       "Why randomisation is what licenses inference",
                       "The cost of a false positive in a product decision",
                       "Where AI features break the standard assumptions"],
                books=candidate(55, "Candidate — needs research for this level"),
                market="Experimentation platforms consolidated in 2025 (OpenAI→Statsig, Datadog→Eppo), "
                       "and AI features are now evaluated online, not only offline."))

# --------------------------------------------------------------------- emit TS
def ts_books(bs):
    out = []
    for b in bs:
        lines = [
            "      {",
            f'        title: "{esc(b["title"])}",',
            f'        authors: "{esc(b["authors"])}",',
            f'        publisher: "{esc(b["publisher"])}",',
            f'        year: {b["year"]},',
            f'        edition: "{esc(b["edition"])}",',
        ]
        if b.get("pages"):
            lines.append(f'        pages: {b["pages"]},')
        if b.get("isbn"):
            lines.append(f'        isbn: "{b["isbn"]}",')
        lines += [
            f'        role: "{esc(b["role"])}",',
            f'        why: "{esc(b["why"])}",',
            "        weaknesses: [" + ", ".join(f'"{esc(w)}"' for w in b["weaknesses"]) + "],"
            if b["weaknesses"] else "        weaknesses: [],",
            f'        availability: "{esc(b.get("availability", ""))}",',
            f'        verified: {"true" if b["verified"] else "false"},',
            "      },",
        ]
        out.append("\n".join(lines))
    return "\n".join(out)


def emit_level(l: L) -> str:
    topics = ",\n".join(f'      "{esc(t)}"' for t in l.topics)
    parts = [
        "  {",
        f"    num: {l.num},",
        f'    slug: "{esc(l.slug)}",',
        f'    title: "{esc(l.title)}",',
        f'    phase: "{l.phase}",',
        f'    what: "{esc(l.what)}",',
        "    topics: [",
        f"{topics},",
        "    ],",
        f'    why: "{esc(l.why)}",',
        f'    project: "{esc(l.project)}",',
        "    books: [",
        ts_books(l.books),
        "    ],",
    ]
    if l.rejected:
        parts.append("    rejectedBooks: [")
        for r in l.rejected:
            parts.append(f'      {{ title: "{esc(r["title"])}", reason: "{esc(r["reason"])}" }},')
        parts.append("    ],")
    if l.no_good:
        parts.append("    noGoodBook: true,")
    if l.market:
        parts.append(f'    market: "{esc(l.market)}",')
    parts.append(f'    status: "{l.status}",')
    if l.href:
        parts.append(f'    href: "{l.href}",')
    if l.lessons:
        parts.append(f"    lessons: {l.lessons},")
    parts.append("  },")
    return "\n".join(parts)


def emit_arc(l: L) -> str:
    musts = ",\n".join(f'      "{esc(m)}"' for m in l.musts)
    return "\n".join([
        f"  {l.num}: {{",
        "    intro: {",
        f'      title: "{esc(l.intro["title"])}",',
        f'      body: "{esc(l.intro["body"])}",',
        "    },",
        "    musts: [",
        f"{musts},",
        "    ],",
        "  },",
    ])


# regions are contiguous bands on the map, so the phase follows the new number
BANDS = [(1, 9, "foundation"), (10, 23, "swe"), (24, 33, "de"),
         (34, 41, "ml"), (42, 52, "llm"), (53, 58, "spec")]
for l in levels:
    for lo, hi, phase in BANDS:
        if lo <= l.num <= hi:
            l.phase = phase

levels.sort(key=lambda x: x.num)
assert [l.num for l in levels] == list(range(1, len(levels) + 1)), [l.num for l in levels]

world = (ROOT / "lib/world.ts").read_text()
head = world[: world.index("type LevelSeed =")]
tail = world[world.index("export const LEVEL_COUNT"):]

interface_head = head.replace(
    '''export interface WorldLevel {''',
    '''export interface LevelBook {
  title: string;
  authors: string;
  publisher: string;
  /** 0 when the edition year is still unconfirmed. */
  year: number;
  edition: string;
  pages?: number;
  /** Only stored for books whose metadata was reported as checked against a publisher. */
  isbn?: string;
  /** What this book carries inside the level. */
  role: string;
  why: string;
  weaknesses: string[];
  availability: string;
  /** True = title/edition/ISBN/pages were reported as publisher-checked by the research pass. */
  verified: boolean;
}

export interface WorldLevel {''')

new_world = interface_head + """type LevelSeed = Omit<WorldLevel, "intro" | "musts">;

const LEVEL_SEEDS: LevelSeed[] = [
""" + "\n".join(emit_level(l) for l in levels) + "\n];\n\n" + tail

# books replace the old single `book` field on the interface
new_world = new_world.replace(
    """  book: { title: string; author: string; publisher: string; why: string };""",
    """  /** The researched book set for this level, in reading order. */
  books: LevelBook[];
  /** Books the research explicitly rejected for this level, and why. */
  rejectedBooks?: { title: string; reason: string }[];
  /** True when the research found no book that fits the level yet. */
  noGoodBook?: boolean;""")

new_world = new_world.replace(
    """export function levelByNum(num: number): WorldLevel | undefined {""",
    """/** The book that opens the level (or the level's only candidate). */
export function primaryBook(level: WorldLevel) {
  return level.books[0];
}

export function levelByNum(num: number): WorldLevel | undefined {""")

(ROOT / "lib/world.ts").write_text(new_world)

arc = (ROOT / "lib/world-arc.ts").read_text()
arc_head = arc[: arc.index("\nexport const LEVEL_ARC")]
(ROOT / "lib/world-arc.ts").write_text(
    arc_head + "\nexport const LEVEL_ARC: Record<number, LevelArc> = {\n"
    + "\n".join(emit_arc(l) for l in levels) + "\n};\n"
)

print("levels:", len(levels))
from collections import Counter
print(Counter(l.phase for l in levels))
print("levels with verified books:", sum(1 for l in levels if any(b["verified"] for b in l.books)))
print("levels still on a candidate book:", sum(1 for l in levels if not any(b["verified"] for b in l.books)))
