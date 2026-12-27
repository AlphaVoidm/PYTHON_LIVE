import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getAdjacent, getLesson, getModule } from "@/lib/curriculum";
import LessonShell from "@/components/lesson/LessonShell";
import {
  EXECUTION_MODEL,
  MEMORY_VIZ,
  MUTATION_VIZ,
  type VizModel,
} from "@/lib/viz-models";
import { LESSON_COPY } from "./lesson-copy";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

const CONTENT_LOADERS: Record<string, () => Promise<MDXModule>> = {
  "running-programs": () =>
    import("@/content/lessons/01-1-running-programs.mdx"),
  "names-and-objects": () =>
    import("@/content/lessons/01-2-names-and-objects.mdx"),
  "mutable-and-immutable": () =>
    import("@/content/lessons/01-3-mutable-and-immutable.mdx"),
};

const VIZ_MODELS: Record<string, VizModel> = {
  "running-programs": EXECUTION_MODEL,
  "names-and-objects": MEMORY_VIZ,
  "mutable-and-immutable": MUTATION_VIZ,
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
  const meta = getLesson("foundations", lesson);
  if (!meta) return {};
  return { title: `${meta.title} — Python Live`, description: meta.summary };
}

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lesson: string }>;
}) {
  const { lesson } = await params;
  const meta = getLesson("foundations", lesson);
  const loader = CONTENT_LOADERS[lesson];
  const copy = LESSON_COPY[lesson];
  if (!meta || !loader || !copy) notFound();

  const mod = getModule(meta.moduleSlug)!;
  const { prev, next } = getAdjacent(meta);
  const Content = (await loader()).default;
  const viz = VIZ_MODELS[lesson];
  const finalStep = viz?.steps[viz.steps.length - 1];
  const example =
    viz && finalStep
      ? {
          code: viz.code,
          output: finalStep.console,
          names: finalStep.names,
          objects: finalStep.objects,
        }
      : undefined;

  return (
    <LessonShell
      eyebrow={`MODULE 01 · LESSON 1.${meta.order}`}
      moduleTitle={mod.title}
      title={meta.title}
      objectives={copy.objectives}
      prerequisites={copy.prerequisites}
      moduleSlug={meta.moduleSlug}
      lessonSlug={meta.slug}
      prev={prev ? { href: prev.href, label: prev.shortTitle } : undefined}
      next={next ? { href: next.href, label: next.shortTitle } : undefined}
      example={example}
    >
      <Content />
    </LessonShell>
  );
}
