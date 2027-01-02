import Link from "next/link";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, BookOpen } from "lucide-react";
import { LESSON_CONTENT } from "@/lib/structures-course-content.generated";
import {
  COURSE_LESSONS,
  courseHref,
  getCourseAdjacent,
  getCourseLesson,
  getUnitOf,
  sourceRef,
  sourceSummary,
  unitShort,
} from "@/lib/structures-course";

export const dynamicParams = false;

export function generateStaticParams() {
  return COURSE_LESSONS.filter((l) => l.written).map((l) => ({ id: l.id }));
}

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const lesson = getCourseLesson(id);
  if (!lesson) return {};
  return { title: `${lesson.title} — level 05 · ASCENT`, description: lesson.summary.slice(0, 180) };
}

export default async function StructuresCourseLessonPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lesson = getCourseLesson(id);
  const loader = LESSON_CONTENT[lesson?.id ?? ""];
  if (!lesson || !loader) notFound();

  const unit = getUnitOf(lesson);
  const { prev, next } = getCourseAdjacent(lesson.id);
  const Content = (await loader()).default;

  const sourceRows = [
    ...lesson.sources.GTG.map((s) => ({ book: "GTG" as const, ...s })),
    ...lesson.sources.TADM.map((s) => ({ book: "TADM" as const, ...s })),
  ];

  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/structures" className="hover:text-accent">
          Level 05 · Data structures
        </Link>
        <span aria-hidden>/</span>
        <Link href="/structures/curriculum" className="hover:text-accent">
          Curriculum
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">{lesson.id}</span>
      </nav>

      <header className="pixel-panel p-5 sm:p-7">
        <p className="font-pixel text-[10px] tracking-wider text-accent">
          {lesson.id} · {unitShort(unit) || lesson.unit}
        </p>
        <h1 className="font-display font-bold text-3xl sm:text-4xl leading-[1.1] mt-2">{lesson.title}</h1>
        <p className="mt-3 inline-flex flex-wrap items-center gap-2 text-[12.5px] text-muted">
          <BookOpen size={13} aria-hidden /> {sourceSummary(lesson)}
        </p>
      </header>

      <article className="mt-8 text-[1.02rem] leading-relaxed space-y-4">
        <Content />
      </article>

      <section aria-label="Sources for this lesson" className="pixel-panel mt-10 overflow-hidden">
        <header className="border-b-2 border-line bg-surface2 px-4 py-2.5">
          <h2 className="font-pixel text-[11px] tracking-wider text-accent">SOURCES FOR THIS LESSON</h2>
        </header>
        <ul className="divide-y-2 divide-line text-[13px]">
          {sourceRows.map((s) => (
            <li key={`${s.book}-${s.title}-${s.pdf_from}`} className="flex flex-wrap gap-x-2 px-4 py-2">
              <span className="font-pixel text-[10px] text-muted mt-0.5">{s.book}</span>
              <span className="text-text">{s.title}</span>
              <span className="text-muted">{sourceRef(s)}</span>
            </li>
          ))}
        </ul>
      </section>

      <nav aria-label="Lesson navigation" className="mt-8 flex flex-wrap items-stretch gap-3">
        {prev && prev.written && (
          <Link
            href={courseHref(prev)}
            className="pixel-panel flex min-h-12 flex-1 items-center gap-2 px-4 py-3 text-[13px] hover:bg-surface2/60"
          >
            <ArrowLeft size={14} aria-hidden />
            <span className="text-muted">{prev.id}</span> {prev.title}
          </Link>
        )}
        {next && (
          <Link
            href={next.written ? courseHref(next) : "/structures/curriculum"}
            className="pixel-panel flex min-h-12 flex-1 items-center justify-end gap-2 px-4 py-3 text-[13px] hover:bg-surface2/60"
          >
            <span className="text-muted">{next.id}</span> {next.title}
            <ArrowRight size={14} aria-hidden />
          </Link>
        )}
      </nav>
    </div>
  );
}
