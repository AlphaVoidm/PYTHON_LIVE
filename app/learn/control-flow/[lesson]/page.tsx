import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getAdjacent, getLesson, getModule } from "@/lib/curriculum";
import LessonShell from "@/components/lesson/LessonShell";
import { CONTROL_FLOW_COPY } from "./lesson-copy";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

const CONTENT_LOADERS: Record<string, () => Promise<MDXModule>> = {
  "conditionals-and-match": () =>
    import("@/content/lessons/04-1-conditionals-and-match.mdx"),
  "loops-and-iteration": () =>
    import("@/content/lessons/04-2-loops-and-iteration.mdx"),
  "comprehensions-and-loop-hazards": () =>
    import("@/content/lessons/04-3-comprehensions-and-loop-hazards.mdx"),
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
  const meta = getLesson("control-flow", lesson);
  if (!meta) return {};
  return { title: `${meta.title} — Python Live`, description: meta.summary };
}

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lesson: string }>;
}) {
  const { lesson } = await params;
  const meta = getLesson("control-flow", lesson);
  const loader = CONTENT_LOADERS[lesson];
  const copy = CONTROL_FLOW_COPY[lesson];
  if (!meta || !loader || !copy) notFound();

  const mod = getModule(meta.moduleSlug)!;
  const { prev, next } = getAdjacent(meta);
  const Content = (await loader()).default;

  return (
    <LessonShell
      eyebrow={`MODULE 04 · LESSON 4.${meta.order}`}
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
