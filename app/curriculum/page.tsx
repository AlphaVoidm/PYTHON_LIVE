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
      <p className="font-pixel text-pyblue text-xs tracking-wider">THE WORLD MAP</p>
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
