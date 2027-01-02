"use client";

import Link from "next/link";
import { useState } from "react";
import { usePathname } from "next/navigation";
import {
  ChevronRight,
  Home,
  Layers,
  Link2,
  Map,
  Moon,
  Terminal,
  Sun,
  Turtle,
  Zap,
} from "lucide-react";
import { useThemeMotion } from "@/app/providers";
import { PixelSidebarScene } from "@/components/art/PixelArt";
import { ALL_LESSONS, MODULES } from "@/lib/curriculum";
import { GitRail } from "@/components/shell/GitRail";
import { LinuxRail } from "@/components/shell/LinuxRail";
import { DataRail } from "@/components/shell/DataRail";
import { StructuresRail } from "@/components/shell/StructuresRail";
import { GIT_RAIL } from "@/lib/git-course-rail.generated";
import { lessonId, rankFor, RANKS, resetProgress, useProgress } from "@/lib/progress";
import { useProfile } from "@/lib/profile";
import CharacterAvatar from "@/components/profile/CharacterAvatar";
import ProfileModal from "@/components/profile/ProfileModal";
import { cn } from "@/lib/utils";

export function Logo() {
  return (
    <Link href="/" className="flex items-center gap-3 shrink-0" aria-label="ASCENT — the trail, home">
      <img src="/assets/bundle/green-dino.webp" alt="" className="h-11 w-auto shrink-0" style={{ imageRendering: "pixelated" }} />
      <span className="leading-none">
        <span className="block font-pixel text-[15px] tracking-wide whitespace-nowrap">
          ASCENT
        </span>
        <span className="hidden sm:block text-[11px] text-muted mt-1 font-display whitespace-nowrap">
          the full-stack AI engineer trail
        </span>
      </span>
    </Link>
  );
}

export function TopBar() {
  const pathname = usePathname();
  const [settingsOpen, setSettingsOpen] = useState(false);
  const { theme, motion, toggleTheme, toggleMotion } = useThemeMotion();
  const { completed } = useProgress();
  const profile = useProfile();
  const [profileOpen, setProfileOpen] = useState(false);
  const [confirmReset, setConfirmReset] = useState(false);
  const pct = Math.round((completed.length / ALL_LESSONS.length) * 100);
  const onGitRoute = pathname === "/git" || pathname.startsWith("/git/");
  const gitWritten = GIT_RAIL.flatMap((u) => u.lessons).filter((l) => l.written).length;
  const gitTotal = GIT_RAIL.flatMap((u) => u.lessons).length;
  const lesson = ALL_LESSONS.find((l) => l.href === pathname);
  const mod = lesson ? MODULES.find((m) => m.slug === lesson.moduleSlug) : undefined;

  return (
    <header className="sticky top-0 z-40 border-b-[3px] border-line bg-surface/95 backdrop-blur-sm">
      <div className="mx-auto max-w-[1600px] px-4 sm:px-6 h-16 flex items-center gap-4">
        <Logo />
        <nav aria-label="Primary" className="hidden md:flex items-center gap-1 ml-3">
          <Link
            href="/"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Trail
          </Link>
          <Link
            href="/python"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Python Live
          </Link>
          <Link
            href="/git"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Git
          </Link>
          <Link
            href="/linux"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Linux
          </Link>
          <Link
            href="/data"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Data
          </Link>
          <Link
            href="/curriculum"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Learning path
          </Link>
          <Link
            href="/atlas"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Book atlas
          </Link>
          <Link
            href="/roadmap"
            className="px-3 py-2 font-display text-sm font-semibold hover:bg-surface2 border-2 border-transparent hover:border-line"
          >
            Roadmap
          </Link>
        </nav>
        {lesson && mod ? (
          <nav
            aria-label="Breadcrumb"
            className="hidden min-[1440px]:flex items-center gap-1.5 ml-4 text-sm min-w-0 max-w-[520px] border-2 border-line bg-surface2 px-3 py-2"
          >
            <span
              className="text-accent font-display font-semibold truncate min-w-0 shrink"
              title={`Module ${mod.order}: ${mod.title}`}
            >
              Module {mod.order}: {mod.title}
            </span>
            <ChevronRight size={15} className="text-muted shrink-0" aria-hidden />
            <span
              className="font-display font-semibold truncate min-w-0 shrink"
              title={`Lesson ${mod.order}.${lesson.order}: ${lesson.shortTitle}`}
            >
              Lesson {mod.order}.{lesson.order}: {lesson.shortTitle}
            </span>
          </nav>
        ) : null}
        <div className="ml-auto flex shrink-0 items-center gap-2 sm:gap-3">
          <span
            className="hidden xl:inline-flex items-center gap-1.5 border-2 border-line bg-surface2 px-2.5 min-h-10 font-display text-xs font-bold whitespace-nowrap"
            title="Experience points: 100 per completed lesson"
          >
            <img src="/assets/bundle/xp-diamond.webp" alt="" className="h-4 w-auto" style={{ imageRendering: "pixelated" }} />
            {completed.length * 100} XP
          </span>
          <button
            type="button"
            onClick={() => setProfileOpen(true)}
            aria-label="Open your character profile"
            title={`Your character — Lv ${completed.length + 1}, ${rankFor(completed.length)}`}
            className="pixel-press hidden min-h-10 cursor-pointer items-center gap-1.5 border-2 border-line bg-surface2 px-2.5 font-display text-xs font-bold lg:inline-flex"
          >
            <CharacterAvatar className="aspect-[169/342] h-8" />
            Lv {completed.length + 1}
          </button>
          {onGitRoute ? (
            <Link
              href="/git/curriculum"
              className="hidden lg:flex shrink-0 items-center gap-2 border-2 border-line bg-surface2 px-2.5 min-h-10 hover:bg-surface3"
              title="Level 02 — written lessons out of the planned curriculum"
            >
              <span className="font-pixel text-[10px] tracking-wider text-accent">GIT</span>
              <span className="text-xs font-display text-muted whitespace-nowrap">
                {gitWritten}/{gitTotal} written
              </span>
            </Link>
          ) : (
          <div
            className="hidden lg:flex shrink-0 items-center gap-2"
            title={`${completed.length} of ${ALL_LESSONS.length} lessons complete`}
          >
            <div
              className="w-20 xl:w-24 h-3.5 border-2 border-line bg-surface2 shrink-0"
              role="progressbar"
              aria-valuenow={pct}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label={`Progress: ${completed.length} of ${ALL_LESSONS.length} lessons complete`}
            >
              <div
                className="h-full bg-good transition-all"
                style={{ width: `${pct}%` }}
              />
            </div>
            <span className="text-xs font-display text-muted whitespace-nowrap">
              {completed.length}/{ALL_LESSONS.length}
            </span>
          </div>
          )}
          <button
            type="button"
            onClick={toggleMotion}
            aria-pressed={motion === "reduced"}
            title={
              motion === "reduced"
                ? "Motion is reduced — click for full motion"
                : "Motion is full — click to reduce motion"
            }
            className="pixel-press inline-flex items-center gap-1.5 min-h-10 px-2.5 border-2 border-line bg-surface2 font-display text-xs font-semibold cursor-pointer"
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
            title={theme === "night" ? "Daylight Bench" : "Pixel Night"}
            className="pixel-press inline-flex items-center justify-center min-w-10 min-h-10 border-2 border-line bg-surface2 cursor-pointer"
          >
            {theme === "night" ? <Sun size={17} /> : <Moon size={17} />}
          </button>
          <div className="relative">
            <button
              type="button"
              onClick={() => setSettingsOpen((o) => !o)}
              aria-haspopup="menu"
              aria-expanded={settingsOpen}
              aria-label="Settings"
              title="Settings"
              className="pixel-press inline-flex items-center justify-center min-w-10 min-h-10 border-2 border-line bg-surface2 cursor-pointer"
            >
              <img src="/assets/bundle/gear-settings.webp" alt="" className="h-5 w-5" style={{ imageRendering: "pixelated" }} />
            </button>
            {settingsOpen ? (
              <>
                <button
                  type="button"
                  aria-label="Close settings"
                  className="fixed inset-0 z-[45] cursor-default"
                  onClick={() => setSettingsOpen(false)}
                />
                <div
                  role="menu"
                  aria-label="Settings"
                  className="pixel-panel absolute right-0 top-[calc(100%+8px)] z-50 w-60 p-3"
                >
                  <p className="font-pixel text-[11px] tracking-wider text-accent">
                    SETTINGS
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setSettingsOpen(false);
                      setProfileOpen(true);
                    }}
                    className="pixel-press mt-3 flex w-full cursor-pointer items-center gap-3 border-2 border-line bg-surface2 px-2.5 py-2 text-left"
                  >
                    <CharacterAvatar className="aspect-[169/342] h-10" />
                    <span className="min-w-0">
                      <span className="block truncate font-display text-sm font-bold">
                        {profile.name || "Traveler"}
                      </span>
                      <span className="block text-xs text-muted">
                        Lv {completed.length + 1} · {rankFor(completed.length)}
                      </span>
                    </span>
                    <ChevronRight size={16} className="ml-auto shrink-0 text-accent" aria-hidden />
                  </button>
                  <div className="mt-3 border-t-2 border-line pt-3">
                    <button
                      type="button"
                      onClick={() => {
                        if (!confirmReset) {
                          setConfirmReset(true);
                          window.setTimeout(() => setConfirmReset(false), 4000);
                        } else {
                          resetProgress();
                          setConfirmReset(false);
                          setSettingsOpen(false);
                        }
                      }}
                      aria-pressed={confirmReset}
                      className={cn(
                        "pixel-press min-h-9 w-full cursor-pointer border-2 px-2.5 font-display text-xs font-bold",
                        confirmReset
                          ? "border-red-400 bg-red-950 text-red-200"
                          : "border-line bg-surface2 text-muted",
                      )}
                    >
                      {confirmReset ? "Click again to erase progress" : "Reset my progress"}
                    </button>
                    <p className="mt-2.5 text-[11px] leading-relaxed text-muted">
                      Character, progress and streak live only on this device.
                      Motion and theme stay in the header.
                    </p>
                  </div>
                </div>
              </>
            ) : null}
          </div>
        </div>
      </div>
      {profileOpen ? (
        <ProfileModal onClose={() => setProfileOpen(false)} />
      ) : null}
    </header>
  );
}

const LESSON_ICONS: Record<string, typeof Terminal> = {
  "running-programs": Terminal,
  "names-and-objects": Link2,
  "mutable-and-immutable": Layers,
};

/** The learning-path rail: modules as districts, lessons as nodes,
 *  pixel landscape and honest progress card at the foot (dashboard-style). */
export function RailNav() {
  const pathname = usePathname();
  const { completed, isComplete, streak } = useProgress();
  // The trail map and its level pages own the full width; the Python rail only
  // belongs on the Python course routes.
  const onTrailRoute =
    pathname === "/" || pathname.startsWith("/levels");
  const onGitRoute = pathname === "/git" || pathname.startsWith("/git/");
  const onLinuxRoute = pathname === "/linux" || pathname.startsWith("/linux/");
  const onDataRoute = pathname === "/data" || pathname.startsWith("/data/");
  const onStructuresRoute =
    pathname === "/structures" || pathname.startsWith("/structures/");
  const hideRail = onTrailRoute;
  const currentIdx = ALL_LESSONS.findIndex((l) => pathname === l.href);
  const pct =
    ALL_LESSONS.length === 0
      ? 0
      : Math.round((completed.length / ALL_LESSONS.length) * 100);
  const atTopRank = completed.length >= RANKS.length - 1;

  if (hideRail) return null;
  if (onGitRoute) return <GitRail />;
  if (onLinuxRoute) return <LinuxRail />;
  if (onDataRoute) return <DataRail />;
  if (onStructuresRoute) return <StructuresRail />;

  return (
    <nav
      aria-label="Learning path"
      className="hidden lg:block w-[300px] shrink-0 border-r-[3px] border-line bg-surface/60"
    >
      <div className="sticky top-16 h-[calc(100vh-4rem)] overflow-y-auto p-4 flex flex-col gap-5">
        <div>
          <p className="font-pixel text-[11px] tracking-wider text-accent flex items-center gap-2 mb-3">
            <Map size={14} aria-hidden /> LEARNING PATH
          </p>
          {MODULES.map((mod) => (
            <div key={mod.slug} className="mb-2">
              <p className="font-pixel text-[10px] tracking-wider text-muted mb-1">
                DISTRICT {String(mod.order).padStart(2, "0")}
              </p>
              <p className="font-display font-bold text-[15px] leading-snug mb-3">
                {mod.title}
              </p>
              <ol className="space-y-1.5">
                {mod.lessons.map((lesson) => {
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
                    <li key={lesson.href}>
                      <Link
                        href={lesson.href}
                        aria-current={isCurrent ? "step" : undefined}
                        aria-disabled={locked || undefined}
                        tabIndex={locked ? -1 : undefined}
                        title={locked ? "Finish the previous lesson first" : undefined}
                        onClick={locked ? (e) => e.preventDefault() : undefined}
                        className={cn(
                          "flex items-center gap-2.5 px-2.5 py-2.5 border-2",
                          isCurrent
                            ? "border-accent bg-surface2 font-semibold"
                            : locked
                              ? "cursor-not-allowed border-transparent"
                              : "border-transparent hover:border-line hover:bg-surface",
                          locked && "opacity-60",
                        )}
                      >
                        <span
                          aria-hidden
                          className={cn(
                            "grid place-items-center w-8 h-8 border-2 border-line shrink-0 font-pixel text-[10px]",
                            done
                              ? "bg-good text-black"
                              : isCurrent
                                ? "border-pyyellow bg-pyyellow text-black"
                                : "bg-surface2 text-muted",
                          )}
                        >
                          {done ? (
                            <img src="/assets/bundle/checkmark.webp" alt="" className="h-4 w-auto" style={{ imageRendering: "pixelated" }} />
                          ) : (
                            (() => {
                              const Icon = LESSON_ICONS[lesson.slug] ?? Terminal;
                              return <Icon size={16} />;
                            })()
                          )}
                        </span>
                        <span className="min-w-0 flex-1">
                          <span className="block font-display font-semibold text-[15px] leading-snug">
                            {mod.order}.{lesson.order} {lesson.shortTitle}
                          </span>
                          {locked ? (
                            <span className="block text-xs text-muted mt-0.5">
                              finish the previous lesson first
                            </span>
                          ) : null}
                        </span>
                        {isCurrent ? (
                          <ChevronRight size={16} className="text-accent shrink-0" aria-hidden />
                        ) : locked ? (
                          <img src="/assets/bundle/purple-lock.webp" alt="" className="h-4 w-auto shrink-0" style={{ imageRendering: "pixelated" }} />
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
        </div>

        <div className="pixel-panel overflow-hidden">
          <PixelSidebarScene className="block w-full" />
        </div>

        <div className="pixel-panel p-4">
          <p className="font-pixel text-[11px] tracking-wider text-accent">
            YOUR PROGRESS
          </p>
          <p
            className="flex items-center gap-1.5 text-xs text-muted mt-2"
            title="Study streak — consecutive days with a completed lesson"
          >
            <img
              src="/assets/bundle/flame-streak.webp"
              alt=""
              className="h-4 w-auto"
              style={{ imageRendering: "pixelated" }}
            />
            {streak > 0 ? (
              <span>
                <span className="font-display font-bold text-white">{streak}-day streak</span>
                {" · "}keep it lit
              </span>
            ) : (
              <span>Finish a lesson today to start a streak</span>
            )}
          </p>
          <p className="flex items-baseline justify-between mt-2.5">
            <span className="font-display font-bold">{rankFor(completed.length)}</span>
            <span className="font-mono text-sm text-muted">{pct}%</span>
          </p>
          <div
            className="h-3.5 border-2 border-line bg-surface2 mt-2"
            role="progressbar"
            aria-valuenow={pct}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label={`Rank progress: ${completed.length} of ${ALL_LESSONS.length} lessons complete`}
          >
            <div className="h-full bg-good" style={{ width: `${pct}%` }} />
          </div>
          <p className="text-xs text-muted mt-2">
            {completed.length} of {ALL_LESSONS.length} lessons complete
            {atTopRank
              ? " · top rank reached"
              : ` · next rank at ${completed.length + 1} lesson${completed.length === 0 ? "" : "s"}`}
          </p>
        </div>

      </div>
    </nav>
  );
}

export function BottomTabs() {
  const pathname = usePathname();
  const tabs = [
    {
      href: "/",
      label: "Trail",
      icon: Home,
      active: pathname === "/" || pathname.startsWith("/levels"),
    },
    {
      href: "/python",
      label: "Python",
      icon: Terminal,
      active: pathname === "/python",
    },
    {
      href: "/learn/running-programs",
      label: "Lessons",
      icon: Map,
      active: pathname.startsWith("/learn") || pathname.startsWith("/curriculum"),
    },
  ];
  return (
    <nav
      aria-label="Primary mobile"
      className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t-[3px] border-line bg-surface/97 backdrop-blur-sm"
    >
      <div className="grid grid-cols-3">
        {tabs.map(({ href, label, icon: Icon, active }) => (
          <Link
            key={href}
            href={href}
            aria-current={active ? "page" : undefined}
            className={cn(
              "flex flex-col items-center gap-0.5 py-2.5 font-display text-xs font-semibold min-h-14 justify-center",
              active ? "bg-accent-deep text-white" : "text-muted",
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
