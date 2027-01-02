/**
 * Level 05 — the authoritative data-structures curriculum.
 *
 * The educational content lives in Markdown under
 * `docs/level-05-data-structures/lessons/`. The metadata below is generated from
 * the source inventory (`docs/level-05-data-structures/inventory.json` →
 * `curriculum.json`) by `scripts/data/build-curriculum-l5.py`, so page numbers,
 * source sections and lesson status all trace back to the audit rather than
 * being re-typed here.
 *
 * Two books, one page convention, both taken from the PDFs themselves:
 *   GTG   Data Structures and Algorithms in Python — cited by its own printed page,
 *         resolved through the PDF's page labels (printed 460 = PDF 482).
 *   TADM  The Algorithm Design Manual, 3rd ed. — cited the same way, with its own
 *         offset (printed 86 = PDF 104). TADM's catalog chapters print labels like
 *         "C1", which have no arithmetic, so those sources fall back to PDF pages.
 */
import data from "@/docs/level-05-data-structures/curriculum.json";

export type BookCode = "GTG" | "TADM";

export interface LessonSource {
  title: string;
  /** The book's own page label for the first page, e.g. "30", or "C1" in TADM's catalog. */
  printed_from: string | null;
  pdf_from: number;
  pdf_to: number;
}

export interface CourseLesson {
  id: string;
  slug: string;
  file: string | null;
  title: string;
  unit: string;
  optional: boolean;
  summary: string;
  volume: {
    pages_gtg?: number;
    pages_tadm?: number;
    chars?: number;
    commands?: number;
    figrefs?: number;
    images?: number;
  };
  sources: { GTG: LessonSource[]; TADM: LessonSource[] };
  written: boolean;
}

export interface CourseUnit {
  name: string;
  lessons: string[];
}

/**
 * The inventory only lists a source for a book that actually teaches the lesson, so
 * 18 lessons arrive with one key. Normalise both here, once, rather than guarding
 * every call site.
 */
function normalise(lesson: CourseLesson): CourseLesson {
  return {
    ...lesson,
    sources: { GTG: lesson.sources?.GTG ?? [], TADM: lesson.sources?.TADM ?? [] },
  };
}

export const COURSE_LESSONS = (data.lessons as CourseLesson[]).map(normalise);
export const COURSE_UNITS = data.units as CourseUnit[];
export const COURSE_COUNTS = data.counts as {
  planned: number;
  written: number;
  units: number;
};
export const COURSE_BOOKS = data.books as Record<
  BookCode,
  {
    name: string;
    pages: number;
    chapters: number;
    sections: number;
    cited_by: string;
  }
>;

const BY_ID = new Map(COURSE_LESSONS.map((l) => [l.id, l]));

export function getCourseLesson(id: string): CourseLesson | undefined {
  return BY_ID.get(id.toUpperCase());
}

export function courseHref(lesson: CourseLesson): string {
  return `/structures/lesson/${lesson.id}`;
}

export function getCourseAdjacent(id: string): { prev?: CourseLesson; next?: CourseLesson } {
  const i = COURSE_LESSONS.findIndex((l) => l.id === id.toUpperCase());
  return {
    prev: i > 0 ? COURSE_LESSONS[i - 1] : undefined,
    next: i >= 0 && i < COURSE_LESSONS.length - 1 ? COURSE_LESSONS[i + 1] : undefined,
  };
}

export function getUnitOf(lesson: CourseLesson): CourseUnit | undefined {
  return COURSE_UNITS.find((u) => u.lessons.includes(lesson.id));
}

/** A short name for a unit: "4 · Trees and heaps" → "Trees and heaps". */
export function unitShort(unit: CourseUnit | undefined): string {
  if (!unit) return "";
  return unit.name.includes("·") ? unit.name.split("·", 2)[1].trim() : unit.name;
}

/** One section's pages, in the book's own numbering. */
export function sourceRef(source: LessonSource): string {
  const start = source.printed_from;
  if (start && /^\d+$/.test(start)) {
    const span = source.pdf_to - source.pdf_from;
    return span > 0 ? `pp. ${start}–${Number(start) + span}` : `p. ${start}`;
  }
  return source.pdf_to > source.pdf_from
    ? `PDF pp. ${source.pdf_from}–${source.pdf_to}`
    : `PDF p. ${source.pdf_from}`;
}

/** One line summarising where a lesson's material comes from. */
export function sourceSummary(lesson: CourseLesson): string {
  const span = (book: BookCode, list: LessonSource[]) => {
    if (!list.length) return null;
    const first = sourceRef(list[0]).replace(/^(pp?\. |PDF pp?\. )/, "").split("–")[0];
    const last = sourceRef(list[list.length - 1])
      .replace(/^(pp?\. |PDF pp?\. )/, "")
      .split("–")
      .pop();
    return `${book} pp. ${first}–${last}`;
  };
  return [span("GTG", lesson.sources.GTG), span("TADM", lesson.sources.TADM)]
    .filter(Boolean)
    .join(" · ");
}

/** Total pages of source material assigned to a lesson. */
export function pageVolume(lesson: CourseLesson): number {
  return (lesson.volume.pages_gtg ?? 0) + (lesson.volume.pages_tadm ?? 0);
}
