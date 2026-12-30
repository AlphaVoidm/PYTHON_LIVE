"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BookOpen, ChevronRight, ListOrdered } from "lucide-react";
import { GIT_RAIL } from "@/lib/git-course-rail.generated";
import { GIT_MODULES } from "@/lib/git-curriculum";
import { PixelSidebarScene } from "@/components/art/PixelArt";
import { cn } from "@/lib/utils";

/**
 * The rail for level 02. The Python rail lists districts and locks lessons behind
 * progress; neither idea belongs here. Git lessons are written in order but read
 * on demand, so the rail mirrors the curriculum: units, lesson ids, and the honest
 * status of each one (written or still planned).
 */
export function GitRail() {
  const pathname = usePathname();
  const lessons = GIT_RAIL.flatMap((u) => u.lessons);
  const written = lessons.filter((l) => l.written).length;
  const core = lessons.filter((l) => !l.optional).length;

  return (
    <nav
      aria-label="Git curriculum"
      className="hidden lg:block w-[300px] shrink-0 border-r-[3px] border-line bg-surface/60"
    >
      <div className="sticky top-16 h-[calc(100vh-4rem)] overflow-y-auto p-4 flex flex-col gap-5">
        <div>
          <p className="font-pixel text-[11px] tracking-wider text-accent flex items-center gap-2 mb-1">
            <BookOpen size={14} aria-hidden /> GIT CURRICULUM
          </p>
          <p className="text-[11px] text-muted mb-3">
            {written} of {lessons.length} written · sources mapped from both books
          </p>

          <div className="flex flex-wrap gap-2 mb-4">
            <Link
              href="/git/curriculum"
              className="inline-flex min-h-8 items-center gap-1.5 border-2 border-line bg-surface2 px-2 font-display text-[11.5px] font-semibold hover:bg-surface3 hover:text-accent"
            >
              <ListOrdered size={12} aria-hidden /> Plan &amp; sources
            </Link>
            <Link
              href="/git"
              className={cn(
                "inline-flex min-h-8 items-center gap-1.5 border-2 px-2 font-display text-[11.5px] font-semibold",
                pathname === "/git"
                  ? "border-accent bg-surface2 text-accent"
                  : "border-line bg-surface2 hover:bg-surface3 hover:text-accent",
              )}
            >
              Level hub
            </Link>
          </div>

          <div className="mb-4">
            <p className="font-pixel text-[10px] tracking-wider text-muted mb-1">
              PROVISIONAL · READABLE NOW
            </p>
            <p className="text-[11px] text-muted mb-2 leading-snug">
              Temporary lessons, deleted one by one as the replacements below are written and checked.
            </p>
            <ol className="space-y-1">
              {GIT_MODULES.flatMap((mod) =>
                mod.lessons.map((lesson) => {
                  const isCurrent = pathname === lesson.href;
                  return (
                    <li key={lesson.href}>
                      <Link
                        href={lesson.href}
                        aria-current={isCurrent ? "page" : undefined}
                        className={cn(
                          "flex items-start gap-2 border-2 px-2 py-1.5",
                          isCurrent
                            ? "border-accent bg-surface2 font-semibold"
                            : "border-transparent hover:border-line hover:bg-surface",
                        )}
                      >
                        <span className="shrink-0 font-mono text-[10.5px] text-muted mt-0.5">
                          {mod.order}.{lesson.order}
                        </span>
                        <span className="min-w-0 flex-1 text-[12.5px] leading-snug">
                          {lesson.shortTitle}
                        </span>
                        {isCurrent && (
                          <ChevronRight size={13} className="shrink-0 text-accent" aria-hidden />
                        )}
                      </Link>
                    </li>
                  );
                }),
              )}
            </ol>
          </div>

          <p className="font-pixel text-[10px] tracking-wider text-muted mb-2">
            THE CURRICULUM · PLANNED
          </p>

          {GIT_RAIL.map((unit) => (
            <div key={unit.title} className="mb-4">
              <p className="font-pixel text-[10px] tracking-wider text-muted mb-1">
                {unit.title.startsWith("Appendix")
                  ? "APPENDIX · OPTIONAL"
                  : `UNIT ${String(GIT_RAIL.indexOf(unit) + 1).padStart(2, "0")}`}
              </p>
              <p className="font-display font-bold text-[14px] leading-snug mb-2">{unit.short}</p>
              <ol className="space-y-1">
                {unit.lessons.map((lesson) => {
                  const isCurrent = pathname === `/git/lesson/${lesson.id}`;
                  const body = (
                    <>
                      <span
                        className={cn(
                          "shrink-0 font-mono text-[10.5px] mt-0.5",
                          lesson.written ? "text-accent" : "text-muted",
                        )}
                      >
                        {lesson.id}
                      </span>
                      <span className="min-w-0 flex-1 text-[12.5px] leading-snug">
                        {lesson.title}
                        {lesson.optional && (
                          <span className="ml-1 text-[10px] uppercase tracking-wide text-muted">
                            · optional
                          </span>
                        )}
                      </span>
                      {lesson.written ? (
                        <ChevronRight size={13} className="shrink-0 text-accent" aria-hidden />
                      ) : (
                        <span className="shrink-0 font-pixel text-[9px] text-muted" aria-hidden>
                          PLANNED
                        </span>
                      )}
                    </>
                  );
                  return (
                    <li key={lesson.id}>
                      {lesson.written ? (
                        <Link
                          href={`/git/lesson/${lesson.id}`}
                          aria-current={isCurrent ? "page" : undefined}
                          className={cn(
                            "flex items-start gap-2 border-2 px-2 py-1.5",
                            isCurrent
                              ? "border-accent bg-surface2 font-semibold"
                              : "border-transparent hover:border-line hover:bg-surface",
                          )}
                        >
                          {body}
                        </Link>
                      ) : (
                        <div className="flex items-start gap-2 border-2 border-transparent px-2 py-1.5 opacity-70">
                          {body}
                        </div>
                      )}
                    </li>
                  );
                })}
              </ol>
            </div>
          ))}
        </div>

        <div className="pixel-panel overflow-hidden">
          <PixelSidebarScene className="block w-full" />
        </div>

        <div className="pixel-panel p-4">
          <p className="font-pixel text-[11px] tracking-wider text-accent">WHERE THIS STANDS</p>
          <p className="text-xs text-muted mt-2 leading-relaxed">
            {core} core lessons and one optional appendix are planned. Lesson content lives in Markdown
            under <span className="font-mono text-[11px]">docs/level-02-git/lessons/</span>; nothing is
            published until a lesson is written and checked.
          </p>
          <p className="text-xs text-muted mt-2 leading-relaxed">
            The twelve lessons reachable from the level hub are a provisional track, kept until their
            replacements exist.
          </p>
        </div>
      </div>
    </nav>
  );
}
