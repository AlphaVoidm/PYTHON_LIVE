import Link from "next/link";
import { BookOpen } from "lucide-react";
import { LEVELS, PHASES, levelHref } from "@/lib/world";

export const metadata = {
  title: `All ${LEVELS.length} levels — full-stack AI engineer trail`,
  description: "The complete skill list of the trail, in order, with the book that teaches each one.",
};

export default function LevelsIndex() {
  return (
    <div className="mx-auto max-w-[1100px] px-4 sm:px-6 py-8 sm:py-10">
      <header className="border-2 border-line bg-surface p-5 sm:p-7">
        <p className="font-pixel text-[11px] tracking-[0.2em] text-accent">LEVEL INDEX</p>
        <h1 className="mt-2 font-display text-3xl font-black sm:text-4xl">All {LEVELS.length} levels, in order</h1>
        <p className="mt-2 max-w-2xl text-[15px] leading-relaxed text-muted">
          The same trail as the map, as a list. Level 01 is live; the rest open one at a time as their
          books arrive.
        </p>
      </header>

      <div className="mt-6 space-y-6">
        {PHASES.map((phase) => (
          <section key={phase.id} aria-labelledby={`p-${phase.id}`} className="border-2 border-line bg-surface">
            <header className="flex flex-wrap items-center gap-2 border-b-2 border-line bg-surface2 px-4 py-2.5">
              <h2 id={`p-${phase.id}`} className="font-display font-bold" style={{ color: phase.accent }}>
                {phase.title}
              </h2>
              <span className="text-[12px] text-muted">{phase.tagline}</span>
              <span className="ml-auto text-[11px] text-muted">
                {LEVELS.filter((l) => l.phase === phase.id).length} skills
              </span>
            </header>
            <ul className="divide-y-2 divide-line/60">
              {LEVELS.filter((l) => l.phase === phase.id).map((level) => (
                <li key={level.num}>
                  <Link href={levelHref(level)} className="flex items-start gap-3 px-4 py-3 hover:bg-surface2">
                    <span className="mt-0.5 font-pixel text-[12px] text-muted">{String(level.num).padStart(2, "0")}</span>
                    <span className="min-w-0 flex-1">
                      <span className="flex flex-wrap items-center gap-2">
                        <span className="font-display font-bold">{level.title}</span>
                        {level.status === "live" ? (
                          <span className="border border-good/60 px-1.5 py-0.5 text-[10px] font-display text-good">LIVE</span>
                        ) : level.status === "next" ? (
                          <span className="border border-gold/60 px-1.5 py-0.5 text-[10px] font-display text-gold">NEXT</span>
                        ) : null}
                      </span>
                      <span className="mt-0.5 block text-[12.5px] leading-snug text-muted">{level.why}</span>
                      <span className="mt-1 block text-[12px] leading-snug text-muted/90">
                        <span className="font-pixel text-[9px] tracking-wider text-accent">CH.0 </span>
                        {level.intro.title}
                      </span>
                      <span className="mt-1 inline-flex items-center gap-1.5 text-[11.5px] text-muted">
                        <BookOpen size={11} aria-hidden /> {level.books[0]?.title}
                      </span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
