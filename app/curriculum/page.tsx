import type { Metadata } from "next";
import CurriculumList from "@/components/curriculum/CurriculumList";

export const metadata: Metadata = {
  title: "Learning path — Python Live",
  description:
    "The Python Live curriculum as a world path: modules as districts, lessons as nodes, prerequisites as roads.",
};

export default function CurriculumPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-8 sm:py-12">
      <section
        aria-label="Pixel library grove banner"
        className="pixel-panel relative overflow-hidden h-36 sm:h-44 mb-6"
      >
        <img
          src="/assets/bundle/library-grove.webp"
          alt=""
          className="absolute inset-0 h-full w-full object-cover"
          style={{ imageRendering: "pixelated" }}
        />
        <span className="absolute bottom-3 left-3 border-2 border-line bg-surface/90 px-2.5 py-1.5 font-pixel text-[10px] sm:text-[11px] tracking-wider text-accent">
          THE WORLD MAP
        </span>
      </section>
      <h1 className="font-display font-bold text-3xl sm:text-4xl mt-2">
        Learning path
      </h1>
      <p className="text-muted text-lg mt-3 max-w-2xl">
        Python learned in connected ground, not isolated tricks. Each
        district builds on the last — follow the path line, and every
        lesson tells you exactly what it assumes you already know.
      </p>
      <div className="mt-8">
        <CurriculumList />
      </div>
      <div className="pixel-panel p-5 mt-8">
        <h2 className="font-display font-bold text-lg">Coming districts</h2>
        <p className="text-muted mt-2 leading-relaxed">
          Collections and data structures · Functions, scope and closures ·
          Iteration and generators · Modules and files · Object-oriented
          Python and the data model · Errors, testing and debugging ·
          Concurrency · and beyond. Districts open one milestone at a
          time, each passing the same teaching-quality gate as Module 01.
        </p>
      </div>
    </div>
  );
}
