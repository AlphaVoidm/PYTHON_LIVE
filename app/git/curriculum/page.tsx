import Link from "next/link";
import { ArrowRight, BookOpen, FileText, ShieldCheck } from "lucide-react";
import {
  COURSE_COUNTS,
  COURSE_LESSONS,
  COURSE_UNITS,
  courseHref,
  getCourseLesson,
  sourceSummary,
} from "@/lib/git-course";

export const metadata = {
  title: "Level 02 curriculum — the Git course, lesson by lesson",
  description:
    "The authoritative 38-lesson Git curriculum plus its optional appendix, built from Pro Git and Learning Git, with the sections and pages each lesson draws on.",
};

export default function GitCurriculumPage() {
  const written = COURSE_COUNTS.written;
  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <Link href="/levels/2" className="hover:text-accent">
          Level 02
        </Link>
        <span aria-hidden>/</span>
        <Link href="/git" className="hover:text-accent">
          Git
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">Curriculum</span>
      </nav>

      <section className="pixel-panel p-5 sm:p-7">
        <p className="font-pixel text-pyyellow text-xs tracking-wider mb-3">
          {COURSE_COUNTS.lessons} CORE LESSONS · {COURSE_COUNTS.units} UNITS · 1 OPTIONAL APPENDIX
        </p>
        <h1 className="font-display font-bold text-3xl sm:text-4xl leading-[1.1]">
          The curriculum, and the pages of the two books behind each lesson.
        </h1>
        <p className="text-muted text-lg mt-4 max-w-3xl">
          Every lesson below is written from <em>Pro Git</em> (2nd ed.) and <em>Learning Git</em>, section
          by section. The list is not a table of contents copied from either book: the two are merged
          where they overlap and kept apart where they disagree, and every section of both books is
          either assigned to a lesson or excluded with a stated reason.
        </p>
        <dl className="mt-5 grid gap-3 sm:grid-cols-3 text-[12.5px]">
          <div className="border-2 border-line bg-surface2 px-3 py-2">
            <dt className="font-pixel text-[10px] tracking-wider text-muted">AUTHORITATIVE SOURCE</dt>
            <dd className="mt-1 font-mono text-[12px] text-text">docs/level-02-git/lessons/*.md</dd>
          </div>
          <div className="border-2 border-line bg-surface2 px-3 py-2">
            <dt className="font-pixel text-[10px] tracking-wider text-muted">WRITTEN SO FAR</dt>
            <dd className="mt-1 text-text">
              {written} of {COURSE_LESSONS.length} lessons
            </dd>
          </div>
          <div className="border-2 border-line bg-surface2 px-3 py-2">
            <dt className="font-pixel text-[10px] tracking-wider text-muted">COVERAGE</dt>
            <dd className="mt-1 text-text">1,134 pages · 0 unassigned</dd>
          </div>
        </dl>
      </section>

      <section aria-label="How to read this page" className="pixel-panel mt-6 p-5">
        <h2 className="font-display font-bold text-lg flex items-center gap-2">
          <ShieldCheck size={16} aria-hidden className="text-accent" /> What the status labels mean
        </h2>
        <ul className="mt-3 space-y-2 text-[13px] text-muted">
          <li>
            <strong className="text-text">Planned</strong> — the sources are mapped and the pages are
            reserved, but the lesson text does not exist yet. Nothing is published under a name it has
            not earned.
          </li>
          <li>
            <strong className="text-text">Written</strong> — the Markdown lesson exists under
            <span className="font-mono"> docs/level-02-git/lessons/</span> and is rendered here from that
            file.
          </li>
          <li>
            <strong className="text-text">PG</strong> pages are the book&apos;s printed page numbers;{" "}
            <strong className="text-text">LG</strong> pages are PDF pages, because that book carries no
            printed numbering.
          </li>
        </ul>
      </section>

      <ol className="mt-8 space-y-6">
        {COURSE_UNITS.map((unit, ui) => (
          <li key={unit.title} className="pixel-panel overflow-hidden">
            <header className="border-b-2 border-line bg-surface2 px-4 py-3">
              <p className="font-pixel text-[10px] tracking-wider text-muted">
                {unit.title.startsWith("Appendix") ? "APPENDIX" : `UNIT ${String(ui + 1).padStart(2, "0")}`}
              </p>
              <h2 className="font-display font-bold text-xl mt-1">{unit.short}</h2>
            </header>
            <ul className="divide-y-2 divide-line">
              {unit.lessons.map((id) => {
                const lesson = getCourseLesson(id);
                if (!lesson) return null;
                const body = (
                  <>
                    <span className="font-pixel text-[10px] text-accent mt-1 shrink-0 w-8">{lesson.id}</span>
                    <span className="min-w-0 flex-1">
                      <span className="flex flex-wrap items-center gap-2 font-display font-bold text-[15px] group-hover:text-accent">
                        {lesson.title}
                        {lesson.optional && (
                          <span className="border border-line px-1.5 py-0.5 font-pixel text-[9px] tracking-wider text-muted">
                            OPTIONAL
                          </span>
                        )}
                        {lesson.written && <ArrowRight size={13} aria-hidden />}
                      </span>
                      <span className="mt-0.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[12px] text-muted">
                        <span className="inline-flex items-center gap-1">
                          <BookOpen size={11} aria-hidden /> {sourceSummary(lesson)}
                        </span>
                        <span className="inline-flex items-center gap-1">
                          <FileText size={11} aria-hidden />
                          {lesson.written ? "written" : "planned"}
                        </span>
                      </span>
                    </span>
                  </>
                );
                return (
                  <li key={id}>
                    {lesson.written ? (
                      <Link
                        href={courseHref(lesson)}
                        className="group flex items-start gap-3 px-4 py-3 hover:bg-surface2/60"
                      >
                        {body}
                      </Link>
                    ) : (
                      <div className="flex items-start gap-3 px-4 py-3 opacity-80">{body}</div>
                    )}
                  </li>
                );
              })}
            </ul>
          </li>
        ))}
      </ol>

      <p className="mt-8 text-[12.5px] text-muted">
        The twelve lessons under <Link href="/git" className="text-accent hover:underline">/git</Link> are
        a provisional track kept live while these are written; they are removed once their replacements
        exist and have passed the same source checks. The audit behind this page — every heading of both
        books, every page accounted for — is in{" "}
        <span className="font-mono">docs/level-02-git/AUDIT.md</span>.
      </p>
    </div>
  );
}
