/**
 * Level 02 — the authoritative Git curriculum.
 *
 * The educational content lives in Markdown under `docs/level-02-git/lessons/`.
 * The metadata below is generated from the source inventory
 * (`docs/level-02-git/inventory.json` → `curriculum.json`) by
 * `scripts/git/build-curriculum.py`, so page numbers, source sections and lesson
 * status all trace back to the audit rather than being re-typed here.
 *
 * The twelve `docs/level-02-git/provisional/` lessons that the site used to serve
 * are a separate, temporary track (see `lib/git-curriculum.ts`) and disappear once
 * their replacements are written and verified.
 */
import data from "@/docs/level-02-git/curriculum.json";

export interface LessonSource {
  title: string;
  /** PG: [printed first, printed last]. LG: [PDF first, PDF last] — LG has no printed pages. */
  pages: [number, number];
}

export interface CourseLesson {
  id: string;
  slug: string;
  file: string;
  title: string;
  unit: string;
  optional: boolean;
  summary: string;
  volume: {
    pages_pg?: number;
    pages_lg?: number;
    chars?: number;
    commands?: number;
    figrefs?: number;
    images?: number;
  };
  sources: { PG: LessonSource[]; LG: LessonSource[] };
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

const BY_ID = new Map(COURSE_LESSONS.map((l) => [l.id, l]));

export function getCourseLesson(id: string): CourseLesson | undefined {
  return BY_ID.get(id.toUpperCase());
}

export function courseHref(lesson: CourseLesson): string {
  return `/git/lesson/${lesson.id}`;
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

/** "pp. 129–149" in the numbering each book actually uses. */
export function formatPages(book: "PG" | "LG", [a, b]: [number, number]): string {
  const label = book === "PG" ? "" : "PDF ";
  return a === b ? `${label}p. ${a}` : `${label}pp. ${a}–${b}`;
}

/** One line summarising where a lesson's material comes from. */
export function sourceSummary(lesson: CourseLesson): string {
  const pg = lesson.sources.PG;
  const lg = lesson.sources.LG;
  const span = (book: "PG" | "LG", list: LessonSource[]) => {
    if (!list.length) return null;
    const first = list[0].pages[0];
    const last = list[list.length - 1].pages[1];
    return book === "PG" ? `PG pp. ${first}–${last}` : `LG PDF pp. ${first}–${last}`;
  };
  return [span("PG", pg), span("LG", lg)].filter(Boolean).join(" · ");
}
