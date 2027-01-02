import Link from "next/link";
import { BookOpen } from "lucide-react";
import {
  COURSE_BOOKS,
  COURSE_COUNTS,
  COURSE_LESSONS,
  COURSE_UNITS,
  courseHref,
  pageVolume,
  sourceRef,
} from "@/lib/structures-course";

export const metadata = {
  title: "Data structures curriculum plan and sources — level 05 of ASCENT",
  description:
    "Every lesson of level 05 with the sections and page ranges it owns in Data Structures and Algorithms in Python and The Algorithm Design Manual, generated from the source inventory.",
};

export default function StructuresCurriculumPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/structures" className="hover:text-accent">
          Level 05 · Data structures
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">Curriculum</span>
      </nav>

      <header className="pixel-panel p-5 sm:p-7">
        <p className="font-pixel text-[10px] tracking-wider text-accent">PLAN &amp; SOURCES</p>
        <h1 className="font-display font-bold text-3xl sm:text-4xl leading-[1.1] mt-2">
          {COURSE_COUNTS.planned} lessons, {COURSE_COUNTS.units} units
        </h1>
        <p className="text-muted mt-3 max-w-2xl text-[15px]">
          The list below is generated from the PDFs&apos; own outlines: each lesson owns specific
          sections, and each section owns a page range. A section is taught here, deferred to level 06
          with an owner recorded, or excluded with a reason — the build fails if one is left
          unaccounted for.
        </p>
        <dl className="mt-4 grid gap-3 sm:grid-cols-2 text-[12.5px]">
          {Object.entries(COURSE_BOOKS).map(([code, book]) => (
            <div key={code} className="border-2 border-line bg-surface2 p-3">
              <dt className="font-pixel text-[10px] tracking-wider text-accent">
                {code} · {book.chapters} CHAPTERS · {book.sections} SECTIONS
              </dt>
              <dd className="mt-1 text-muted">
                {book.name} — {book.pages} PDF pages, cited by {book.cited_by.toLowerCase()}.
              </dd>
            </div>
          ))}
        </dl>
      </header>

      <div className="mt-6 space-y-8">
        {COURSE_UNITS.map((unit) => (
          <section key={unit.name}>
            <h2 className="font-display font-bold text-xl mb-3">{unit.name}</h2>
            <ul className="space-y-3">
              {unit.lessons.map((id) => {
                const lesson = COURSE_LESSONS.find((l) => l.id === id);
                if (!lesson) return null;
                return (
                  <li key={id} className="pixel-panel p-4">
                    <div className="flex flex-wrap items-baseline gap-x-2">
                      <span className="font-pixel text-[10px] text-accent">{lesson.id}</span>
                      {lesson.written ? (
                        <Link href={courseHref(lesson)} className="font-display font-semibold hover:text-accent">
                          {lesson.title}
                        </Link>
                      ) : (
                        <span className="font-display font-semibold text-muted">{lesson.title}</span>
                      )}
                      <span className="text-[11px] text-muted">
                        {pageVolume(lesson)} pages · {lesson.written ? "written" : "planned"}
                      </span>
                    </div>
                    <p className="text-[12.5px] text-muted mt-1">{lesson.summary}</p>
                    <div className="mt-2 grid gap-2 sm:grid-cols-2">
                      {(["GTG", "TADM"] as const).map((code) =>
                        lesson.sources[code].length ? (
                          <div key={code} className="text-[11.5px]">
                            <p className="font-pixel text-[9.5px] tracking-wider text-muted inline-flex items-center gap-1">
                              <BookOpen size={10} aria-hidden /> {code}
                            </p>
                            <ul className="mt-1 space-y-0.5 text-muted">
                              {lesson.sources[code].map((s) => (
                                <li key={`${s.title}-${s.pdf_from}`}>
                                  {s.title} <span className="text-muted/70">({sourceRef(s)})</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                        ) : null,
                      )}
                    </div>
                  </li>
                );
              })}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
