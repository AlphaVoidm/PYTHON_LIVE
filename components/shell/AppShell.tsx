"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Check,
  Circle,
  Home,
  Map,
  Moon,
  Sun,
  Turtle,
  Zap,
  FlaskConical,
} from "lucide-react";
import { useThemeMotion } from "@/app/providers";
import { ALL_LESSONS, MODULES } from "@/lib/curriculum";
import { lessonId, useProgress } from "@/lib/progress";
import { cn } from "@/lib/utils";

export function Logo() {
  return (
    <Link href="/" className="flex items-center gap-3 shrink-0" aria-label="Python Live home">
      <span
        aria-hidden
        className="grid place-items-center w-9 h-9 border-2 border-line bg-pyyellow text-[#1a1400] font-pixel text-lg pixel-press"
      >
        &gt;_
      </span>
      <span className="leading-none">
        <span className="block font-pixel text-[15px] tracking-wide">
          PYTHON<span className="text-pyblue">LIVE</span>
        </span>
        <span className="block text-[11px] text-muted mt-1 font-display">
          a pixel workshop for Python
        </span>
      </span>
    </Link>
  );
}

export function TopBar() {
  const { theme, motion, toggleTheme, toggleMotion } = useThemeMotion();
  const { completed } = useProgress();
  const pct = Math.round((completed.length / ALL_LESSONS.length) * 100);

  return (
    <header className="sticky top-0 z-40 border-b-2 border-line bg-bg/95 backdrop-blur-sm">
      <div className="mx-auto max-w-[1500px] px-4 sm:px-6 h-16 flex items-center gap-4">
        <Logo />
        <nav aria-label="Primary" className="hidden md:flex items-center gap-1 ml-4">
          <Link
            href="/"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Workshop
          </Link>
          <Link
            href="/curriculum"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Learning path
          </Link>
        </nav>
        <div className="ml-auto flex items-center gap-2 sm:gap-3">
          <div
            className="hidden sm:flex items-center gap-2"
            title={`${completed.length} of ${ALL_LESSONS.length} lessons complete`}
          >
            <div
              className="w-24 h-3 border-2 border-line bg-surface2"
              role="progressbar"
              aria-valuenow={pct}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label={`Progress: ${completed.length} of ${ALL_LESSONS.length} lessons complete`}
            >
              <div
                className="h-full bg-pyyellow transition-all"
                style={{ width: `${pct}%` }}
              />
            </div>
            <span className="text-xs font-display text-muted">
              {completed.length}/{ALL_LESSONS.length}
            </span>
          </div>
          <button
            type="button"
            onClick={toggleMotion}
            aria-pressed={motion === "reduced"}
            title={
              motion === "reduced"
                ? "Motion is reduced — click for full motion"
                : "Motion is full — click to reduce motion"
            }
            className="pixel-press inline-flex items-center gap-1.5 min-h-10 px-2.5 border-2 border-line bg-surface font-display text-xs font-semibold cursor-pointer"
          >
            {motion === "reduced" ? <Turtle size={16} /> : <Zap size={16} />}
            <span className="hidden lg:inline">
              {motion === "reduced" ? "Calm" : "Motion"}
            </span>
          </button>
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={theme === "night" ? "Switch to daylight theme" : "Switch to night theme"}
            title={theme === "night" ? "Daylight Bench" : "Night Lab"}
            className="pixel-press inline-flex items-center justify-center min-w-10 min-h-10 border-2 border-line bg-surface cursor-pointer"
          >
            {theme === "night" ? <Sun size={17} /> : <Moon size={17} />}
          </button>
        </div>
      </div>
    </header>
  );
}

/** The world-path rail: modules as districts, lessons as nodes. */
export function RailNav() {
  const pathname = usePathname();
  const { isComplete } = useProgress();

  if (pathname === "/") return null;

  const currentIdx = ALL_LESSONS.findIndex((l) => pathname === l.href);

  return (
    <nav
      aria-label="Learning path"
      className="hidden lg:block w-72 shrink-0 border-r-2 border-line bg-surface/60"
    >
      <div className="sticky top-16 h-[calc(100vh-4rem)] overflow-y-auto p-4">
        {MODULES.map((mod) => (
          <div key={mod.slug} className="mb-6">
            <p className="font-pixel text-[11px] tracking-wider text-pyblue mb-1">
              DISTRICT {String(mod.order).padStart(2, "0")}
            </p>
            <p className="font-display font-bold text-[15px] leading-snug mb-3">
              {mod.title}
            </p>
            <ol className="relative ml-2 border-l-2 border-dashed border-line pl-5 space-y-1">
              {mod.lessons.map((lesson, i) => {
                const globalIdx = ALL_LESSONS.findIndex((l) => l.href === lesson.href);
                const done = isComplete(lessonId(lesson.moduleSlug, lesson.slug));
                const isCurrent = pathname === lesson.href;
                const locked = globalIdx > 0 && !isComplete(
                  lessonId(
                    ALL_LESSONS[globalIdx - 1].moduleSlug,
                    ALL_LESSONS[globalIdx - 1].slug,
                  ),
                ) && !done;
                return (
                  <li key={lesson.href} className="relative">
                    <span
                      aria-hidden
                      className={cn(
                        "absolute -left-[27px] top-2.5 grid place-items-center w-[18px] h-[18px] border-2 border-line",
                        done
                          ? "bg-good text-black"
                          : isCurrent
                            ? "bg-pyyellow text-black"
                            : "bg-surface2 text-muted",
                      )}
                    >
                      {done ? (
                        <Check size={12} strokeWidth={3.5} />
                      ) : (
                        <Circle size={8} fill="currentColor" />
                      )}
                    </span>
                    <Link
                      href={lesson.href}
                      aria-current={isCurrent ? "step" : undefined}
                      className={cn(
                        "block px-3 py-2.5 border-2 text-[15px] leading-snug",
                        isCurrent
                          ? "border-pyyellow bg-surface font-semibold"
                          : "border-transparent hover:border-line hover:bg-surface",
                        locked && "opacity-60",
                      )}
                    >
                      <span className="font-pixel text-[10px] text-muted block mb-0.5">
                        {mod.order}.{lesson.order}
                      </span>
                      {lesson.shortTitle}
                      {locked ? (
                        <span className="block text-xs text-muted mt-0.5">
                          finish the previous lesson first
                        </span>
                      ) : null}
                    </Link>
                  </li>
                );
              })}
            </ol>
            <p className="sr-only">
              You are at step {currentIdx + 1} of {ALL_LESSONS.length}
            </p>
          </div>
        ))}
        <div className="pixel-panel p-3 text-sm">
          <p className="font-display font-bold flex items-center gap-2">
            <FlaskConical size={16} className="text-pyblue" /> The Code Lab
          </p>
          <p className="text-muted mt-1 leading-snug">
            Every lesson carries its own bench: real Python (3.13), running
            safely in your browser.
          </p>
        </div>
      </div>
    </nav>
  );
}

export function BottomTabs() {
  const pathname = usePathname();
  const tabs = [
    { href: "/", label: "Workshop", icon: Home, active: pathname === "/" },
    {
      href: "/curriculum",
      label: "Path",
      icon: Map,
      active: pathname.startsWith("/curriculum") || pathname.startsWith("/learn"),
    },
  ];
  return (
    <nav
      aria-label="Primary mobile"
      className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t-2 border-line bg-bg/97 backdrop-blur-sm"
    >
      <div className="grid grid-cols-2">
        {tabs.map(({ href, label, icon: Icon, active }) => (
          <Link
            key={href}
            href={href}
            aria-current={active ? "page" : undefined}
            className={cn(
              "flex flex-col items-center gap-0.5 py-2.5 font-display text-xs font-semibold min-h-14 justify-center",
              active ? "bg-surface2 text-pyyellow" : "text-muted",
            )}
          >
            <Icon size={19} />
            {label}
          </Link>
        ))}
      </div>
    </nav>
  );
}
