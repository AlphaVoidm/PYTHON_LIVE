import Link from "next/link";
import { notFound } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Building2,
  Compass,
  Flag,
  Layers,
  Lock,
  Play,
  Target,
  Wrench,
} from "lucide-react";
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
    description: `${level.intro.title}. ${level.why}`,
  };
}

const STATUS = {
  live: {
    label: "LIVE",
    chip: "border-good/70 bg-good/10 text-good",
    Icon: Play,
    blurb: "Built and open. Every lesson runs real code in the browser.",
  },
  next: {
    label: "NEXT TO BUILD",
    chip: "border-gold/70 bg-gold/10 text-gold",
    Icon: Flag,
    blurb: "Queued as the next level. It opens when its books arrive.",
  },
  locked: {
    label: "QUEUED",
    chip: "border-line bg-surface2 text-muted",
    Icon: Lock,
    blurb: "Planned on the trail; its books have not been sent yet.",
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
    <div className="mx-auto max-w-[1100px] px-4 py-8 sm:px-6 sm:py-10">
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <Link href="/levels" className="hover:text-accent">
          Levels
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
          <span
            className={`inline-flex items-center gap-1.5 border-2 px-2 py-0.5 font-display text-[11px] font-bold uppercase tracking-wider ${status.chip}`}
          >
            <StatusIcon size={12} aria-hidden /> {status.label}
          </span>
          <span className="text-[12px] text-muted">
            {phase.title} · {level.topics.length} deep-dive topics
          </span>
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
              <Layers size={14} aria-hidden /> See all {LEVELS.length} levels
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

      {/* The three chapters, in the order a level is actually taught. */}
      <section className="mt-6 border-2 border-line bg-surface" aria-labelledby="ch0">
        <header className="flex items-center gap-2 border-b-2 border-line bg-surface2 px-4 py-2.5">
          <Compass size={14} aria-hidden style={{ color: phase.accent }} />
          <p className="font-pixel text-[10px] tracking-[0.18em]" style={{ color: phase.accent }}>
            CHAPTER 0 · ORIENTATION
          </p>
        </header>
        <div className="p-5">
          <h2 id="ch0" className="font-display text-xl font-black leading-tight sm:text-2xl">
            {level.intro.title}
          </h2>
          <p className="mt-2.5 max-w-3xl text-[14.5px] leading-relaxed text-muted">{level.intro.body}</p>
          <p className="mt-3 text-[12.5px] text-muted">
            A level never opens with a technique. First: what this is, why it exists, what it is used for,
            and where it sits in the product you are building — then the ground it stands on, then the deep
            dive.
          </p>
          {level.market ? (
            <p className="mt-3 border-l-2 border-gold/60 bg-gold/5 py-2 pl-3 text-[13px] leading-relaxed text-muted">
              <span className="font-pixel text-[10px] tracking-wider text-gold">WHY IT IS ON THE TRAIL NOW · </span>
              {level.market}
            </p>
          ) : null}
        </div>
      </section>

      <section className="mt-4 border-2 border-line bg-surface" aria-labelledby="ch1">
        <header className="flex items-center gap-2 border-b-2 border-line bg-surface2 px-4 py-2.5">
          <Wrench size={14} aria-hidden style={{ color: phase.accent }} />
          <p className="font-pixel text-[10px] tracking-[0.18em]" style={{ color: phase.accent }}>
            CHAPTER 1 · THE GROUND IT STANDS ON
          </p>
        </header>
        <div className="p-5">
          <h2 id="ch1" className="font-display text-xl font-black">
            What the roadmap skips — and this level cannot
          </h2>
          <p className="mt-1.5 max-w-3xl text-[13.5px] leading-relaxed text-muted">
            The roadmap lists the topics you want to learn; it does not list the ground underneath them.
            These come first, because the deep dive is guesswork without them.
          </p>
          <ul className="mt-3 grid gap-1.5 sm:grid-cols-2">
            {level.musts.map((item) => (
              <li key={item} className="flex items-start gap-2 text-[13.5px] leading-snug">
                <span aria-hidden className="mt-[7px] h-1.5 w-1.5 shrink-0" style={{ background: phase.accent }} />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section className="mt-4 border-2 border-line bg-surface" aria-labelledby="ch2">
        <header className="flex items-center gap-2 border-b-2 border-line bg-surface2 px-4 py-2.5">
          <Target size={14} aria-hidden style={{ color: phase.accent }} />
          <p className="font-pixel text-[10px] tracking-[0.18em]" style={{ color: phase.accent }}>
            CHAPTER 2 · THE DEEP DIVE
          </p>
        </header>
        <div className="p-5">
          <h2 id="ch2" className="font-display text-xl font-black">
            {level.topics.length} topics, expanded
          </h2>
          <p className="mt-1.5 max-w-3xl text-[13.5px] leading-relaxed text-muted">
            The roadmap&apos;s list below is the minimum this level must cover, not the whole of it. Each
            topic is taught inside its context, with the surrounding material the books cover — so the level
            ends at the standard of the book, not at the size of a list.
          </p>
          <ul className="mt-3 grid gap-1.5 sm:grid-cols-2">
            {level.topics.map((topic) => (
              <li key={topic} className="flex items-start gap-2 text-[13.5px] leading-snug">
                <span className="font-pixel text-[10px] text-muted">{String(level.topics.indexOf(topic) + 1).padStart(2, "0")}</span>
                <span>{topic}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <div className="mt-4 grid gap-4 lg:grid-cols-[minmax(0,1fr)_340px]">
        <section className="border-2 border-line bg-surface p-5" aria-labelledby="prove">
          <h2 id="prove" className="font-display text-xl font-black">
            What proves the level is finished
          </h2>
          <p className="mt-2 flex items-start gap-2 text-[14px] leading-relaxed">
            <Target size={16} aria-hidden className="mt-0.5 shrink-0 text-good" />
            {level.project}
          </p>
          <p className="mt-3 text-[13px] leading-relaxed text-muted">
            Every lesson ends in running code, a deliberate-error challenge and a common-mistakes table. A
            level is finished when you can build that artefact without the notes — not when a timer runs out.
          </p>
          <div className="mt-4 border-2 border-line bg-surface2 p-3">
            <p className="font-pixel text-[9px] tracking-wider text-accent">PLANNED ON TOP OF EVERY LEVEL</p>
            <ul className="mt-1.5 space-y-1 text-[12.5px] leading-snug text-muted">
              <li>
                <span className="font-display font-bold text-text">Interview drill</span> — a researched question
                library per skill, the kind big-tech loops actually ask.
              </li>
              <li>
                <span className="font-display font-bold text-text">Project brief</span> — the artefact above,
                specified with milestones and acceptance checks.
              </li>
              <li>
                <span className="font-display font-bold text-text">Practice sets</span> — problems pulled from
                judges (Codeforces, HackerRank), graded here.
              </li>
            </ul>
            <p className="mt-1.5 text-[11px] text-muted">Planned, not built yet.</p>
          </div>
          {level.status === "live" ? (
            <>
              <h3 className="mt-5 font-display text-[13px] font-bold uppercase tracking-wider text-muted">
                The {MODULES.length} modules already built
              </h3>
              <ol className="mt-2 grid gap-1 sm:grid-cols-2">
                {MODULES.map((m) => (
                  <li key={m.slug} className="flex items-baseline gap-2 text-[13px]">
                    <span className="font-pixel text-[10px] text-muted">{String(m.order).padStart(2, "0")}</span>
                    <span className="font-display font-bold">{m.title}</span>
                    <span className="text-muted">· {m.lessons.length}</span>
                  </li>
                ))}
              </ol>
            </>
          ) : null}
        </section>

        <aside className="space-y-4">
          <section className="border-2 border-line bg-surface p-4" aria-labelledby="book">
            <h2 id="book" className="font-display text-[13px] font-bold uppercase tracking-wider text-muted">
              Books for this level · {level.books.length}
            </h2>
            <ol className="mt-2 space-y-3">
              {level.books.map((b, i) => (
                <li key={b.title} className="border-b-2 border-line/60 pb-2.5 last:border-0 last:pb-0">
                  <p className="flex items-start gap-1.5">
                    <span className="mt-0.5 font-pixel text-[10px] text-accent">{String(i + 1).padStart(2, "0")}</span>
                    <span className="min-w-0">
                      <span className="block font-display text-[14px] font-bold leading-tight">{b.title}</span>
                      <span className="block text-[12px] text-muted">
                        {b.authors}
                        {b.edition && b.edition !== "—" ? ` · ${b.edition}` : ""}
                        {b.year ? ` · ${b.year}` : ""}
                      </span>
                    </span>
                  </p>
                  <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[11px] text-muted">
                    <span className="inline-flex items-center gap-1">
                      <Building2 size={10} aria-hidden /> {b.publisher}
                    </span>
                    {b.pages ? <span>{b.pages} pp.</span> : null}
                    <span
                      className={`border px-1 py-0.5 ${
                        b.verified ? "border-good/60 text-good" : "border-gold/60 text-gold"
                      }`}
                      title={
                        b.verified
                          ? "Metadata reported as checked against the publisher by the book-research pass"
                          : "Metadata not yet confirmed — treat title, edition and page count as provisional"
                      }
                    >
                      {b.verified ? "metadata checked" : "unconfirmed"}
                    </span>
                  </p>
                  <p className="mt-1 text-[12px] leading-snug text-muted">
                    <span className="font-display font-bold text-text">Carries: </span>
                    {b.role}
                  </p>
                  <p className="mt-0.5 text-[12px] leading-snug text-muted">{b.why}</p>
                  {b.weaknesses.length ? (
                    <p className="mt-0.5 text-[11.5px] leading-snug text-muted">
                      <span className="text-red-300/80">Weak: </span>
                      {b.weaknesses.join(" · ")}
                    </p>
                  ) : null}
                  {b.availability ? (
                    <p className="mt-0.5 text-[11px] text-muted">{b.availability}</p>
                  ) : null}
                </li>
              ))}
            </ol>

            {level.noGoodBook ? (
              <p className="mt-2 border-l-2 border-gold/60 pl-2 text-[11.5px] leading-snug text-muted">
                <span className="font-pixel text-[9px] tracking-wider text-gold">GAP · </span>
                The research found no book that truly fits this skill yet. What is listed is the closest
                stopgap, not the answer.
              </p>
            ) : null}

            {level.rejectedBooks?.length ? (
              <details className="mt-2.5 border-t-2 border-line pt-2">
                <summary className="cursor-pointer font-display text-[11.5px] font-bold text-muted hover:text-accent">
                  Rejected for this level ({level.rejectedBooks.length})
                </summary>
                <ul className="mt-1.5 space-y-1">
                  {level.rejectedBooks.map((r) => (
                    <li key={r.title} className="text-[11.5px] leading-snug text-muted">
                      <span className="line-through decoration-line">{r.title}</span> — {r.reason}
                    </li>
                  ))}
                </ul>
              </details>
            ) : null}

            <p className="mt-3 border-t-2 border-line pt-2 text-[11px] leading-snug text-muted">
              One book is rarely enough for a level: a database-design book sits beside a SQL book exactly
              as ten Python books sit behind level 01. Videos and courses are deliberately excluded.
              &ldquo;Metadata checked&rdquo; means the research pass reported confirming the edition against
              the publisher — ISBNs and page counts are shown only for those, and are still worth
              confirming before you buy.
            </p>
          </section>

          <section className="border-2 border-line bg-surface p-4" aria-labelledby="needs">
            <h2 id="needs" className="font-display text-[13px] font-bold uppercase tracking-wider text-muted">
              What unlocks it
            </h2>
            <ul className="mt-2 space-y-1.5 text-[12.5px] leading-snug text-muted">
              <li>1. Send the book(s) for this skill — one or more, any format.</li>
              <li>2. I read every page and index the corpus.</li>
              <li>3. I design the three chapters above, beginner→advanced, nothing skipped.</li>
              <li>4. Lessons are written with page-cited insights and executed code.</li>
            </ul>
          </section>

          <nav
            className="flex items-center justify-between gap-2 border-2 border-line bg-surface p-3 text-[12.5px]"
            aria-label="Adjacent levels"
          >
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

          <Link
            href="/levels"
            className="flex items-center justify-center gap-1.5 border-2 border-line bg-surface px-3 py-2 font-display text-[12.5px] font-bold hover:border-accent"
          >
            <BookOpen size={13} aria-hidden /> All {LEVELS.length} levels
          </Link>
        </aside>
      </div>
    </div>
  );
}
