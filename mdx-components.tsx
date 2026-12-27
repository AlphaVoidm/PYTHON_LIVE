import type { MDXComponents } from "mdx/types";
import CodeLab from "@/components/lab/CodeLabLazy";
import ExecutionViz from "@/components/viz/ExecutionViz";
import MemoryViz from "@/components/viz/MemoryViz";
import MutationViz, { EqualityPlayground } from "@/components/viz/MutationViz";
import { CheckExercise } from "@/components/exercises/Exercises";
import type { ReactNode } from "react";

/** Wrap a viz figure so the Visualize tab can scroll to the first one. */
function Sectioned({
  section,
  children,
}: {
  section: string;
  children: ReactNode;
}) {
  return <div data-lesson-section={section}>{children}</div>;
}

/** Reference-style "big idea" callout: one sentence to carry away. */
function BigIdea({ title = "THE BIG IDEA", children }: { title?: string; children: ReactNode }) {
  return (
    <aside aria-label={title} className="pixel-panel my-6 overflow-hidden">
      <header className="flex items-center gap-2 px-4 py-2.5 border-b-2 border-line bg-surface2">
        <img src="/assets/bundle/lightbulb.png" alt="" className="h-5 w-auto" style={{ imageRendering: "pixelated" }} />
        <span className="font-pixel text-[11px] tracking-wider text-pyyellow">{title}</span>
      </header>
      <div className="p-4 sm:p-5 font-display text-[1.05rem] leading-relaxed [&_p]:m-0">
        {children}
      </div>
    </aside>
  );
}

export function useMDXComponents(components: MDXComponents): MDXComponents {
  return {
    h2: ({ children }) => (
      <h2 className="font-display font-bold text-[1.4rem] leading-snug mt-12 mb-4 bg-surface2/80 border-2 border-line border-l-8 border-l-accent px-4 py-3">
        {children}
      </h2>
    ),
    h3: ({ children }) => (
      <h3 className="font-display font-bold text-xl text-accent mt-9 mb-3">{children}</h3>
    ),
    p: ({ children }) => <p className="my-4 leading-[1.8] text-[1.02rem]">{children}</p>,
    ul: ({ children }) => (
      <ul className="my-4 space-y-2 leading-relaxed list-none pl-1">{children}</ul>
    ),
    ol: ({ children }) => (
      <ol className="my-4 space-y-2 leading-relaxed list-decimal pl-7 marker:text-accent marker:font-bold">{children}</ol>
    ),
    li: ({ children }) => (
      <li className="flex gap-2.5">
        <span aria-hidden className="mt-[0.7em] shrink-0 w-2 h-2 bg-accent" />
        <span className="flex-1">{children}</span>
      </li>
    ),
    h1: ({ children }) => (
      <h1 className="font-display font-bold text-[1.7rem] leading-snug text-accent mt-8 mb-4">
        {children}
      </h1>
    ),
    code: ({ children, className }) => {
      // Block code (```python) arrives with className="language-…" and must
      // keep its newlines; only inline code gets the nowrap chip style.
      const isBlock = typeof className === "string" && className.includes("language-");
      return isBlock ? (
        <code className="font-mono text-[15px] leading-relaxed">{children}</code>
      ) : (
        <code className="font-mono font-semibold text-[0.92em] text-viz-name bg-surface3 border border-line px-1.5 py-0.5 whitespace-nowrap">
          {children}
        </code>
      );
    },
    pre: ({ children }) => (
      <pre className="pixel-inset my-5 p-4 overflow-x-auto font-mono text-[15px] leading-relaxed">
        {children}
      </pre>
    ),
    a: ({ href, children }) => (
      <a href={href} className="text-accent font-semibold underline decoration-2 underline-offset-2 hover:text-pyyellow">
        {children}
      </a>
    ),
    blockquote: ({ children }) => (
      <blockquote className="my-5 border-2 border-line border-l-8 border-l-gold bg-surface px-5 py-4 leading-relaxed">
        <span className="font-pixel text-[10px] tracking-wider text-gold block mb-1.5">
          ★ TIP
        </span>
        <span className="[&_p]:my-0 block">{children}</span>
      </blockquote>
    ),
    hr: () => <hr className="my-10 border-t-2 border-dashed border-line" />,
    CodeLab,
    ExecutionViz: () => (
      <Sectioned section="visualize">
        <ExecutionViz />
      </Sectioned>
    ),
    MemoryViz: () => (
      <Sectioned section="visualize">
        <MemoryViz />
      </Sectioned>
    ),
    MutationViz: () => (
      <Sectioned section="visualize">
        <MutationViz />
      </Sectioned>
    ),
    EqualityPlayground: (props) => (
      <Sectioned section="visualize">
        <EqualityPlayground {...props} />
      </Sectioned>
    ),
    CheckExercise: (props) => (
      <Sectioned section="practice">
        <CheckExercise {...props} />
      </Sectioned>
    ),
    BigIdea,
    ...components,
  };
}
