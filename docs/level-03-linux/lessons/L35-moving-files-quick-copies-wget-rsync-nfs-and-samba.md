# Moving files: quick copies, wget, rsync, NFS and Samba

Lesson 34 copied single files with `scp`. This lesson is about everything harder: mirroring a whole tree, resuming a download, keeping two directories identical, and the difference between *copying* files to another machine and *sharing* a filesystem with it.

The framing question comes from HLW: "This chapter describes some alternative ways to transfer files because not every file transfer problem is the same. Sometimes you need to provide quick, temporary access to machines that you don't know much about, sometimes you need to efficiently maintain copies of large directory structures, and sometimes you need more constant access." (HLW PDF p. 351).

Three problems, three tools. That is the shape of this lesson.

## Quick copy: a throwaway web server

"Let's say you want to copy a file (or files) from your machine to another one on your network, and you don't care about copying it back or need to do anything fancy. You just want to do it quickly. There's a convenient way to do this with Python. Just go to the directory containing the file(s) and run `$ python -m SimpleHTTPServer`" (HLW PDF p. 351).

HLW's 2014-era `SimpleHTTPServer` is Python 2; the Python 3 spelling is `http.server`, and it is in this image:

```console
$ ( cd tree && python3 -m http.server 8100 & ); sleep 1
$ curl -s http://127.0.0.1:8100/a.txt
one
$ wget -q -O- http://127.0.0.1:8100/sub/b.txt
two
$ curl -s http://127.0.0.1:8100/ | grep -o 'a.txt\|sub' | sort -u
a.txt
sub
```

Note what you get for free: a directory listing and a working HTTP client in every OS. Note what you do not get: any authentication, any encryption, any upload. HLW is explicit about the intended scope — "It usually runs on port 8000" (HLW PDF p. 351) and it is for machines "that you don't know much about". **Never do this on an interface the internet can reach**; it is a file listing of your working directory to anyone who asks.

## ftp and lftp: the classic, and why it died

"One of the true "classic" programs, ftp gets its name from the protocol it uses, the File Transfer Protocol. FTP was once the most widely used method of downloading files over the Internet." (TLC p. 186). "FTP (in its original form) is not secure because it sends account names and passwords in cleartext. This means they are not encrypted, and anyone sniffing the network can see them." (TLC p. 186).

That is the same sentence as lesson 34's verdict on `telnet`, and it is why `ftp` survives only for public downloads: "almost all FTP done over the Internet is done by anonymous FTP servers. An anonymous server allows anyone to log in using the login name "anonymous" and a meaningless password." (TLC p. 186).

The interactive vocabulary is unchanged across decades (TLC Table 16-1, p. 187): `cd` changes the remote directory, `lcd` the local one, `ls` lists remotely, `get` downloads, `put` uploads, `bye` quits. "Typing help at the ftp> prompt will display a list of the supported commands. Using ftp on a server where sufficient permissions have been granted, it is possible to perform many ordinary file management tasks. It's clumsy, but it does work." (TLC p. 187).

`lftp` fixes the clumsiness: "ftp is not the only command-line FTP client. In fact, there are many. One of the better (an…" (TLC p. 187) — it adds history, tab completion, a `mirror` command that recursively copies a tree in either direction, and resumable transfers.

**Neither `ftp` nor `lftp` is installed here**, so no transcript is possible. Use `sftp` (lesson 34) instead: same verbs, encrypted transport, no anonymous mode needed.

## wget: the downloader that finishes what it starts

"Another popular command-line program for file downloading is wget. It is useful for downloading content from both web and FTP sites. Single files, multiple files, and even entire sites can be downloaded." (TLC p. 188).

```console
$ wget -q -O page.html http://127.0.0.1:3000/linux && wc -c < page.html
62632
```

"The program's many options allow wget to recursively download, download files in the background (allowing you to log off but continue downloading), and complete the download of a partially downloaded file." (TLC p. 188) — three capabilities, each with a flag:

```console
$ head -c 200 page.html > part.html
$ wget -q -c -O part.html http://127.0.0.1:3000/linux
$ wc -c < part.html
62632
```

`-c` (continue) asked the server for the remaining bytes; the file grew from 200 bytes to the full 62,632. This is the difference between a downloader and a copy: HTTP range requests let you resume, and `wget` uses them.

Recursion is the "entire sites" claim:

```console
$ wget -q -r -l 1 -np -k -P mirror http://127.0.0.1:3000/linux
$ find mirror -type f | head -3
mirror/127.0.0.1:3000/linux/curriculum
mirror/127.0.0.1:3000/linux/lesson/L01
mirror/127.0.0.1:3000/linux/lesson/L02
$ du -sh mirror
11M	mirror
```

Read the flags as a safety belt: `-r` recursive, `-l 1` one level deep, `-np` no-parent (never climb above `/linux`), `-k` convert links for offline browsing, `-P` prefix for the output tree. Without `-l` and `-np`, `wget -r` will happily try to fetch the entire internet reachable from the start page — which is the classic way to get an IP banned.

Three more that earn their place:

```console
$ wget -q --spider http://127.0.0.1:3000/linux; echo "spider rc=$?"
spider rc=0
$ printf 'http://127.0.0.1:3000/linux\nhttp://127.0.0.1:3000/linux/curriculum\n' > urls.txt
$ wget -q -i urls.txt -P batch && ls batch
curriculum  linux
$ wget -q -O x.html http://127.0.0.1:49999/; echo "rc=$?"
rc=4
```

`--spider` checks existence without downloading; `-i` reads a list of URLs (the batch mode for a mirror list); and `rc=4` is wget's "network failure" — a scriptable answer that requires no parsing. `--limit-rate=50k` caps bandwidth, which matters when the download shares an uplink with everything else (the same problem rsync solves with `--bwlimit`).

## Copying a tree: three methods and their traps

"`scp -r`—or if you need a little more performance, `tar` in a pipeline: `$ tar cBvf - directory | ssh remote_host tar xBvpf -`" (HLW PDF p. 352). Both work here:

```console
$ scp -qr tree scp_copy; find scp_copy -type f | sort
scp_copy/a.txt
scp_copy/sub/b.txt
$ ( cd tree && tar czf - . ) | ssh -o BatchMode=yes 127.0.0.1 'mkdir -p /tmp/s35/via_ssh && tar xzf - -C /tmp/s35/via_ssh'
$ find via_ssh -type f | sort
via_ssh/a.txt
via_ssh/sub/b.txt
```

But HLW's warning is the reason `rsync` exists: "These methods get the job done but are not very flexible. In particular, after the transfer completes, the remote host may not have an exact copy of the directory. If directory already exists on the remote machine and contains some extraneous files, those files persist after the transfer." (HLW PDF p. 352).

That is the crux. `cp`, `scp` and `tar` **add** files. They never remove anything. After a hundred deploys, the destination is a museum of every file you ever shipped, and the one you deleted locally three months ago is still there, still being served.

## rsync: the synchroniser

"If you need to do this sort of thing regularly (and especially if you plan to automate the process), use a dedicated synchronizer system. On Linux, rsync is the standard synchronizer, offering good performance and many useful ways to perform transfers." (HLW PDF p. 352).

**`rsync` is not installed in this image**, so the rest of this section is the book's semantics, explained, with no invented transcript. Everything below is what the flags *mean*, which is what you need in order to use it correctly on a machine that has it.

Requirements: "To get rsync working between two hosts, the rsync program must be installed on both the source and destination, and you'll need a way to access one machine from the other. The easiest way to transfer files is to use a remote shell account, and we'll assume that you want to transfer files using SSH access." (HLW PDF p. 352). That is why `-e ssh` is usually redundant nowadays — SSH is the default transport, and rsync needs `rsync` *on the remote host* too (a missing remote binary produces the "your remote shell can't find rsync" notice, fixed with `--rsync-path=path`).

Copying only files is the default: "Unless you supply extra options, rsync copies only files. In fact, if you specify just the options described so far and you supply a directory dir as an argument, you'll see this message: skipping directory dir" (HLW PDF p. 353). So:

```console
$ rsync -a dir host:destination_dir
```

"To transfer entire directory hierarchies—complete with symbolic links, permissions, modes, and devices—use the -a option." (HLW PDF p. 353). `-a` is `-rlptgoD` — recursive, links, permissions, times, group, owner, devices — i.e. lesson 19's metadata, preserved.

### Dry run first, always

"Copying directories can be tricky, so if you're not exactly sure what will happen when you transfer the files, use the -nv option combination. The -n option tells rsync to operate in "dry run" mode—that is, to run a trial without actually copying any files." (HLW PDF p. 353).

This is the single most valuable habit in this lesson. `-n -v` prints exactly what *would* happen, including deletions, at zero risk.

### `--delete` and its danger

"To make an exact replica of the source directory, you must delete files in the destination directory that do not exist in the source directory … Use the --delete option to do that" (HLW PDF p. 354), with the warning in the book's own words: "This can be dangerous, because you should typically inspect the destination directory to see if there's anything that you'll inadvertently delete. Remember, if you're not certain about your transfer, use the -n option to perform a dry run so that you'll know exactly when rsync wants to delete a file." (HLW PDF p. 354).

`--delete` is what makes a deploy idempotent — the destination becomes an exact image of the source, including the absences. It is also one typo away from deleting a backup volume.

### The trailing slash

This is the famous one:

```console
$ rsync -a dir host:dest_dir
$ rsync -a dir/ host:dest_dir
```

"Upon completion, you'll have a directory dir inside dest_dir on host. … However, adding a slash (/) significantly changes the behavior … Here, rsync copies everything inside dir to dest_dir on host" (HLW PDF p. 354). No slash: the *directory* is copied, so you get `dest_dir/dir/...`. With slash: the *contents* are copied, so you get `dest_dir/...`.

The disaster case: "you must be careful to avoid disaster when combining the trailing / with the --delete option, because you can easily remove unrelated files this way." (HLW PDF p. 355). Right slash plus wrong `--delete` equals an emptied destination.

And a live hazard HLW flags: "Be wary of your shell's automatic filename completion feature. GNU readline and many other completion libraries tack trailing slashes onto completed directory names." (HLW PDF p. 356). Tab-completing a directory path silently adds the `/` that changes the meaning.

The same distinction exists, less famously, in `cp` — here is the analogue, since `rsync` is absent:

```console
$ mkdir copy3 copy4
$ cp -a tree copy3; find copy3 | sort
copy3
copy3/tree
copy3/tree/a.txt
copy3/tree/sub
copy3/tree/sub/b.txt
$ cp -a tree/. copy4; find copy4 | sort
copy4
copy4/a.txt
copy4/sub
copy4/sub/b.txt
```

`tree` into an existing directory nests; `tree/.` merges the contents. Same idea, different spelling — rsync uses the slash, `cp` uses `/.`.

### Excluding things

"One very important feature of rsync is its ability to exclude files and directories from a transfer operation." (HLW PDF p. 356):

```console
$ rsync -a --exclude=.git src host:
$ rsync -a --exclude=/src/.git src host:
```

"Note that this command excludes all files and directories named .git because --exclude takes a pattern, not an absolute filename. To exclude one specific item, specify an absolute path that starts with /" (HLW PDF p. 356) — and "The first / in /src/.git in this command is not the root directory of your system but rather the base directory of the transfer." (HLW PDF p. 356).

More tips from the same page: multiple `--exclude`s are allowed, a list can live in a file used with `--exclude-from=file`, and patterns can be narrowed so that directories named `item` are excluded while files of that name are kept.

### Is it already there?

"To speed operation, rsync uses a quick check to determine whether any files on the transfer source are already on the destination. The quick check uses a combination of the file size and its last-modified date." (HLW PDF p. 357). Two consequences: the first run copies everything, and the second run "should see that no files show up in the transfer list" — which is the test that your sync is actually idempotent.

If size-plus-mtime is not trustworthy (and after a restore from backup it often is not), `--checksum` (`-c`) compares content hashes instead of metadata — slower, correct. `--stats` gives a summary, and `-v`/`-vv` the detail.

### Compression and bandwidth

"Many users like the -z option in conjunction with -a to compress the data before transmission: `$ rsync -az dir host:destination_dir`" (HLW PDF p. 358). The trade-off is stated exactly: compression helps "when uploading a large amount of data across a slow connection … or when the latency between the two hosts is high. However, across a fast local area network, the two endpoint machines can be constrained by the CPU time that it takes to compress and decompress data, so uncompressed transfer may be faster." (HLW PDF p. 358).

`--bwlimit` does for the uplink what `wget --limit-rate` does for a download: "It's easy to clog the uplink of Internet connections when uploading a large amount of data to a remote host." (HLW PDF p. 358).

### Pulling, and local use

Direction is just which side has `host:` — `$ rsync -a host:src_dir dest_dir` (HLW PDF p. 359) pulls. And "you can use rsync to duplicate directories on your local machines if you omit host: entirely" (HLW PDF p. 359), which makes it the best local `cp -a` with a `--delete` and a dry run.

HLW's closing advice on the tool is the reason it appears in every backup system: "Whenever you need to copy numerous files, rsync should be one of the first utilities that comes to mind." (HLW PDF p. 359), including batch mode, state files that make long transfers resumable, and the periodic `rsync --delete` to network storage as a backup strategy.

**What to do here instead, since rsync is absent:** `tar` over `ssh` (above) for a copy, `diff -r` to compare two trees, and `find`-plus-`cmp` when you need to know if a copy is exact. All three are installed.

## Samba: sharing files with Windows

"If you have machines running Windows, you'll probably want to permit access to your Linux system's files and printers from those Windows machines using the standard Windows network protocol, Server Message Block (SMB). … The standard file-sharing software suite for Unix is called Samba." (HLW PDF p. 360). That is sharing, not copying: the files never move, the remote machine mounts a directory.

The four steps HLW lists are the whole outline: create `smb.conf`, add file-sharing sections, add printer-sharing sections, start `nmbd` and `smbd`. "When you install Samba from a distribution package, your system should perform the steps listed above using some reasonable defaults for the server. However, it probably won't be able to determine which particular shares (resources) on your Linux machine you offer to clients." (HLW PDF p. 360).

"The smb.conf file is similar to the XDG style that you've seen elsewhere (such as the systemd configuration format) and breaks down into several sections denoted with square brackets (such as [global] and [printers])." (HLW PDF p. 361) — lesson 21's unit-file format again, which is why one config format is worth learning once.

```
[global]
    netbios name = name
    server string = My server via Samba
    workgroup = MYNETWORK
```

`netbios name` is the server's name (defaulting to the Unix hostname), `server string` its description, `workgroup` the Windows workgroup or domain (HLW PDF p. 361). Access control lives in the share sections: `valid users` takes a user list, `guest ok` allows anonymous access, `browseable no` hides a share from the network browser while keeping it reachable by name (HLW PDF p. 362).

Passwords are the awkward part, and HLW says why: "the basic password system on Unix is different than that on Windows, so unless you specify clear-text network passwords or authenticate passwords with a Windows server, you must set up an alternative password system." (HLW PDF p. 362) — Samba's own TDB backend, managed with `smbpasswd -a user`, `-x` to remove, `-d`/`-e` to disable and re-enable (HLW PDF p. 363).

Starting it: "`# nmbd -D -s smb_config_file` and `# smbd -D -s smb_config_file`" (HLW PDF p. 364) — "The nmbd daemon is a NetBIOS name server, and smbd does the actual work of handling share requests. The -D option specifies daemon mode." (HLW PDF p. 364). On a modern system you would `systemctl enable --now smbd` instead, and reload with `systemctl reload smbd` because "If you alter the smb.conf file while smbd is running, you can notify the daemon of the changes with a HUP signal".

The client side: "The Samba client program smbclient can print to and access remote Windows shares." (HLW PDF p. 366) — `smbclient -L -U username SERVER` lists shares, and `smbclient '\\SERVER\sharename'` gives an interactive prompt whose verbs (`get`, `put`, `cd`, `lcd`, `pwd`) mirror FTP's. For regular access, mount it: "`# mount -t cifs SERVER:sharename mountpoint -o user=username,pass=password`" (HLW PDF p. 368) — note the `SERVER:sharename` form replacing the backslash form, and the separate CIFS utilities package that `mount` needs.

**None of Samba is installed here** (`smbd`, `nmbd`, `smbclient`, `mount.cifs` all absent), so this section is description only. Samba's place in a modern stack: it is what a NAS or a Windows-adjacent file server speaks, and it is the one thing on this list that a Linux-only shop can ignore.

## NFS: sharing between Unix machines

"The standard system for file sharing among Unix systems is NFS; there are many different versions of NFS for different scenarios." (HLW PDF p. 368). The client command is the same shape as CIFS: "To mount a remote directory on a server with NFS, use the same basic syntax as for mounting a CIFS directory: `# mount -t nfs server:directory mountpoint`" (HLW PDF p. 368).

The NFS *client* tools exist in this image (`/sbin/mount.nfs`, `rpc.statd`, and `/etc/nfs.conf`), but there is no NFS server, and a mount attempt simply blocks. That is itself the pedagogical point: a missing server produces no error message, just a hang, because `mount.nfs` retries. (Our attempt — via `sudo -n`, since mounting needs root — had to be killed rather than allowed to finish.) The configuration file we do have is metadata, not a mount:

```console
$ head -6 /etc/nfs.conf
#
# This is a general configuration for the
# NFS daemons and tools
#
[general]
pipefs-directory=/run/rpc_pipefs
```

Serving is deliberately out of scope in HLW too: "Setting up an NFS server to share files to other Linux machines is more complicated than using a simple NFS client. You need to run the server daemons (mountd and nfsd) and set up the /etc/exports file to reflect the directories that you're sharing. However, we won't cover NFS servers primarily because shared storage over a network is often made much more convenient by simply purchasing an NAS device to handle it for you." (HLW PDF p. 369).

Related: HLW's quick mention of RPC (HLW PDF p. 315) is the reason `rpcbind` listens on port 111 — the port-mapper that NFS needs, which lesson 33 found with `ss -tln`.

## Sharing versus copying, decided

| Need | Tool | Notes |
| --- | --- | --- |
| Hand someone a few files now | `python3 -m http.server`, `nc` | No auth, no crypto |
| Download from the web | `wget`, `curl` | `-c` resumes, `--limit-rate` protects |
| Copy one file | `scp`, `sftp` | Lesson 34 |
| Copy a tree | `scp -r`, `tar \| ssh tar` | Adds files, removes nothing |
| Keep a tree *in sync* | `rsync -a --delete` | Exact image, dry-run first |
| Share a directory with Windows | Samba (`smbd`, `smbclient`, `mount -t cifs`) | Needs SMB passwords |
| Share a directory with Unix | NFS (`mount -t nfs`) | Trusts the network more |

## Why it works

Copying (scp, tar, cp) is a stream: read bytes here, write bytes there. Synchronising (rsync) is a *diff*: compare two directory trees, then transfer only what differs — which is why it needs a program on both ends, and why it can delete as well as add.

Sharing (NFS, SMB) is neither: the kernel translates every `open()`, `read()` and `write()` into network requests, so the remote directory appears as a filesystem. Lesson 18's "everything is a file" is what makes that possible; the cost is that every file operation now depends on a network being up.

## Limits and failure modes

- **`http.server` has no authentication and no encryption** — it is for a trusted LAN, for minutes.
- **`wget -r` without `-l`/`-np`** can attempt to mirror far more than you intended.
- **`ftp` sends passwords in cleartext**; use `sftp` or `scp`.
- **`scp -r`/`tar` never delete**; the destination accumulates stale files.
- **`rsync` needs to be installed on both ends**, and the remote path must be findable (`--rsync-path`).
- **A trailing slash changes what is copied**, and completion adds slashes.
- **`--delete` plus the wrong slash empties things**; `-n` first, always.
- **`--exclude` takes patterns**, not paths; a leading `/` means the transfer root, not the filesystem root.
- **`rsync`'s default check is size plus mtime**, so a restored file may be skipped; use `--checksum` when it matters.
- **`-z` costs CPU**; on a fast LAN it can be slower than no compression.
- **Mounting needs root**, and an unreachable NFS server hangs rather than fails.
- **Samba needs its own password database**; Unix passwords do not automatically apply.
- **NFS trusts the network** far more than SSH does; no encryption in the common configurations.

## Connections

- **Lesson 34**'s `scp`/`sftp` is the simple case this lesson generalises.
- **Lesson 20**'s `tar` is half of the `tar | ssh tar` idiom.
- **Lesson 19**'s permissions and ownership are what `rsync -a` preserves and what Samba/NFS then reinterpret.
- **Lesson 21**'s `smb.conf`-style sections are the same configuration idiom as unit files.
- **Lesson 33**'s `ss -tln` shows the ports these services listen on (`445`, `139`, `2049`, `111`).
- **Lesson 36** covers compression in full, which is what `-z` switches on.
- **Lesson 38**'s deploy script uses exactly this choice: `rsync` for the code, `scp` for the secrets, `ssh` for the commands.

## Check yourself

1. Why is `python3 -m http.server` acceptable for five minutes and unacceptable as a service?
2. What does `wget -c` do, and what protocol feature makes it possible?
3. `scp -r src host:dest` runs twice; the second run leaves a file in `dest` that you deleted from `src`. Why?
4. What is the difference between `rsync -a dir host:d` and `rsync -a dir/ host:d`?
5. Why is `--delete` both the most useful and the most dangerous rsync option?
6. What does rsync's default change-detection use, and when is it wrong?
7. Why does `-z` sometimes make rsync slower?
8. NFS and SMB both "share a directory" — what is the practical difference in trust?

### Answers

1. There is no authentication and no encryption: anyone who can reach the port can read the directory listing and every file in it. Fine on a trusted LAN for a few minutes, unacceptable on anything routable.
2. It resumes a partial download using HTTP range requests, asking the server for the bytes after the ones already on disk.
3. Because `scp -r` (like `cp` and `tar`) only adds and overwrites; it never removes files that exist only at the destination. That is the exact problem `rsync --delete` solves.
4. Without the slash the directory itself is copied, producing `d/dir/...`; with the slash its contents are copied, producing `d/...`.
5. It is what makes the destination an exact image (removing what should no longer exist); a wrong source path plus `--delete` removes the wrong things, silently, at speed.
6. File size plus last-modified time. It is wrong when timestamps have been altered — a restore, a copy that did not preserve mtime, or a file edited within the same second with the same size — so `--checksum` compares content instead.
7. Because compression costs CPU at both ends; on a fast LAN the transfer is not the bottleneck, so the CPU becomes it.
8. NFS is the Unix-native choice and typically trusts the client hosts (older versions relied on host-based trust); SMB carries its own user/password authentication database. Neither is encrypted by default in the older configurations.

## Exercises

1. Serve a directory with `python3 -m http.server`, fetch one file with `curl` and one with `wget`, then stop the server and confirm both fail.
2. Download a page with `wget`, truncate the file to 1 KB, and resume with `-c`. Prove the final size matches the original.
3. Mirror a small site one level deep with `wget -r -l 1 -np -k`, then do it again without `-np` and compare the number of files fetched.
4. Copy a tree three ways — `cp -a`, `scp -r`, `tar | ssh tar` — and compare `find | sort` output from each.
5. Add a file to the copy that is not in the source, re-run each of the three copies, and show that the stale file survives in all of them.
6. Using `cp -a`, reproduce rsync's trailing-slash distinction: copy `tree` into an existing directory and then `tree/.` into another, and `find` both.
7. Write the `rsync -a --delete -n -v src dst` command you *would* run to deploy a directory, and explain what each flag prevents.
8. Write a minimal `smb.conf` for a read-only share of `/srv/public` with `guest ok = yes` and `browseable = yes`, and list the three things you would have to do before a Windows client could see it.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Not every transfer problem is the same | HLW PDF p. 351 | "This chapter describes some alternative ways to transfer files because not every file transfer problem is the same. Sometimes you need to provide quick, temporary access to machines that you don’t know much about, sometimes you need to efficiently maintain copies of large directory structures, and sometimes you need more constant access." |
| Quick copy with Python | HLW PDF p. 351 | "Let’s say you want to copy a file (or files) from your machine to another one on your network, and you don’t care about copying it back or need to do anything fancy. You just want to do it quickly. There’s a convenient way to do this with Python." |
| Default port 8000 | HLW PDF p. 351 | "It usually runs on port 8000" |
| ftp is a classic | TLC p. 186 | "One of the true “classic” programs, ftp gets its name from the protocol it uses, the File Transfer Protocol. FTP was once the most widely used method of downloading files over the Internet." |
| FTP is cleartext | TLC p. 186 | "FTP (in its original form) is not secure because it sends account names and passwords in cleartext. This means they are not encrypted, and anyone sniffing the network can see them." |
| Anonymous FTP | TLC p. 186 | "almost all FTP done over the Internet is done by anonymous FTP servers. An anonymous server allows anyone to log in using the login name “anonymous” and a meaningless password." |
| ftp works but is clumsy | TLC p. 187 | "Typing help at the ftp> prompt will display a list of the supported commands. Using ftp on a server where sufficient permissions have been granted, it is possible to perform many ordinary file management tasks. It’s clumsy, but it does work." |
| Many ftp clients | TLC p. 187 | "ftp is not the only command-line FTP client. In fact, there are many." |
| wget downloads files and sites | TLC p. 188 | "Another popular command-line program for file downloading is wget. It is useful for downloading content from both web and FTP sites. Single files, multiple files, and even entire sites can be downloaded." |
| wget resumes and recurses | TLC p. 188 | "The program’s many options allow wget to recursively download, download files in the background (allowing you to log off but continue downloading), and complete the download of a partially downloaded file." |
| scp -r or tar pipeline | HLW PDF p. 352 | "If you want to move an entire directory structure around, you can do so with scp -r—or if you need a little more performance, tar in a pipeline" |
| Copies are not exact | HLW PDF p. 352 | "These methods get the job done but are not very flexible. In particular, after the transfer completes, the remote host may not have an exact copy of the directory. If directory already exists on the remote machine and contains some extraneous files, those files persist after the transfer." |
| rsync is the standard synchronizer | HLW PDF p. 352 | "If you need to do this sort of thing regularly (and especially if you plan to automate the process), use a dedicated synchronizer system. On Linux, rsync is the standard synchronizer, offering good performance and many useful ways to perform transfers." |
| Needs installing on both ends | HLW PDF p. 352 | "To get rsync working between two hosts, the rsync program must be installed on both the source and destination, and you’ll need a way to access one machine from the other. The easiest way to transfer files is to use a remote shell account, and we’ll assume that you want to transfer files using SSH access." |
| Only files by default | HLW PDF p. 353 | "Unless you supply extra options, rsync copies only files. In fact, if you specify just the options described so far and you supply a directory dir as an argument, you’ll see this message: skipping directory dir" |
| -a for hierarchies | HLW PDF p. 353 | "To transfer entire directory hierarchies—complete with symbolic links, permissions, modes, and devices—use the -a option." |
| Dry run first | HLW PDF p. 353 | "Copying directories can be tricky, so if you’re not exactly sure what will happen when you transfer the files, use the -nv option combination. The -n option tells rsync to operate in “dry run” mode—that is, to run a trial without actually copying any files." |
| --delete makes an exact replica | HLW PDF p. 354 | "To make an exact replica of the source directory, you must delete files in the destination directory that do not exist in the source directory" |
| --delete is dangerous | HLW PDF p. 354 | "This can be dangerous, because you should typically inspect the destination directory to see if there’s anything that you’ll inadvertently delete. Remember, if you’re not certain about your transfer, use the -n option to perform a dry run so that you’ll know exactly when rsync wants to delete a file." |
| No slash nests the directory | HLW PDF p. 354 | "Upon completion, you’ll have a directory dir inside dest_dir on host." |
| Slash copies the contents | HLW PDF p. 354 | "However, adding a slash (/) significantly changes the behavior" |
| Slash plus --delete is disaster | HLW PDF p. 355 | "you must be careful to avoid disaster when combining the trailing / with the --delete option, because you can easily remove unrelated files this way." |
| Completion adds slashes | HLW PDF p. 356 | "Be wary of your shell’s automatic filename completion feature. GNU readline and many other completion libraries tack trailing slashes onto completed directory names." |
| Exclusions matter | HLW PDF p. 356 | "One very important feature of rsync is its ability to exclude files and directories from a transfer operation." |
| --exclude is a pattern | HLW PDF p. 356 | "Note that this command excludes all files and directories named .git because --exclude takes a pattern, not an absolute filename. To exclude one specific item, specify an absolute path that starts with /, as shown here" |
| Leading slash means transfer root | HLW PDF p. 356 | "The first / in /src/.git in this command is not the root directory of your system but rather the base directory of the transfer." |
| Change detection is size and mtime | HLW PDF p. 357 | "To speed operation, rsync uses a quick check to determine whether any files on the transfer source are already on the destination. The quick check uses a combination of the file size and its last-modified date." |
| Compression flag | HLW PDF p. 358 | "Many users like the -z option in conjunction with -a to compress the data before transmission" |
| Compression trade-off | HLW PDF p. 358 | "However, across a fast local area network, the two endpoint machines can be constrained by the CPU time that it takes to compress and decompress data, so uncompressed transfer may be faster." |
| Uploads clog the uplink | HLW PDF p. 358 | "It’s easy to clog the uplink of Internet connections when uploading a large amount of data to a remote host." |
| rsync works locally too | HLW PDF p. 359 | "you can use rsync to duplicate directories on your local machines if you omit host: entirely" |
| rsync first for many files | HLW PDF p. 359 | "Whenever you need to copy numerous files, rsync should be one of the first utilities that comes to mind." |
| Samba speaks SMB | HLW PDF p. 360 | "If you have machines running Windows, you’ll probably want to permit access to your Linux system’s files and printers from those Windows machines using the standard Windows network protocol, Server Message Block (SMB)." |
| Samba's four steps | HLW PDF p. 360 | "When you install Samba from a distribution package, your system should perform the steps listed above using some reasonable defaults for the server. However, it probably won’t be able to determine which particular shares (resources) on your Linux machine you offer to clients." |
| smb.conf sections | HLW PDF p. 361 | "The smb.conf file is similar to the XDG style that you’ve seen elsewhere (such as the systemd configuration format) and breaks down into several sections denoted with square brackets (such as [global] and [printers])." |
| netbios name | HLW PDF p. 361 | "The server name. If you omit this parameter, Samba uses the Unix hostname." |
| Password systems differ | HLW PDF p. 362 | "the basic password system on Unix is different than that on Windows, so unless you specify clear-text network passwords or authenticate passwords with a Windows server, you must set up an alternative password system." |
| smbpasswd adds users | HLW PDF p. 363 | "The first thing you need to do in order to give a Windows user access to your Samba server is to add the user to the password database with the smbpasswd -a command" |
| Two daemons | HLW PDF p. 364 | "The nmbd daemon is a NetBIOS name server, and smbd does the actual work of handling share requests. The -D option specifies daemon mode." |
| smbclient lists shares | HLW PDF p. 366 | "The Samba client program smbclient can print to and access remote Windows shares." |
| cifs mount syntax | HLW PDF p. 368 | "Using the CIFS Filesystem If you need frequent, regular access to files on a Windows server, you can attach a share directly to your system with mount." |
| NFS is the Unix standard | HLW PDF p. 368 | "The standard system for file sharing among Unix systems is NFS; there are many different versions of NFS for different scenarios." |
| nfs mount syntax | HLW PDF p. 368 | "To mount a remote directory on a server with NFS, use the same basic syntax as for mounting a CIFS directory" |
| RPC needs a port mapper | HLW PDF p. 315 | "RPC implementations use transport protocols such as TCP and UDP, and they require a special intermediary service to map program numbers to TCP and UDP ports." |
| NFS servers are harder | HLW PDF p. 369 | "Setting up an NFS server to share files to other Linux machines is more complicated than using a simple NFS client. You need to run the server daemons (mountd and nfsd) and set up the /etc/exports file to reflect the directories that you’re sharing." |
