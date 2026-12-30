# Distributed workflows

A Git server (L23) is only plumbing. This lesson is about the thing it enables and that most people never
think about: **who is allowed to push where**, and what that choice does to the shape of your team's work.

PG's framing:

> In this chapter, you'll see how to work with Git in a distributed environment as a contributor and an
> integrator. That is, you'll learn how to contribute code successfully to a project and make it as easy on you
> and the project maintainer as possible, and also how to maintain a project successfully with a number of
> developers contributing. (p. 126)

## 1. Nodes and hubs

> In contrast with Centralized Version Control Systems (CVCSs), the distributed nature of Git allows you to be
> far more flexible in how developers collaborate on projects. In centralized systems, every developer is a node
> working more or less equally with a central hub. In Git, however, every developer is potentially both a node
> and a hub; that is, every developer can both contribute code to other repositories and maintain a public
> repository on which others can base their work and which they can contribute to. (p. 126)

Everything below is a consequence of that one sentence. Because a repository is just a directory of objects
(L32), *any* clone can be pushed to by *anyone* who can reach it, so "the server" is a policy decision rather
than a technical one. PG covers three arrangements: "you can choose a single one to use, or you can mix and
match features from each" (p. 126).

## 2. Centralized workflow: one hub, everybody pushes

> One central hub, or repository, can accept code, and everyone synchronizes their work with it. A number of
> developers are nodes — consumers of that hub — and synchronize with that centralized location. (p. 126)

This is Subversion's model, and it works unchanged in Git:

> This means that if two developers clone from the hub and both make changes, the first developer to push their
> changes back up can do so with no problems. The second developer must merge in the first one's work before
> pushing changes up, so as not to overwrite the first developer's changes. (pp. 126–127)

Watched in full, with two people editing two different files:

```bash
$ git clone hub.git john          # john and jess both clone the same hub
$ git clone hub.git jess
$ ( cd john && echo one > a.txt && git commit -qam "john: edit a" && git push origin main )
$ ( cd jess && echo two > b.txt && git commit -qam "jess: edit b" && git push origin main )
To /tmp/vc/dist/hub.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/tmp/vc/dist/hub.git'
hint: Updates were rejected because the remote contains work that you do
hint: not have locally. This is usually caused by another repository pushing
```

> Say John and Jessica both start working at the same time. John finishes his change and pushes it to the
> server. Then Jessica tries to push her changes, but the server rejects them. She is told that she's trying to
> push non-fast-forward changes and that she won't be able to do so until she fetches and merges. (p. 127)

The modern transcript says `fetch first` where PG's older one says "non-fast-forward changes"; the mechanism is
identical — the push is refused because it would not fast-forward (L06) the hub's `main`. The safety property
is the whole reason the workflow survives:

> Simply set up a single repository, and give everyone on your team push access; Git won't let users overwrite
> each other. (p. 127)

Jessica's fix is the L12 cycle:

```bash
$ git fetch
$ git merge --no-edit origin/main
Merge made by the 'ort' strategy.
 a.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git push origin main
$ git log --oneline --graph --decorate
*   79b321a (HEAD -> main, origin/main, origin/HEAD) Merge remote-tracking branch 'origin/main'
|\
| * 153c97a john: edit a
* | 66a468e jess: edit b
|/
* fa5324b seed: initial
```

Two observations worth carrying forward. First, the merge commit is **published** — it is now in the hub, in
everyone's history, forever, even though it represents no work, only scheduling. That noise is one of the
motivations for the integration-manager style and for rebasing your own unpublished work (L17). Second, the
model does scale surprisingly far: "With Git's branching model, it's possible for hundreds of developers to
successfully work on a single project through dozens of branches simultaneously" (p. 127). PG's reason for
liking it is social rather than technical: "This workflow is attractive to a lot of people because it's a
paradigm that many are familiar and comfortable with" (p. 127).

## 3. Integration-manager workflow: nobody but the maintainer pushes

> Because Git allows you to have multiple remote repositories, it's possible to have a workflow where each
> developer has write access to their own public repository and read access to everyone else's. This scenario
> often includes a canonical repository that represents the "official" project. (p. 127)

The six steps, verbatim (p. 127):

1. The project maintainer pushes to their public repository.
2. A contributor clones that repository and makes changes.
3. The contributor pushes to their own public copy.
4. The contributor sends the maintainer an email asking them to pull changes.
5. The maintainer adds the contributor's repository as a remote and merges locally.
6. The maintainer pushes merged changes to the main repository.

Steps 4–6 are the interesting half, because they are what a "fork and pull request" *is* under the interface.
Reproduced with plain remotes and no hosting site at all:

```bash
# the contributor (jess) publishes her work to her own bare repository
$ git clone --bare hub.git jess-public.git
$ ( cd jess && git remote add public ../jess-public.git
             && git switch -c feature-readme
             && git commit -qam "jess: add README"
             && git push public feature-readme )
# the maintainer, in a clone of the official repository
$ git remote add jess ../jess-public.git
$ git fetch jess
$ git log --oneline HEAD..jess/feature-readme
91757f9 jess: add README
$ git diff --stat HEAD...jess/feature-readme
 README.md | 1 +
 1 file changed, 1 insertion(+)
$ git merge --no-edit jess/feature-readme
$ git push origin main
   79b321a..91757f9  main -> main
```

`HEAD..jess/feature-readme` is step 5's review queue — the same dots syntax as L08, now answering "what is this
person asking me to take?" — and `HEAD...x` (three dots, L21) gives the diffstat against the merge base, which
is what a reviewer actually wants to see. Note the merge fast-forwarded here: the contribution sat directly on
top of the maintainer's `main`, so no merge commit was needed.

Why developers put up with the extra hop:

> One of the main advantages of this approach is that you can continue to work, and the maintainer of the main
> repository can pull in your changes at any time. Contributors don't have to wait for the project to
> incorporate their changes — each party can work at their own pace. (p. 128)

> This is a very common workflow with hub-based tools like GitHub or GitLab, where it's easy to fork a project
> and push your changes into your fork for everyone to see. (p. 128)

GitHub's fork button is step 3; the pull request is step 4; the merge button is step 5; and the push is step 6.
The vocabulary changes; the graph does not.

## 4. Dictator and lieutenants: integration managers in layers

> This is a variant of a multiple-repository workflow. It's generally used by huge projects with hundreds of
> collaborators; one famous example is the Linux kernel. Various integration managers are in charge of certain
> parts of the repository; they're called lieutenants. All the lieutenants have one integration manager known as
> the benevolent dictator. The benevolent dictator pushes from their directory to a reference repository from
> which all the collaborators need to pull. (p. 128)

The process, verbatim (p. 128):

1. Regular developers work on their topic branch and rebase their work on top of master. The master branch is
   that of the reference repository to which the dictator pushes.
2. Lieutenants merge the developers' topic branches into their master branch.
3. The dictator merges the lieutenants' master branches into the dictator's master branch.
4. Finally, the dictator pushes that master branch to the reference repository so the other developers can
   rebase on it.

Two details are worth extracting. Step 1 says **rebase**, not merge — contributors keep their work linear on
top of a branch they do not control, which is exactly the "only rebase unpublished work" rule from L17 applied
to someone else's published branch. And step 3 is the same integration-manager move as §3, applied recursively:
each lieutenant is a maintainer whose "official" repository is the dictator's.

> This kind of workflow isn't common, but can be useful in very big projects, or in highly hierarchical
> environments. It allows the project leader (the dictator) to delegate much of the work and collect large
> subsets of code at multiple points before integrating them. (p. 128)

## 5. Choosing between them

| | Centralized | Integration-manager | Dictator & lieutenants |
| --- | --- | --- | --- |
| Who can push to the canonical repo | everyone | the maintainer | the dictator |
| Typical size | small teams to hundreds with branches | open source, company projects | hundreds of contributors, kernel-scale |
| Contributor's branch shape | whatever they push | their own topic branches | rebased on the reference |
| Merge commits on the hub | from every late pusher | only when the maintainer merges | from lieutenants and the dictator |
| Failure mode | merge noise, one bad push | maintainer is a bottleneck | two layers of latency |

> These are some commonly used workflows that are possible with a distributed system like Git, but you can see
> that many variations are possible to suit your particular real-world workflow. (p. 129)

## 6. What decides your contribution process

PG reduces it to three variables (p. 129), each of which changes what "contributing" means:

> The first variable is active contributor count — how many users are actively contributing code to this
> project, and how often?

and its consequence, which is the practical argument for rebasing and for reviewing promptly:

> Changes you submit may be rendered obsolete or severely broken by work that is merged in while you were
> working or while your changes were waiting to be approved or applied. (p. 129)

Then "the next variable is the workflow in use for the project" and "the next variable is your commit access"
(p. 129). Commit access is the one that people underestimate: with write access you can push a topic branch and
open a pull request; without it you must fork, and everything about your loop — where your branches live, how
you stay current, whether your CI even runs — follows from that.

## 7. Limits and failure modes

- **The hub is a single point of failure and a single point of trust.** Governance, not Git, decides who may
  force-push. Protect the default branch on the server side (L36 and hosting settings) or the "nobody
  overwrites anyone" property is only a convention.
- **Every late pusher adds a merge commit to shared history.** With many contributors, `git pull --rebase` or
  an integration-manager flow keeps the graph readable.
- **Forks drift.** A long-lived fork diverges, and the rebase gets expensive; keep the fork's `main` a pure
  mirror and do work on topic branches.
- **A rejected push is not an error in your work** — it is the hub protecting a branch. Diagnose with
  `git log HEAD..origin/main` (L08), not with `--force`.
- **Deleting the upstream branch** leaves clones with `main...origin/main [gone]`; prune and re-track.
- **Published merges cannot be un-published** cheaply: you revert (L21) or you rewrite and force (L20), and
  rewriting other people's bases breaks their work.
- **A pull request is not a review.** The mechanics of steps 3–6 say nothing about whether the change is good;
  that is L25's territory.

## 8. Check yourself

1. What does "every developer is potentially both a node and a hub" mean concretely?
2. In a centralized workflow, why does the second push get rejected, and what are the two commands that fix it?
3. Which commit types end up in shared history in a centralized flow that do not in an integration-manager one?
4. List the integration-manager steps from the contributor's push to the official repository.
5. In the dictator workflow, why do regular developers rebase rather than merge?
6. What are PG's three variables that shape how you contribute?
7. Why is "git won't let users overwrite each other" only a partial guarantee?

### Answers

1. Any clone can accept pushes, so any clone can act as a hub for others (p. 126).
2. The push would not fast-forward, because someone else already pushed; `git fetch` then `git merge` (or
   `git pull`), then push again (p. 127).
3. The "Merge remote-tracking branch" commits created by late pushers.
4. Contributor pushes to their own public copy, asks the maintainer to pull; the maintainer adds the remote,
   fetches, merges locally, and pushes to the canonical repository (p. 127).
5. To keep their work linear on top of a branch they do not control — the reference repository's `master`
   (p. 128).
6. Active contributor count, the project's workflow, and your commit access (p. 129).
7. It prevents non-fast-forward pushes, but anyone with write access can still force-push or rewrite history;
   protection is a server policy (p. 127 sets the expectation).

## 9. Exercises

1. **Reject yourself.** Build a hub, clone it twice, and reproduce the `! [rejected] main -> main (fetch
   first)` output. Fix it with fetch and merge, then with fetch and rebase, and compare the resulting graphs.
2. **Fork without a hosting site.** Reproduce §3 end to end with three local bare repositories and no network.
   Write the six steps as a shell script that a colleague could run.
3. **Review like a maintainer.** Before merging a contribution, use `HEAD..their-branch` and
   `HEAD...their-branch` and explain in one sentence what each shows.
4. **Fast-forward or not.** Arrange a contribution so the maintainer's merge fast-forwards, then arrange it so it
   cannot, and note the difference in the graph.
5. **Lieutenants.** Simulate three lieutenants each merging two topic branches, then a dictator merging the
   three, and push the result. How many merge commits ended up in the reference repository?

## 10. Connections

- **L05–L06** are remotes and fast-forwards: the rejection in §2 is a fast-forward check, nothing more.
- **L12** is the fetch/merge cycle that resolves it.
- **L17–L18** are rebase and history rewrite, which is what step 1 of the dictator workflow assumes.
- **L21** is the three-dot diff that a maintainer uses to review a contribution.
- **L23** is the server that hosts the hub in every diagram here.
- **L25** is the maintainer's side of the inbox: patches, reviews and releases.
- **L36** is protection rules and CI, which turn these conventions into enforcement.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| The chapter covers contributing and maintaining | PG p. 126 | "how to work with Git in a distributed environment as a contributor and an integrator" |
| Git is more flexible than centralized systems | PG p. 126 | "the distributed nature of Git allows you to be far more flexible in how developers collaborate" |
| Every developer can be a hub | PG p. 126 | "every developer is potentially both a node and a hub" |
| Developers can host a public repository | PG p. 126 | "maintain a public repository on which others can base their work" |
| Several paradigms are described | PG p. 126 | "we'll cover a few common paradigms that take advantage of this flexibility" |
| Workflows can be mixed | PG p. 126 | "you can choose a single one to use, or you can mix and match features from each" |
| One hub accepts code in a centralized flow | PG p. 126 | "One central hub, or repository, can accept code, and everyone synchronizes their work with it." |
| Nodes consume the hub | PG p. 126 | "consumers of that hub" |
| The first push succeeds | PG p. 126 | "the first developer to push their changes back up can do so with no problems" |
| The second must merge before pushing | PG p. 127 | "first one's work before pushing changes up" |
| The reason is not to overwrite | PG p. 127 | "so as not to overwrite the first developer's changes" |
| The model works in Git as in Subversion | PG p. 127 | "This concept is as true in Git as it is in Subversion" |
| Push access can be given to everyone | PG p. 127 | "give everyone on your team push access; Git won't let users overwrite each other" |
| The rejected push is non-fast-forward | PG p. 127 | "she's trying to push non-fast-forward changes" |
| Fetch and merge is the remedy | PG p. 127 | "until she fetches and merges" |
| Familiarity is why people choose it | PG p. 127 | "This workflow is attractive to a lot of people because it's a paradigm that many are familiar" |
| It scales with branches | PG p. 127 | "hundreds of developers to successfully work on a single project through dozens of branches" |
| Multiple remotes enable the integration-manager flow | PG p. 127 | "each developer has write access to their own public repository and read access to everyone else's" |
| A canonical repository represents the project | PG p. 127 | "a canonical repository that represents the "official" project" |
| Contributors publish to their own copy | PG p. 127 | "The contributor pushes to their own public copy." |
| The request is sent to the maintainer | PG p. 127 | "The contributor sends the maintainer an email asking them to pull changes." |
| The maintainer merges locally | PG p. 127 | "The maintainer adds the contributor's repository as a remote and merges locally." |
| The maintainer pushes the result | PG p. 127 | "The maintainer pushes merged changes to the main repository." |
| Forking is how hosting sites implement it | PG p. 128 | "it's easy to fork a project and push your changes into your fork" |
| Each party works at its own pace | PG p. 128 | "each party can work at their own pace" |
| The maintainer can pull at any time | PG p. 128 | "the maintainer of the main repository can pull in your changes at any time" |
| Lieutenants own parts of the repository | PG p. 128 | "Various integration managers are in charge of certain parts of the repository" |
| One dictator integrates above them | PG p. 128 | "All the lieutenants have one integration manager known as the benevolent dictator" |
| The kernel is the classic example | PG p. 128 | "one famous example is the Linux kernel" |
| Developers rebase onto the reference master | PG p. 128 | "Regular developers work on their topic branch and rebase their work on top of master" |
| Lieutenants merge topic branches | PG p. 128 | "Lieutenants merge the developers' topic branches into their master branch." |
| The dictator merges lieutenants | PG p. 128 | "The dictator merges the lieutenants' master branches into the dictator's master branch." |
| The dictator publishes the reference | PG p. 128 | "the dictator pushes that master branch to the reference repository" |
| The model suits large or hierarchical projects | PG p. 128 | "can be useful in very big projects, or in highly hierarchical environments" |
| Delegation is the point | PG p. 128 | "It allows the project leader (the dictator) to delegate much of the work" |
| Variations are expected | PG p. 129 | "many variations are possible to suit your particular real-world workflow" |
| Contributor count is the first variable | PG p. 129 | "The first variable is active contributor count" |
| More contributors means more merge friction | PG p. 129 | "with more and more developers, you run into more issues with making sure your code applies cleanly" |
| Work can become obsolete while waiting | PG p. 129 | "Changes you submit may be rendered obsolete or severely broken by work that is merged in" |
| The workflow is the second variable | PG p. 129 | "The next variable is the workflow in use for the project" |
| Commit access is the third variable | PG p. 129 | "The next variable is your commit access" |
| Commit access changes the required workflow | PG p. 129 | "The workflow required in order to contribute to a project is much different if you have write access" |
