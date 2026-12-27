import type { MDXComponents } from "mdx/types";
import CodeLab from "@/components/lab/CodeLabLazy";
import ExecutionViz from "@/components/viz/ExecutionViz";
import MemoryViz from "@/components/viz/MemoryViz";
import MutationViz, { EqualityPlayground } from "@/components/viz/MutationViz";
import { CheckExercise } from "@/components/exercises/Exercises";

export function useMDXComponents(components: MDXComponents): MDXComponents {
  return {
    h2: ({ children }) => (
      <h2 className="font-display font-bold text-[1.55rem] leading-snug mt-12 mb-4 border-l-4 border-pyyellow pl-4">
        {children}
      </h2>
    ),
    h3: ({ children }) => (
      <h3 className="font-display font-bold text-xl mt-8 mb-3">{children}</h3>
    ),
    p: ({ children }) => <p className="my-4 leading-[1.75]">{children}</p>,
    ul: ({ children }) => (
      <ul className="my-4 space-y-2 leading-relaxed list-none pl-1">{children}</ul>
    ),
    ol: ({ children }) => (
      <ol className="my-4 space-y-2 leading-relaxed list-decimal pl-7">{children}</ol>
    ),
    li: ({ children }) => (
      <li className="flex gap-2.5">
        <span aria-hidden className="mt-[0.7em] shrink-0 w-2 h-2 bg-pyblue" />
        <span className="flex-1">{children}</span>
      </li>
    ),
    code: ({ children }) => (
      <code className="font-mono text-[0.92em] bg-surface2 border border-line px-1.5 py-0.5 whitespace-nowrap">
        {children}
      </code>
    ),
    pre: ({ children }) => (
      <pre className="pixel-inset my-5 p-4 overflow-x-auto font-mono text-[15px] leading-relaxed">
        {children}
      </pre>
    ),
    a: ({ href, children }) => (
      <a href={href} className="text-pyblue font-semibold underline decoration-2 underline-offset-2 hover:text-pyyellow">
        {children}
      </a>
    ),
    blockquote: ({ children }) => (
      <blockquote className="my-5 border-l-4 border-pyblue bg-surface px-5 py-4 leading-relaxed [&>p]:my-0">
        {children}
      </blockquote>
    ),
    hr: () => <hr className="my-10 border-t-2 border-dashed border-line" />,
    CodeLab,
    ExecutionViz,
    MemoryViz,
    MutationViz,
    EqualityPlayground,
    CheckExercise,
    ...components,
  };
}
