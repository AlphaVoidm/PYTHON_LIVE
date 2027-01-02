import Link from "next/link";
import { ArrowRight, BookOpen, CheckCircle2, Layers } from "lucide-react";
import { COURSE_COUNTS, COURSE_LESSONS, COURSE_UNITS, courseHref, unitShort } from "@/lib/structures-course";
import { PixelLandscape } from "@/components/art/PixelArt";

export const metadata = {
  title: "Data Structures — level 05 of ASCENT",
  description:
    "Level 05's data-structures curriculum: 31 lessons in 8 units, written from Data Structures and Algorithms in Python and The Algorithm Design Manual, with every claim carrying a page and every cost measured on CPython 3.11.",
};

export default function StructuresHub() {
  const next = COURSE_LESSONS.find((l) => l.written);

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <Link href="/levels/5" className="hover:text-accent">
          Level 05
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">Data structures</span>
      </nav>

      <section aria-label="Data structures level" className="pixel-panel relative overflow-hidden mb-6 h-52 sm:h-64">
        <PixelLandscape className="absolute inset-0 h-full w-full" />
        <span className="absolute bottom-3 left-3 inline-flex items-center gap-2 border-2 border-line bg-surface/90 px-2.5 py-1.5 font-pixel text-[10px] sm:text-[11px] tracking-wider text-accent">
          <Layers size={13} aria-hidden /> LEVEL 05 · 31 OF 31 WRITTEN
        </span>
      </section>

      <section className="pixel-panel p-5 sm:p-7">
        <p className="font-pixel text-pyyellow text-xs tracking-wider mb-3">
          {COURSE_COUNTS.planned} LESSONS · {COURSE_COUNTS.written} WRITTEN · {COURSE_COUNTS.units} UNITS
        </p>
        <h1 className="font-display font-bold text-3xl sm:text-5xl leading-[1.08]">
          A container is a promise about cost. This level reads the promise, then measures it.
        </h1>
        <p className="text-muted text-lg mt-4 max-w-2xl">
          An array promises O(1) indexing and pays for it in resizing. A linked list promises O(1)
          insertion and pays for it in cache misses. A hash table promises O(1) lookup and pays for it
          in cycles. Every lesson takes one of those promises from Goodrich, Tamassia and Goldwasser,
          checks what Skiena says about choosing between them, then builds the structure in CPython and
          reports what it actually cost in bytes and nanoseconds — including the places where the
          2013 book and Python 3.11 disagree.
        </p>
        <p className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 text-[12.5px] text-muted">
          <span className="inline-flex items-center gap-1.5">
            <BookOpen size={13} aria-hidden /> Data Structures and Algorithms in Python (GTG) + The
            Algorithm Design Manual 3rd ed (Skiena)
          </span>
          <span className="inline-flex items-center gap-1.5">
            <CheckCircle2 size={13} aria-hidden /> Every claim carries a book and a page
          </span>
        </p>
        {next && (
          <Link
            href={courseHref(next)}
            className="mt-6 inline-flex min-h-11 items-center gap-2 border-2 border-line bg-accent px-4 font-display text-sm font-semibold text-surface hover:opacity-90"
          >
            Start with {next.id} · {next.title} <ArrowRight size={15} aria-hidden />
          </Link>
        )}
      </section>

      <section className="mt-6 grid gap-4 sm:grid-cols-2">
        {COURSE_UNITS.map((unit) => {
          const lessons = unit.lessons
            .map((id) => COURSE_LESSONS.find((l) => l.id === id)!)
            .filter(Boolean);
          const written = lessons.filter((l) => l.written).length;
          return (
            <div key={unit.name} className="pixel-panel p-4">
              <p className="font-pixel text-[10px] tracking-wider text-accent">{unitShort(unit).toUpperCase()}</p>
              <p className="mt-1 text-[12px] text-muted">
                {written} of {lessons.length} written
              </p>
              <ul className="mt-3 space-y-1 text-[13px]">
                {lessons.map((lesson) =>
                  lesson.written ? (
                    <li key={lesson.id}>
                      <Link href={courseHref(lesson)} className="hover:text-accent">
                        <span className="font-pixel text-[10px] text-muted mr-2">{lesson.id}</span>
                        {lesson.title}
                      </Link>
                    </li>
                  ) : (
                    <li key={lesson.id} className="text-muted/70">
                      <span className="font-pixel text-[10px] mr-2">{lesson.id}</span>
                      {lesson.title}
                    </li>
                  ),
                )}
              </ul>
            </div>
          );
        })}
      </section>

      <p className="mt-6 text-[13px] text-muted">
        The full plan — every lesson with the book sections and page ranges it owns, and the chapters
        deliberately left out — is on the{" "}
        <Link href="/structures/curriculum" className="text-accent hover:underline">
          curriculum page
        </Link>
        .
      </p>
    </div>
  );
}
