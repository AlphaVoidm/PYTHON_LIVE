import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getAdjacent, getLesson, getModule } from "@/lib/curriculum";
import LessonShell from "@/components/lesson/LessonShell";
import { WEB_COPY } from "./lesson-copy";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

const CONTENT_LOADERS: Record<string, () => Promise<MDXModule>> = {
  "http-from-first-principles": () => import("@/content/lessons/15-1-http-from-first-principles.mdx"),
  "wsgi-and-sync-frameworks": () => import("@/content/lessons/15-2-wsgi-and-sync-frameworks.mdx"),
  "asgi-and-async-frameworks": () => import("@/content/lessons/15-3-asgi-and-async-frameworks.mdx"),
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
  const meta = getLesson("web", lesson);
  if (!meta) return {};
  return { title: `${meta.title} — Python Live`, description: meta.summary };
}

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lesson: string }>;
}) {
  const { lesson } = await params;
  const meta = getLesson("web", lesson);
  const loader = CONTENT_LOADERS[lesson];
  const copy = WEB_COPY[lesson];
  if (!meta || !loader || !copy) notFound();

  const mod = getModule(meta.moduleSlug)!;
  const { prev, next } = getAdjacent(meta);
  const Content = (await loader()).default;

  return (
    <LessonShell
      eyebrow={`MODULE 15 · LESSON 15.${meta.order}`}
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
