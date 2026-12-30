/**
 * Level 04 — the authoritative Python-for-data-analysis curriculum.
 *
 * The educational content lives in Markdown under `docs/level-04-data-analysis/lessons/`.
 * The metadata below is generated from the source inventory
 * (`docs/level-04-data-analysis/inventory.json` → `curriculum.json`) by
 * `scripts/data/build-curriculum.py`, so page numbers, source sections and lesson
 * status all trace back to the audit rather than being re-typed here.
 *
 * Two books, one page convention, both taken from the PDFs themselves:
 *   PDA  Python for Data Analysis, 3rd ed. — cited by its own printed page
 *        (arabic body, roman front matter), resolved through the PDF's page labels.
 *   PCB  Pandas Cookbook — cited the same way, with its own offset. Neither book is
 *        cited by PDF page unless a citation says so explicitly.
 */
import data from "@/docs/level-04-data-analysis/curriculum.json";

export type BookCode = "PDA" | "PCB";

export interface LessonSource {
  title: string;
  /** Pre-formatted in the book's own numbering, e.g. "pp. 12–14" or "PDF pp. 23–25". */
  ref: string;
  tier: string;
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
    pages_pda?: number;
    pages_pcb?: number;
    chars?: number;
    commands?: number;
    figrefs?: number;
    images?: number;
  };
  sources: { PDA: LessonSource[]; PCB: LessonSource[] };
  written: boolean;
}

export interface CourseUnit {
  title: string;
  short: string;
  lessons: string[];
}

export const COURSE_LESSONS = data.lessons as CourseLesson[];
export const COURSE_UNITS = data.units as CourseUnit[];
export const COURSE_COUNTS = data.counts as {
  lessons: number;
  optional: number;
  written: number;
  units: number;
};
export const COURSE_BOOKS = data.books as Record<
  BookCode,
  { name: string; pages: number; chapters: number; sections: number; cited_by: string }
>;

const BY_ID = new Map(COURSE_LESSONS.map((l) => [l.id, l]));

export function getCourseLesson(id: string): CourseLesson | undefined {
  return BY_ID.get(id.toUpperCase());
}

export function courseHref(lesson: CourseLesson): string {
  return `/data/lesson/${lesson.id}`;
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

/** One line summarising where a lesson's material comes from. */
export function sourceSummary(lesson: CourseLesson): string {
  const span = (book: BookCode, list: LessonSource[]) => {
    if (!list.length) return null;
    const first = list[0].ref.replace(/^p\. /, "").split("–")[0];
    const last = list[list.length - 1].ref.replace(/^p\. /, "").split("–").pop();
    return `${book} pp. ${first}–${last}`;
  };
  return [span("PDA", lesson.sources.PDA), span("PCB", lesson.sources.PCB)]
    .filter(Boolean)
    .join(" · ");
}

/** Total pages of source material assigned to a lesson. */
export function pageVolume(lesson: CourseLesson): number {
  return (lesson.volume.pages_pda ?? 0) + (lesson.volume.pages_pcb ?? 0);
}
