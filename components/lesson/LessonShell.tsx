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
  HelpCircle,
  ListChecks,
  Target,
  Terminal,
} from "lucide-react";
import { PixelLandscape } from "@/components/art/PixelArt";
import MiniConsole from "@/components/lab/MiniConsole";
import SourceMap from "@/components/lesson/SourceMap";
import { lessonId, useProgress } from "@/lib/progress";
import { ALL_LESSONS } from "@/lib/curriculum";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export interface AdjacentLink {
  href: string;
  label: string;
}

/** Final-step snapshot of the lesson's visualisation truth model,
 *  shown in the right rail (Code Example / Output / Memory Diagram). */
export interface LessonExample {
  code: string[];
  output: string[];
  names: { name: string; objectId: string }[];
  objects: { id: string; type: string; value: string }[];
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
  example,
  hubHref = "/curriculum",
  hubLabel = "Learning path",
  hideConsole = false,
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
  example?: LessonExample;
  /** Where the breadcrumb's first link goes (defaults to the Python learning path). */
  hubHref?: string;
  hubLabel?: string;
  /** Hide the Python console for levels that do not run Python. */
  hideConsole?: boolean;
  children: ReactNode;
}) {
  const { isComplete, markComplete } = useProgress();
  const [activeTab, setActiveTab] = useState<TabKey>("learn");
  const articleRef = useRef<HTMLElement | null>(null);
  const id = lessonId(moduleSlug, lessonSlug);
  const done = isComplete(id);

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
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-x-1.5 gap-y-1 text-sm text-muted">
        <Link href={hubHref} className="hover:text-accent font-display font-semibold">
          {hubLabel}
        </Link>
        <span aria-hidden>›</span>
        <Link
          href={hubHref}
          className="hover:text-accent font-display font-semibold max-w-[38ch] truncate"
          title={moduleTitle}
        >
          {moduleTitle}
        </Link>
        <span aria-hidden>›</span>
        <span className="text-text font-display font-semibold max-w-[44ch] truncate" title={title}>
          {title}
        </span>
      </nav>

      {/* Parchment banner over the pixel night landscape (reference style) */}
      <section aria-label={`Lesson title: ${title}`} className="pixel-panel relative overflow-hidden mt-4">
        <PixelLandscape className="absolute inset-0 h-full w-full" />
        <div className="relative px-4 py-10 sm:py-14">
          <div className="parchment pixel-clip mx-auto max-w-[580px] px-5 py-5 sm:px-8 sm:py-6 text-center">
            <p className="font-pixel text-[10px] sm:text-[11px] tracking-widest text-[#7a5a1e]">
              {eyebrow}
            </p>
            <h1 className="font-pixel font-bold text-xl sm:text-[1.75rem] leading-[1.35] mt-2 text-[#3a2a12]">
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
        <div className="min-w-0">
          {children}
          {hideConsole ? null : <MiniConsole />}
        </div>

        {/* Right rail (reference-style side panels) */}
        <aside className="hidden xl:block sticky top-[150px] space-y-5 self-start">
          {example ? (
            <>
              <section aria-label="Code example" className="pixel-panel overflow-hidden">
                <header className="flex items-center gap-2 px-4 py-2.5 border-b-2 border-line bg-surface2">
                  <span className="font-pixel text-[11px] tracking-wider text-accent">
                    CODE EXAMPLE
                  </span>
                  <span aria-hidden className="ml-auto flex gap-1">
                    <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
                    <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
                  </span>
                </header>
                <div className="p-3">
                  <ol className="font-mono text-[13px] leading-relaxed">
                    {example.code.map((line, i) => (
                      <li key={i} className="flex gap-2.5 whitespace-pre">
                        <span aria-hidden className="text-muted select-none w-4 text-right shrink-0">
                          {i + 1}
                        </span>
                        <span className="break-all">{line}</span>
                      </li>
                    ))}
                  </ol>
                  <Button
                    type="button"
                    variant="run"
                    size="sm"
                    className="mt-3"
                    onClick={() => scrollToSection("code")}
                  >
                    <Terminal size={15} /> Run it in the lab
                  </Button>
                </div>
              </section>

              <section aria-label="Example output" className="pixel-panel overflow-hidden">
                <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent">
                  OUTPUT
                </header>
                <div className="p-3">
                  <div className="pixel-inset p-3 font-mono text-[13px] leading-relaxed min-h-16">
                    {example.output.length > 0 ? (
                      example.output.map((line, i) => (
                        <p key={i} className="whitespace-pre-wrap break-words">
                          {line}
                        </p>
                      ))
                    ) : (
                      <p className="text-muted">(no output)</p>
                    )}
                    <p aria-hidden className="text-good">
                      &gt;_
                    </p>
                  </div>
                  <p className="text-[11px] text-muted mt-2 px-1">
                    Preview of the example above — it runs for real in the
                    Code Lab.
                  </p>
                </div>
              </section>

              <section aria-label="Memory diagram" className="pixel-panel overflow-hidden">
                <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent">
                  MEMORY DIAGRAM
                </header>
                <div className="p-3 space-y-2">
                  {example.names.length === 0 ? (
                    <p className="text-sm text-muted px-1">
                      No names bound in this example.
                    </p>
                  ) : (
                    example.names.map((n) => {
                      const obj = example.objects.find((o) => o.id === n.objectId);
                      return (
                        <p key={n.name} className="flex items-center gap-2 min-w-0">
                          <code className="font-mono font-bold text-sm bg-surface2 border-2 border-accent text-viz-name px-2 py-0.5 shrink-0">
                            {n.name}
                          </code>
                          <span aria-hidden className="flex-1 border-t-2 border-dashed border-accent/70 min-w-2" />
                          <ArrowRight size={14} className="text-accent shrink-0" aria-hidden />
                          <code className="font-mono text-sm bg-surface2 border-2 border-gold text-viz-object px-2 py-0.5 truncate">
                            {obj ? `${obj.value} ` : "?"}
                            <span className="text-viz-type text-xs">{obj?.type}</span>
                          </code>
                        </p>
                      );
                    })
                  )}
                  <p className="text-[11px] text-muted px-1 pt-1">
                    Final state of the example: names → objects they refer to.
                  </p>
                </div>
              </section>
            </>
          ) : null}

          <SourceMap moduleSlug={moduleSlug} lessonSlug={lessonSlug} />

          <section aria-label="Key takeaways" className="pixel-panel overflow-hidden">
            <header className="px-4 py-2.5 border-b-2 border-line bg-surface2 font-pixel text-[11px] tracking-wider text-accent flex items-center gap-2">
              <img src="/assets/bundle/gold-star.webp" alt="" className="h-4 w-auto" style={{ imageRendering: "pixelated" }} />
              KEY TAKEAWAYS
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
            <div className="p-4 flex gap-4">
              <img src="/assets/bundle/wizard.gif" alt="" className="h-32 w-auto shrink-0 self-center" style={{ imageRendering: "pixelated" }} />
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

        </aside>
      </div>

      <footer id="lesson-review" data-lesson-section="review" className="mt-12 pixel-panel p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            {done ? (
              <p className="inline-flex items-center gap-2 font-display font-bold text-good" role="status">
                <img
                  src="/assets/concept/sparkle.webp"
                  alt=""
                  className="h-5 w-auto"
                  style={{ imageRendering: "pixelated" }}
                />
                <Check size={19} strokeWidth={3} /> Lesson complete — nice work.
              </p>
            ) : (
              <Button type="button" variant="primary" onClick={() => markComplete(id)}>
                <Check size={17} strokeWidth={3} /> Mark lesson complete
              </Button>
            )}
            <span className="text-sm text-muted max-w-[330px]">
              Completing a lesson colours the path — pace yourself, the
              exercises are the point.
            </span>
          </div>
          <div className="hidden sm:flex items-center gap-2.5">
            <img
              src="/assets/bundle/brown-spellbook.webp"
              alt=""
              className="h-9 w-auto"
              style={{ imageRendering: "pixelated" }}
            />
            <span className="leading-tight">
              <span className="block font-pixel text-[9px] tracking-wider text-muted">
                CURRENT MODULE
              </span>
              <span className="block font-display text-sm font-bold">{moduleTitle}</span>
            </span>
          </div>
        </div>
        <nav
          aria-label="Lesson navigation"
          className="flex flex-wrap items-center justify-between gap-3 mt-5 pt-5 border-t-2 border-line"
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
            <span aria-hidden className="hidden md:block w-44" />
          )}
          <div className="flex items-center gap-1.5" role="img" aria-label="Module progress: completed lessons are filled squares">
            {ALL_LESSONS.map((l) => {
              const lid = lessonId(l.moduleSlug, l.slug);
              return (
                <span
                  key={lid}
                  title={l.title}
                  aria-hidden
                  className={cn(
                    "block w-3.5 h-3.5 border-2 border-line",
                    isComplete(lid) ? "bg-good" : "bg-surface2",
                    lid === id && "outline outline-2 outline-accent outline-offset-2",
                  )}
                />
              );
            })}
          </div>
          {next ? (
            <Link
              href={next.href}
              className="pixel-press inline-flex items-center gap-2.5 min-h-11 px-4 border-2 border-line bg-accent-deep text-white font-display font-bold"
            >
              <img
                src="/assets/bundle/open-tome.webp"
                alt=""
                className="h-7 w-auto"
                style={{ imageRendering: "pixelated" }}
              />
              <span className="text-right">
                <span className="block text-[10px] font-pixel tracking-wider text-white/80">NEXT</span>
                {next.label}
              </span>
              <ArrowRight size={17} />
            </Link>
          ) : (
            <Link
              href="/curriculum"
              className="pixel-press inline-flex items-center gap-2.5 min-h-11 px-4 border-2 border-line bg-accent-deep text-white font-display font-bold"
            >
              <img
                src="/assets/bundle/brown-spellbook.webp"
                alt=""
                className="h-7 w-auto"
                style={{ imageRendering: "pixelated" }}
              />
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
