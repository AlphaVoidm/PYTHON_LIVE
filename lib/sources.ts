import booksJson from "@/content/atlas/books.json";
import sourceJson from "@/content/atlas/lesson-sources.json";
import { ALL_LESSONS, getLesson } from "@/lib/curriculum";

export interface BookChapter {
  t: string;
  s: number;
  e: number;
  secs: [string, number, number][];
}

export interface BookAtlas {
  id: string;
  title: string;
  pages: number;
  toc: number;
  tagged: number;
  chapters: BookChapter[];
}

export interface SourceRef {
  b: string;
  p: number;
  q: number;
  h: string;
  n: number;
}

export const BOOKS = booksJson.books as BookAtlas[];
export const ATLAS_TOTALS = booksJson.totals as {
  pages: number;
  tagged: number;
  chapters: number;
  sections: number;
};

const SOURCES = sourceJson as unknown as Record<string, SourceRef[]>;

/** Short academic names used in the UI (the books themselves are B1–B10). */
export const BOOK_LABELS: Record<string, string> = {
  B1: "Python Crash Course",
  B2: "Fluent Python",
  B3: "Effective Python",
  B4: "Python Cookbook",
  B5: "The Quick Python Book",
  B6: "Learning Scientific Programming",
  B7: "Automate the Boring Stuff",
  B8: "Python for the Absolute Beginner",
  B9: "Learning Python",
  B10: "Intro to Scientific Computing",
};

/**
 * Curriculum lesson -> topic id used by the page scan.
 * Module 12 lesson 3 fans out to the four elective topics.
 */
export function topicIdsFor(moduleSlug: string, lessonOrder: number): string[] {
  const mod = ALL_LESSONS.find(
    (l) => l.moduleSlug === moduleSlug && l.order === lessonOrder,
  );
  if (!mod) return [];
  const moduleIndex = moduleSlugToNumber(moduleSlug);
  if (!moduleIndex) return [];
  if (moduleSlug === "capstone" && lessonOrder === 3) {
    return ["m12-l3a", "m12-l3b", "m12-l3c", "m12-l3d"];
  }
  return [`m${String(moduleIndex).padStart(2, "0")}-l${lessonOrder}`];
}

const MODULE_ORDER: Record<string, number> = {
  foundations: 1,
  values: 2,
  collections: 3,
  "control-flow": 4,
  functions: 5,
  errors: 6,
  files: 7,
  modules: 8,
  oop: 9,
  iteration: 10,
  testing: 11,
  capstone: 12,
  algorithms: 13,
  tooling: 14,
  web: 15,
  ecosystem: 16,
};

export function moduleSlugToNumber(slug: string): number | undefined {
  return MODULE_ORDER[slug];
}

/** Flat, de-duplicated list of book pages behind a lesson, strongest first. */
export function sourcesFor(moduleSlug: string, lessonSlug: string): SourceRef[] {
  const meta = getLesson(moduleSlug, lessonSlug);
  if (!meta) return [];
  const ids = topicIdsFor(moduleSlug, meta.order);
  const out: SourceRef[] = [];
  const seen = new Set<string>();
  for (const id of ids) {
    for (const ref of SOURCES[id] ?? []) {
      const key = `${ref.b}:${ref.h}`;
      if (seen.has(key)) continue;
      seen.add(key);
      out.push(ref);
    }
  }
  return out.slice(0, 6);
}
