# Hooks: client, server, and enforcing policy

> Like many other Version Control Systems, Git has a way to fire off custom scripts when certain important actions
> occur. There are two groups of these hooks: client-side and server-side. Client-side hooks are triggered by
> operations such as committing and merging, while server-side hooks run on network operations such as receiving pushed
> commits. You can use these hooks for all sorts of reasons. (p. 354)

Hooks are the only place in Git where you can say *no*. Everything in this course so far has been Git telling you what
it did; a hook is Git asking permission. That also makes hooks the most frequently misunderstood feature in the tool,
because a hook you wrote yourself is enforcement, and a hook you inherited is a surprise.

> In addition to the client-side hooks, you can use a couple of important server-side hooks as a system administrator to
> enforce nearly any kind of policy for your project. These scripts run before and after pushes to the server. (p. 356)

This lesson follows PG's pages 354–365, which build one policy — ticket references and a per-directory ACL — twice: once
as a server-side `update` hook, then again as client-side hooks that warn you before the server has to reject you.
Ruby is not installed in the environment where these were reproduced, so the scripts below are Python 3 and POSIX
shell versions of PG's Ruby. The hook names, arguments, stdin formats and exit-code contracts are identical, and that
is the part that matters.

## 1. Where hooks live

> The hooks are all stored in the hooks subdirectory of the Git directory. In most projects, that's `.git/hooks`. (p. 354)

`git init` fills that directory with `.sample` files, inert until you rename them and make them executable:

```bash
$ ls .git/hooks
applypatch-msg.sample
commit-msg.sample
fsmonitor-watchman.sample
post-update.sample
pre-applypatch.sample
pre-commit.sample
pre-merge-commit.sample
pre-push.sample
```

> It's important to note that client-side hooks are not copied when you clone a repository. If your intent with these
> scripts is to enforce a policy, you'll probably want to do that on the server side (p. 355)

Verified, because this is the fact people most often get wrong: clone the repository whose `.git/hooks/update` and
`pre-receive` are actively rejecting pushes, and the clone has thirteen files, all samples, none of them your hooks.
A hook is a property of *the repository you are in*, not of the project.

## 2. The committing-workflow hooks

> The pre-commit hook is run first, before you even type in a commit message. It's used to inspect the snapshot that's
> about to be committed … Exiting non-zero from this hook aborts the commit, although you can bypass it with
> `git commit --no-verify`. You can do things like check for code style (run lint or something equivalent), check for
> trailing whitespace (the default hook does exactly this), or check for appropriate documentation on new methods.
> (p. 355)

```bash
$ cat .git/hooks/pre-commit
#!/bin/sh
# refuse trailing whitespace and forgotten conflict markers
if git diff --cached --check; then
  exit 0
fi
echo "[POLICY] whitespace errors found, commit refused" >&2
exit 1
$ chmod +x .git/hooks/pre-commit
$ printf 'bad line   \n' > ws.txt && git add ws.txt
$ git commit -m "add ws"
ws.txt:1: trailing whitespace.
+bad line   
[POLICY] whitespace errors found, commit refused
$ git commit -m "add ws" --no-verify
[main 08b798d] add ws
```

Two things to notice. First, the hook's own output goes to the terminal before Git's, so the explanation lands above the
refusal. Second, `--no-verify` skipped it entirely — every client-side hook is advisory in the strict sense, and that
flag is why "we enforce X with a client-side hook" is not a security statement.

> The `prepare-commit-msg` hook is run before the commit message editor is fired up but after the default message is
> created. It lets you edit the default message before the commit author sees it. This hook takes a few parameters: the
> path to the file that holds the commit message so far, the type of commit, and the commit SHA-1 if this is an amended
> commit. (p. 355)

A hook that seeds the message with the branch name, only when there is no source message yet:

```bash
$ cat .git/hooks/prepare-commit-msg
#!/bin/sh
case "$2" in
  "") printf '[%s] ' "$(git symbolic-ref --short HEAD)" > "$1" ;;
esac
$ GIT_EDITOR=./ed.sh git commit          # editor appends "add d [ref: 9]"
[main 7dcd70c] [main] add d [ref: 9]
```

The `case` on `$2` is the detail worth keeping: `$2` is `message`, `template`, `merge`, `squash` or `commit` (amend) when
there is already a message, and empty when there is not. Prepending to a `-F` message or an amend would corrupt something
the user deliberately wrote.

> [the `commit-msg`] file that contains the proposed commit message. Git aborts the patch if this script exits
> non-zero. You can use this to make sure a commit message is properly formatted, or to normalize the message by having
> the script edit it in place. (p. 356)

Here is the ticket rule that the rest of this lesson enforces, at the client:

```bash
$ cat .git/hooks/commit-msg
#!/bin/sh
if grep -qE '\[ref: [0-9]+\]' "$1"; then
  exit 0
fi
echo "[POLICY] Your message is not formatted correctly" >&2
echo '[POLICY] expected a "[ref: 1234]" reference' >&2
exit 1
$ git commit -m "boring message"
[POLICY] Your message is not formatted correctly
[POLICY] expected a "[ref: 1234]" reference
$ git commit -m 'Test [ref: 132]'
[main 283c288] Test [ref: 132]
```

Those two output lines are PG's `[POLICY] Your message is not formatted correctly`, reused later by the server hook so
that the message looks the same wherever it comes from.

**Email workflow.** Three hooks belong to `git am` (L26):

> The next hook to run when applying patches via `git am` is `pre-applypatch`. Somewhat confusingly, it is run after the
> patch is applied but before a commit is made … The last hook to run during a `git am` operation is `post-applypatch`,
> which runs after the commit is made. You can use it to notify a group or the author of the patch you pulled in that
> you've done so. You can't stop the patching process with this script. (p. 356)

## 3. The other client-side hooks

> The `pre-rebase` hook runs before you rebase anything and can halt the process by exiting non-zero. You can use this
> hook to disallow rebasing any commits that have already been pushed. The example `pre-rebase` hook that Git installs
> does this, although it makes some assumptions that may not match with your workflow. (p. 356)

That is worth building, because it prevents the single most common self-inflicted incident in Git (rewriting published
history):

```bash
$ cat .git/hooks/pre-rebase
#!/bin/sh
upstream=${1:-origin/master}
branch=${2:-HEAD}
for commit in $(git rev-list "$upstream..$branch"); do
  if git branch -r --contains "$commit" 2>/dev/null | grep -q .; then
    echo "[POLICY] $commit is already pushed; rebase refused" >&2
    exit 1
  fi
done
$ git rebase -i HEAD~3
[POLICY] 2d3a347ee26cfbf3584e41ad22a9907e9425297a is already pushed; rebase refused
fatal: The pre-rebase hook refused to rebase.
$ git rebase -i HEAD~2          # on a branch whose commits are all local
Successfully rebased and updated refs/heads/localonly.
```

Exit status 128, nothing rewritten. Note the two arguments: `$1` is the upstream you are rebasing onto and `$2` the
branch being rebased (absent when you rebase the current branch).

> The `post-rewrite` hook is run by commands that replace commits, such as `git commit --amend` and `git rebase` (though
> not by `git filter-branch`). Its single argument is which command triggered the rewrite, and it receives a list of
> rewrites on stdin. (p. 356)

`post-rewrite` is how tooling keeps up with rewritten hashes (your editor's "blame line" markers, for instance). The
rest of the client family — `post-checkout`, `post-merge`, `pre-push` — are all notifications of the same shape: they
run, they cannot change what already happened, and they are the right place for side effects like installing
dependencies or printing a reminder.

## 4. The server-side hooks

Three hooks do all the real enforcement work:

> The first script to run when handling a push from a client is `pre-receive`. It takes a list of references that are
> being pushed from stdin; if it exits non-zero, none of them are accepted. You can use this hook to do things like make
> sure none of the updated references are non-fast-forwards, or to do access control for all the refs and files they're
> modifying with the push. (p. 357)

> The `update` script is very similar to the `pre-receive` script, except that it's run once for each branch the pusher
> is trying to update. If the pusher is trying to push to multiple branches, `pre-receive` runs only once, whereas
> `update` runs once per branch they're pushing to. Instead of reading from stdin, this script takes three arguments: the
> name of the reference (branch), the SHA-1 that reference pointed to before the push, and the SHA-1 the user is trying
> to push. If the `update` script exits non-zero, only that reference is rejected; other references can still be
> updated. (p. 357)

> The `post-receive` hook runs after the entire process is completed and can be used to update other services or notify
> users. It takes the same stdin data as the `pre-receive` hook … This script can't stop the push process, but the client
> doesn't disconnect until it has completed (p. 357)

The once-versus-per-ref distinction, measured by pushing two new branches at once with all three hooks installed:

```bash
$ git push origin t1 t2
remote: [pre-receive] one call for the whole push
remote: [pre-receive] refs/heads/t1 0000000..2b0a821
remote: [pre-receive] refs/heads/t2 0000000..5bc2026
remote: [update] called for refs/heads/t1
remote: [update] called for refs/heads/t2
remote: [post-receive] notified CI about refs/heads/t1
remote: [post-receive] notified CI about refs/heads/t2
 * [new branch]      t1 -> t1
 * [new branch]      t2 -> t2
```

Choose by blast radius: `pre-receive` for "nothing about this push is acceptable", `update` for "these two branches are
fine and that one is not", `post-receive` for "tell everyone".

## 5. Building the policy: an `update` hook

PG's example is a policy server for a team: every commit message must contain a ticket reference, and users may only
touch directories their ACL grants. It starts with the three arguments and the user:

> You also have access to the user doing the pushing if the push is being run over SSH … Here we'll assume the connecting
> user is in the `$USER` environment variable, so your `update` script begins by gathering all the information you need
> (p. 358)

PG's Ruby then prints a header and exits non-zero on violations. The Python 3 equivalent:

```python
#!/usr/bin/env python3
import os, re, subprocess, sys

refname, oldrev, newrev = sys.argv[1:4]
user = os.environ.get("USER", "unknown")
print("Enforcing Policies...")
print(f"({refname}) ({oldrev[:6]}) ({newrev[:6]})")

revs = subprocess.run(["git", "rev-list", f"{oldrev}..{newrev}"],
                      capture_output=True, text=True).stdout.split()

for rev in revs:
    raw = subprocess.run(["git", "cat-file", "commit", rev],
                         capture_output=True, text=True).stdout
    message = raw.split("\n\n", 1)[1] if "\n\n" in raw else ""
    if not re.search(r"\[ref: (\d+)\]", message):
        print("[POLICY] Your message is not formatted correctly")
        sys.exit(1)

access = {}
for line in open("acl"):
    parts = line.strip().split("|")
    if not parts or parts[0] != "avail":
        continue
    paths = parts[2:] or [None]
    for u in parts[1].split(","):
        access.setdefault(u, []).extend(paths)

for rev in revs:
    files = subprocess.run(["git", "log", "-1", "--name-only", "--pretty=format:", rev],
                           capture_output=True, text=True).stdout.split("\n")
    for path in filter(None, files):
        allowed = access.get(user, [])
        if not any(a is None or path.startswith(a) for a in allowed):
            print(f"[POLICY] You do not have access to push to {path}")
            sys.exit(1)
```

The plumbing inside it is PG's, and each piece is a lesson already met:

> You can get a list of the SHA-1 values of all the commits that are being pushed by taking the `$newrev` and `$oldrev`
> values and passing them to a Git plumbing command called `git rev-list`. This is basically the `git log` command, but by
> default it prints out only the SHA-1 values (p. 358)

> A simple way to get the commit message from a commit when you have the SHA-1 value is to go to the first blank line and
> take everything after that. You can do so with the `sed` command on Unix systems (p. 359)

```bash
$ git cat-file commit ca82a6 | sed '1,/^$/d'
Change the version number
```

`rev-list old..new` is the range notation from L29; `cat-file commit` and the "blank line separates headers from
message" rule are the object format from L36; `git log -1 --name-only --pretty=format:''` is L22's traversal.

The ACL format is CVS's, and PG's example file is the specification:

> it uses a series of lines, where the first field is `avail` or `unavail`, the next field is a comma-delimited list of
> the users to which the rule applies, and the last field is the path to which the rule applies (blank meaning open
> access). All of these fields are delimited by a pipe (`|`) character. (p. 360)

```
avail|nickh,pjhyett,defunkt,tpw
avail|usinclair,cdickens,ebronte|doc
avail|schacon|lib
avail|schacon|tests
```

> You begin by reading this data into a structure that you can use. In this case, to keep the example simple, you'll only
> enforce the `avail` directives. (p. 360)

Something subtle and important is happening in that first line: a rule with **no path** means open access, so the four
admins can push anywhere. The ACL is deny-by-default only for users who appear *with* paths — and a user who appears
nowhere gets nothing, which is the right default for a policy file but will surprise the first person who adds a
teammate to the wrong line.

## 6. Watching it work

> If you run `chmod u+x .git/hooks/update`, which is the file into which you should have put all this code, and then try
> to push a commit with a non-compliant message, you get something like this (p. 362)

```bash
$ git push origin master
remote: Enforcing Policies...
remote: (refs/heads/master) (ef7bdf) (8fb217)
remote: [POLICY] Your message is not formatted correctly
remote: error: hook declined to update refs/heads/master
To /tmp/vc/hooks/srv.git
 ! [remote rejected] master -> master (hook declined)
error: failed to push some refs to '/tmp/vc/hooks/srv.git'
```

The same push after fixing the message, then one that trips the ACL:

```bash
$ git commit --amend -m "comply with the ticket rule [ref: 42]"
$ USER=schacon git push origin master
remote: Enforcing Policies...
remote: (refs/heads/master) (ef7bdf) (2d3a34)
   ef7bdf7..2d3a347  master -> master

$ mkdir doc && echo guide > doc/guide.md && git add doc && git commit -m "docs work [ref: 43]"
$ USER=schacon git push origin master
remote: [POLICY] You do not have access to push to doc/guide.md
 ! [remote rejected] master -> master (hook declined)
```

> The first line was printed out by you, the other two were Git telling you that the `update` script exited non-zero.
> (p. 362)

And PG's per-user variant, where a documentation writer touches code:

> [POLICY] You do not have access to push to lib/test.rb (p. 363)

Note the `remote:` prefix. Everything a hook prints to stdout is relayed to the client with that prefix, which is why
your policy messages can be helpful instead of mysterious — and why they must never contain secrets, since the pusher
sees them.

> From now on, as long as that `update` script is there and executable, your repository will never have a commit message
> without your pattern in it, and your users will be sandboxed. (p. 363)

## 7. The client-side mirror

> The downside to this approach is the whining that will inevitably result when your users' commit pushes are rejected.
> Having their carefully crafted work rejected at the last minute can be extremely frustrating and confusing; and
> furthermore, they will have to edit their history to correct it, which isn't always for the faint of heart. The answer
> to this dilemma is to provide some client-side hooks that users can run to notify them when they're doing something
> that the server is likely to reject. (p. 363)

That is the design principle for the whole feature: **the server enforces, the client warns**. The client script is a
near-copy of the server one with exactly two differences, and PG is precise about both:

> Because the server-side method looks at the log of commits, and, at this point, the commit hasn't been recorded yet, you
> must get your file listing from the staging area instead. Instead of: `files_modified = \`git log -1 --name-only
> --pretty=format:'' #{ref}\`` you have to use: `files_modified = \`git diff-index --cached --name-only HEAD\`` (p. 365)

So the port of the ACL check to `pre-commit` is:

```bash
$ USER=schacon sh -c 'git diff-index --cached --name-only HEAD' | while read -r path; do
>   case "$path" in lib/*|tests/*) ;; *) echo "[POLICY] You do not have access to push to $path"; exit 1 ;; esac
> done
```

`git diff-index --cached --name-only HEAD` is the plumbing form of "what is staged" — the same set `git status --short`
shows in its first column (L09). And the second difference, from PG's own note:

> One caveat is that it expects you to be running locally as the same user you push as to the remote machine. If that is
> different, you must set the `$user` variable manually. (p. 365)

That caveat is the general problem with client-side policy: the identity it checks is your local one, and nothing stops
you from typing `USER=schacon git push`. Which is the point of the split — the client hook is a courtesy, the server hook
is the policy.

> Because hooks aren't transferred with a clone of a project, you must distribute these scripts some other way and then
> have your users copy them to their `.git/hooks` directory and make them executable. You can distribute these hooks
> within the project or in a separate project, but Git won't set them up automatically. (p. 363)

That gap is usually closed with `core.hooksPath` pointing at a committed directory (a modern addition PG does not
mention) or with a tool that installs them; either way it is a step you must take, and the hooks in a fresh clone are
always the samples.

## 8. Limits and failure modes

- **Client-side hooks are not distributed** (p. 355, p. 363) and are not copied on clone — verified: a fresh clone of the
  policed server has thirteen `.sample` files and none of the real hooks.
- **`--no-verify` bypasses `pre-commit` and `commit-msg`** (p. 355). Any policy that matters must be replicated
  server-side.
- **Hook scripts must be executable**; a non-executable hook is silently ignored, which looks exactly like a broken hook
  (p. 362's `chmod u+x` is not incidental).
- **Exit non-zero rejects, output explains** (pp. 355–357): stdout/stderr reach the client as `remote:` lines.
- **`pre-receive` is all-or-nothing, `update` is per-ref** (p. 357) — the difference determines whether one bad branch
  blocks a release push.
- **`post-receive` cannot reject** (p. 357); by the time it runs the refs have moved. Use it for notifications and
  deployments, never for validation.
- **The server hook runs as the server's user**, and over SSH everyone may arrive as `git`; PG's `$USER` assumption is
  then wrong and needs a shell wrapper or an environment variable set from the key (p. 358).
- **Hooks run in the repository's directory**: server hooks in the bare repository (so `acl`, not `../acl`), client
  hooks in the working tree — the path bug PG calls out explicitly (pp. 364–365).
- **Hooks cannot use the working tree on the server** — a bare repository has none, so anything you need must come from
  plumbing (`rev-list`, `cat-file`, `diff-index`) or from the environment.
- **A slow hook slows every operation** it guards, and a hook that prompts will hang a GUI push; keep them fast, quiet
  and non-interactive.

## 9. Check yourself

1. Where do hooks live, and why are they not part of the project?
2. Which hook runs first in a commit, and which one can edit the message before you see it?
3. What does exiting non-zero mean, per hook, for `pre-commit`, `commit-msg` and `update`?
4. How do you bypass a client-side hook, and what does that imply about enforcement?
5. What is the difference between `pre-receive` and `update`, in invocation count and in blast radius?
6. What three arguments does `update` receive, and what comes on stdin instead for `pre-receive`?
7. Why can `post-receive` not reject a push, and what is it for?
8. In the ACL format, what does a rule with no path mean?
9. Which plumbing commands list the pushed commits, read a commit message, and list changed files?
10. Why does the client-side version of the ACL check use `git diff-index --cached --name-only HEAD`?
11. How do you block rebasing commits that are already published?
12. What happens to a client clone's hooks, and how do teams get real hooks to their users?

### Answers

1. `.git/hooks`; hooks are per-repository files, not versioned content, and clones get only samples (pp. 354–355).
2. `pre-commit` (p. 355); `prepare-commit-msg` edits the message before the editor appears (p. 355).
3. Commit aborted; commit aborted; that single ref rejected while other refs in the same push proceed (pp. 355–357).
4. `--no-verify`; it means client hooks are advisory, so real policy belongs on the server (p. 355).
5. `pre-receive` runs once per push and can reject the whole push; `update` runs once per ref and rejects only that ref
   (p. 357).
6. The ref name, the old SHA and the new SHA; `pre-receive` gets `oldrev newrev refname` lines on stdin (p. 357).
7. Because the refs have already moved when it runs; it is for notification and deployment (p. 357).
8. Open access — that user may push anywhere (p. 360).
9. `git rev-list old..new`, `git cat-file commit <sha>` (with `sed '1,/^$/d'` for the message), and
   `git log -1 --name-only --pretty=format:'' <sha>` (pp. 358–361).
10. Because the commit does not exist yet, so the file list must come from the index (p. 365).
11. A `pre-rebase` hook that checks `git branch -r --contains` for each commit being rewritten (pp. 356, 365).
12. Nothing is copied — only `.sample` files; teams distribute hooks separately or point `core.hooksPath` at a committed
    directory (p. 363).

## 10. Exercises

1. **Whitespace gate.** Write a `pre-commit` that refuses staged changes with whitespace errors, prove it blocks a
   commit, then prove `--no-verify` does not.
2. **Message gate, both ends.** Implement the `[ref: N]` rule as `commit-msg` and again as a server `update` hook, and
   compare what the user sees in each case.
3. **Counting hooks.** Install `pre-receive`, `update` and `post-receive` that each print their name, then push two
   branches at once and explain the ordering of the nine lines you get.
4. **ACL.** Recreate PG's four-line ACL and verify four pushes: an admin anywhere, a docs writer in `doc/`, the same
   writer in `lib/`, and a user who appears on no line at all.
5. **Publish guard.** Add the `pre-rebase` guard, rebase a pushed branch (refused), and rebase a purely local one
   (allowed).
6. **Prepare vs commit-msg.** Use `prepare-commit-msg` to prefix the branch name and `commit-msg` to validate; show
   which one sees `-F` messages and which does not.
7. **Distribution.** Write a `hooks/` directory in a project, install it with `core.hooksPath`, and show that a fresh
   clone with the same config gets working hooks while a default clone does not.
8. **Policy review.** Take a policy you have seen enforced by documentation ("always run the tests before pushing") and
   rewrite it as the smallest hook that actually enforces it, then state what it still cannot prevent.

## 11. Connections

- **L26** is `git am`, the workflow hooks `applypatch-msg`, `pre-applypatch` and `post-applypatch` belong to.
- **L29** is revision ranges, which is what `rev-list old..new` consumes.
- **L33** is `receive.denyNonFastForwards` and `denyDeletes`: the built-in policies that complement these hooks.
- **L21** is review workflow, where `pre-push` checks and CI belong.
- **L36** is the commit object layout that `cat-file` and the blank-line rule depend on.
- **L37** is the receive-pack protocol that `pre-receive` and `update` sit inside.
- **L38** is data recovery — the reason a `pre-rebase` guard is worth having.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Git can run scripts on important actions | PG p. 354 | "Git has a way to fire off custom scripts when certain important actions occur" |
| There are two hook families | PG p. 354 | "There are two groups of these hooks: client-side and server-side" |
| Client hooks fire on local operations | PG p. 354 | "Client-side hooks are triggered by operations such as committing and merging" |
| Server hooks fire on received pushes | PG p. 354 | "server-side hooks run on network operations such as receiving pushed commits" |
| Hooks live in .git/hooks | PG p. 354 | "The hooks are all stored in the hooks subdirectory of the Git directory" |
| Server hooks enforce project policy | PG p. 356 | "you can use a couple of important server-side hooks as a system administrator to enforce nearly any kind of policy for your project" |
| Client hooks are not copied by clone | PG p. 355 | "client-side hooks are not copied when you clone a repository" |
| Enforcement therefore belongs on the server | PG p. 355 | "If your intent with these scripts is to enforce a policy, you'll probably want to do that on the server side" |
| pre-commit runs before the message | PG p. 355 | "The pre-commit hook is run first, before you even type in a commit message" |
| pre-commit inspects the snapshot | PG p. 355 | "It's used to inspect the snapshot that's about to be committed" |
| Non-zero aborts the commit | PG p. 355 | "Exiting non-zero from this hook aborts the commit" |
| --no-verify bypasses it | PG p. 355 | "although you can bypass it with git commit --no-verify" |
| The default hook checks whitespace | PG p. 355 | "check for trailing whitespace (the default hook does exactly this)" |
| prepare-commit-msg runs before the editor | PG p. 355 | "run before the commit message editor is fired up but after the default message is created" |
| It can edit the default message | PG p. 355 | "It lets you edit the default message before the commit author sees it" |
| It receives the message path and type | PG p. 355 | "the path to the file that holds the commit message so far, the type of commit" |
| commit-msg validates the message | PG p. 356 | "You can use this to make sure a commit message is properly formatted" |
| commit-msg can rewrite in place | PG p. 356 | "or to normalize the message by having the script edit it in place" |
| Exiting non-zero aborts the commit | PG p. 356 | "Git aborts the patch if this script exits non-zero" |
| pre-applypatch runs before the commit is made | PG p. 356 | "it is run after the patch is applied but before a commit is made" |
| post-applypatch cannot stop the patch | PG p. 356 | "You can't stop the patching process with this script" |
| pre-rebase can halt a rebase | PG p. 356 | "The pre-rebase hook runs before you rebase anything and can halt the process" |
| It can refuse to rewrite published commits | PG p. 356 | "disallow rebasing any commits that have already been pushed" |
| post-rewrite fires on amends and rebases | PG p. 356 | "The post-rewrite hook is run by commands that replace commits" |
| post-rewrite gets the rewrite list on stdin | PG p. 356 | "it receives a list of rewrites on stdin" |
| pre-receive reads refs from stdin | PG p. 357 | "It takes a list of references that are being pushed from stdin" |
| A failing pre-receive rejects everything | PG p. 357 | "if it exits non-zero, none of them are accepted" |
| pre-receive runs once per push | PG p. 357 | "pre-receive runs only once" |
| update runs once per ref | PG p. 357 | "it's run once for each branch the pusher is trying to update" |
| update takes three arguments | PG p. 357 | "the name of the reference (branch), the SHA-1 that reference pointed to before the push, and the SHA-1 the user is trying to push" |
| A failing update rejects only that ref | PG p. 357 | "only that reference is rejected; other references can still be updated" |
| post-receive runs after the process | PG p. 357 | "runs after the entire process is completed and can be used to update other services or notify users" |
| post-receive shares pre-receive's stdin | PG p. 357 | "It takes the same stdin data as the pre-receive hook" |
| post-receive cannot reject | PG p. 357 | "This script can't stop the push process" |
| The pushing user comes from the environment | PG p. 358 | "you may have to give that user a shell wrapper that determines which user is connecting based on the public key" |
| rev-list lists the pushed commits | PG p. 358 | "You can get a list of the SHA-1 values of all the commits that are being pushed" |
| cat-file shows raw commit data | PG p. 359 | "you can use another plumbing command called git cat-file" |
| The message follows the first blank line | PG p. 359 | "go to the first blank line and take everything after that" |
| Unformatted messages reject the push | PG p. 358 | "if the string is absent from any of the commits, exit non-zero so the push is rejected" |
| The ACL has three field kinds | PG p. 360 | "the first field is avail or unavail, the next field is a comma-delimited list of the users" |
| A blank path means open access | PG p. 360 | "the last field is the path to which the rule applies (blank meaning open access)" |
| Only avail directives are enforced | PG p. 360 | "you'll only enforce the avail directives" |
| Modified paths come from the log | PG p. 361 | "see what files have been modified in a single commit with the --name-only option" |
| Unauthorised paths reject the push | PG p. 361 | "[POLICY] You do not have access to push to" |
| The hook must be executable | PG p. 362 | "If you run chmod u+x .git/hooks/update" |
| The refusal names the hook that failed | PG p. 362 | "error: hooks/update exited with error code 1" |
| The push is rejected as hook declined | PG p. 362 | "[remote rejected] master -> master (hook declined)" |
| Hook output reaches the client | PG p. 362 | "Anything your script echoes to stdout will be transferred to the client" |
| Users are then sandboxed | PG p. 363 | "your users will be sandboxed" |
| Last-minute rejection frustrates people | PG p. 363 | "Having their carefully crafted work rejected at the last minute can be extremely frustrating" |
| Client hooks warn before the server rejects | PG p. 363 | "notify them when they're doing something that the server is likely to reject" |
| Hooks must be distributed separately | PG p. 363 | "you must distribute these scripts some other way" |
| Clone does not install them | PG p. 363 | "Git won't set them up automatically" |
| The client check reads the index | PG p. 365 | "you must get your file listing from the staging area instead" |
| The client uses diff-index --cached | PG p. 365 | "git diff-index --cached --name-only HEAD" |
| The ACL path differs on the client | PG p. 365 | "access = get_acl_access_data('.git/acl')" |
| The client identity may not match the pusher | PG p. 365 | "it expects you to be running locally as the same user you push as to the remote machine" |
| The client check is otherwise the same | PG p. 365 | "But those are the only two differences" |
| Server config already covers the obvious force cases | PG p. 365 | "the server is already configured with receive.denyDeletes and receive.denyNonFastForwards" |
