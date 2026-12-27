export interface LessonMeta {
  slug: string;
  moduleSlug: string;
  order: number;
  shortTitle: string;
  title: string;
  summary: string;
  href: string;
}

export interface ModuleMeta {
  slug: string;
  order: number;
  title: string;
  tagline: string;
  description: string;
  lessons: LessonMeta[];
}

function lesson(
  moduleSlug: string,
  order: number,
  slug: string,
  shortTitle: string,
  title: string,
  summary: string,
): LessonMeta {
  return {
    slug,
    moduleSlug,
    order,
    shortTitle,
    title,
    summary,
    href: `/learn/${moduleSlug}/${slug}`,
  };
}

export const MODULES: ModuleMeta[] = [
  {
    slug: "foundations",
    order: 1,
    title: "How Python runs and remembers",
    tagline: "Programs, names, objects",
    description:
      "Before syntax drills: learn what a program is when it runs, what a name actually is, and why some changes are visible everywhere while others are not. Every later Python idea stands on this module.",
    lessons: [
      lesson(
        "foundations",
        1,
        "running-programs",
        "Running programs",
        "Running programs: statements, expressions and output",
        "How Python executes a script line by line, what expressions and statements are, and how to read output — and errors — like a programmer.",
      ),
      lesson(
        "foundations",
        2,
        "names-and-objects",
        "Names & objects",
        "Names refer to objects: variables are not boxes",
        "The mental model underpinning all of Python: names bound to objects, assignment as binding, and why two names can point at one thing.",
      ),
      lesson(
        "foundations",
        3,
        "mutable-and-immutable",
        "Mutable vs immutable",
        "Mutable and immutable objects: when changes stick",
        "Why lists change under every alias while numbers seem to change alone — mutation vs rebinding, and identity vs equality.",
      ),
    ],
  },
];

export const ALL_LESSONS: LessonMeta[] = MODULES.flatMap((m) => m.lessons);

export function getLesson(moduleSlug: string, lessonSlug: string): LessonMeta | undefined {
  return ALL_LESSONS.find((l) => l.moduleSlug === moduleSlug && l.slug === lessonSlug);
}

export function getAdjacent(lesson: LessonMeta): {
  prev?: LessonMeta;
  next?: LessonMeta;
} {
  const idx = ALL_LESSONS.findIndex(
    (l) => l.moduleSlug === lesson.moduleSlug && l.slug === lesson.slug,
  );
  return {
    prev: idx > 0 ? ALL_LESSONS[idx - 1] : undefined,
    next: idx >= 0 && idx < ALL_LESSONS.length - 1 ? ALL_LESSONS[idx + 1] : undefined,
  };
}

export function getModule(moduleSlug: string): ModuleMeta | undefined {
  return MODULES.find((m) => m.slug === moduleSlug);
}
