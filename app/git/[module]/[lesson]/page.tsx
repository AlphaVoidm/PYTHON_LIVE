import type { ComponentType } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import LessonShell from "@/components/lesson/LessonShell";
import {
  GIT_MODULES,
  getGitAdjacent,
  getGitLesson,
  getGitModule,
} from "@/lib/git-curriculum";

type MDXModule = { default: ComponentType<Record<string, unknown>> };

/** Static import map: every Git lesson is prerendered, one entry per lesson. */
const CONTENT_LOADERS: Record<string, Record<string, () => Promise<MDXModule>>> = {
  "git-orientation": {
    "what-version-control-is": () => import("@/docs/level-02-git/provisional/02-1-what-version-control-is.mdx"),
    "the-three-areas": () => import("@/docs/level-02-git/provisional/02-2-the-three-areas.mdx"),
    "first-repository": () => import("@/docs/level-02-git/provisional/02-3-first-repository.mdx"),
  },
  "git-objects": {
    "objects-and-hashes": () => import("@/docs/level-02-git/provisional/02-4-objects-and-hashes.mdx"),
    "the-index-and-amend": () => import("@/docs/level-02-git/provisional/02-5-the-index-and-amend.mdx"),
    "reading-history": () => import("@/docs/level-02-git/provisional/02-6-reading-history.mdx"),
  },
  "git-branches": {
    "branches-are-pointers": () => import("@/docs/level-02-git/provisional/02-7-branches-are-pointers.mdx"),
    "merges-and-conflicts": () => import("@/docs/level-02-git/provisional/02-8-merges-and-conflicts.mdx"),
    "rebase-and-cherry-pick": () => import("@/docs/level-02-git/provisional/02-9-rebase-and-cherry-pick.mdx"),
  },
  "git-collaboration": {
    "remotes-and-sync": () => import("@/docs/level-02-git/provisional/02-10-remotes-and-sync.mdx"),
    "pull-requests-and-review": () => import("@/docs/level-02-git/provisional/02-11-pull-requests-and-review.mdx"),
    "recovery-and-hygiene": () => import("@/docs/level-02-git/provisional/02-12-recovery-and-hygiene.mdx"),
  },
};

export function generateStaticParams() {
  return GIT_MODULES.flatMap((m) => m.lessons.map((l) => ({ module: m.slug, lesson: l.slug })));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ module: string; lesson: string }>;
}): Promise<Metadata> {
  const { module: moduleSlug, lesson } = await params;
  const meta = getGitLesson(moduleSlug, lesson);
  if (!meta) return {};
  return { title: `${meta.title} — level 02 · ASCENT`, description: meta.summary };
}

export default async function GitLessonPage({
  params,
}: {
  params: Promise<{ module: string; lesson: string }>;
}) {
  const { module: moduleSlug, lesson } = await params;
  const meta = getGitLesson(moduleSlug, lesson);
  const loader = CONTENT_LOADERS[moduleSlug]?.[lesson];
  if (!meta || !loader) notFound();

  const mod = getGitModule(meta.moduleSlug) ?? GIT_MODULES[0];
  const { prev, next } = getGitAdjacent(meta);
  const Content = (await loader()).default;

  return (
    <LessonShell
      eyebrow="LEVEL 02 · GIT"
      moduleTitle={mod.title}
      title={meta.title}
      objectives={meta.objectives}
      prerequisites={meta.prerequisites}
      moduleSlug={meta.moduleSlug}
      lessonSlug={meta.slug}
      hubHref="/git"
      hubLabel="Level 02 · Git"
      hideConsole
      prev={prev ? { href: prev.href, label: prev.shortTitle } : undefined}
      next={next ? { href: next.href, label: next.shortTitle } : undefined}
    >
      <Content />
    </LessonShell>
  );
}
