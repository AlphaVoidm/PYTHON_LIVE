import Link from "next/link";
import { ArrowRight, BookMarked, BookOpen, Flag, Layers, Sparkles, Terminal } from "lucide-react";
import TrailMap, { type TrailRegion } from "@/components/world/TrailMap";
import { LEVELS, NEXT_LEVEL, PHASES, levelHref } from "@/lib/world";
import { GIT_LESSON_COUNT } from "@/lib/git-curriculum";
import { COURSE_COUNTS } from "@/lib/linux-course";
import { COURSE_COUNTS as DATA_COUNTS } from "@/lib/data-course";
import { COURSE_COUNTS as STRUCT_COUNTS } from "@/lib/structures-course";
import { ALL_LESSONS } from "@/lib/curriculum";

export const metadata = {
  title: "ASCENT — the full-stack AI engineer trail",
  description:
    "Fifty-nine levels from Python to a deployed AI product. Every level starts with what the thing is and why it exists, then the ground it stands on, then the deep dive.",
};

const LINUX_LESSON_COUNT = COURSE_COUNTS.written;
const DATA_WRITTEN = DATA_COUNTS.written;
const DATA_TOTAL = DATA_COUNTS.lessons + DATA_COUNTS.optional;
const STRUCT_WRITTEN = STRUCT_COUNTS.written;
const STRUCT_TOTAL = STRUCT_COUNTS.planned;

function regions(): TrailRegion[] {
  return PHASES.map((phase) => ({
    id: phase.id,
    title: phase.title,
    tagline: phase.tagline,
    accent: phase.accent,
    nodes: LEVELS.filter((l) => l.phase === phase.id).map((l) => ({
      num: l.num,
      slug: l.slug,
      title: l.title,
      phase: l.phase,
      status: l.status,
      href: levelHref(l),
      book: l.books.length > 1 ? `${l.books[0].title} +${l.books.length - 1}` : l.books[0].title,
      why: l.why,
      introTitle: l.intro.title,
      market: l.market,
      lessons: l.lessons,
    })),
  }));
}

const pad = (n: number) => String(n).padStart(2, "0");

export default function TrailPage() {
  const liveLevels = LEVELS.filter((l) => l.status === "live");
  const liveCount = liveLevels.length;
  const builtLessons = liveLevels.reduce((sum, l) => sum + (l.lessons ?? 0), 0);
  // Derived from the level list, never typed: opening a level must not mean editing
  // this sentence again, which is exactly what kept happening while levels shipped.
  const openSpan =
    liveCount === 0
      ? "—"
      : liveCount === 1
        ? pad(liveLevels[0].num)
        : `${pad(liveLevels[0].num)}–${pad(liveLevels[liveLevels.length - 1].num)}`;

  return (
    <div className="mx-auto max-w-[1400px] px-4 py-7 sm:px-6 sm:py-9">
      <header className="relative overflow-hidden border-2 border-line bg-surface">
        <div
          aria-hidden
          className="pointer-events-none absolute inset-0 opacity-[0.12]"
          style={{
            backgroundImage:
              "repeating-linear-gradient(to right, var(--color-line) 0 1px, transparent 1px 24px), repeating-linear-gradient(to bottom, var(--color-line) 0 1px, transparent 1px 24px)",
          }}
        />
        <div className="relative flex flex-col gap-5 p-5 sm:p-7 lg:flex-row lg:items-end lg:justify-between">
          <div className="min-w-0">
            <p className="flex items-center gap-2 font-pixel text-[11px] tracking-[0.22em] text-accent">
              <img
                src="/assets/bundle/green-dino.webp"
                alt=""
                className="h-5 w-5 object-contain"
                style={{ imageRendering: "pixelated" }}
              />
              THE FULL-STACK AI ENGINEER TRAIL
            </p>
            <h1 className="mt-3 max-w-3xl font-display text-3xl font-black leading-[1.05] sm:text-[42px]">
              {LEVELS.length} levels. {PHASES.length} regions. One journey.{" "}
              <span className="text-good">
                Levels {openSpan} are open — {builtLessons} lessons across {liveCount}{" "}
                {liveCount === 1 ? "course" : "courses"}
                {NEXT_LEVEL ? ` — and level ${pad(NEXT_LEVEL.num)} is next.` : "."}
              </span>
            </h1>
            <p className="mt-3 max-w-2xl text-[14.5px] leading-relaxed text-muted">
              Each skill is a level, and each level is built in three chapters: what the thing is and why
              it exists, the ground it stands on, then the deep dive. The list was re-checked against what
              AI-engineer roles actually ask for in 2026, which is why LLM engineering became its own
              region. No videos, no time estimates — a level ends when you can build its artefact.
            </p>
            <div className="mt-4 flex flex-wrap items-center gap-2.5">
              <Link
                href={levelHref(liveLevels[0])}
                prefetch
                className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
              >
                <Sparkles size={15} aria-hidden /> Enter Python Live · {ALL_LESSONS.length} lessons
              </Link>
              <Link
                href="/git"
                prefetch
                className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
              >
                <Sparkles size={15} aria-hidden /> Enter Git · {GIT_LESSON_COUNT} lessons
              </Link>
              <Link
                href="/linux"
                prefetch
                className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
              >
                <Terminal size={15} aria-hidden /> Enter Linux · {LINUX_LESSON_COUNT} lessons
              </Link>
              <Link
                href="/data"
                prefetch
                className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
              >
                <Sparkles size={15} aria-hidden /> Enter Data analysis · {DATA_WRITTEN} of {DATA_TOTAL} lessons
              </Link>
              <Link
                href="/structures"
                prefetch
                className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
              >
                <Layers size={15} aria-hidden /> Enter Data structures · {STRUCT_WRITTEN} of {STRUCT_TOTAL} lessons
              </Link>
              {NEXT_LEVEL ? (
                <Link
                  href={`/levels/${NEXT_LEVEL.num}`}
                  className="inline-flex items-center gap-2 border-2 border-gold/70 bg-gold/10 px-4 py-2 font-display text-sm font-bold text-gold hover:bg-gold/20"
                >
                  <Flag size={15} aria-hidden /> Next: {NEXT_LEVEL.title}
                </Link>
              ) : null}
              <Link
                href="/levels"
                className="inline-flex items-center gap-2 border-2 border-line px-4 py-2 font-display text-sm font-bold hover:border-accent"
              >
                <Layers size={15} aria-hidden /> The list view
              </Link>
            </div>
          </div>

          <dl className="grid shrink-0 grid-cols-2 gap-2.5 sm:grid-cols-4 lg:w-[420px]">
            {[
              [`${LEVELS.length}`, "levels"],
              [`${PHASES.length}`, "regions"],
              [`${liveCount}`, "live now"],
              [`${builtLessons}`, "lessons built"],
            ].map(([value, label]) => (
              <div key={label} className="border-2 border-line bg-surface2 px-3 py-2">
                <dt className="font-display text-xl font-black">{value}</dt>
                <dd className="text-[10.5px] uppercase tracking-wider text-muted">{label}</dd>
              </div>
            ))}
          </dl>
        </div>
      </header>

      <div className="mt-5">
        <TrailMap regions={regions()} />
      </div>

      <section className="mt-8 border-2 border-line bg-surface p-5 sm:p-6" aria-labelledby="how">
        <h2 id="how" className="font-display text-2xl font-black">
          How a level is designed
        </h2>
        <p className="mt-1 max-w-3xl text-[13.5px] leading-relaxed text-muted">
          The roadmap&apos;s topic list is the starting point of a level, never the whole of it: it names
          what you want to learn, not what the skill contains. Every level is built in this order.
        </p>
        <ol className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {[
            [
              "Chapter 0 · Orientation",
              "What the thing is, why it exists, what it is used for, and where it sits in the product you are building — before any technique.",
            ],
            [
              "Chapter 1 · The ground",
              "The prerequisites the roadmap skips: databases and schema design before SELECT, memory and cost before data structures, metrics before models.",
            ],
            [
              "Chapter 2 · The deep dive",
              "The roadmap's topics, expanded and ordered, plus everything around them the level needs to be complete beginner→advanced.",
            ],
            [
              "Books, then proof",
              "Every level is built from whole books read page by page, and it ends with an artefact — the thing that proves you can use it.",
            ],
          ].map(([title, body], i) => (
            <li key={title} className="border-2 border-line bg-surface2 p-3.5">
              <span className="font-pixel text-[10px] text-accent">{String(i + 1).padStart(2, "0")}</span>
              <p className="mt-1 font-display font-bold leading-tight">{title}</p>
              <p className="mt-1 text-[12.5px] leading-snug text-muted">{body}</p>
            </li>
          ))}
        </ol>
        <p className="mt-4 flex items-start gap-2 text-[12.5px] text-muted">
          <BookMarked size={14} aria-hidden className="mt-0.5 shrink-0" />
          A level opens when its books arrive. Send one or several per skill; they are combined, and every
          claim on the finished level traces back to a page.
        </p>
        <div className="mt-3 flex flex-wrap gap-4">
          <Link
            href="/levels/2"
            className="inline-flex items-center gap-1.5 font-display text-sm font-bold text-accent hover:text-pyyellow"
          >
            See what level 02 needs <ArrowRight size={14} aria-hidden />
          </Link>
          <Link
            href="/python"
            className="inline-flex items-center gap-1.5 font-display text-sm font-bold text-muted hover:text-accent"
          >
            <BookOpen size={14} aria-hidden /> What a finished level looks like <ArrowRight size={14} aria-hidden />
          </Link>
        </div>
      </section>
    </div>
  );
}
