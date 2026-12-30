import Link from "next/link";
import { ArrowRight, BookOpen, GitBranch, CheckCircle2 } from "lucide-react";
import { GIT_MODULES, GIT_LESSON_COUNT } from "@/lib/git-curriculum";
import { COURSE_COUNTS } from "@/lib/git-course";
import { PixelLandscape } from "@/components/art/PixelArt";

export const metadata = {
  title: "Git & Version Control — level 02 of ASCENT",
  description:
    "Level 02's Git curriculum: a 38-lesson course plus an optional appendix written from Pro Git and Learning Git, with a provisional twelve-lesson track while it is being written.",
};

export default function GitHub() {
  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <Link href="/levels/2" className="hover:text-accent">
          Level 02
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">Git</span>
      </nav>

      <section
        aria-label="Git level"
        className="pixel-panel relative overflow-hidden mb-6 h-52 sm:h-64"
      >
        <PixelLandscape className="absolute inset-0 h-full w-full" />
        <span className="absolute bottom-3 left-3 inline-flex items-center gap-2 border-2 border-line bg-surface/90 px-2.5 py-1.5 font-pixel text-[10px] sm:text-[11px] tracking-wider text-accent">
          <GitBranch size={13} aria-hidden /> LEVEL 02 · OPEN
        </span>
      </section>

      <section className="pixel-panel p-5 sm:p-7">
        <p className="font-pixel text-pyyellow text-xs tracking-wider mb-3">
          {COURSE_COUNTS.lessons} CORE LESSONS · {COURSE_COUNTS.written} WRITTEN · PROVISIONAL TRACK BELOW
        </p>
        <h1 className="font-display font-bold text-3xl sm:text-5xl leading-[1.08]">
          Git, taught as a database of snapshots — not a list of commands to memorise.
        </h1>
        <p className="text-muted text-lg mt-4 max-w-2xl">
          Every command in this level falls out of one model: a commit is a snapshot addressed by
          its own content, a branch is a pointer to one commit, and HEAD is the pointer you move.
          Once that is solid, merge, rebase, <span className="font-mono text-[0.95em]">reset</span>{" "}
          and <span className="font-mono text-[0.95em]">reflog</span> stop being folklore.
        </p>
        <p className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 text-[12.5px] text-muted">
          <span className="inline-flex items-center gap-1.5">
            <BookOpen size={13} aria-hidden /> Pro Git 2nd ed (Chacon &amp; Straub) + Learning Git
            (Skoulikari)
          </span>
          <span className="inline-flex items-center gap-1.5">
            <CheckCircle2 size={13} aria-hidden /> Every claim carries a book and a PDF page
          </span>
        </p>
      </section>

      <section aria-label="Authoritative curriculum" className="pixel-panel mt-6 p-5">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0">
            <h2 className="font-display font-bold text-xl">The authoritative curriculum is being written</h2>
            <p className="text-[13.5px] text-muted mt-2 max-w-2xl">
              {COURSE_COUNTS.lessons} core lessons in {COURSE_COUNTS.units} units, plus one optional
              appendix, each built from named sections and pages of <em>Pro Git</em> and{" "}
              <em>Learning Git</em>. The Markdown lessons are the source of truth; this site renders them.
              {" "}
              {COURSE_COUNTS.written === 0
                ? "None is written yet, so nothing is published under their names."
                : `${COURSE_COUNTS.written} of ${COURSE_COUNTS.lessons} are written so far.`}
            </p>
          </div>
          <Link
            href="/git/curriculum"
            className="inline-flex min-h-11 items-center gap-2 border-2 border-line bg-surface2 px-4 font-display text-[13px] font-semibold hover:bg-surface3 hover:text-accent"
          >
            See the plan <ArrowRight size={14} aria-hidden />
          </Link>
        </div>
      </section>

      <p className="mt-8 font-pixel text-[10px] tracking-wider text-muted">
        PROVISIONAL TRACK · {GIT_LESSON_COUNT} LESSONS · REPLACED LESSON BY LESSON
      </p>

      <ol className="mt-8 space-y-6">
        {GIT_MODULES.map((mod) => (
          <li key={mod.slug} className="pixel-panel overflow-hidden">
            <header className="border-b-2 border-line bg-surface2 px-4 py-3">
              <p className="font-pixel text-[10px] tracking-wider text-muted">
                MODULE {String(mod.order).padStart(2, "0")}
              </p>
              <h2 className="font-display font-bold text-xl mt-1">{mod.title}</h2>
              <p className="text-[13px] text-muted mt-1 max-w-3xl">{mod.description}</p>
            </header>
            <ul className="divide-y-2 divide-line">
              {mod.lessons.map((l) => (
                <li key={l.slug}>
                  <Link
                    href={l.href}
                    className="group flex items-start gap-3 px-4 py-3 hover:bg-surface2/60"
                  >
                    <span className="font-pixel text-[10px] text-accent mt-1 shrink-0">
                      {String(l.order).padStart(2, "0")}
                    </span>
                    <span className="min-w-0">
                      <span className="flex items-center gap-2 font-display font-bold text-[15px] group-hover:text-accent">
                        {l.shortTitle}
                        <ArrowRight size={13} aria-hidden className="opacity-0 group-hover:opacity-100" />
                      </span>
                      <span className="block text-[12.5px] text-muted mt-0.5">{l.summary}</span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </div>
  );
}
