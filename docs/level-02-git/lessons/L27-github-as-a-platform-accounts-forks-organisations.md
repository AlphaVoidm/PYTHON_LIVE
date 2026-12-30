# GitHub as a platform: accounts, forks, organisations, API

> GitHub is the single largest host for Git repositories, and is the central point of collaboration for millions
> of developers and projects. ... So while it's not a direct part of the Git open source project, there's a good
> chance that you'll want or need to interact with GitHub at some point while using Git professionally. (PG p. 166)

The distinction in that sentence is the theme of this lesson: GitHub is a *platform* layered on Git, and the parts
worth learning are the ones that change what Git itself does — fork refs, pull request refs, credentials, and the
API. The web UI you can learn by clicking; the mechanics you cannot.

PG also opens with a warning that has aged well:

> It's important to note that like many active websites, the UI elements in these screenshots are bound to change
> over time. Hopefully the general idea of what we're trying to accomplish here will still be there. (p. 166)

So: mechanics here, screenshots wherever they are.

## 1. Account setup, and the one setting that matters

Signing up is a form: username, email, password, then an email verification that PG calls "pretty important (as
we'll see later)" (p. 167) — it matters because *email is the join key between commits and accounts*:

> The way that GitHub maps your Git commits to your user is by email address. If you use multiple email addresses
> in your commits and you want GitHub to link them up properly, you need to add all the email addresses you have
> used to the Emails section of the admin section. (p. 170)

This is why your commits show a face and a link on the site: `user.email` (L02) matched against your account's
addresses. Two consequences follow. A commit made with a laptop's default address — `ann@laptop.local` — is
permanently unattributable. And an unverified address cannot be made primary: "The final address is unverified,
meaning that you can't make it your primary address" (p. 170).

Three more settings, briefly. **SSH keys** are per-key named so they can be revoked:

> Be sure to name your SSH key something you can remember. You can name each of your keys (e.g. "My Laptop" or
> "Work Account") so that if you need to revoke a key later, you can easily tell which one you're looking for.
> (p. 168)

**Avatar** is optional, and Gravatar is picked up automatically (p. 169). **2FA** is not optional in spirit:

> for extra security, you should definitely set up Two-factor Authentication or "2FA" ... Turning it on will make
> GitHub ask you for two different methods of authentication, so that if one of them is compromised, an attacker
> will not be able to access your account. (p. 170)

Enabling it means "you will have to provide a code in addition to your password whenever you log into GitHub"
(p. 171) — which, for command-line users, also means the password stops being enough for HTTPS pushes (next
section).

### Credentials: the part of PG that has moved

LG has the current picture, and it is worth stating plainly because it breaks the most common first-day failure:

> The HTTPS protocol uses a username and some sort of password (or authentication credential) to allow you to
> securely connect to remote repositories. In the past, all the hosting services allowed you to use the password
> you use to log in to your account ... However, GitHub and Bitbucket no longer allow this; they require you to
> create another authentication credential. (LG p. 174)

| Hosting service | Username | Password |
| --- | --- | --- |
| GitHub | email address or username | personal access token |
| GitLab | email address or username | account password |
| Bitbucket | email address or username | app password |

(LG p. 175, Table 6-1.) So the practical rule: over HTTPS, GitHub wants a **token**, not your account password;
over SSH, it wants a key. LG's advice is to pick one and not agonise:

> You need to set up only one of these, and you can choose which one you prefer. (LG p. 173)

and, if unsure, "I recommend setting up the HTTPS protocol ... because the process is slightly simpler" (p. 174).
Note the shape of the URLs an account produces: "there will be two URLs: an HTTPS URL and an SSH URL. You will
have to use the URL for the protocol you decide to use" (p. 174) — the protocol is chosen per remote, in the URL
itself, which is L23's lesson applied.

PG's SSH section is the same choice from the other side: "As of right now, you're fully able to connect with Git
repositories using the `https://` protocol, authenticating with the username and password you just set up.
However, to simply clone public projects, you don't even need to sign up" (p. 167). Public read access needs no
identity; writing is where accounts begin.

## 2. Fork: a namespace, not a schism

> If you want to contribute to an existing project to which you don't have push access, you can "fork" the
> project. When you "fork" a project, GitHub will make a copy of the project that is entirely yours; it lives in
> your namespace, and you can push to it. (p. 171)

PG immediately defuses the word, because it carries baggage from the 1990s:

> Historically, the term "fork" has been somewhat negative in context, meaning that someone took an open source
> project in a different direction, sometimes creating a competing project and splitting the contributors. In
> GitHub, a "fork" is simply the same project in your own namespace, allowing you to make changes to a project
> publicly as a way to contribute in a more open manner. (p. 171)

Operating consequence: "This way, projects don't have to worry about adding users as collaborators to give them
push access" (p. 171). A fork is what replaced "email me a patch" (L25 §6) for the majority of projects, without
changing anything about Git: it is a clone whose `origin` happens to be a repository you own.

## 3. The GitHub flow

> GitHub is designed around a particular collaboration workflow, centered on Pull Requests. (p. 172)

The eight steps, verbatim (p. 172):

1. Fork the project.
2. Create a topic branch from master.
3. Make some commits to improve the project.
4. Push this branch to your GitHub project.
5. Open a Pull Request on GitHub.
6. Discuss, and optionally continue committing.
7. The project owner merges or closes the Pull Request.
8. Sync the updated master back to your fork.

> This is basically the Integration Manager workflow covered in Integration-Manager Workflow, but instead of using
> email to communicate and review changes, teams use GitHub's web based tools. (p. 172)

Compare with L24's six steps and L25's nine: same graph, different transport. Step 8 is the one people skip, and
§6 below is about doing it well.

Two qualifications that matter. First, forks are not required:

> It's important to note that you can also open a Pull Request between two branches in the same repository. If
> you're working on a feature with someone and you both have write access to the project, you can push a topic
> branch to the repository and open a Pull Request on it to the master branch of that same project to initiate the
> code review and discussion process. No forking necessary. (p. 180)

Second, a merged PR closes itself: "if you merge that branch into the master branch and push it to GitHub, the
Pull Request will automatically be closed" (p. 180). The pull request is a *comparison*, not an object with a
life of its own — which is exactly why pushing more commits updates it (L25 §7).

## 4. What a pull request is, if you are the one merging it

The email GitHub sends contains something you can use from a terminal, and it is the fastest way to test a change
locally:

> If you notice the line that says `git pull <url> patch-1`, this is a simple way to merge in a remote branch
> without having to add a remote. (p. 194)

> The other interesting URLs are the `.diff` and `.patch` URLs, which as you may guess, provide unified diff and
> patch versions of the Pull Request. (p. 194)

```bash
$ curl https://github.com/tonychacon/fade/pull/1.patch | git am
```

That single line is L25 §6's whole email workflow, minus the email: a patch series fetched over HTTPS and applied
with authorship intact. The `| git am` half is the same pipe you can test offline — here applied from a file
instead of a URL:

```bash
$ cat 0001-Document-how-to-run-the-tests.patch | git am
Applying: Document how to run the tests
```

### The merge button is `--no-ff`, always

> If the merge is trivial, you can also just hit the "Merge" button on the GitHub site. This will do a
> "non-fast-forward" merge, creating a merge commit even if a fast-forward merge was possible. This means that no
> matter what, every time you hit the merge button, a merge commit is created. (p. 195)

LG says the same thing about hosting services generally (L25 §7), and the consequence is the graph
shape you have seen on every project hosted there: a merge commit per pull request, whether or not the branch had
diverged.

### Pull request refs: the trick worth memorising

> GitHub actually advertises the Pull Request branches for a repository as sort of pseudo-branches on the server.
> By default you don't get them when you clone, but they are there in an obscured way and you can access them
> pretty easily. (p. 196)

> There are two references per Pull Request - the one that ends in `/head` points to exactly the same commit as
> the last commit in the Pull Request branch. (p. 197)

Because they live outside `refs/heads/`, a clone ignores them — but `ls-remote` shows everything. Simulated
locally against a bare repository with hand-made `refs/pull/*` refs:

```bash
$ git ls-remote /tmp/vc/gh/blink.git
08c813f...	HEAD
08c813f...	refs/heads/main
08c813f...	refs/pull/1/head
08c813f...	refs/pull/2/head
08c813f...	refs/pull/2/merge
08c813f...	refs/pull/4/head
$ git clone blink.git work && cd work && git branch -r
  origin/HEAD -> origin/main
  origin/main
```

Everything is advertised; nothing but `refs/heads/*` and tags is fetched by default. One PR at a time:

```bash
$ git fetch origin refs/pull/2/head
 * branch            refs/pull/2/head -> FETCH_HEAD
```

All of them, by adding a second fetch refspec (L37 is the anatomy of this line):

```bash
$ git config --add remote.origin.fetch '+refs/pull/*/head:refs/remotes/origin/pr/*'
$ git fetch
 * [new ref]         refs/pull/1/head -> origin/pr/1
 * [new ref]         refs/pull/2/head -> origin/pr/2
 * [new ref]         refs/pull/4/head -> origin/pr/4
$ git checkout pr/2
Switched to a new branch 'pr/2'
branch 'pr/2' set up to track 'origin/pr/2'.
```

> Now all of the remote pull requests are represented locally with refs that act much like tracking branches;
> they're read-only, and they update when you do a fetch. This makes it super easy to try the code from a pull
> request locally. (p. 198)

There is also a second ref per PR: "There's also a `refs/pull/#/merge` ref on the GitHub side, which represents the
commit that would result if you push the 'merge' button on the site. This can allow you to test the merge before
even hitting the button" (p. 198). That is the one to fetch when you want to know whether a PR merges *before* you
say so in a review.

And PRs can target PRs: "you can actually open a Pull Request targeting any branch in the network. In fact, you
can even target another Pull Request" (p. 198).

## 5. Advanced pull requests: conversations, not patch queues

> many projects don't really think of Pull Requests as queues of perfect patches that should apply cleanly in
> order, as most mailing list-based projects think of patch series contributions. Most GitHub projects think about
> Pull Request branches as iterative conversations around a proposed change, culminating in a unified diff that is
> applied by merging. (p. 180)

This is a cultural difference with mechanical consequences. If the PR page says it does not merge cleanly, you fix
it, and PG gives the two options:

> You can either rebase your branch on top of whatever the target branch is (normally the master branch of the
> repository you forked), or you can merge the target branch into your branch. (p. 181)

> Most developers on GitHub will choose to do the latter ... What matters is the history and the final merge, so
> rebasing isn't getting you much other than a slightly cleaner history and in return is far more difficult and
> error prone. (p. 181)

So the contributor adds the original repository as a remote named `upstream`:

```bash
$ git remote add upstream https://github.com/schacon/blink
$ git fetch upstream
$ git merge upstream/main
   ... fix the conflict ...
$ git push origin slow-blink
```

> Once you do that, the Pull Request will be automatically updated and re-checked to see if it merges cleanly.
> (p. 182)

> One of the great things about Git is that you can do that continuously. If you have a very long-running project,
> you can easily merge from the target branch over and over again and only have to deal with conflicts that have
> arisen since the last time that you merged. (p. 182)

And if you insist on a clean history, the rule:

> If you absolutely wish to rebase the branch to clean it up, you can certainly do so, but it is highly encouraged
> to not force push over the branch that the Pull Request is already opened on. If other people have pulled it
> down and done more work on it, you run into all of the issues outlined in The Perils of Rebasing. Instead, push
> the rebased branch to a new branch on GitHub and open a brand new Pull Request referencing the old one, then
> close the original. (p. 182)

That is L17's rule in a new costume: `--force-with-lease` is not a licence, and a PR branch is a *shared*
reference once people have reviewed it.

### Cross references

> you can simply put `#<num>` in any comment or description. You can also be more specific if the Issue or Pull
> request lives somewhere else; write `username#<num>` if you're referring to an Issue or Pull Request in a fork
> of the repository you're in, or `username/repo#<num>` to reference something in another repository. (p. 183)

> In addition to issue numbers, you can also reference a specific commit by SHA-1. You have to specify a full 40
> character SHA-1, but if GitHub sees that in a comment, it will link directly to the commit. (p. 184)

The full-SHA rule is a hint about how the parser works: it is looking for something unambiguous. And referencing a
closed PR creates a trackback, "a link back to the one that superseded it" (p. 184) — the audit trail that makes
"close and re-open a fresh PR" a safe move rather than a lost thread.

## 6. Keeping a fork up to date

> Once you've forked a GitHub repository, your repository (your "fork") exists independently from the original. In
> particular, when the original repository has new commits, GitHub informs you by a message like: "This branch is 5
> commits behind progit:master." (p. 189)

> But your GitHub repository will never be automatically updated by GitHub; this is something that you must do
> yourself. (p. 190)

The no-configuration version:

```bash
$ git checkout master
$ git pull https://github.com/progit/progit2.git
$ git push origin master
```

> This works, but it is a little tedious having to spell out the fetch URL every time. (p. 190)

The configured version, which is the one worth setting up:

```bash
$ git remote add progit https://github.com/progit/progit2.git
$ git fetch progit
$ git branch --set-upstream-to=progit/master master
$ git config --local remote.pushDefault origin
```

> ①Add the source repository and give it a name. ... ③Set your master branch to fetch from the progit remote.
> ④Define the default push repository to origin. (p. 190)

After which "the workflow becomes much simpler": `git checkout master`, `git pull`, `git push` (p. 190). The trick
is that **pull follows the upstream, push follows `pushDefault`** — two different remotes, one pair of commands.
Reproduced:

```bash
$ git branch --set-upstream-to=upstream/main main
branch 'main' set up to track 'upstream/main'.
$ git config --local remote.pushDefault origin
$ git pull
Fast-forward
 blink.ino | 1 +
$ git push
To /tmp/vc/gh/fork.git
   833acea..15cc040  main -> main
```

`pull` moved work from `upstream`; `push` delivered it to `origin`. Neither command mentioned a remote. If you
only remember one thing from this lesson, remember that asymmetry: it is what makes "fork stays a mirror, work
lives on topic branches" (L25 §5) cheap to maintain.

PG is honest about the cost: "This approach can be useful, but it's not without downsides" (p. 190) — the main one
being that `git pull` with no arguments silently means something different in every repository you clone, which is
a real hazard for scripts and for muscle memory.

## 7. Maintaining your own repository

**Create it.** Name only; everything else optional, and GitHub shows you the two URLs it now answers on:

> Every project on GitHub is accessible over HTTPS as `https://github.com/<user>/<project_name>`, and over SSH as
> `git@github.com:<user>/<project_name>`. Git can fetch from and push to both of these URLs, but they are
> access-controlled based on the credentials of the user connecting to them. (p. 192)

> It is often preferable to share the HTTPS based URL for a public project, since the user does not have to have a
> GitHub account to access it for cloning. (p. 192)

**Add collaborators** when someone needs push access without forking: type a username, "Add collaborator", and "If
you need to revoke access, just click the 'X' on the right-hand side of their row" (p. 193). That is the whole
access model for small repositories, and it is the same `push` permission L23's protocols were enforcing at the
filesystem level.

**Review.** Pull requests arrive with an email containing "a small diffstat", a link, and "a few URLs that you can
use from the command line" (p. 194). Comments can be made "on specific lines of code, comment on whole commits or
comment on the entire Pull Request itself, using GitHub Flavored Markdown everywhere" (p. 195), and replying to the
notification email posts into the thread (p. 195).

**Mentions pull people in.** "In any comment you can start typing a `@` character and it will begin to autocomplete
with the names and usernames of people who are collaborators or contributors in the project" (p. 199):

> Once you post a comment with a user mention, that user will be notified. This means that this can be a really
> effective way of pulling people into conversations rather than making them poll. (p. 199)

Mentioning someone also subscribes them: "If someone gets mentioned on a Pull Request or Issue, they will be
'subscribed' to it and will continue getting notifications any time some activity occurs on it" (p. 200). You are
subscribed by opening, commenting, or watching — and there is an unsubscribe button for the reverse (p. 200).

**Notifications** have two channels, "Email" and "Web", and you can choose either, neither or both (p. 201). The
web channel is a filtered list with click-to-acknowledge and mute; "Many GitHub power users will simply turn off
email notifications entirely and manage all of their notifications through this screen" (p. 202). Email carries
metadata headers specifically so you can filter on them (p. 202).

**Special files.** `README` is rendered on the project landing page, and PG lists what teams put in it: what the
project is for, how to install it, an example, the licence, and how to contribute (p. 203). `CONTRIBUTING` is the
one that changes other people's behaviour at the right moment: "If you have a file named `CONTRIBUTING` with any
file extension, GitHub will show [it] when anyone starts opening a Pull Request" (p. 203). That is the cheapest
process improvement available to a maintainer: write the rules once, deliver them at the moment of use.

**Default branch and transfer.** The default branch determines "which branch is checked out by default when
someone clones the repository" (p. 204) — set it before you rename anything. Transferring ownership moves "all its
watchers and stars", and "it also sets up a redirect from your URL to the new place. It will also redirect clones
and fetches from Git, not just web requests" (p. 204). That redirect is the reason a transfer is a legitimate
answer to "the project outgrew my account" rather than a breaking change.

## 8. Organisations

> In addition to single-user accounts, GitHub has what are called Organizations. Like personal accounts,
> Organizational accounts have a namespace where all their projects exist ... These accounts represent a group of
> people with shared ownership of projects, and there are many tools to manage subgroups of those people. (p. 205)

**Teams** are the permission unit, and PG's example is exactly why you want them:

> say your company has three repositories: `frontend`, `backend`, and `deployscripts`. You'd want your
> HTML/CSS/JavaScript developers to have access to `frontend` and maybe `backend`, and your Operations people to
> have access to `backend` and `deployscripts`. Teams make this easy, without having to manage the collaborators
> for every individual repository. (p. 206)

> Each team can have read only, read/write or administrative access to the repositories. (p. 206)

Teams are also mention targets: "team @mentions (such as `@acmecorp/frontend`) work much the same as they do with
individual users, except that all members of the team are then subscribed to the thread" (p. 207). And PG makes a
point that survives in practice: teams are not only access control — "Special-interest teams like `ux`, `css`, or
`refactoring` are useful for certain kinds of questions, and others like `legal` and `colorblind` for an entirely
different kind" (p. 207).

**The audit log** is the organisation's reflog:

> Organizations also give owners access to all the information about what went on under the organization. You can
> go to the 'Audit Log' tab and see what events have happened at an organization level, who did them and where in
> the world they were done. (p. 207)

## 9. Automating the platform

Two mechanisms, pointed in opposite directions.

**Webhooks** push events *to you*: "Services and hooks give you a way to receive push notifications about events
that happen on your repositories" (p. 212). GitHub keeps the payloads it sent, and "you can redeliver any of the
payloads to test your service easily" (p. 212) — which is the difference between a webhook integration you can
debug and one you cannot.

**The API** lets you ask. The unauthenticated tier is enough for reads:

> The most basic thing you can do is a simple GET request on an endpoint that doesn't require authentication. ...
> For example, if we want to know more about a user named "schacon", we can run something like this (p. 213):

```bash
$ curl https://api.github.com/users/schacon
{
  "login": "schacon",
  "id": 70,
  "avatar_url": "https://avatars.githubusercontent.com/u/70",
  ...
}
```

and writes need a token:

> if you want to do an action on the website such as comment on an Issue or Pull Request or if you want to view or
> interact with private content, you'll need to authenticate. (p. 214)

> You can use basic authentication with just your username and password, but generally it's a better idea to use a
> personal access token. (p. 214)

> GitHub will only show you the token once, so be sure to copy it. ... This is nice because you can limit the scope
> of what you want to do and the token is revocable. (p. 214)

The rate limit is the argument that usually settles it:

> Without authenticating, you will be limited to 60 requests per hour. If you authenticate you can make up to
> 5,000 requests per hour. (p. 214)

**Commit statuses** are the API feature that turns a PR into a gate:

> Each commit can have one or more statuses associated with it and there is an API to add and query that status.
> (p. 215)

PG's worked example is a webhook that inspects every pushed commit for `Signed-off-by` and posts
`/repos/<user>/<repo>/statuses/<commit_sha>` with `state`, `description`, `target_url` and `context` (p. 216). The
result is the mechanism you already rely on:

> You can now see a little green check mark next to the commit that has a "Signed-off-by" string in the message and
> a red cross through the one where the author forgot to sign off. You can also see that the Pull Request takes the
> status of the last commit on the branch and warns you if it is a failure. (p. 217)

> This is really useful if you're using this API for test results so you don't accidentally merge something where
> the last commit is failing tests. (p. 217)

That sentence is the CI industry. The green check is a status object attached to a commit SHA (L31's subject and
L34's hook territory), and the pull request is *reading* it — which is why "CI is failing" and "the last commit is
red" are the same claim.

**Libraries.** "several open-source libraries exist that make this API available in a more idiomatic way ... they
handle much of the HTTP for you" (p. 217); PG points at Octokit. Use one unless you enjoy writing header plumbing.

## 10. Limits and failure modes

- **The UI drifts; the primitives do not.** `ls-remote`, refspecs, `pull`/`push` defaults, tokens and webhooks are
  worth learning; button positions are not (p. 166).
- **Account password ≠ HTTPS credential** on GitHub and Bitbucket (LG p. 174). A 403 that says "password
  authentication is not supported" is this, not a typo.
- **Email is identity.** Commits from an address not on your account are unattributed forever (p. 170); fix
  `user.email` before the commit, not after.
- **Forks do not auto-update** (p. 190). The "5 commits behind" banner is the only notification you get.
- **`remote.pushDefault` + upstream-tracking changes what bare `git pull` and `git push` mean** in that repository.
  Convenient for you, dangerous for scripts.
- **Force-pushing a PR branch is a shared-history rewrite** (p. 182); publish a new branch instead (L17).
- **PR refs are read-only and pruned.** `origin/pr/*` refs disappear when the PR is deleted or the refspec is
  removed; do not build a workflow that assumes they persist.
- **The merge button can never fast-forward** (p. 195), so hosted history is permanently merge-commit shaped.
- **A webhook needs a reachable endpoint and a secret.** Redelivery helps you debug, not authenticate.
- **Tokens are bearer credentials**: 5,000 requests per hour with whatever scopes you granted, and revocable only
  if you remember which one it was (p. 214).
- **An organisation is not a backup or an audit trail by itself**; the audit log records events, not repository
  contents (p. 207).

## 11. Check yourself

1. How does GitHub connect a commit to an account, and what breaks if the address is wrong?
2. What credential does GitHub want for HTTPS, and what do GitLab and Bitbucket want?
3. What is a fork, in GitHub's sense, and what historical meaning is PG distinguishing it from?
4. Recite the eight steps of the GitHub flow. Which one is the fork-specific step?
5. What does `curl <pr>.patch | git am` do, and which earlier lesson built both halves?
6. Why do `git ls-remote` and `git clone` disagree about which refs exist?
7. Write the refspec that makes every `refs/pull/*/head` appear as `origin/pr/*`.
8. What is `refs/pull/N/merge` for?
9. Which command fetches from upstream and which pushes to your fork, after PG's four setup commands?
10. What does a `CONTRIBUTING` file change, and when is it shown?
11. Which HTTP response code would you get after exceeding an unauthenticated rate limit, and what is the limit
    before and after authentication?
12. How does a commit status become the green check on a pull request?

### Answers

1. By email address matched against the addresses on the account; an unmatched address leaves the commit
   unattributed (p. 170).
2. A personal access token; GitLab accepts the account password, Bitbucket wants an app password (LG p. 175).
3. A copy of the project in your own namespace that you can push to; distinguished from the historical "competing
   project" sense (p. 171).
4. Fork, topic branch, commits, push to your fork, open PR, discuss and commit more, owner merges or closes, sync
   your fork (p. 172). Step 8 is fork-specific.
5. Downloads a PR as a patch series and applies it with authorship preserved — `format-patch`/`am` from L25, plus
   the URL from p. 194.
6. `ls-remote` lists every advertised ref; clone and fetch only take `refs/heads/*` and tags unless a refspec says
   otherwise (p. 197).
7. `+refs/pull/*/head:refs/remotes/origin/pr/*` (p. 198).
8. The commit that the merge button would produce, so the merge can be tested before it happens (p. 198).
9. `git pull` follows the tracked upstream remote, `git push` follows `remote.pushDefault` (p. 190).
10. It is rendered when someone starts opening a pull request, so your rules arrive at the moment they apply
    (p. 203).
11. 403 with a rate-limit message; 60 requests per hour unauthenticated, 5,000 authenticated (p. 214).
12. A status object is posted to `/repos/<owner>/<repo>/statuses/<sha>`; the PR displays the status of its last
    commit (pp. 216–217).

## 12. Exercises

1. **Identity audit.** Run `git log --format='%ae' | sort -u` in three of your repositories. How many of those
   addresses are on your hosting account? Fix the outliers with `git commit --amend --author` or a rewrite (L18).
2. **Fork refs.** Build a local bare repository with `refs/pull/1/head` and `refs/pull/1/merge`, clone it, and
   prove that `ls-remote` sees both while `git branch -r` sees neither. Then add the refspec and check out `pr/1`.
3. **Mirror discipline.** Set up `upstream` + `remote.pushDefault` as in §6, then make `git pull` and `git push`
   print different remotes in their output. Write down which is which.
4. **Patch a PR.** Serve a `format-patch` file over a local HTTP server and fetch it with `curl ... | git am`.
   Confirm the author survived.
5. **Diffstat review.** Using the PR refs from exercise 2, compare `git log --no-merges main..origin/pr/1` with
   `git diff main...origin/pr/1` and say in one sentence what each tells a reviewer.
6. **Write a CONTRIBUTING.** Draft the five things you would want a stranger to know before opening a PR on your
   project, and check them against PG's README list (p. 203).
7. **Status by hand.** If you have a token, POST a commit status to a scratch repository and watch the check appear.
   If you do not, write the JSON body and the URL you would use, and explain the four required fields (p. 216).

## 13. Connections

- **L02** is `user.name`/`user.email`, which is exactly what email-based attribution depends on.
- **L19/L25** are `format-patch`/`am`, which `curl <pr>.patch | git am` reuses unchanged.
- **L23** is protocols and credentials: this lesson is the hosted instance of that choice.
- **L24** is the integration-manager workflow the GitHub flow implements with a web UI.
- **L26** is the maintainer side: merging, deleting branches, releases.
- **L28** goes deeper on the fetch/pull/push behaviour used throughout §6.
- **L34** is hooks and CI, where commit statuses are produced automatically.
- **L37** is the refspec, including the `+refs/pull/*/head:...` line used in §4.
- **L38** is recovery, which matters because a force-push to a PR branch is a rewrite you may want back.

## 14. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| GitHub is the largest Git host | PG p. 166 | "GitHub is the single largest host for Git repositories" |
| GitHub is not part of Git | PG p. 166 | "while it's not a direct part of the Git open source project" |
| UI screenshots go stale | PG p. 166 | "the UI elements in these screenshots are bound to change over time" |
| Sign-up asks for user name, email, password | PG p. 166 | "choose a user name that isn't already taken, provide an email address and a password" |
| Email verification matters later | PG p. 167 | "Go ahead and do this; it's pretty important (as we'll see later)." |
| Public cloning needs no account | PG p. 167 | "to simply clone public projects, you don't even need to sign up" |
| SSH keys are added in settings | PG p. 168 | "paste the contents of your ~/.ssh/id_rsa.pub" |
| Name keys so they can be revoked | PG p. 168 | "so that if you need to revoke a key later, you can easily tell which one you're looking for" |
| Gravatar is used if present | PG p. 169 | "that avatar will be used by default and you don't need to do this step" |
| Commits map to users by email | PG p. 170 | "The way that GitHub maps your Git commits to your user is by email address" |
| All used addresses should be registered | PG p. 170 | "you need to add all the email addresses you have used" |
| Unverified addresses cannot be primary | PG p. 170 | "The final address is unverified, meaning that you can't make it your primary address" |
| 2FA mitigates a stolen password | PG p. 170 | "to mitigate the risk of your account being compromised if your password is stolen" |
| 2FA asks for two methods | PG p. 170 | "GitHub ask you for two different methods of authentication" |
| 2FA adds a code at login | PG p. 171 | "you will have to provide a code in addition to your password" |
| A fork is your own copy | PG p. 171 | "GitHub will make a copy of the project that is entirely yours" |
| Forking used to mean a schism | PG p. 171 | "the term "fork" has been somewhat negative in context" |
| Forking avoids adding collaborators | PG p. 171 | "projects don't have to worry about adding users as collaborators to give them push access" |
| GitHub is built around pull requests | PG p. 172 | "GitHub is designed around a particular collaboration workflow, centered on Pull Requests" |
| The flow works for teams and strangers | PG p. 172 | "whether you're collaborating with a tightly-knit team in a single shared repository" |
| Step 2 branches from master | PG p. 172 | "Create a topic branch from master." |
| Step 5 opens the pull request | PG p. 172 | "Open a Pull Request on GitHub." |
| Step 8 syncs the fork | PG p. 172 | "Sync the updated master back to your fork." |
| It is the integration-manager workflow | PG p. 172 | "This is basically the Integration Manager workflow covered in Integration-Manager Workflow" |
| PRs also work inside one repository | PG p. 180 | "you can also open a Pull Request between two branches in the same repository" |
| Merging closes the PR | PG p. 180 | "the Pull Request will automatically be closed" |
| PR branches are conversations | PG p. 180 | "Most GitHub projects think about Pull Request branches as iterative conversations" |
| A dirty PR must be fixed by the contributor | PG p. 181 | "you'll want to fix your branch so that it turns green" |
| Two remedies exist | PG p. 181 | "You can either rebase your branch on top of whatever the target branch is" |
| Most people merge the target branch in | PG p. 181 | "Most developers on GitHub will choose to do the latter" |
| The base is added as upstream | PG p. 181 | "you would add the original repository as a new remote, fetch from it" |
| Pushing again updates the PR | PG p. 182 | "the Pull Request will be automatically updated and re-checked to see if it merges cleanly" |
| Conflicts can be handled incrementally | PG p. 182 | "only have to deal with conflicts that have arisen since the last time that you merged" |
| Do not force-push a PR branch | PG p. 182 | "it is highly encouraged to not force push over the branch that the Pull Request is already opened on" |
| A rewrite means a new PR | PG p. 182 | "push the rebased branch to a new branch on GitHub and open a brand new Pull Request" |
| #num references an issue or PR | PG p. 183 | "you can simply put #<num> in any comment or description" |
| Repo-qualified references exist | PG p. 183 | "username/repo#<num> to reference something in another repository" |
| Commits need a full SHA-1 | PG p. 184 | "You have to specify a full 40 character SHA-1" |
| References create trackbacks | PG p. 184 | "GitHub has automatically created a trackback event" |
| Task lists are GitHub markdown | PG p. 185 | "The first really useful GitHub specific Markdown feature" |
| Task lists render as checkboxes | PG p. 185 | "A task list is a list of checkboxes of things you want to get done" |
| Boxes can be clicked | PG p. 185 | "you can simply click the checkboxes to update the comment" |
| Task progress shows in the PR list | PG p. 186 | "you can see how far done it is" |
| Code is fenced with backticks | PG p. 186 | "To add a snippet of code you have to "fence" it in backticks" |
| A language name enables highlighting | PG p. 186 | "GitHub will also try to syntax highlight the snippet" |
| Quoting uses the > character | PG p. 187 | "selectively quote out of the other comment by preceding the lines with the > character" |
| r quotes the selection | PG p. 187 | "hit the r key, it will quote that text in the comment box for you" |
| Emoji use :name: syntax | PG p. 188 | "Emojis take the form of :<name>: anywhere in the comment" |
| Images can be dragged in | PG p. 189 | "GitHub allows you to drag and drop images into text areas to embed them" |
| Forks are told when they are behind | PG p. 189 | "This branch is 5 commits behind progit:master." |
| GitHub never updates your fork | PG p. 190 | "your GitHub repository will never be automatically updated by GitHub" |
| A URL can be pulled without config | PG p. 190 | "you can keep your master branch up-to-date like this" |
| Naming the source remote is easier | PG p. 190 | "You can automate this work with a bit of configuration" |
| Upstream tracking is set on the branch | PG p. 190 | "Set your master branch to fetch from the progit remote." |
| pushDefault chooses the push remote | PG p. 190 | "Define the default push repository to origin." |
| The shorthand is pull and push alone | PG p. 190 | "Once this is done, the workflow becomes much simpler" |
| The shorthand has downsides | PG p. 190 | "This approach can be useful, but it's not without downsides" |
| Creating a repository needs only a name | PG p. 192 | "All you really have to do here is provide a project name" |
| Each project has HTTPS and SSH URLs | PG p. 192 | "Every project on GitHub is accessible over HTTPS" |
| Access control depends on credentials | PG p. 192 | "they are access-controlled based on the credentials of the user connecting to them" |
| HTTPS is better for public sharing | PG p. 192 | "It is often preferable to share the HTTPS based URL for a public project" |
| Collaborators are added by username | PG p. 193 | "just type a username into the box, and click "Add collaborator."" |
| Access can be revoked | PG p. 193 | "If you need to revoke access, just click the "X"" |
| PR notifications carry a diffstat | PG p. 194 | "It will give you a small diffstat" |
| Notifications include CLI URLs | PG p. 194 | "It also gives you a few URLs that you can use from the command line" |
| git pull url branch avoids a remote | PG p. 194 | "this is a simple way to merge in a remote branch without having to add a remote" |
| .diff and .patch URLs exist | PG p. 194 | "provide unified diff and patch versions of the Pull Request" |
| curl piped to am applies a PR | PG p. 194 | "curl https://github.com/tonychacon/fade/pull/1.patch | git am" |
| Comments can target lines or commits | PG p. 195 | "You can comment on specific lines of code, comment on whole commits" |
| Email replies join the thread | PG p. 195 | "Responses to emails are included in the thread" |
| The merge button never fast-forwards | PG p. 195 | "creating a merge commit even if a fast-forward merge was possible" |
| PR branches are advertised refs | PG p. 196 | "GitHub actually advertises the Pull Request branches for a repository as sort of pseudo-branches" |
| ls-remote lists server references | PG p. 196 | "it's useful to show us what references are present on the server" |
| PR refs live outside refs/heads | PG p. 197 | "since they're not under refs/heads/ you don't get them normally" |
| Each PR has a head ref | PG p. 197 | "the one that ends in /head points to exactly the same commit as the last commit in the Pull Request branch" |
| A single ref can be fetched directly | PG p. 197 | "git fetch origin refs/pull/958/head" |
| The refspec maps them locally | PG p. 198 | "refs/remotes/origin/pr/123" |
| Fetched PR refs act like tracking branches | PG p. 198 | "they're read-only, and they update when you do a fetch" |
| pr/N can be checked out | PG p. 198 | "git checkout pr/2" |
| A merge ref also exists | PG p. 198 | "There's also a refs/pull/#/merge ref on the GitHub side" |
| PRs can target PRs | PG p. 198 | "you can even target another Pull Request" |
| Mentions autocomplete | PG p. 199 | "In any comment you can start typing a @ character and it will begin to autocomplete" |
| Mentions notify | PG p. 199 | "Once you post a comment with a user mention, that user will be notified" |
| Mentions subscribe | PG p. 200 | "they will be "subscribed" to it" |
| Comments and watching also subscribe | PG p. 200 | "You will also be subscribed to something if you opened it" |
| Notifications can be muted | PG p. 202 | "There is also a mute button next to each checkmark" |
| Email and web channels are separate | PG p. 201 | "The two choices are to get notifications over "Email" and over "Web"" |
| Power users live in the web inbox | PG p. 202 | "Many GitHub power users will simply turn off email notifications entirely" |
| Email carries filterable headers | PG p. 202 | "a fair amount of metadata embedded in the headers of the emails" |
| README is rendered on the landing page | PG p. 203 | "If GitHub sees a README file in your source, it will render it on the landing page" |
| README covers setup and contribution | PG p. 203 | "How to configure and install it" |
| CONTRIBUTING shows when a PR is opened | PG p. 203 | "GitHub will show Opening a Pull Request when a CONTRIBUTING file exists" |
| The default branch is what clones get | PG p. 204 | "which branch is checked out by default when someone clones the repository" |
| Transfer moves stars and watchers | PG p. 204 | "this move the repository along with all its watchers and stars" |
| Transfer redirects Git too | PG p. 204 | "also redirect clones and fetches from Git, not just web requests" |
| Organisations share ownership | PG p. 205 | "These accounts represent a group of people with shared ownership of projects" |
| Teams simplify repo permissions | PG p. 206 | "Teams make this easy, without having to manage the collaborators for every individual repository" |
| Teams have three access levels | PG p. 206 | "read only, read/write or administrative access" |
| Team mentions subscribe everyone | PG p. 207 | "all members of the team are then subscribed to the thread" |
| Teams need not be about access | PG p. 207 | "Special-interest teams like ux, css, or refactoring are useful for certain kinds of questions" |
| The audit log records events | PG p. 207 | "see what events have happened at an organization level, who did them and where in the world they were done" |
| Webhooks are inbound events | PG p. 212 | "Services and hooks give you a way to receive push notifications about events" |
| Payloads can be redelivered | PG p. 212 | "you can redeliver any of the payloads to test your service easily" |
| An unauthenticated GET reads public data | PG p. 213 | "a simple GET request on an endpoint that doesn't require authentication" |
| The users endpoint is the example | PG p. 213 | "curl https://api.github.com/users/schacon" |
| Writes need authentication | PG p. 214 | "if you want to view or interact with private content, you'll need to authenticate" |
| Tokens beat passwords | PG p. 214 | "generally it's a better idea to use a personal access token" |
| A token is shown once | PG p. 214 | "GitHub will only show you the token once" |
| Tokens are scoped and revocable | PG p. 214 | "you can limit the scope of what you want to do and the token is revocable" |
| Auth raises the rate limit | PG p. 214 | "Without authenticating, you will be limited to 60 requests per hour" |
| The authenticated limit is 5000 | PG p. 214 | "you can make up to 5,000 requests per hour" |
| Commits can carry statuses | PG p. 215 | "Each commit can have one or more statuses associated with it" |
| The status endpoint is per commit | PG p. 216 | "status_url = \"https://api.github.com/repos/#{repo_name}/statuses/#{sha}\"" |
| A status has state and context | PG p. 216 | "\"context\" => \"validate/signoff\"" |
| Statuses render as checks | PG p. 217 | "a little green check mark next to the commit" |
| A PR shows its last commit's status | PG p. 217 | "the Pull Request takes the status of the last commit on the branch" |
| Statuses gate merges | PG p. 217 | "so you don't accidentally merge something where the last commit is failing tests" |
| Client libraries exist | PG p. 217 | "several open-source libraries exist that make this API available in a more idiomatic way" |
| Libraries handle the HTTP | PG p. 217 | "they handle much of the HTTP for you" |
| Hosting services are companies | LG p. 171 | "hosting services are companies that provide hosting for projects using Git" |
| Three main services are covered | LG p. 171 | "I will provide information about the three main Git hosting services: GitHub, GitLab, and Bitbucket" |
| Remotes are reached over SSH or HTTPS | LG p. 171 | "you must connect and authenticate using either SSH or" |
| Authentication must be prepared first | LG p. 172 | "you will have to have prepared authentication details for the protocol you want to use beforehand" |
| Login to the site is one form of auth | LG p. 173 | "By logging in to the hosting service via its website and making changes there directly." |
| Only one protocol is needed | LG p. 173 | "You need to set up only one of these" |
| HTTP URLs come in pairs per protocol | LG p. 174 | "an HTTPS URL and an SSH URL" |
| HTTPS is the simpler setup | LG p. 174 | "the process is slightly simpler" |
| Account passwords no longer work on GitHub | LG p. 174 | "GitHub and Bitbucket no longer allow this" |
| GitHub uses a personal access token | LG p. 174 | "In GitHub, the authentication credential is called a personal access token" |
| Bitbucket uses an app password | LG p. 174 | "In Bitbucket, it's called an app password" |
| GitLab still accepts the password | LG p. 174 | "With GitLab, you can still simply use your account password to authenticate" |
| The credential table exists | LG p. 175 | "GitHub Email address or username Personal access token" |
