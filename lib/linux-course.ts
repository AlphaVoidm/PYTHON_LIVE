/**
 * Level 03 — the authoritative Linux / command-line curriculum.
 *
 * The educational content lives in Markdown under `docs/level-03-linux/lessons/`.
 * The metadata below is generated from the source inventory
 * (`docs/level-03-linux/inventory.json` → `curriculum.json`) by
 * `scripts/linux/build-curriculum.py`, so page numbers, source sections and lesson
 * status all trace back to the audit rather than being re-typed here.
 *
 * Two books, two page conventions, both taken from the PDFs themselves:
 *   TLC  The Linux Command Line, 2nd ed. — cited by its own printed page (arabic
 *        body, roman front matter), resolved through the PDF's page labels.
 *   HLW  How Linux Works, 3rd ed. — has no printed page numbers in its text layer,
 *        so it is cited by PDF page.
 */
import data from "@/docs/level-03-linux/curriculum.json";

export type BookCode = "TLC" | "HLW";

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
    pages_tlc?: number;
    pages_hlw?: number;
    chars?: number;
    commands?: number;
    figrefs?: number;
    images?: number;
  };
  sources: { TLC: LessonSource[]; HLW: LessonSource[] };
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
  return `/linux/lesson/${lesson.id}`;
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
    return book === "TLC" ? `TLC pp. ${first}–${last}` : `HLW PDF pp. ${first}–${last}`;
  };
  return [span("TLC", lesson.sources.TLC), span("HLW", lesson.sources.HLW)]
    .filter(Boolean)
    .join(" · ");
}

/** Total pages of source material assigned to a lesson. */
export function pageVolume(lesson: CourseLesson): number {
  return (lesson.volume.pages_tlc ?? 0) + (lesson.volume.pages_hlw ?? 0);
}
