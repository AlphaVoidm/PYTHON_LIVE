import Link from "next/link";
import { ArrowRight, BookMarked, Flag, Layers, Sparkles } from "lucide-react";
import TrailMap, { type TrailRegion } from "@/components/world/TrailMap";
import { LEVELS, LIVE_LEVEL, NEXT_LEVEL, PHASES, levelHref } from "@/lib/world";
import { ALL_LESSONS } from "@/lib/curriculum";

export const metadata = {
  title: "The Trail — full-stack AI engineer",
  description:
    "One journey, 44 levels, from Python to a deployed AI product. Every level is a region of the map; the first one is live.",
};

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
      book: l.book.title,
      why: l.why,
      lessons: l.lessons,
    })),
  }));
}

export default function TrailPage() {
  const liveCount = LEVELS.filter((l) => l.status === "live").length;
  return (
    <div className="mx-auto max-w-[1200px] px-4 sm:px-6 py-8 sm:py-10">
      <header className="relative overflow-hidden border-2 border-line bg-surface p-5 sm:p-8">
        <div
          aria-hidden
          className="pointer-events-none absolute inset-0 opacity-[0.14]"
          style={{
            backgroundImage:
              "repeating-linear-gradient(to right, var(--color-line) 0 1px, transparent 1px 24px), repeating-linear-gradient(to bottom, var(--color-line) 0 1px, transparent 1px 24px)",
          }}
        />
        <div className="relative">
          <p className="font-pixel text-[11px] tracking-[0.25em] text-accent">THE FULL-STACK AI ENGINEER TRAIL</p>
          <h1 className="mt-3 max-w-3xl font-display text-3xl font-black leading-[1.08] sm:text-5xl">
            Forty-four levels. One journey.{" "}
            <span className="text-good">Level 01 — Python — is already open.</span>
          </h1>
          <p className="mt-4 max-w-2xl text-[15px] leading-relaxed text-muted sm:text-base">
            Every level is a skill you will need to ship an AI product end to end: from syntax and SQL to
            Spark, PyTorch, retrieval, evaluation and production. Each one is taught from whole books, read
            page by page, with runnable code — the way level 01 already works.
          </p>
          <div className="mt-6 flex flex-wrap items-center gap-2.5">
            <Link
              href={levelHref(LIVE_LEVEL)}
              prefetch
              className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
            >
              <Sparkles size={15} aria-hidden /> Enter Python Live · {ALL_LESSONS.length} lessons
            </Link>
            {NEXT_LEVEL ? (
              <Link
                href={`/levels/${NEXT_LEVEL.num}`}
                className="inline-flex items-center gap-2 border-2 border-gold/70 bg-gold/10 px-4 py-2 font-display text-sm font-bold text-gold hover:bg-gold/20"
              >
                <Flag size={15} aria-hidden /> Next level: {NEXT_LEVEL.title}
              </Link>
            ) : null}
            <Link
              href="/levels"
              className="inline-flex items-center gap-2 border-2 border-line px-4 py-2 font-display text-sm font-bold hover:border-accent"
            >
              <Layers size={15} aria-hidden /> All 44 levels
            </Link>
          </div>
          <dl className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              ["44", "levels"],
              ["5", "regions"],
              [`${liveCount}`, "live now"],
              ["10", "books read"],
            ].map(([value, label]) => (
              <div key={label} className="border-2 border-line bg-surface2 px-3 py-2">
                <dt className="font-display text-xl font-black">{value}</dt>
                <dd className="text-[11px] uppercase tracking-wider text-muted">{label}</dd>
              </div>
            ))}
          </dl>
        </div>
      </header>

      <div className="mt-8">
        <TrailMap regions={regions()} />
      </div>

      <section className="mt-12 border-2 border-line bg-surface p-5 sm:p-7" aria-labelledby="how">
        <h2 id="how" className="font-display text-2xl font-black">
          How a level gets built
        </h2>
        <ol className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            ["You send the books", "One canonical book per skill from the roadmap (more where one is not enough)."],
            ["I read them whole", "Every page, start to finish, with the corpus scanned into a page index."],
            ["I build the curriculum", "Chapters → lessons, each with page-cited insights and runnable code."],
            ["Level goes live", "The node turns green on this map and its lessons open, exactly like Python's."],
          ].map(([title, body], i) => (
            <li key={title} className="border-2 border-line bg-surface2 p-3.5">
              <span className="font-pixel text-[11px] text-accent">{String(i + 1).padStart(2, "0")}</span>
              <p className="mt-1 font-display font-bold">{title}</p>
              <p className="mt-1 text-[13px] leading-snug text-muted">{body}</p>
            </li>
          ))}
        </ol>
        <p className="mt-4 flex items-start gap-2 text-[13px] text-muted">
          <BookMarked size={15} aria-hidden className="mt-0.5 shrink-0" />
          No videos and no time estimates: the roadmap&apos;s day counts are generated guesses, and each level
          here is measured by what you can build, not by how long it took.
        </p>
        <div className="mt-4">
          <Link
            href="/levels/2"
            className="inline-flex items-center gap-1.5 font-display text-sm font-bold text-accent hover:text-pyyellow"
          >
            See what level 02 needs <ArrowRight size={14} aria-hidden />
          </Link>
        </div>
      </section>
    </div>
  );
}
