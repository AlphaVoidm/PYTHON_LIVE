import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, BookOpen, Building2, CheckCircle2, Flag, Lock, Play, Target } from "lucide-react";
import { LEVELS, levelByNum, phaseById, levelsInPhase } from "@/lib/world";
import { MODULES } from "@/lib/curriculum";

export function generateStaticParams() {
  return LEVELS.map((level) => ({ num: String(level.num) }));
}

export async function generateMetadata({ params }: { params: Promise<{ num: string }> }) {
  const { num } = await params;
  const level = levelByNum(Number(num));
  if (!level) return {};
  return {
    title: `Level ${String(level.num).padStart(2, "0")} — ${level.title}`,
    description: level.why,
  };
}

const STATUS = {
  live: {
    label: "LIVE",
    chip: "border-good/70 bg-good/10 text-good",
    Icon: Play,
    blurb: "This level is built and open. Lessons run real code.",
  },
  next: {
    label: "NEXT TO BUILD",
    chip: "border-gold/70 bg-gold/10 text-gold",
    Icon: Flag,
    blurb: "This is the level queued to be built next — it needs its books.",
  },
  locked: {
    label: "QUEUED",
    chip: "border-line bg-surface2 text-muted",
    Icon: Lock,
    blurb: "Planned on the trail. It opens when its books arrive and its curriculum is built.",
  },
} as const;

export default async function LevelPage({ params }: { params: Promise<{ num: string }> }) {
  const { num } = await params;
  const level = levelByNum(Number(num));
  if (!level) notFound();

  const phase = phaseById(level.phase);
  const siblings = levelsInPhase(level.phase);
  const index = siblings.findIndex((l) => l.num === level.num);
  const prev = siblings[index - 1] ?? LEVELS.find((l) => l.num === level.num - 1);
  const next = siblings[index + 1] ?? LEVELS.find((l) => l.num === level.num + 1);
  const status = STATUS[level.status];
  const StatusIcon = status.Icon;

  return (
    <div className="mx-auto max-w-[1100px] px-4 sm:px-6 py-8 sm:py-10">
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <span style={{ color: phase.accent }}>{phase.title}</span>
        <span aria-hidden>/</span>
        <span className="text-text">Level {String(level.num).padStart(2, "0")}</span>
      </nav>

      <header className="mt-4 border-2 border-line bg-surface p-5 sm:p-7">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex h-10 w-12 items-center justify-center border-2 border-line font-pixel text-sm">
            {String(level.num).padStart(2, "0")}
          </span>
          <span className={`inline-flex items-center gap-1.5 border-2 px-2 py-0.5 font-display text-[11px] font-bold uppercase tracking-wider ${status.chip}`}>
            <StatusIcon size={12} aria-hidden /> {status.label}
          </span>
          <span className="text-[12px] text-muted">{phase.title} · {level.topics.length} topics</span>
        </div>
        <h1 className="mt-3 font-display text-3xl font-black leading-tight sm:text-4xl">{level.title}</h1>
        <p className="mt-3 max-w-3xl text-[15px] leading-relaxed text-muted">{level.why}</p>

        <div className="mt-5 flex flex-wrap gap-2.5">
          {level.status === "live" && level.href ? (
            <Link
              href={level.href}
              className="inline-flex items-center gap-2 border-2 border-good bg-good/15 px-4 py-2 font-display text-sm font-bold text-good hover:bg-good/25"
            >
              <Play size={14} aria-hidden /> Start the level · {level.lessons} lessons
            </Link>
          ) : (
            <Link
              href="/levels"
              className="inline-flex items-center gap-2 border-2 border-gold/70 bg-gold/10 px-4 py-2 font-display text-sm font-bold text-gold hover:bg-gold/20"
            >
              <BookOpen size={14} aria-hidden /> See all 44 levels
            </Link>
          )}
          <Link
            href="/"
            className="inline-flex items-center gap-2 border-2 border-line px-4 py-2 font-display text-sm font-bold hover:border-accent"
          >
            <ArrowLeft size={14} aria-hidden /> Back to the trail
          </Link>
        </div>
        <p className="mt-3 text-[12.5px] text-muted">{status.blurb}</p>
      </header>

      <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
        <div className="min-w-0 space-y-6">
          <section className="border-2 border-line bg-surface p-5" aria-labelledby="teaches">
            <h2 id="teaches" className="font-display text-xl font-black">What this level teaches</h2>
            <p className="mt-2 text-[14px] leading-relaxed text-muted">{level.what}</p>
            <h3 className="mt-4 font-display text-[13px] font-bold uppercase tracking-wider text-muted">
              Topic checklist
            </h3>
            <ul className="mt-2 grid gap-1.5 sm:grid-cols-2">
              {level.topics.map((topic) => (
                <li key={topic} className="flex items-start gap-2 text-[13.5px] leading-snug">
                  <CheckCircle2 size={14} aria-hidden className="mt-0.5 shrink-0 text-accent" />
                  <span>{topic}</span>
                </li>
              ))}
            </ul>
          </section>

          <section className="border-2 border-line bg-surface p-5" aria-labelledby="prove">
            <h2 id="prove" className="font-display text-xl font-black">What proves you finished it</h2>
            <p className="mt-2 flex items-start gap-2 text-[14px] leading-relaxed">
              <Target size={16} aria-hidden className="mt-0.5 shrink-0 text-good" />
              {level.project}
            </p>
            <p className="mt-3 text-[13px] leading-relaxed text-muted">
              Every lesson on this site ends in running code, a deliberate-error challenge and a
              &ldquo;common mistakes&rdquo; table — so a level is finished when you can build the artefact
              above without the notes, not when a timer runs out.
            </p>
          </section>

          {level.status === "live" ? (
            <section className="border-2 border-line bg-surface p-5" aria-labelledby="modules">
              <h2 id="modules" className="font-display text-xl font-black">
                The {MODULES.length} modules of this level
              </h2>
              <ol className="mt-3 space-y-1.5">
                {MODULES.map((m) => (
                  <li key={m.slug} className="flex items-baseline gap-2 text-[13.5px]">
                    <span className="font-pixel text-[10px] text-muted">{String(m.order).padStart(2, "0")}</span>
                    <span className="font-display font-bold">{m.title}</span>
                    <span className="text-muted">· {m.lessons.length} lessons</span>
                  </li>
                ))}
              </ol>
            </section>
          ) : null}
        </div>

        <aside className="space-y-4">
          <section className="border-2 border-line bg-surface p-4" aria-labelledby="book">
            <h2 id="book" className="font-display text-[13px] font-bold uppercase tracking-wider text-muted">
              Canonical book
            </h2>
            <p className="mt-2 font-display text-[15px] font-bold leading-tight">{level.book.title}</p>
            <p className="text-[12.5px] text-muted">{level.book.author}</p>
            <p className="mt-1 flex items-center gap-1.5 text-[11.5px] text-muted">
              <Building2 size={11} aria-hidden /> {level.book.publisher}
            </p>
            <p className="mt-2 text-[12.5px] leading-relaxed text-muted">{level.book.why}</p>
            <p className="mt-3 border-t-2 border-line pt-2 text-[11.5px] leading-snug text-muted">
              The roadmap also lists a free and a paid course. They are intentionally not part of this
              site: the curriculum is built from books, read whole, with page-level citations.
            </p>
          </section>

          <section className="border-2 border-line bg-surface p-4" aria-labelledby="needs">
            <h2 id="needs" className="font-display text-[13px] font-bold uppercase tracking-wider text-muted">
              What unlocks it
            </h2>
            <ul className="mt-2 space-y-1.5 text-[12.5px] leading-snug text-muted">
              <li>1. The book above (PDF/EPUB), plus any second book you want for depth.</li>
              <li>2. I read every page and index the corpus.</li>
              <li>3. Research how the topic is taught, then design the chapters.</li>
              <li>4. Lessons written with page-cited insights and executed code.</li>
            </ul>
            <p className="mt-2 text-[12px] text-muted">
              One book is rarely enough for a level this size — send more and they are combined.
            </p>
          </section>

          <nav className="flex items-center justify-between gap-2 border-2 border-line bg-surface p-3 text-[12.5px]" aria-label="Adjacent levels">
            {prev ? (
              <Link href={`/levels/${prev.num}`} className="inline-flex items-center gap-1 hover:text-accent">
                <ArrowLeft size={13} aria-hidden /> {String(prev.num).padStart(2, "0")} {prev.title}
              </Link>
            ) : (
              <span className="text-muted">Start of the trail</span>
            )}
            {next ? (
              <Link href={`/levels/${next.num}`} className="inline-flex items-center gap-1 text-right hover:text-accent">
                {String(next.num).padStart(2, "0")} {next.title} <ArrowRight size={13} aria-hidden />
              </Link>
            ) : (
              <span className="text-muted">End of the trail</span>
            )}
          </nav>
        </aside>
      </div>
    </div>
  );
}
