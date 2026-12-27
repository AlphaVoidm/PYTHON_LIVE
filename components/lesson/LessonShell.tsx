"use client";

import Link from "next/link";
import { useRef, useState, type ReactNode } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  BookmarkCheck,
  Check,
  Eye,
  FlaskConical,
  HelpCircle,
  ListChecks,
  Target,
  Terminal,
} from "lucide-react";
import { PixelLandscape, PixelWizard } from "@/components/art/PixelArt";
import { ALL_LESSONS } from "@/lib/curriculum";
import { lessonId, rankFor, useProgress } from "@/lib/progress";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export interface AdjacentLink {
  href: string;
  label: string;
}

const TABS = [
  { key: "learn", label: "Learn", icon: BookOpen },
  { key: "visualize", label: "Visualize", icon: Eye },
  { key: "code", label: "Code", icon: Terminal },
  { key: "practice", label: "Practice", icon: ListChecks },
  { key: "review", label: "Review", icon: BookmarkCheck },
] as const;

type TabKey = (typeof TABS)[number]["key"];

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
  const { completed, isComplete, markComplete } = useProgress();
  const [activeTab, setActiveTab] = useState<TabKey>("learn");
  const articleRef = useRef<HTMLElement | null>(null);
  const id = lessonId(moduleSlug, lessonSlug);
  const done = isComplete(id);
  const pct =
    ALL_LESSONS.length === 0
      ? 0
      : Math.round((completed.length / ALL_LESSONS.length) * 100);

  function scrollToSection(key: TabKey) {
    setActiveTab(key);
    const behavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "auto"
      : "smooth";
    if (key === "learn") {
      articleRef.current?.scrollIntoView({ behavior, block: "start" });
      return;
    }
    document
      .querySelector(`[data-lesson-section="${key}"]`)
      ?.scrollIntoView({ behavior, block: "start" });
  }

  return (
    <article ref={articleRef} className="mx-auto max-w-[1360px] px-4 sm:px-6 py-6 sm:py-8 scroll-mt-40">
      <nav aria-label="Breadcrumb" className="text-sm text-muted">
        <Link href="/curriculum" className="hover:text-accent font-display font-semibold">
          Learning path
        </Link>
        <span aria-hidden> › </span>
        <span>{moduleTitle}</span>
      </nav>

      {/* Parchment banner over the pixel night landscape (reference style) */}
      <section aria-label={`Lesson title: ${title}`} className="pixel-panel relative overflow-hidden mt-4">
        <PixelLandscape className="absolute inset-0 h-full w-full" />
        <div className="relative px-4 py-10 sm:py-14">
          <div className="parchment pixel-clip mx-auto max-w-2xl px-5 py-5 sm:px-8 sm:py-6 text-center">
            <p className="font-pixel text-[10px] sm:text-[11px] tracking-widest text-[#7a5a1e]">
              {eyebrow}
            </p>
            <h1 className="font-display font-extrabold text-2xl sm:text-4xl leading-[1.15] mt-2 text-[#3a2a12]">
              {title}
            </h1>
            <p className="mt-2 text-sm sm:text-[15px] font-display font-semibold text-[#6b4e1e]">
              {moduleTitle}
            </p>
          </div>
        </div>
      </section>

      {/* Section tabs — anchor navigation into the lesson's parts */}
      <nav
        aria-label="Lesson sections"
        className="pixel-panel sticky top-[72px] z-30 mt-5 flex overflow-x-auto"
      >
        {TABS.map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            type="button"
            onClick={() => scrollToSection(key)}
            aria-current={activeTab === key ? "true" : undefined}
            className={cn(
              "flex-1 min-w-[92px] inline-flex items-center justify-center gap-2 min-h-12 px-3 font-display text-sm font-semibold cursor-pointer border-b-4 border-transparent whitespace-nowrap",
              activeTab === key
                ? "bg-surface2 text-accent border-b-accent"
                : "text-muted hover:text-text hover:bg-surface2/60",
            )}
          >
            <Icon size={17} aria-hidden />
            {label}
          </button>
        ))}
      </nav>

      {/* Objectives — full panel below xl; the right rail carries it above xl */}
      <section
        aria-label="Learning objectives"
        data-lesson-section="learn"
        className="pixel-panel mt-6 xl:hidden"
      >
        <header className="flex items-center gap-2 px-4 py-3 border-b-2 border-line bg-surface2">
          <Target size={17} className="text-gold" aria-hidden />
          <h2 className="font-pixel text-[12px] tracking-wide">BY THE END, YOU CAN</h2>
        </header>
        <div className="p-5">
          <ObjectiveList objectives={objectives} done={done} />
          <PrereqNote prerequisites={prerequisites} />
        </div>
      </section>

      <div className="mt-4 grid gap-8 xl:grid-cols-[minmax(0,1fr)_320px] items-start">
        <div className="min-w-0">{children}</div>

        {/* Right rail (reference-style side panels) */}
        <aside className="hidden xl:block sticky top-[150px] space-y-5 self-start">
          <section aria-label="Your progress" className="pixel-panel overflow-hidden">
            <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent">
              YOUR PROGRESS
            </header>
            <div className="p-4">
              <p className="flex items-baseline justify-between">
                <span className="font-display font-bold">{rankFor(completed.length)}</span>
                <span className="font-mono text-sm text-muted">{pct}%</span>
              </p>
              <div
                className="h-3.5 border-2 border-line bg-surface2 mt-2"
                role="progressbar"
                aria-valuenow={pct}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`Module progress: ${completed.length} of ${ALL_LESSONS.length} lessons complete`}
              >
                <div className="h-full bg-good" style={{ width: `${pct}%` }} />
              </div>
              <p className="text-xs text-muted mt-2">
                {completed.length} of {ALL_LESSONS.length} lessons complete ·{" "}
                {completed.length * 100} XP
              </p>
            </div>
          </section>

          <section aria-label="Key takeaways" className="pixel-panel overflow-hidden">
            <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent">
              ★ KEY TAKEAWAYS
            </header>
            <div className="p-4">
              <ObjectiveList objectives={objectives} done={done} compact />
              <PrereqNote prerequisites={prerequisites} />
            </div>
          </section>

          <section aria-label="Quick check" className="pixel-panel overflow-hidden">
            <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-gold flex items-center gap-2">
              <HelpCircle size={15} aria-hidden /> QUICK CHECK
            </header>
            <div className="p-4 flex gap-3">
              <PixelWizard className="w-14 h-auto shrink-0 self-start" />
              <div>
                <p className="text-sm leading-relaxed">
                  The wizard insists: <strong>predict first, then reveal.</strong>{" "}
                  Wrong guesses in private are how the mental model gets fixed.
                </p>
                <Button
                  type="button"
                  size="sm"
                  variant="yellow"
                  className="mt-3"
                  onClick={() => scrollToSection("practice")}
                >
                  <ListChecks size={15} /> Jump to checks
                </Button>
              </div>
            </div>
          </section>

          <section aria-label="Code lab" className="pixel-panel overflow-hidden">
            <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent flex items-center gap-2">
              <FlaskConical size={15} aria-hidden /> CODE LAB
            </header>
            <div className="p-4">
              <p className="text-sm leading-relaxed text-muted">
                Real Python 3.13 runs in your browser on every bench below —
                no simulator, no fake output.
              </p>
              <Button
                type="button"
                variant="run"
                size="sm"
                className="mt-3"
                onClick={() => scrollToSection("code")}
              >
                <Terminal size={15} /> Jump to the lab
              </Button>
            </div>
          </section>
        </aside>
      </div>

      <footer id="lesson-review" data-lesson-section="review" className="mt-12 pixel-panel p-5 sm:p-6">
        <div className="flex flex-wrap items-center gap-3">
          {done ? (
            <p className="inline-flex items-center gap-2 font-display font-bold text-good" role="status">
              <Check size={19} strokeWidth={3} /> Lesson complete — nice work.
            </p>
          ) : (
            <Button type="button" variant="primary" onClick={() => markComplete(id)}>
              <Check size={17} strokeWidth={3} /> Mark lesson complete
            </Button>
          )}
          <span className="text-sm text-muted">
            Completing a lesson colours the path — pace yourself, the
            exercises are the point.
          </span>
        </div>
        <nav
          aria-label="Lesson navigation"
          className="flex flex-wrap items-center justify-between gap-3 mt-6"
        >
          {prev ? (
            <Link
              href={prev.href}
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-surface2 font-display font-semibold"
            >
              <ArrowLeft size={17} />
              <span>
                <span className="block text-[10px] font-pixel tracking-wider text-muted">PREVIOUS</span>
                {prev.label}
              </span>
            </Link>
          ) : (
            <span />
          )}
          <BookOpen size={22} className="text-accent hidden sm:block" aria-hidden />
          {next ? (
            <Link
              href={next.href}
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-accent-deep text-white font-display font-bold text-right"
            >
              <span>
                <span className="block text-[10px] font-pixel tracking-wider text-white/80">NEXT</span>
                {next.label}
              </span>
              <ArrowRight size={17} />
            </Link>
          ) : (
            <Link
              href="/curriculum"
              className="pixel-press inline-flex items-center gap-2 min-h-11 px-4 border-2 border-line bg-accent-deep text-white font-display font-bold"
            >
              Back to the path <ArrowRight size={17} />
            </Link>
          )}
        </nav>
      </footer>
    </article>
  );
}

function ObjectiveList({
  objectives,
  done,
  compact = false,
}: {
  objectives: string[];
  done: boolean;
  compact?: boolean;
}) {
  return (
    <ul className={cn("space-y-2 leading-relaxed", compact && "text-sm")}>
      {objectives.map((o) => (
        <li key={o} className="flex gap-2.5">
          <span
            aria-hidden
            className={cn(
              "mt-1.5 shrink-0 w-3 h-3 border-2 border-line",
              done ? "bg-good" : "bg-accent",
            )}
          />
          <span>{o}</span>
        </li>
      ))}
    </ul>
  );
}

function PrereqNote({
  prerequisites,
}: {
  prerequisites: { label: string; detail: string }[];
}) {
  return (
    <p className="mt-4 text-sm text-muted border-t-2 border-dashed border-line pt-3">
      <strong className="text-text font-display">Builds on:</strong>{" "}
      {prerequisites.length > 0 ? (
        <>
          {prerequisites.map((p) => p.label).join(" · ")} —{" "}
          {prerequisites.map((p) => p.detail).join(" ")}
        </>
      ) : (
        "nothing — this lesson starts from zero and defines every term it uses."
      )}
    </p>
  );
}
