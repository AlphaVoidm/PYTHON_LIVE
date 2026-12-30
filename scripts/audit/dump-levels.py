"""Extract the current trail (levels + arcs) out of lib/world.ts and lib/world-arc.ts to JSON.

Run from the repo root: python3 scripts/audit/dump-levels.py > /tmp/levels.json
"""
import json
import pathlib
import re

ROOT = pathlib.Path("/home/user/PYTHON_LIVE")
world = (ROOT / "lib/world.ts").read_text()
arc_src = (ROOT / "lib/world-arc.ts").read_text()


def unescape(s: str) -> str:
    return s.replace('\\"', '"').replace("\\u2014", "—").replace("\\u2019", "’")


def field(body: str, name: str):
    m = re.search(rf'{name}: "((?:[^"\\]|\\.)*)"', body)
    return unescape(m.group(1)) if m else None


levels = []
for m in re.finditer(r"  \{\n    num: (\d+),\n(.*?)\n  \},", world, re.S):
    num, body = int(m.group(1)), m.group(2)
    topics_m = re.search(r"topics: \[(.*?)\n    \]", body, re.S)
    topics = [unescape(t) for t in re.findall(r'"((?:[^"\\]|\\.)*)"', topics_m.group(1))] if topics_m else []
    book_m = re.search(r"book: \{(.*?)\n    \}", body, re.S)
    book = {}
    if book_m:
        book = {
            "title": field(book_m.group(1), "title"),
            "author": field(book_m.group(1), "author"),
            "publisher": field(book_m.group(1), "publisher"),
            "why": field(book_m.group(1), "why"),
        }
    levels.append(
        {
            "num": num,
            "slug": field(body, "slug"),
            "title": field(body, "title"),
            "phase": field(body, "phase"),
            "what": field(body, "what"),
            "topics": topics,
            "why": field(body, "why"),
            "project": field(body, "project"),
            "book": book,
            "market": field(body, "market"),
            "status": field(body, "status"),
            "href": field(body, "href"),
            "lessons": int(m2.group(1)) if (m2 := re.search(r"lessons: (\d+)", body)) else None,
        }
    )

arcs = {}
for m in re.finditer(r"\n  (\d+): \{\n(.*?)\n  \},", arc_src, re.S):
    num, body = int(m.group(1)), m.group(2)
    intro_m = re.search(r"intro: \{(.*?)\n    \},", body, re.S)
    musts_m = re.search(r"musts: \[(.*?)\n    \]", body, re.S)
    arcs[num] = {
        "intro": {
            "title": field(intro_m.group(1), "title"),
            "body": field(intro_m.group(1), "body"),
        },
        "musts": [unescape(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', musts_m.group(1))],
    }

out = {"levels": levels, "arcs": arcs}
pathlib.Path("/tmp/levels.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("levels:", len(levels), "arcs:", len(arcs))
print("missing arc:", [l["num"] for l in levels if l["num"] not in arcs])
print("topics per level min/max:", min(len(l["topics"]) for l in levels), max(len(l["topics"]) for l in levels))
