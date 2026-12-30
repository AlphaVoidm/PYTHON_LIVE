# Protocols and servers

Up to here every repository was one person's. Collaboration needs a *third* copy that everybody pushes to
and pulls from — and the moment you decide to run one, two questions appear: what does that repository look
like on disk, and how do people reach it?

## 1. Why a shared repository, and why bare

PG's argument for the intermediate copy is worth quoting in full because it is the whole design:

> Although you can technically push changes to and pull changes from individuals' repositories, doing so is
> discouraged because you can fairly easily confuse what they're working on if you're not careful.
> Furthermore, you want your collaborators to be able to access the repository even if your computer is
> offline — having a more reliable common repository is often useful. (p. 105)

And the shape of that copy:

> A remote repository is generally a bare repository — a Git repository that has no working directory.
> Because the repository is only used as a collaboration point, there is no reason to have a snapshot checked
> out on disk; it's just the Git data. (p. 105)

A bare repository is *exactly* the `.git` directory with nothing beside it — there is no working tree to be
"checked out", so nobody is editing files in it, and every branch is free to move. Converting is one command:

```bash
$ git clone --bare my_project my_project.git
Cloning into bare repository 'my_project.git'...
```

PG notes the equivalence: "This is roughly equivalent to something like `cp -Rf my_project/.git my_project.git`"
(p. 110). And the convention is the `.git` suffix, which is why remote paths end in `.git` even though they are
directories.

### Permissions: `--shared`

If several humans push to one directory, the *files inside it* need group write access, not just the directory.
`git init --bare --shared` arranges that:

```bash
$ git init -q --bare plain.git
$ git init -q --bare --shared=group shared.git
$ git -C plain.git config core.sharedRepository ; echo "(unset)"
$ git -C shared.git config core.sharedRepository
1
$ stat -c '%A %n' plain.git/objects shared.git/objects
drwxr-xr-x plain.git/objects
drwxrwsr-x shared.git/objects
```

`core.sharedRepository = 1` means "group", and the second line shows the mechanism: the directory gained the
setgid bit (`drwxrw**s**r-x`), so new files inherit the group instead of the creator's primary group. This is
PG's claim ("Git will automatically add group write permissions to a repository properly if you run the
`git init` command with the `--shared` option", p. 111) made visible. Without it, the first push by a second
user creates objects that the third user cannot write.

## 2. The four protocols, in one table

| Protocol | URL shape | Auth | Encrypted | Push | Port |
| --- | --- | --- | --- | --- | --- |
| Local | `/srv/git/project.git` | filesystem | n/a | yes | — |
| HTTP(S) | `https://example.com/gitproject.git` | HTTP auth | with TLS | yes (Smart) | 80/443 |
| SSH | `git@server:project.git` | keys | yes | yes | 22 |
| Git | `git://server/project.git` | none | **no** | practically no | 9418 |

> Git can use four distinct protocols to transfer data: Local, HTTP, Secure Shell (SSH) and Git. — PG p. 105

Each has a section below; the table is the summary you actually use, and the rest of this lesson is the
evidence behind it.

## 3. Local protocol: fastest, and the one that bites

A remote that is a plain path needs no daemon at all:

```bash
$ git clone /srv/git/project.git
$ git remote add local_proj /srv/git/project.git
```

The interesting part is what "clone" means on a local filesystem:

> If you just specify the path, Git tries to use hardlinks or directly copy the files it needs. If you specify
> `file://`, Git fires up the processes that it normally uses to transfer data over a network, which is
> generally much less efficient. — PG p. 106

Reproduced, with `stat` and `git count-objects` as the instruments:

```bash
$ git clone -q src bypath          # plain path
$ git clone -q file:///tmp/vc/proto/src byfile
$ stat -c '%i %h %n' src/.git/objects/56/26ab* bypath/.git/objects/56/26ab*
21538 2 src/.git/objects/56/26abf0f72e58d7a153368ba57db4c673c0e171
21538 2 bypath/.git/objects/56/26abf0f72e58d7a153368ba57db4c673c0e171
```

Same inode (21538), link count 2: the clone did not copy the object, it made a second name for it. The
`file://` clone has no loose objects at all — the sender packed them and the receiver unpacked nothing:

```bash
$ (cd bypath && git count-objects -v | egrep 'count:|in-pack:')
count: 3
in-pack: 0
$ (cd byfile && git count-objects -v | egrep 'count:|in-pack:')
count: 0
in-pack: 3
$ du -sk src/.git bypath/.git byfile/.git
92      src/.git
95      bypath/.git
107     byfile/.git
```

That is PG's "much less efficient" measured: 107 KB against 95 KB for one commit, and the gap grows with the
history. So why use `file://` at all? PG gives the one reason: "if you want a clean copy of the repository with
extraneous references or objects left out — generally after an import from another VCS" (p. 106). Hardlinks
also mean the two repositories share object *bytes*; deleting in one is safe but a corrupted shared object is
corrupted in both.

The cons PG lists are the ones that matter operationally: every user has "full shell access to the 'remote'
directory, and there is nothing preventing them from changing or removing internal Git files and corrupting the
repository" (p. 106), and a network filesystem is often *slower* than SSH to the same machine.

## 4. HTTP: two protocols wearing one URL

> Prior to Git 1.6.6, there was only one way it could do this which was very simple and generally read-only. In
> version 1.6.6, a new, smarter protocol was introduced that involved Git being able to intelligently negotiate
> data transfer in a manner similar to how it does over SSH. — PG p. 107

The difference is visible in one request. **Dumb HTTP** serves the repository as static files:

```bash
$ git clone --bare /path/to/git_project gitproject.git
$ cd gitproject.git
$ mv hooks/post-update.sample hooks/post-update
$ chmod a+x hooks/post-update
```

> The post-update hook that comes with Git by default runs the appropriate command (`git update-server-info`)
> to make HTTP fetching and cloning work properly. — PG p. 107

Reproduced with any static file server (no Apache needed), after running the hook's command by hand:

```bash
$ git --git-dir=dumb/project.git update-server-info
$ ls dumb/project.git/info/
exclude  refs
$ cat dumb/project.git/info/refs
506df17f15f41cfed4cd5b5f2d9e9b62c0a8a3d8	refs/heads/main
$ python3 -m http.server 8973 --bind 127.0.0.1   # document root = ../dumb
$ git clone http://127.0.0.1:8973/project.git dumbclone
```

and the server log shows what the client actually did:

```text
GET /project.git/info/refs?service=git-upload-pack
GET /project.git/HEAD
GET /project.git/objects/50/6df17f15f41cfed4cd5b5f2d9e9b62c0a8a3d8
GET /project.git/objects/20/e50a07feffafe7699bf38ff4027a606f406eaa
GET /project.git/objects/56/26abf0f72e58d7a153368ba57db4c673c0e171
```

One file per object, one request each, in the order history needs them — the client had to *guess* and fetch.
**Smart HTTP** answers the same URL with a Git-aware service:

```bash
$ GIT_PROJECT_ROOT=/tmp/vc/proto/srv GIT_HTTP_EXPORT_ALL=1 \
  PATH_INFO=/project.git/info/refs QUERY_STRING=service=git-upload-pack \
  REQUEST_METHOD=GET git http-backend
Content-Type: application/x-git-upload-pack-advertisement

001e# service=git-upload-pack
0000010b506df17f15f41cfed4cd5b5f2d9e9b62c0a8a3d8 HEAD
```

The `application/x-git-upload-pack-advertisement` content type and the pkt-line framing are the whole point:
the server now speaks Git, so it can answer "which objects do you already have?" and send a single packfile.
The dumb response and the smart response came from the same repository; only the front end differs — which is
why "if the server does not respond with a Git HTTP smart service, the Git client will try to fall back to the
simpler Dumb HTTP protocol" (p. 107).

Production setup is PG's Apache recipe: enable the CGI, give the web server group access, and point the URL
path at `git-http-backend`.

```apache
SetEnv GIT_PROJECT_ROOT /srv/git
SetEnv GIT_HTTP_EXPORT_ALL
ScriptAlias /git/ /usr/lib/git-core/git-http-backend/
```

> If you leave out `GIT_HTTP_EXPORT_ALL` environment variable, then Git will only serve to unauthenticated
> clients the repositories with the `git-daemon-export-ok` file in them, just like the Git daemon did. — PG p. 118

Note the symmetry with §6: one file name controls anonymous access in two different protocols.

### Why HTTP won

> It has probably become the most popular way to use Git now, since it can be set up to both serve anonymously
> like the `git://` protocol, and can also be pushed over with authentication and encryption like the SSH
> protocol. Instead of having to set up different URLs for these things, you can now use a single URL for both.
> — PG p. 107

The practical cons are small: harder to set up on some servers, and credentials are occasionally more awkward
than a key — for which PG points at credential caching (p. 108).

## 5. SSH: the default for self-hosting

```bash
$ git clone ssh://[user@]server/project.git
$ git clone [user@]server:project.git       # scp-like, the one people type
```

> In both cases above, if you don't specify the optional username, Git assumes the user you're currently
> logged in as. — PG p. 109

PG's pros: "SSH is relatively easy to set up", "access over SSH is secure — all data transfer is encrypted and
authenticated", and it is efficient (p. 109). The con is the missing anonymous mode: "it doesn't support
anonymous access to your Git repository ... even in a read-only capacity" (p. 109).

### One account, many developers

The pattern that scales past a handful of people is a single `git` user whose `authorized_keys` holds everyone's
public key:

```bash
$ cat /tmp/id_rsa.john.pub >> ~/.ssh/authorized_keys
$ cat ~/.ssh/git_user_keys.pub >> ~/.ssh/authorized_keys
```

PG's reassurance is the one people doubt: "This doesn't affect the commit data in any way — the SSH user you
connect as doesn't affect the commits you've recorded" (p. 112). Identity lives in `user.name`/`user.email`
inside each commit (L02), not in the transport. The server side is then just a bare repository:

```bash
$ cd /srv/git && mkdir project.git && cd project.git && git init --bare
$ git remote add origin git@gitserver:/srv/git/project.git
$ git push origin master
```

### `git-shell`: take away the shell, keep the Git

> You should note that currently all these users can also log into the server and get a shell as the git user.
> — PG p. 115

`git-shell` is the fix: set it as that account's login shell and the account can run Git's transport commands
and nothing else.

```bash
$ sudo chsh git -s $(which git-shell)
$ ssh git@gitserver
fatal: Interactive git shell is not enabled.
hint: ~/git-shell-commands should exist and have read and execute access.
Connection to gitserver closed.
```

Recreated locally, where the shell's whitelist is easier to see than the rejection:

```bash
$ which git-shell
/usr/bin/git-shell
$ git-shell -c "ls -l"
fatal: unrecognized command 'ls -l'
$ git-shell -c "git-receive-pack '/tmp/vc/proto/srv/project.git'"
00b1... refs/heads/mainreport-status report-status-v2 ... agent=git/2.39.5
```

Exactly two verbs are allowed — `git-receive-pack` (push) and `git-upload-pack` (fetch) — which is why the
first command dies and the second tries to speak protocol with you. PG also notes the smaller door: SSH
port-forwarding is still available through that account unless you prepend
`no-port-forwarding,no-X11-forwarding,no-agent-forwarding,no-pty` to each key in `authorized_keys` (p. 115).

## 6. The Git protocol: fast, anonymous, and dangerous

```bash
$ git daemon --reuseaddr --base-path=/srv/git/ /srv/git/
```

> The `--reuseaddr` option allows the server to restart without waiting for old connections to time out, while
> the `--base-path` option allows people to clone projects without specifying the entire path. — PG p. 116

Each repository must opt in with a marker file:

> In order for a repository to be served over the Git protocol, you must create a `git-daemon-export-ok` file —
> the daemon won't serve a repository without that file in it — but, other than that, there is no security. —
> PG p. 109

```bash
$ git clone git://127.0.0.1:9419/project.git d1
fatal: remote error: access denied or repository not exported: /project.git
$ touch srv/project.git/git-daemon-export-ok
$ git clone git://127.0.0.1:9419/project.git d2
Cloning into 'd2'...
$ git -C d2 log --oneline
506df17 first
```

The refusal is the whole authorization model, and it is a *server-side* refusal — the client is told the
repository does not exist.

**The security warning is not boilerplate.** PG spells out the attack in a bullet you should be able to
reproduce from memory (p. 110):

> If you run `git clone git://example.com/project.git`, an attacker who controls e.g your router can modify the
> repo you just cloned, inserting malicious code into it. If you then compile/run the code you just cloned, you
> will execute the malicious code. Running `git clone http://example.com/project.git` should be avoided for the
> same reason.

There is no TLS on port 9418, and no authentication at all — "anyone on the internet who finds your project's
URL could push to that project" if you enable push (p. 109). Its use is public, read-only, high-volume access,
often inside a firewall for CI. It is also, per PG, "probably the most difficult protocol to set up" because it
needs a daemon and a hole in the firewall at 9418 (p. 110).

## 7. Choosing

- **Two or three people, existing SSH access:** SSH plus a bare repo. PG: "just add SSH-able accounts on a
  server, and stick a bare repository somewhere that all those users have read and write access to. You're
  ready to go — nothing else needed" (p. 111).
- **Many people, mixed clients, browser UI:** Smart HTTP. One URL, password auth, works through firewalls.
- **Public read-only, heavy traffic, CI:** the Git protocol, or HTTPS read-only.
- **Everyone on one NFS mount:** local paths, fastest and simplest, with no protection against a careless `rm`.

## 8. Limits and failure modes

- **A server is not a backup.** It is one more copy, on one machine, with one filesystem. L35 is about actual
  backup and integrity.
- **Permissions are the authorization model** for SSH and local access: whoever can write the `objects`
  directory can rewrite history there.
- **`--shared` must be applied at `git init` time** on the server copy, or later pushes create
  unreadable-by-others objects (p. 111).
- **Dumb HTTP needs `info/refs` to be current** — that means the `post-update` hook, or a manual
  `git update-server-info` after every push. Forget it and clients silently see stale refs.
- **`git://` has no TLS and no auth**; treating it as "just a faster HTTPS" is the mistake PG warns about
  (p. 110).
- **Anonymous ≠ read-only by default** on Smart HTTP: `git-http-backend` will accept pushes unless your web
  server requires auth for `git-receive-pack` (p. 118).
- **A bare repository cannot be checked out**, so nobody can hot-fix it; debugging a server-side problem means
  cloning it elsewhere.

## 9. Check yourself

1. What is a bare repository, literally, on disk?
2. `git clone /path` versus `git clone file:///path`: what differs, and when do you want the second?
3. What does `core.sharedRepository = 1` do, and which filesystem bit makes it work?
4. How does the client distinguish Smart from Dumb HTTP, and what does it do when it finds the dumb one?
5. What two commands can make a repository servable by dumb HTTP after a push?
6. What does `git-shell` allow, and what does the rejected command look like?
7. Which file must exist before `git daemon` will serve a repository, and what does the client see without it?
8. Why is `git clone git://…` risky in a way `https://…` is not?

### Answers

1. The contents of `.git` with no working directory — "the contents of your project's .git directory and
   nothing else" (PG p. 105).
2. The plain path uses hardlinks/copies; `file://` runs the network transfer code, which is slower but gives a
   clean copy with extraneous refs and objects omitted (p. 106).
3. Group-shared permissions on repository files; the setgid bit on directories, so new files inherit the group
   (p. 111).
4. By the content type of the `info/refs` response; if the server is not smart, the client falls back to dumb
   file fetching (p. 107).
5. The `post-update` hook, which runs `git update-server-info` (p. 107); or that command run manually.
6. Only `git-receive-pack` and `git-upload-pack`; anything else prints `fatal: unrecognized command '…'`
   (p. 115).
7. `git-daemon-export-ok` (p. 109); without it the client gets `access denied or repository not exported`.
8. There is no encryption or authentication on port 9418, so anyone in the path can alter what you clone
   (p. 110).

## 10. Exercises

1. **Bare or not.** Convert a working repository into a bare one two ways (`clone --bare`, `cp -Rf .git`) and
   diff the config files to find the minor differences PG mentions.
2. **Measure the protocols.** Clone the same repository by path and by `file://`; compare `du -sk .git` and
   `git count-objects -v`. Explain the difference in one sentence.
3. **Serve it dumb.** Put a bare repository behind any static file server, clone it, and inspect the request
   log. Then delete `info/refs` and try again.
4. **Serve it smart.** Run `git http-backend` by hand with the CGI environment variables, as in §4, and
   explain the pkt-line prefix.
5. **Export gate.** Run `git daemon` on a spare port and prove both outcomes: refusal without
   `git-daemon-export-ok`, success with it.
6. **Lock the shell.** Set `git-shell` as a login shell for a throwaway account and check which Git operations
   still work.

## 11. Connections

- **L01** established that `.git` is the repository; this lesson is about publishing that directory.
- **L05** is `remote add`/`push`/`fetch`, which these protocols merely transport.
- **L24** continues this server into a distributed workflow: forks, pull requests, patch exchange.
- **L25** is the maintainer's inbox that sits on top of the server.
- **L32–L34** are the Git internals PG points at for how the dumb protocol serves "basic static files" (p. 108).
- **L36** is hooks: the `post-update` hook here is the first one that is not optional.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Collaboration wants an intermediate repository | PG p. 105 | "the preferred method for collaborating with someone is to set up an intermediate repository that you both have access to" |
| Pushing to individuals' repositories is discouraged | PG p. 105 | "doing so is discouraged because you can fairly easily confuse what they're working on" |
| A remote repository is usually bare | PG p. 105 | "A remote repository is generally a bare repository" |
| A bare repository has no working directory | PG p. 105 | "a Git repository that has no working directory" |
| Four protocols exist | PG p. 105 | "Git can use four distinct protocols to transfer data: Local, HTTP, Secure Shell (SSH) and Git" |
| Local protocol clones by path | PG p. 105 | "use the path to the repository as the URL" |
| file:// changes how clone transfers data | PG p. 106 | "If you specify file://, Git fires up the processes that it normally uses to transfer data over a network" |
| A path clone uses hardlinks or copies | PG p. 106 | "Git tries to use hardlinks or directly copy the files it needs" |
| file:// is less efficient | PG p. 106 | "which is generally much less efficient" |
| file:// gives a clean copy | PG p. 106 | "The main reason to specify the file:// prefix is if you want a clean copy of the repository" |
| Local remotes can be added by path | PG p. 106 | "git remote add local_proj /srv/git/project.git" |
| Local protocol has no protection against corruption | PG p. 106 | "Every user has full shell access to the "remote" directory" |
| A network filesystem can be slower | PG p. 106 | "A repository on NFS is often slower than the repository over SSH on the same server" |
| HTTP had a read-only mode before 1.6.6 | PG p. 107 | "Prior to Git 1.6.6, there was only one way it could do this which was very simple and generally read-only" |
| Smart HTTP negotiates like SSH | PG p. 107 | "a new, smarter protocol was introduced" |
| Clients fall back to dumb HTTP | PG p. 107 | "the Git client will try to fall back to the simpler Dumb HTTP protocol" |
| Dumb HTTP is a bare repo plus a hook | PG p. 107 | "put a bare Git repository under your HTTP document root and set up a specific post-update hook" |
| The post-update hook runs update-server-info | PG p. 107 | "runs the appropriate command (git update-server-info)" |
| Dumb HTTP serves static files | PG p. 108 | "The Git data is served as basic static files" |
| Smart HTTP allows anonymous reads and authenticated pushes | PG p. 107 | "it can be set up to both serve anonymously like the git:// protocol, and can also be pushed over with authentication" |
| One URL works for viewing, cloning and pushing | PG p. 107 | "is the same URL you can use to clone and" |
| Password auth is easier than keys for some users | PG p. 108 | "Being able to authenticate with a username and password is also a big advantage over SSH" |
| HTTPS passes corporate firewalls | PG p. 108 | "corporate firewalls are often set up to allow traffic through their ports" |
| HTTPS setup can be trickier than SSH | PG p. 108 | "Git over HTTPS can be a little more tricky to set up compared to SSH on some servers" |
| SSH URLs come in two syntaxes | PG p. 108 | "git clone ssh://[user@]server/project.git" |
| The scp-like form omits the scheme | PG p. 109 | "you can use the shorter scp-like syntax" |
| SSH assumes the current username | PG p. 109 | "Git assumes the user you're currently logged in as" |
| SSH encrypts and authenticates | PG p. 109 | "all data transfer is encrypted and authenticated" |
| SSH has no anonymous access | PG p. 109 | "it doesn't support anonymous access to your Git repository" |
| A single git user plus authorized_keys works | PG p. 112 | "add that key to the ~/.ssh/authorized_keys file of that new 'git' account" |
| The SSH account does not change commit identity | PG p. 112 | "the SSH user you connect as doesn't affect the commits you've recorded" |
| Server repositories are created with init --bare | PG p. 114 | "git init --bare" |
| Developers add a remote and push | PG p. 114 | "git remote add origin git@gitserver:/srv/git/project.git" |
| Key users can also get a shell | PG p. 115 | "all these users can also log into the server and get a shell as the git user" |
| git-shell restricts the account | PG p. 115 | "a limited shell tool called git-shell that comes with Git" |
| A shell login is refused under git-shell | PG p. 115 | "fatal: Interactive git shell is not enabled." |
| authorized_keys options block forwarding | PG p. 115 | "no-port-forwarding,no-X11-forwarding,no-agent-forwarding,no-pty" |
| git-shell commands can be customized | PG p. 116 | "you can also set up a directory in the git user's home directory that customizes the git-shell command" |
| The daemon needs --reuseaddr and --base-path | PG p. 116 | "git daemon --reuseaddr --base-path=/srv/git/ /srv/git/" |
| --base-path shortens clone URLs | PG p. 116 | "the --base-path option allows people to clone projects without specifying the entire path" |
| The Git protocol listens on 9418 | PG p. 109 | "it listens on a dedicated port (9418)" |
| The daemon requires an export marker | PG p. 109 | "you must create a git-daemon-export-ok file" |
| The daemon refuses unmarked repositories | PG p. 109 | "the daemon won't serve a repository without that file in it" |
| git:// has no authentication | PG p. 109 | "with absolutely no authentication or cryptography" |
| git:// is the fastest transport | PG p. 109 | "The Git protocol is often the fastest network transfer protocol available" |
| Plain http:// and git:// can be tampered with | PG p. 110 | "an attacker who controls e.g your router can modify the repo you just cloned" |
| https:// avoids the tampering problem | PG p. 110 | "Running git clone https://example.com/project.git does not suffer from the same problem" |
| The Git protocol needs its own daemon | PG p. 110 | "It must run its own daemon" |
| Port 9418 is often blocked | PG p. 110 | "this obscure port is commonly blocked" |
| Servers start from a bare clone | PG p. 110 | "you have to export an existing repository into a new bare repository" |
| clone --bare creates the bare repository | PG p. 110 | "git clone --bare my_project my_project.git" |
| Bare repository equals copying .git | PG p. 110 | "This is roughly equivalent to something like cp -Rf my_project/.git my_project.git" |
| Conventions put .git at the end of the name | PG p. 110 | "bare repository directory names end with the suffix .git" |
| A bare copy can be scp'd to the server | PG p. 111 | "scp -r my_project.git user@git.example.com:/srv/git" |
| Write access to the directory means push access | PG p. 111 | "they will also automatically have push access" |
| init --shared adds group write permissions | PG p. 111 | "Git will automatically add group write permissions to a repository properly" |
| Server-side init is init --bare --shared | PG p. 111 | "git init --bare --shared" |
| SSH plus a bare repository is a complete server | PG p. 111 | "just add SSH-able accounts on a server, and stick a bare repository somewhere" |
| Smart HTTP is a CGI shipped with Git | PG p. 117 | "enabling a CGI script that is provided with Git called git-http-backend" |
| The CGI falls back to dumb behavior | PG p. 117 | "otherwise it will fall back to the dumb behavior" |
| Apache needs the cgi, alias and env modules | PG p. 118 | "a2enmod cgi alias env" |
| The web server user needs access to the repositories | PG p. 118 | "chgrp -R www-data /srv/git" |
| GIT_PROJECT_ROOT points at the repository directory | PG p. 118 | "SetEnv GIT_PROJECT_ROOT /srv/git" |
| Without GIT_HTTP_EXPORT_ALL the export marker applies | PG p. 118 | "Git will only serve to unauthenticated clients the repositories with the git-daemon-export-ok file in them" |
| Pushes should be authenticated | PG p. 118 | "make writes be authenticated somehow" |
| TLS is recommended for HTTP | PG p. 118 | "You'll also almost certainly want to set this up over SSL" |
