"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BookOpen, ListOrdered } from "lucide-react";
import { STRUCTURES_RAIL } from "@/lib/structures-course-rail.generated";
import { PixelSidebarScene } from "@/components/art/PixelArt";
import { cn } from "@/lib/utils";

/**
 * The rail for level 05. Like the other course rails, it mirrors the curriculum
 * rather than locking anything: units, lesson ids, and the honest status of each
 * lesson.
 */
export function StructuresRail() {
  const pathname = usePathname();
  const lessons = STRUCTURES_RAIL.flatMap((u) => u.lessons);
  const written = lessons.filter((l) => l.written).length;

  return (
    <nav
      aria-label="Data structures curriculum"
      className="hidden lg:block w-[300px] shrink-0 border-r-[3px] border-line bg-surface/60"
    >
      <div className="sticky top-16 h-[calc(100vh-4rem)] overflow-y-auto p-4 flex flex-col gap-5">
        <div>
          <p className="font-pixel text-[11px] tracking-wider text-accent flex items-center gap-2 mb-1">
            <BookOpen size={14} aria-hidden /> DATA STRUCTURES CURRICULUM
          </p>
          <p className="text-[11px] text-muted mb-3">
            {written} of {lessons.length} written · sources mapped from both books
          </p>

          <div className="flex flex-wrap gap-2 mb-4">
            <Link
              href="/structures/curriculum"
              className="inline-flex min-h-8 items-center gap-1.5 border-2 border-line bg-surface2 px-2 font-display text-[11.5px] font-semibold hover:bg-surface3 hover:text-accent"
            >
              <ListOrdered size={12} aria-hidden /> Plan &amp; sources
            </Link>
            <Link
              href="/structures"
              className={cn(
                "inline-flex min-h-8 items-center gap-1.5 border-2 px-2 font-display text-[11.5px] font-semibold",
                pathname === "/structures"
                  ? "border-accent bg-surface2 text-accent"
                  : "border-line bg-surface2 hover:bg-surface3 hover:text-accent",
              )}
            >
              Level hub
            </Link>
          </div>

          <div className="flex flex-col gap-4">
            {STRUCTURES_RAIL.map((unit) => (
              <div key={unit.title}>
                <p className="font-pixel text-[10px] tracking-wider text-muted mb-1.5">
                  {unit.short.toUpperCase()}
                </p>
                <ul className="space-y-0.5">
                  {unit.lessons.map((lesson) => {
                    const href = `/structures/lesson/${lesson.id}`;
                    const active = pathname === href;
                    return lesson.written ? (
                      <li key={lesson.id}>
                        <Link
                          href={href}
                          className={cn(
                            "flex items-start gap-2 border-2 px-2 py-1.5 text-[12px] leading-snug",
                            active
                              ? "border-accent bg-surface2 text-accent"
                              : "border-transparent hover:border-line hover:bg-surface2",
                          )}
                        >
                          <span className="font-pixel text-[9.5px] text-muted mt-0.5 shrink-0">
                            {lesson.id}
                          </span>
                          <span>{lesson.title}</span>
                        </Link>
                      </li>
                    ) : (
                      <li
                        key={lesson.id}
                        className="flex items-start gap-2 px-2 py-1.5 text-[12px] leading-snug text-muted/70"
                      >
                        <span className="font-pixel text-[9.5px] mt-0.5 shrink-0">{lesson.id}</span>
                        <span>{lesson.title}</span>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <PixelSidebarScene className="mt-auto" />
      </div>
    </nav>
  );
}
