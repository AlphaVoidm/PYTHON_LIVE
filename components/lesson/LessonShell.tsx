"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { ArrowLeft, ArrowRight, Check, Target } from "lucide-react";
import { lessonId, useProgress } from "@/lib/progress";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export interface AdjacentLink {
  href: string;
  label: string;
}

export default function LessonShell({
  eyebrow,
  moduleTitle,
  title,
  objectives,
  prerequisites,
  moduleSlug,
  lessonSlug,
  prev,
  next,
  children,
}: {
  eyebrow: string;
  moduleTitle: string;
  title: string;
  objectives: string[];
  prerequisites: { label: string; detail: string }[];
  moduleSlug: string;
  lessonSlug: string;
  prev?: AdjacentLink;
  next?: AdjacentLink;
  children: ReactNode;
}) {
  const { isComplete, markComplete } = useProgress();
  const id = lessonId(moduleSlug, lessonSlug);
  const done = isComplete(id);

  return (
    <article className="mx-auto max-w-3xl px-4 sm:px-6 py-8 sm:py-10">
      <nav aria-label="Breadcrumb" className="text-sm text-muted">
        <Link href="/curriculum" className="hover:text-pyblue font-display font-semibold">
          Learning path
        </Link>
        <span aria-hidden> › </span>
        <span>{moduleTitle}</span>
      </nav>

      <p className="font-pixel text-[11px] tracking-wider text-pyblue mt-6">{eyebrow}</p>
      <h1 className="font-display font-bold text-3xl sm:text-[2.6rem] leading-[1.12] mt-2">
        {title}
      </h1>

      <section
        aria-label="Learning objectives"
        className="pixel-panel p-5 mt-6"
      >
        <h2 className="font-display font-bold flex items-center gap-2">
          <Target size={18} className="text-pyyellow" aria-hidden />
          By the end, you can
        </h2>
        <ul className="mt-3 space-y-2 leading-relaxed">
          {objectives.map((o) => (
            <li key={o} className="flex gap-2.5">
              <span
                aria-hidden
                className={cn(
                  "mt-1.5 shrink-0 w-3 h-3 border-2 border-line",
                  done ? "bg-good" : "bg-pyyellow",
                )}
              />
              <span>{o}</span>
            </li>
          ))}
        </ul>
        {prerequisites.length > 0 ? (
          <p className="mt-4 text-sm text-muted border-t-2 border-dashed border-line pt-3">
            <strong className="text-text font-display">Builds on:</strong>{" "}
            {prerequisites.map((p) => p.label).join(" · ")} —{" "}
            {prerequisites.map((p) => p.detail).join(" ")}
          </p>
        ) : (
          <p className="mt-4 text-sm text-muted border-t-2 border-dashed border-line pt-3">
            <strong className="text-text font-display">Builds on:</strong> nothing
            — this lesson starts from zero and defines every term it uses.
          </p>
        )}
      </section>

      <div className="lesson-prose">{children}</div>

      <footer className="mt-12 border-t-2 border-line pt-6">
        <div className="flex flex-wrap items-center gap-3">
          {done ? (
            <p className="inline-flex items-center gap-2 font-display font-bold text-good" role="status">
              <Check size={19} strokeWidth={3} /> Lesson complete — nice work.
            </p>
          ) : (
            <Button
              type="button"
              variant="yellow"
              onClick={() => markComplete(id)}
            >
              <Check size={17} strokeWidth={3} /> Mark lesson complete
            </Button>
          )}
          <span className="text-sm text-muted">
            Completing a lesson unlocks the path colour — pace yourself, the
            exercises are the point.
          </span>
        </div>
        <nav
          aria-label="Lesson navigation"
          className="flex flex-wrap justify-between gap-3 mt-6"
        >
          {prev ? (
            <Link
              href={prev.href}
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-surface font-display font-semibold"
            >
              <ArrowLeft size={17} /> {prev.label}
            </Link>
          ) : (
            <span />
          )}
          {next ? (
            <Link
              href={next.href}
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-pyyellow text-[#1a1400] font-display font-bold"
            >
              Next: {next.label} <ArrowRight size={17} />
            </Link>
          ) : (
            <Link
              href="/curriculum"
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-pyyellow text-[#1a1400] font-display font-bold"
            >
              Back to the path <ArrowRight size={17} />
            </Link>
          )}
        </nav>
      </footer>
    </article>
  );
}
