import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getAdjacent, getLesson, getModule } from "@/lib/curriculum";
import LessonShell from "@/components/lesson/LessonShell";
import { FILES_COPY } from "./lesson-copy";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

const CONTENT_LOADERS: Record<string, () => Promise<MDXModule>> = {
  "files-encodings-and-with": () =>
    import("@/content/lessons/07-1-files-encodings-and-with.mdx"),
  "paths-with-pathlib": () =>
    import("@/content/lessons/07-2-paths-with-pathlib.mdx"),
  "csv-json-and-serialization": () =>
    import("@/content/lessons/07-3-csv-json-and-serialization.mdx"),
};

export function generateStaticParams() {
  return Object.keys(CONTENT_LOADERS).map((lesson) => ({ lesson }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ lesson: string }>;
}): Promise<Metadata> {
  const { lesson } = await params;
  const meta = getLesson("files", lesson);
  if (!meta) return {};
  return { title: `${meta.title} — Python Live`, description: meta.summary };
}

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lesson: string }>;
}) {
  const { lesson } = await params;
  const meta = getLesson("files", lesson);
  const loader = CONTENT_LOADERS[lesson];
  const copy = FILES_COPY[lesson];
  if (!meta || !loader || !copy) notFound();

  const mod = getModule(meta.moduleSlug)!;
  const { prev, next } = getAdjacent(meta);
  const Content = (await loader()).default;

  return (
    <LessonShell
      eyebrow={`MODULE 07 · LESSON 7.${meta.order}`}
      moduleTitle={mod.title}
      title={meta.title}
      objectives={copy.objectives}
      prerequisites={copy.prerequisites}
      moduleSlug={meta.moduleSlug}
      lessonSlug={meta.slug}
      prev={prev ? { href: prev.href, label: prev.shortTitle } : undefined}
      next={next ? { href: next.href, label: next.shortTitle } : undefined}
    >
      <Content />
    </LessonShell>
  );
}
