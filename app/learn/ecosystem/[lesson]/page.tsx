import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getAdjacent, getLesson, getModule } from "@/lib/curriculum";
import LessonShell from "@/components/lesson/LessonShell";
import { ECOSYSTEM_COPY } from "./lesson-copy";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

const CONTENT_LOADERS: Record<string, () => Promise<MDXModule>> = {
  "paradigms-procedural-functional-oop": () =>
    import("@/content/lessons/16-1-paradigms-procedural-functional-oop.mdx"),
  "requests-httpx-click-and-rich": () =>
    import("@/content/lessons/16-2-requests-httpx-click-and-rich.mdx"),
  "dashboards-from-data-to-page": () =>
    import("@/content/lessons/16-3-dashboards-from-data-to-page.mdx"),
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
  const meta = getLesson("ecosystem", lesson);
  if (!meta) return {};
  return { title: `${meta.title} — Python Live`, description: meta.summary };
}

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lesson: string }>;
}) {
  const { lesson } = await params;
  const meta = getLesson("ecosystem", lesson);
  const loader = CONTENT_LOADERS[lesson];
  const copy = ECOSYSTEM_COPY[lesson];
  if (!meta || !loader || !copy) notFound();

  const mod = getModule(meta.moduleSlug)!;
  const { prev, next } = getAdjacent(meta);
  const Content = (await loader()).default;

  return (
    <LessonShell
      eyebrow={`MODULE 16 · LESSON 16.${meta.order}`}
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
