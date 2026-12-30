# Credentials, hosting and self-hosted options

Two questions get tangled in this lesson and they are separate. **Where does the repository live** — GitWeb on a
server, GitLab, or somebody else's cloud — and **how does Git prove who you are** each time it talks to that server.
The first is deployment; the second is the credential system, which is the same whether your remote is
`git@gitserver:project.git` or `https://server/namespace/project.git`.

## Part one: serving a repository

### 1. The floor is a CGI script

The chapter that sets up a server ends where this lesson starts:

> with a CGI called `git-http-backend` that when invoked will do all the negotiation to send and receive data over
> HTTP. It does not implement any authentication itself, but that can easily be controlled at the layer of the web server
> that invokes it. You can do this with nearly any CGI-capable web server, so go with the one that you know best.
> (p. 119)

That one sentence is the architecture of every Git host: **Git speaks the protocol, the web server does the
authorisation**. Everything GitLab, Gitea and GitHub add on top is users, permissions, a database of repositories and a
web UI around the same two operations.

Reproduced, because it makes the claim concrete — a 40-line Python wrapper that authenticates and then execs
`git http-backend`:

```bash
$ GIT_TERMINAL_PROMPT=0 git ls-remote http://127.0.0.1:8081/project.git
fatal: could not read Username for 'http://127.0.0.1:8081': terminal prompts disabled

$ GIT_TERMINAL_PROMPT=0 git ls-remote http://alice:wrong@127.0.0.1:8081/project.git
fatal: unable to access 'http://127.0.0.1:8081/project.git/': The requested URL returned error: 403

$ git -c credential.helper='!f() { echo "username=alice"; echo "password=s3cre7"; }; f' \
      ls-remote http://127.0.0.1:8081/project.git
1d1686df7cb1e20f71266bd0ab7c2f7d59d04d44	refs/heads/master
```

401 without credentials, 403 with the wrong ones, and a working fetch when a credential helper supplies the right pair.
The same channel carries pushes once `http.receivepack` is enabled on the server:

```bash
$ git -c credential.helper='!f() { echo "username=alice"; echo "password=s3cre7"; }; f' \
      clone http://127.0.0.1:8081/project.git httpclone
Cloning into 'httpclone'...
$ git -c credential.helper='!f() { echo "username=alice"; echo "password=s3cre7"; }; f' \
      push origin master
To http://127.0.0.1:8081/project.git
   1d1686d..7116c9b  master -> master
```

Nothing in Git knew the password. Git asked a helper, the helper answered, and the *server* decided whether the answer
was good — which is why credential security is mostly a question of what you trust to store the secret.

The server's own log for that clone and push is the clearest picture of the protocol's shape:

```
"GET /project.git/info/refs?service=git-upload-pack HTTP/1.1" 401 24
"GET /project.git/info/refs?service=git-upload-pack HTTP/1.1" 200 147
"POST /project.git/git-upload-pack HTTP/1.1" 200 264
"GET /project.git/info/refs?service=git-receive-pack HTTP/1.1" 401 24
"GET /project.git/info/refs?service=git-receive-pack HTTP/1.1" 200 218
"POST /project.git/git-receive-pack HTTP/1.1" 200 52
```

Every operation starts with a 401 (Git probing without credentials), retries with the credential from the helper, then
speaks the actual service — `git-upload-pack` for fetch and `git-receive-pack` for push (L37 covers those two
programs). The 401-then-200 pattern is why an unauthenticated `git clone` "just works" after a password prompt: the
prompt is the second attempt, not a separate step.

### 2. GitWeb: the built-in browser

> Now that you have basic read/write and read-only access to your project, you may want to set up a simple web-based
> visualizer. Git comes with a CGI script called GitWeb that is sometimes used for this. (p. 119)

For a quick look there is a throwaway mode:

> If you want to check out what GitWeb would look like for your project, Git comes with a command to fire up a
> temporary instance if you have a lightweight web server on your system like lighttpd or webrick … you may be able to
> get it to run by typing `git instaweb` in your project directory. (p. 119)

```bash
$ git instaweb --httpd=webrick
$ git instaweb --httpd=webrick --stop
```

> That starts up an HTTPD server on port 1234 and then automatically starts a web browser that opens on that page. (p. 120)

> When you're done and want to shut down the server, you can run the same command with the `--stop` option (p. 120)

Honest note: neither handler exists in the environment these transcripts come from, and the failures are informative
about the dependency:

```bash
$ git instaweb --httpd=lighttpd --start
lighttpd not found. Install lighttpd or use --httpd to specify another httpd daemon.
$ git instaweb --httpd=webrick --start
/usr/bin/env: 'ruby': No such file or directory
Could not execute http daemon webrick.
```

GitWeb itself is Perl plus a CGI handler; `git instaweb` is only a launcher. For a permanent installation PG walks
through building the CGI from the Git source and pointing it at your repositories:

> Notice that you have to tell the command where to find your Git repositories with the `GITWEB_PROJECTROOT` variable. (p. 120)

```bash
$ git clone https://git.kernel.org/pub/scm/git/git.git
$ cd git/
$ make GITWEB_PROJECTROOT="/srv/git" prefix=/usr gitweb
$ sudo cp -Rf gitweb /var/www/
```

then an Apache `VirtualHost` with `Options +ExecCGI` — presented here as instructions rather than as transcripts, since
installing an Apache and a Perl CGI stack is a deployment exercise, not a Git one. The conceptual takeaway: GitWeb is
**read-only** and has no notion of accounts, so private repositories need the web server's own authentication in front
of it. That is exactly what §1 was about.

### 3. GitLab: when the CGI is not enough

> GitWeb is pretty simplistic though. If you're looking for a modern, fully featured Git server, there are several open
> source solutions out there that you can install instead. As GitLab is one of the popular ones, we'll cover installing
> and using it as an example. (p. 121)

> GitLab is a database-backed web application, so its installation is more involved than some other Git servers. (p. 121)

> GitLab strongly recommends installing GitLab on your server via the official Omnibus GitLab package. (p. 121)

The alternatives PG lists are worth knowing because they map onto your constraints: Helm chart for Kubernetes, Docker
images, from source, or a cloud provider's managed offering (p. 121). **None of this is installable in the sandbox this
course is built in**, so the rest of this section is PG's text plus what an administrator sees, not a reproduction.

Administration is web-based, and the first login is the interesting part:

> Omnibus GitLab automatically generates a password for and stores it to `/etc/gitlab/initial_root_password` for at least
> 24 hours. (p. 121)

Users can be removed in two very different ways, and choosing the wrong one is unrecoverable:

> "Blocking" a user prevents them from logging into the GitLab instance, but all of the data under that user's namespace
> will be preserved, and commits signed with that user's email address will still link back to their profile. (p. 122)

> "Destroying" a user, on the other hand, completely removes them from the database and filesystem. All projects and data
> in their namespace is removed, and any groups they own will also be removed. (p. 122)

The safe default is block. Destruction exists for GDPR-style deletion requests, not for someone leaving the team.

> A GitLab group is a collection of projects, along with data about how users can access those projects. (p. 122)

> Each group is associated with a number of users, each of which has a level of permissions for the group's projects and
> the group itself. These range from "Guest" (issues and chat only) to "Owner" (full control of the group, its members,
> and its projects). (p. 123)

> A GitLab project roughly corresponds to a single Git repository. Every project belongs to a single namespace, either a
> user or a group. (p. 123)

> Every project has a visibility level, which controls who has read access to that project's pages and repository. If a
> project is Private, the project's owner must explicitly grant access to specific users. An Internal project is visible
> to any logged-in user, and a Public project is visible to anyone. Note that this controls both `git fetch` access as
> well as access to the web UI for that project. (p. 123)

That last sentence is the one administrators get wrong: visibility is not a UI setting, it is a *clone* setting. A
Public project is a public repository, git protocol included.

Hooks in GitLab are a different animal from L34's:

> GitLab includes support for hooks, both at a project or system level. For either of these, the GitLab server will
> perform an HTTP POST with some descriptive JSON whenever relevant events occur. (p. 123)

So a `post-receive` shell script becomes a webhook receiver — same purpose (notify, integrate), different transport, and
the same inability to reject a push.

Connecting a local repository:

> Each project is accessible over HTTPS or SSH, either of which can be used to configure a Git remote. The URLs are
> visible at the top of the project's home page. (p. 124)

```bash
$ git remote add gitlab https://server/namespace/project.git
$ git clone https://server/namespace/project.git
```

> The simplest way of working together on a GitLab project is by giving each user direct push access to the Git repository.
> You can add a user to a project by going to the "Members" section of that project's settings, and associating the new
> user with an access level … By giving a user an access level of "Developer" or above, that user can push commits and
> branches directly to the repository. (p. 124)

> Another, more decoupled way of collaboration is by using merge requests. This feature enables any user that can see a
> project to contribute to it in a controlled way. (p. 124)

Merge requests are GitHub's pull requests (L21, L25, L27) with a different name and the same lifecycle: branch, push,
open, review, merge. That convergent design is worth noticing — every host reinvented the same four steps because the
protocol only carries refs, not permission to change them.

## Part two: credentials

### 4. Why this exists

> If you use the SSH transport for connecting to remotes, it's possible for you to have a key without a passphrase, which
> allows you to securely transfer data without typing in your username and password. However, this isn't possible with the
> HTTP protocols — every connection needs a username and password. This gets even harder for systems with two-factor
> authentication, where the token you use for a password is randomly generated and unpronounceable. (p. 330)

Two transports, two authentication models. SSH authenticates with a key held by your agent (L27 covers the keys
themselves); HTTP authenticates every request, which is why the credential machinery exists at all.

### 5. The five options, in order of what they store

> The default is not to cache at all. Every connection will prompt you for your username and password. (p. 330)

> The "cache" mode keeps credentials in memory for a certain period of time. None of the passwords are ever stored on
> disk, and they are purged from the cache after 15 minutes. (p. 330)

> The "store" mode saves the credentials to a plain-text file on disk, and they never expire … The downside of this
> approach is that your passwords are stored in cleartext in a plain file in your home directory. (p. 330)

> If you're using macOS, Git comes with an "osxkeychain" mode, which caches credentials in the secure keychain that's
> attached to your system account. (p. 330)

> If you're using Windows, you can enable the Git Credential Manager feature when installing Git for Windows … It can also
> serve credentials to WSL1 or WSL2. (p. 330)

> You can choose one of these methods by setting a Git configuration value: `git config --global credential.helper cache`
> (p. 330)

The choice is a straight trade between convenience and blast radius: `cache` (memory, 15 minutes, gone on reboot),
`store` (cleartext in `$HOME`, forever), keychain/Credential Manager (encrypted at rest, protected by your login). If you
use `store`, the file is a plaintext password list — back it up and you have backed up your accounts.

Options:

> The "store" helper can take a `--file <path>` argument, which customizes where the plain-text file is saved (the default
> is `~/.git-credentials`). The "cache" helper accepts the `--timeout <seconds>` option, which changes the amount of time
> its daemon is kept running (the default is "900", or 15 minutes). (pp. 330–331)

```bash
$ git config --global credential.helper 'store --file ~/.my-credentials'
```

### 6. More than one helper

> Git even allows you to configure several helpers. When looking for credentials for a particular host, Git will query them
> in order, and stop after the first answer is provided. When saving credentials, Git will send the username and password
> to all of the helpers in the list, and they can choose what to do with them. (p. 331)

PG's example is a credentials file on a thumb drive plus the memory cache as a fallback:

```ini
[credential]
	helper = store --file /mnt/thumbdrive/.git-credentials
	helper = cache --timeout 30000
```

Reproduced with two helpers configured in that order, and the store half observed doing its job:

```bash
$ git config --global --add credential.helper 'store --file /tmp/vc/cred/thumb-creds'
$ git config --global --add credential.helper 'cache --timeout 30000'
$ git config --get-all credential.helper
store --file /tmp/vc/cred/thumb-creds
cache --timeout 30000
$ printf 'protocol=https\nhost=mygithost\nusername=bob\npassword=s3cre7\n\n' | git credential approve
$ cat /tmp/vc/cred/thumb-creds
https://bob:s3cre7@mygithost
```

Note the asymmetry PG describes: a *lookup* stops at the first helper that answers, but a *save* goes to every helper.
That is why the file got written even though nothing was looking for it.

### 7. Under the hood: `git credential`

> Git's root command for the credential-helper system is `git credential`, which takes a command as an argument, and then
> more input through stdin. (p. 331)

The protocol is four lines of key=value and a blank line, in both directions:

```bash
$ printf 'protocol=https\nhost=mygithost\n\n' | git credential fill
protocol=https
host=mygithost
username=bob
password=s3cre7
```

> Git-credential is then waiting for input on stdin. We provide it with the things we know: the protocol and hostname.
> (p. 332)

> A blank line indicates that the input is complete, and the credential system should answer with what it knows. (p. 332)

> If credentials are not found, Git asks the user for the username and password, and provides them back to the invoking
> stdout (here they're attached to the same console). (p. 332)

That fallback, in a shell with no terminal:

```bash
$ printf 'protocol=https\nhost=otherhost\n\n' | git credential fill
fatal: could not read Username for 'https://otherhost': terminal prompts disabled
```

Exit 128. In an interactive terminal you would get PG's `Username for 'https://unknownhost':` prompt instead — this
error is the same code path with nowhere to prompt, and it is what a cron job or a CI pipeline sees.

The other two commands are the write side:

```bash
$ printf 'protocol=https\nhost=mygithost\nusername=bob\npassword=s3cre7\n\n' | git credential approve
$ cat /tmp/vc/cred/store-creds
https://bob:s3cre7@mygithost
$ printf 'protocol=https\nhost=mygithost\nusername=bob\npassword=s3cre7\n\n' | git credential reject
$ cat /tmp/vc/cred/store-creds
$
```

`approve` stores, `reject` erases — the two things Git calls after a successful or failed authentication. The file
format is exactly what PG shows:

> It's just a series of lines, each of which contains a credential-decorated URL. (p. 333)

### 8. How Git finds the helper

> The credential system is actually invoking a program that's separate from Git itself; which one and how depends on the
> `credential.helper` configuration value. (p. 332)

| Configuration value | Behaviour |
| --- | --- |
| `foo` | Runs `git-credential-foo` |
| `foo -a --opt=bcd` | Runs `git-credential-foo -a --opt=bcd` |
| `/absolute/path/foo -xyz` | Runs `/absolute/path/foo -xyz` |
| `!f() { echo "password=s3cre7"; }; f` | Code after `!` evaluated in shell |

The inline form is genuinely useful for tests, and it works:

```bash
$ git -c credential.helper='!f() { echo "username=inline"; echo "password=s3cre7"; }; f' credential fill
protocol=https
host=inlinehost
username=inline
password=s3cre7
```

> So the helpers described above are actually named `git-credential-cache`, `git-credential-store`, and so on, and we can
> configure them to take command-line arguments. The general form for this is "`git-credential-foo [args] <action>`."
> (p. 332)

The helpers get a slightly different vocabulary from `git credential` itself:

> `get` is a request for a username/password pair. `store` is a request to save a set of credentials in this helper's
> memory. `erase` purge the credentials for the given properties from this helper's memory. (p. 332)

> For the `store` and `erase` actions, no response is required (Git ignores it anyway). For the `get` action, however, Git
> is very interested in what the helper has to say. (p. 332)

Verified against the store and cache helpers directly:

```bash
$ printf 'protocol=https\nhost=mygithost\n\n' | git credential-cache get
username=bob
password=s3cre7
$ printf 'protocol=https\nhost=mygithost\n\n' | git credential-cache erase
$ printf 'protocol=https\nhost=mygithost\n\n' | git credential-cache get
$                                  # no output: nothing cached any more
```

While the cache had an entry, a `git-credential-cache--daemon` process was running — memory, as advertised, with a
process owning it.

### 9. Writing your own

> Given that `git-credential-store` and friends are separate programs from Git, it's not much of a leap to realize that
> any program can be a Git credential helper. (p. 333)

PG's motivating case is credentials shared by a whole team, kept in a shared directory that changes often, so copying them
into your own store is wrong. The requirements are his list:

> The only action we need to pay attention to is `get`; `store` and `erase` are write operations, so we'll just exit
> cleanly when they're received. (p. 333)

> The file format of the shared-credential file is the same as that used by `git-credential-store`. (p. 333)

> The location of that file is fairly standard, but we should allow the user to pass a custom path just in case. (p. 333)

PG writes it in Ruby (`git-credential-read-only`); here is the same program in Python, because Ruby is not installed in
this environment:

```python
#!/usr/bin/env python3
import sys, re

path = "/tmp/vc/cred/shared"
for arg in sys.argv[1:]:
    if arg.startswith("--file="):
        path = arg.split("=", 1)[1]
if len(sys.argv) < 2 or sys.argv[-1].lower() != "get":
    sys.exit(0)                      # store and erase are not our business

known = {}
for line in sys.stdin:
    if line.strip() == "":
        break
    key, _, value = line.strip().partition("=")
    known[key] = value

for line in open(path):
    m = re.match(r"^(.*?)://(.*?):(.*?)@(.*)$", line.strip())
    if not m:
        continue
    prot, user, password, host = m.groups()
    if prot == known.get("protocol") and host == known.get("host"):
        print(f"protocol={prot}\nhost={host}\nusername={user}\npassword={password}")
        sys.exit(0)
```

Saved as `git-credential-read-only`, executable, on `PATH`:

```bash
$ printf 'protocol=https\nhost=mygithost\n\n' | git-credential-read-only --file=/tmp/vc/cred/shared get
protocol=https
host=mygithost
username=bob
password=s3cre7
```

> Since its name starts with "git-", we can use the simple syntax for the configuration value (p. 334)

```bash
$ PATH=/tmp/vc/cred/bin:$PATH \
  git -c credential.helper='read-only --file=/tmp/vc/cred/shared' credential fill
protocol=https
host=mygithost
username=bob
password=s3cre7
```

The naming convention **is** the configuration syntax: `git-credential-read-only` on `PATH` becomes
`credential.helper = read-only`. That is the whole plugin system — no registry, no API, just a filename.

## 10. Limits and failure modes

- **`store` is plaintext and permanent** (p. 330). Treat `~/.git-credentials` as a password file.
- **`cache` is memory only, purged after 15 minutes** by default (pp. 330–331); a long CI job may need `--timeout`.
- **2FA tokens are passwords that expire** (p. 330) — fine for `cache`, painful for `store`, and a reason to prefer
  host-issued tokens with narrow scopes over account passwords.
- **Lookups stop at the first answer, saves go to every helper** (p. 331); order your helpers deliberately.
- **No helper means a prompt**, which is a fatal error wherever there is no terminal (`terminal prompts disabled`).
- **Credentials are matched at host granularity by default**; `credential.useHttpPath` narrows it per repository path, at
  the cost of storing more entries.
- **SSH keys with passphrases belong in an agent**, not in the credential system; the two mechanisms do not overlap.
- **`git http-backend` does no authentication at all** (p. 119) — if you serve repositories and forget the web server's
  auth, you have published them.
- **GitLab visibility controls clone access, not just the UI** (p. 123); "Internal" is every logged-in account.
- **Destroying a user deletes their projects and groups** (p. 122). Block instead unless you are answering a legal request.
- **GitWeb and GitLab are not available here**; the transcripts above that could be run locally (HTTP backend, credential
  helpers, custom helper) are, and the rest are PG's text clearly marked as such.

## 11. Check yourself

1. Which component authenticates HTTP access to a Git repository, and what does `git-http-backend` do about it?
2. What two commands start and stop a temporary GitWeb, and on which port does it listen?
3. What is the difference between blocking and destroying a GitLab user?
4. In GitLab, which visibility level is visible to every logged-in user, and what does it control besides the UI?
5. Why does the credential system exist for HTTP but not for SSH?
6. What do `cache`, `store` and `osxkeychain` each do with your password, and which one is dangerous in a backup?
7. What are the defaults for `store --file` and `cache --timeout`?
8. With two helpers configured, what happens on a lookup, and what happens on a save?
9. What four lines make up a `git credential fill` exchange, and what ends the input?
10. What is the difference between `git credential fill` and `git credential-store get`?
11. How does Git know that `credential.helper = read-only` means `git-credential-read-only`?
12. Which actions must a helper implement, and which may it ignore?

### Answers

1. The web server in front of it; `git-http-backend` implements no authentication itself (p. 119).
2. `git instaweb` and `git instaweb --stop`; port 1234 (pp. 119–120).
3. Blocking preserves the user's data and commit links; destroying removes projects, data and owned groups permanently
   (p. 122).
4. Internal; it controls `git fetch` access as well as web UI access (p. 123).
5. SSH authenticates with a key held locally; HTTP needs a username and password on every connection (p. 330).
6. `cache` keeps them in memory for 15 minutes, `store` writes cleartext to `~/.git-credentials` forever, `osxkeychain`
   puts them in the encrypted system keychain; `store` is the one that leaks through a backup (p. 330).
7. `~/.git-credentials` and 900 seconds (pp. 330–331).
8. A lookup queries in order and stops at the first answer; a save is sent to all helpers (p. 331).
9. `protocol=`, `host=`, then the answer's `username=`/`password=`; a blank line ends the input (pp. 331–332).
10. `git credential fill` is Git's own front end that consults configured helpers and may prompt; `git credential-store
    get` talks to the store helper directly (pp. 332–333).
11. By convention: the value names a program called `git-credential-<value>` on `PATH` (p. 332).
12. `get` must be answered; `store` and `erase` may be ignored by exiting cleanly (pp. 332–333).

## 12. Exercises

1. **Protocol by hand.** Run `git credential fill` twice, once for a host a helper knows and once for an unknown host, and
   write down what differs on stdout and on stderr.
2. **Store and inspect.** Configure `store --file ./creds`, approve a credential, `cat` the file, then `reject` it and
   prove the line is gone.
3. **Two helpers.** Configure a file helper and the cache, save once, and explain why the file exists even though the
   lookup never reached it.
4. **Timeout.** Configure `cache --timeout 5`, store a credential, and show that it is gone after ten seconds.
5. **Custom helper.** Write `git-credential-read-only` in your language of choice, put it on `PATH`, and use the short
   config form. Then break it deliberately: make it print nothing and confirm Git falls back to prompting.
6. **Serve read-only.** Put a bare repository behind any web server with basic auth, and demonstrate the three responses:
   no credentials, wrong credentials, and a helper-supplied pair.
7. **Publish and protect.** Enable `http.receivepack` on that server and push through it, then disable the web server's
   auth and show why that is a data breach (on a throwaway repository).
8. **Policy comparison.** Take one rule from L34's hook (no pushes without a ticket reference) and describe how you would
   express it on a hosted platform — which feature replaces the hook, and what you lose.

## 13. Connections

- **L21/L25** are the review and pull-request workflow that merge requests reimplement.
- **L27** is GitHub's fork-and-remote model and the SSH keys that make credential helpers unnecessary.
- **L32** is `protocol.file.allow`, another transport-level switch.
- **L34** is server-side hooks, which GitLab replaces with webhooks.
- **L37** is the transfer protocols underneath smart HTTP.
- **L38** is environment variables, including `GIT_TERMINAL_PROMPT` and per-command credential settings.

## 14. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| git-http-backend performs the HTTP negotiation | PG p. 119 | "with a CGI called git-http-backend that when invoked will do all the negotiation" |
| It implements no authentication | PG p. 119 | "It does not implement any authentication itself" |
| The web server controls authentication | PG p. 119 | "that can easily be controlled at the layer of the web server that invokes it" |
| GitWeb is a CGI visualiser | PG p. 119 | "Git comes with a CGI script called GitWeb" |
| instaweb needs a lightweight server | PG p. 119 | "if you have a lightweight web server on your system like lighttpd or webrick" |
| The handler can be chosen | PG p. 119 | "To start instaweb with a non-lighttpd handler, you can run it with the --httpd option" |
| instaweb listens on 1234 | PG p. 120 | "starts up an HTTPD server on port 1234" |
| instaweb can be stopped | PG p. 120 | "you can run the same command with the --stop option" |
| GitWeb needs the repository root | PG p. 120 | "you have to tell the command where to find your Git repositories with the GITWEB_PROJECTROOT variable" |
| GitWeb is simplistic | PG p. 121 | "GitWeb is pretty simplistic though" |
| GitLab is a database-backed application | PG p. 121 | "GitLab is a database-backed web application" |
| Omnibus is the recommended install | PG p. 121 | "GitLab strongly recommends installing GitLab on your server via the official Omnibus GitLab package" |
| Installation has several alternatives | PG p. 121 | "GitLab Helm chart, for use with Kubernetes" |
| The root password is written to a file | PG p. 121 | "/etc/gitlab/initial_root_password" |
| Blocking preserves data | PG p. 122 | "prevents them from logging into the GitLab instance" |
| Blocking keeps commit links | PG p. 122 | "commits signed with that user's email address will still link back to their profile" |
| Destroying deletes everything | PG p. 122 | "completely removes them from the database and filesystem" |
| Destroying also removes groups | PG p. 122 | "any groups they own will also be removed" |
| Groups collect projects and access | PG p. 122 | "A GitLab group is a collection of projects, along with data about how users can access those projects" |
| Permissions run from Guest to Owner | PG p. 123 | "These range from "Guest" (issues and chat only) to "Owner"" |
| A project is roughly a repository | PG p. 123 | "A GitLab project roughly corresponds to a single Git repository" |
| Visibility has three levels | PG p. 123 | "An Internal project is visible to any logged-in user, and a Public project is visible to anyone" |
| Visibility covers fetch access | PG p. 123 | "this controls both git fetch access as well as access to the web UI" |
| Hooks are HTTP POSTs | PG p. 123 | "the GitLab server will perform an HTTP POST with some descriptive JSON" |
| Projects are reachable over HTTPS or SSH | PG p. 124 | "Each project is accessible over HTTPS or SSH, either of which can be used to configure a Git remote" |
| A remote can be added for the project | PG p. 124 | "git remote add gitlab https://server/namespace/project.git" |
| Direct push needs Developer access | PG p. 124 | "that user can push commits and branches directly to the repository" |
| Merge requests decouple contribution | PG p. 124 | "This feature enables any user that can see a project to contribute to it in a controlled way" |
| SSH keys remove the password prompt | PG p. 330 | "it's possible for you to have a key without a passphrase" |
| HTTP needs credentials every time | PG p. 330 | "every connection needs a username and password" |
| 2FA tokens are unpronounceable | PG p. 330 | "the token you use for a password is randomly generated and unpronounceable" |
| The default is no caching | PG p. 330 | "The default is not to cache at all" |
| cache keeps credentials in memory | PG p. 330 | "keeps credentials in memory for a certain period of time" |
| cache never writes to disk | PG p. 330 | "None of the passwords are ever stored on disk" |
| cache purges after 15 minutes | PG p. 330 | "they are purged from the cache after 15 minutes" |
| store writes a plain-text file | PG p. 330 | "saves the credentials to a plain-text file on disk, and they never expire" |
| store is cleartext in your home | PG p. 330 | "your passwords are stored in cleartext in a plain file in your home directory" |
| osxkeychain uses the system keychain | PG p. 330 | "caches credentials in the secure keychain that's attached to your system account" |
| Windows has Git Credential Manager | PG p. 330 | "you can enable the Git Credential Manager feature when installing Git for Windows" |
| The helper is chosen by config | PG p. 330 | "git config --global credential.helper cache" |
| store accepts --file | PG p. 330 | "The "store" helper can take a --file <path> argument" |
| The default store path is ~/.git-credentials | PG p. 331 | "the default is ~/.git-credentials" |
| cache accepts --timeout | PG p. 331 | "changes the amount of time its daemon is kept running (the default is "900", or 15 minutes)" |
| Several helpers can be configured | PG p. 331 | "Git even allows you to configure several helpers" |
| Lookups stop at the first answer | PG p. 331 | "Git will query them in order, and stop after the first answer is provided" |
| Saves go to all helpers | PG p. 331 | "Git will send the username and password to all of the helpers in the list" |
| git credential is the root command | PG p. 331 | "Git's root command for the credential-helper system is git credential" |
| Input waits on stdin | PG p. 332 | "Git-credential is then waiting for input on stdin" |
| A blank line ends the input | PG p. 332 | "A blank line indicates that the input is complete" |
| A miss falls back to prompting | PG p. 332 | "If credentials are not found, Git asks the user for the username and password" |
| Helpers are separate programs | PG p. 332 | "The credential system is actually invoking a program that's separate from Git itself" |
| A bare name runs git-credential-NAME | PG p. 332 | "So the helpers described above are actually named git-credential-cache, git-credential-store" |
| The bang form runs shell code | PG p. 332 | "Code after ! evaluated in shell" |
| get requests a credential pair | PG p. 332 | "get is a request for a username/password pair" |
| store saves it | PG p. 332 | "store is a request to save a set of credentials in this helper's memory" |
| erase removes it | PG p. 332 | "erase purge the credentials for the given properties from this helper's memory" |
| Write actions need no reply | PG p. 332 | "For the store and erase actions, no response is required" |
| get must answer usefully | PG p. 332 | "Git is very interested in what the helper has to say" |
| The file is a list of credential URLs | PG p. 333 | "It's just a series of lines, each of which contains a credential-decorated URL" |
| Any program can be a helper | PG p. 333 | "it's not much of a leap to realize that any program can be a Git credential helper" |
| Only get needs implementing | PG p. 333 | "The only action we need to pay attention to is get" |
| The shared file reuses the store format | PG p. 333 | "The file format of the shared-credential file is the same as that used by git-credential-store" |
| The path should be overridable | PG p. 333 | "we should allow the user to pass a custom path just in case" |
| The git- prefix enables the short form | PG p. 334 | "Since its name starts with "git-", we can use the simple syntax for the configuration value" |
