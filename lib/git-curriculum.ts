/**
 * Level 02 — Git & Version Control.
 *
 * The curriculum for the second level of the trail. It mirrors the shape of
 * level 01 (modules -> lessons, each lesson three parts: orientation, ground,
 * deep dive) but no two levels share a module slug, so progress keys never
 * collide with the Python course.
 *
 * Sources for every lesson are the two books read for this level:
 *   PG = Pro Git, 2nd edition (Chacon & Straub, Apress 2014, 501 PDF pages)
 *   LG = Learning Git (Skoulikari, O'Reilly 2023, 633 PDF pages)
 * Page numbers in lessons are PDF pages of the files in /Git.
 */

export interface GitLessonMeta {
  slug: string;
  moduleSlug: string;
  order: number;
  shortTitle: string;
  title: string;
  summary: string;
  objectives: string[];
  prerequisites: { label: string; detail: string }[];
  href: string;
}

export interface GitModuleMeta {
  slug: string;
  order: number;
  title: string;
  tagline: string;
  description: string;
  lessons: GitLessonMeta[];
}

function lesson(
  moduleSlug: string,
  order: number,
  slug: string,
  shortTitle: string,
  title: string,
  summary: string,
  objectives: string[],
  prerequisites: { label: string; detail: string }[],
): GitLessonMeta {
  return {
    slug,
    moduleSlug,
    order,
    shortTitle,
    title,
    summary,
    objectives,
    prerequisites,
    href: `/git/${moduleSlug}/${slug}`,
  };
}

const TERMINAL = {
  label: "A terminal",
  detail:
    "You need a shell and Git installed (level 03 goes deeper on the shell; `git --version` is enough here).",
};

const REPO = {
  label: "A scratch repository",
  detail: "Any empty directory you can break. Everything here is done on throwaway repos.",
};

export const GIT_MODULES: GitModuleMeta[] = [
  {
    slug: "git-orientation",
    order: 1,
    title: "What version control is, and what Git stores",
    tagline: "Snapshots, three areas, first repo",
    description:
      "Before a single command: what problem version control solves, why Git stores snapshots instead of diffs, and what the three areas of a repository actually are. Then the first repository, configured properly, with a history you can read.",
    lessons: [
      lesson(
        "git-orientation",
        1,
        "what-version-control-is",
        "What version control is",
        "What version control is, and why Git stores snapshots",
        "Local, centralised and distributed version control; what a commit actually contains; why Git's snapshot model changes which commands are cheap; and where all of it lives in .git.",
        [
          "Explain what a version control system is for, and what breaks without one",
          "Describe the three states of a file and the three areas they live in",
          "Say what `git commit` actually writes, and where",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-orientation",
        2,
        "the-three-areas",
        "The three areas",
        "The three areas: working tree, staging area and repository",
        "Read `git status` and `git diff` until they stop being noise: what each column means, what staging buys you, and how partial staging makes a commit honest.",
        [
          "Decode every line and column of `git status` output",
          "Stage part of a file, not all of it, and say why that matters",
          "Tell the difference between `git diff`, `git diff --staged` and `git show`",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-orientation",
        3,
        "first-repository",
        "First repository",
        "Your first repository, configured and readable",
        "`git init`, the three config levels, an ignore file that means what you think, and a first commit whose history you can actually read afterwards.",
        [
          "Configure identity, editor and line endings once, at the right level",
          "Write `.gitignore` rules that match directories, not just files",
          "Read a history with `git log` without leaving the terminal",
        ],
        [TERMINAL, REPO],
      ),
    ],
  },
  {
    slug: "git-objects",
    order: 2,
    title: "What a commit really is",
    tagline: "Blobs, trees, hashes, the index",
    description:
      "The object model under every command: content-addressed blobs and trees, commits that point at trees and parents, refs that name commits — plus the index as a real file, and the history-reading tools that become obvious once the model is clear.",
    lessons: [
      lesson(
        "git-objects",
        4,
        "objects-and-hashes",
        "Objects & hashes",
        "Blobs, trees and commits: the four objects and their hashes",
        "Git is a content-addressed database. Read it with `cat-file`, write to it with `hash-object`, and watch a tree change when one byte of one file changes.",
        [
          "Name the four object types and what each one stores",
          "Explain why a hash is derived from content, and what that guarantees",
          "Inspect any object with `git cat-file` without a GUI",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-objects",
        5,
        "the-index-and-amend",
        "The index",
        "The index: the file that decides what your commit contains",
        "The staging area is a real, mergeable file. Learn how it records intent, how `--amend` and `reset HEAD` manipulate it, and what a commit refuses to store.",
        [
          "Describe the index as a file and what an entry contains",
          "Amend a commit without losing the message or the author date",
          "Explain what Git deliberately does not track (empty directories, mode changes you did not make)",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-objects",
        6,
        "reading-history",
        "Reading history",
        "Reading history: log, ranges, pickaxe and blame",
        "Ask history real questions: who changed this line, when did this constant appear, what landed between two tags — and get an answer without a web UI.",
        [
          "Filter `git log` by path, author, date range and content",
          "Use the pickaxe (`-S`) and `-L` to find when a line changed",
          "Read a commit graph with `--graph --oneline --decorate`",
        ],
        [TERMINAL, REPO],
      ),
    ],
  },
  {
    slug: "git-branches",
    order: 3,
    title: "Branching, merging and rewriting",
    tagline: "Pointers, 3-way merges, rebase",
    description:
      "A branch is a pointer and HEAD is where you are. That single fact explains fast-forward merges, three-way merges, conflicts, rebase, cherry-pick and interactive history editing — including exactly when rewriting history is safe.",
    lessons: [
      lesson(
        "git-branches",
        7,
        "branches-are-pointers",
        "Branches are pointers",
        "Branches are pointers, and HEAD is where you are",
        "Create, switch, rename and delete branches; understand detached HEAD; and see why branching in Git costs 41 bytes instead of a directory copy.",
        [
          "Explain a branch as a movable reference to one commit",
          "Predict what happens to your files when you switch branches",
          "Get out of detached HEAD deliberately, not by guessing",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-branches",
        8,
        "merges-and-conflicts",
        "Merging & conflicts",
        "Merging: fast-forward, three-way, and conflicts",
        "Two kinds of merge, one common ancestor, and conflict markers you can read. Resolve a real conflict, abort one cleanly, and let `rerere` remember how.",
        [
          "Say when a merge can fast-forward and when it must not",
          "Resolve a conflict by understanding base, ours and theirs",
          "Abort a merge, or record a resolution for reuse",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-branches",
        9,
        "rebase-and-cherry-pick",
        "Rebase & cherry-pick",
        "Rebase, cherry-pick and the cost of rewriting history",
        "Rebase replays commits onto a new base, which means new hashes and a rule about shared branches. Interactive rebase turns a messy branch into reviewable commits.",
        [
          "Rebase a branch and explain why the hashes change",
          "State the golden rule of rebasing and the one exception",
          "Squash, reword and drop commits with `rebase -i`",
        ],
        [TERMINAL, REPO],
      ),
    ],
  },
  {
    slug: "git-collaboration",
    order: 4,
    title: "Working with other people",
    tagline: "Remotes, pull requests, recovery",
    description:
      "Remotes and what actually moves over the wire, the pull-request loop and why reviewable commits are a technical requirement, and the recovery tools — reflog, bisect, rerere, hooks — that turn a mistake into ten minutes instead of a lost day.",
    lessons: [
      lesson(
        "git-collaboration",
        10,
        "remotes-and-sync",
        "Remotes",
        "Remotes: fetch, pull, push and tracking branches",
        "What a remote really is, why `fetch` is safe and `pull` is not, what a rejected push means, and how tags and pruning keep a clone honest.",
        [
          "Explain the difference between `fetch`, `pull` and `push` in terms of refs",
          "Set up tracking branches and read `origin/main` correctly",
          "Recover from a rejected push without force-pushing blindly",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-collaboration",
        11,
        "pull-requests-and-review",
        "Pull requests",
        "Pull requests: the review loop, and what a good one contains",
        "Forks versus branches, the lifecycle of a pull request, review comments as a reviewable diff, merge strategies on the platform, and protection rules that make them meaningful.",
        [
          "Run a change from branch to merged without a mess",
          "Write a description a reviewer can act on, and split a PR that is too big",
          "Choose between merge, squash and rebase when merging a PR",
        ],
        [TERMINAL, REPO],
      ),
      lesson(
        "git-collaboration",
        12,
        "recovery-and-hygiene",
        "Recovery & hygiene",
        "Recovery and hygiene: reflog, bisect, hooks, force-with-lease",
        "The commands that turn a disaster into an inconvenience: reflog for lost commits, bisect for a broken build, revert for a bad merge, hooks for prevention, and force-with-lease instead of force.",
        [
          "Recover a deleted branch or a bad reset from the reflog",
          "Find the commit that broke something with `git bisect`",
          "Explain what `revert` does that `reset` cannot do on shared history",
        ],
        [TERMINAL, REPO],
      ),
    ],
  },
];

export const ALL_GIT_LESSONS: GitLessonMeta[] = GIT_MODULES.flatMap((m) => m.lessons);

export function getGitModule(slug: string): GitModuleMeta | undefined {
  return GIT_MODULES.find((m) => m.slug === slug);
}

export function getGitLesson(moduleSlug: string, lessonSlug: string): GitLessonMeta | undefined {
  return getGitModule(moduleSlug)?.lessons.find((l) => l.slug === lessonSlug);
}

export function getGitAdjacent(meta: GitLessonMeta): {
  prev?: GitLessonMeta;
  next?: GitLessonMeta;
} {
  const i = ALL_GIT_LESSONS.findIndex(
    (l) => l.moduleSlug === meta.moduleSlug && l.slug === meta.slug,
  );
  return { prev: i > 0 ? ALL_GIT_LESSONS[i - 1] : undefined, next: ALL_GIT_LESSONS[i + 1] };
}

export const GIT_LESSON_COUNT = ALL_GIT_LESSONS.length;
