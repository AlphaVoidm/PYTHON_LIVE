# Secure remote access: SSH, scp and sftp

Everything up to now stayed on one machine. This lesson crosses the network — and the first thing to understand is what the old tools got wrong, because it explains every design decision in SSH.

"These programs, however, suffer from the same fatal flaw that the ftp program does; they transmit all their communications (including login names and passwords) in cleartext. This makes them wholly inappropriate for use in the Internet Age." (TLC p. 188) — that is `rlogin` and `telnet`, and `ftp` alongside them.

The replacement arrived with two guarantees: "It authenticates that the remote host is who it says it is (thus preventing so-called man-in-the-middle attacks)" and "It encrypts all of the communications between the local and remote hosts." (TLC p. 188). "SSH consists of two parts. An SSH server runs on the remote host, listening for incoming connections, by default, on port 22, while an SSH client is used on the local system to communicate with the remote server." (TLC p. 188).

That "by default, port 22" is why lesson 33's `ss -tln` showed a listener there.

## OpenSSH: client and server

"Most Linux distributions ship an implementation of SSH called OpenSSH from the OpenBSD project. Some distributions include both the client and the server packages by default (for example, Red Hat), while others (such as Ubuntu) supply only the client." (TLC p. 189).

```console
$ ssh -V
OpenSSH_9.2p1 Debian-2+deb12u10, OpenSSL 3.0.20 7 Apr 2026
$ ls /etc/ssh/
moduli
ssh_config
ssh_config.d
ssh_host_ecdsa_key
ssh_host_ecdsa_key.pub
ssh_host_ed25519_key
ssh_host_ed25519_key.pub
ssh_host_rsa_key
ssh_host_rsa_key.pub
sshd_config
```

This image has the **client** (`ssh`, `scp`, `sftp`, `ssh-keygen`, `ssh-keyscan`), the host keys and `sshd_config` — but **no `sshd` binary on `PATH`**, even though something is listening on port 22. The sandbox's host provides that listener, so every transcript below is a real SSH session to `127.0.0.1`, not a simulated one. TLC anticipated exactly this setup: "If you don't have a remote system to connect to but want to try these examples, make sure the OpenSSH-server package is installed on your system and use localhost as the name of the remote host. That way, your machine will create network connections with itself." (TLC p. 189).

## The first connection: host keys

```console
$ ssh 127.0.0.1
Warning: Permanently added '127.0.0.1' (ED25519) to the list of known hosts.
```

That one line is the whole trust model in miniature. The first time, you are asked; afterwards the key is remembered. TLC's version shows the question:

```
The authenticity of host 'remote-sys (192.168.1.4)' can't be established.
RSA key fingerprint is 41:ed:7a:df:23:19:bf:3c:a5:17:bc:61:b3:7f:d9:bb.
Are you sure you want to continue connecting (yes/no)?
```

"This is because the client program has never seen this remote host before. To accept the credentials of the remote host, enter yes when prompted." (TLC p. 189). The fingerprint is the host's public key hash; if it matches what the administrator told you out of band, you are talking to the right machine.

Where it is stored, and what it looks like:

```console
$ cat ~/.ssh/known_hosts | cut -c1-60
|1|QFvppezzaf/GaSte6G7F4WjUPwU=|KwSwII7sewU7sL4ZJFDbfXMmEQA=
```

`|1|` marks a **hashed** hostname (OpenSSH's default, so a stolen `known_hosts` does not leak which hosts you use). That is also why grepping `known_hosts` for a hostname finds nothing — use `ssh-keygen -F host` instead.

The fingerprint of the server's key, computed locally:

```console
$ ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
256 SHA256:IX34JK4yVBwuQMNrAZcFcZErDHy2fHr+uaz5/F68xQc root@instance (ED25519)
$ ssh-keyscan -t ed25519 127.0.0.1 2>/dev/null > scan.pub
$ ssh-keygen -lf scan.pub
256 SHA256:IX34JK4yVBwuQMNrAZcFcZErDHy2fHr+uaz5/F68xQc 127.0.0.1 (ED25519)
```

The same fingerprint from two directions: the key file on the server, and the key the server presents to a client. `ssh-keyscan` does the second half without logging in, which is how administrators pre-seed `known_hosts` for automation.

### When the key changes

If the key it sees does not match `known_hosts`, ssh refuses:

```
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that the RSA host key has just been changed.
...
Host key verification failed.
```

"This message is caused by one of two possible situations. First, an attacker may be attempting a man-in-the-middle attack. This is rare because everybody knows that ssh alerts the user to this. The more likely culprit is that the remote system has been changed somehow; for example, its operating system or SSH server has been reinstalled. In the interests of security and safety, however, the first possibility should not be dismissed out of hand." (TLC p. 190). HLW agrees and adds the practical detail: the message names the offending line number, and "If you don't suspect foul play, just remove the offending line or replace it with the correct public key." (HLW PDF p. 307).

**This is the single most important behaviour to understand about SSH**: it is not a warning you click through. `StrictHostKeyChecking=no` exists for scripts and it means "stop checking the very property SSH was designed for".

## Running commands remotely

`ssh host command` runs one command and returns:

```console
$ ssh -o BatchMode=yes 127.0.0.1 'hostname; whoami; pwd; echo $SHELL'
e2b.local
user
/home/user
/bin/bash
```

Note `echo $SHELL` printed `/bin/bash`, not an empty string — that is discussed under quoting below. Standard input and output pass through, which is what makes pipelines work:

```console
$ printf 'a\nb\n' | ssh -o BatchMode=yes 127.0.0.1 'wc -l'
2
```

That is the basis of HLW's directory-copy idiom: "You can also run pipelines to and from an ssh command as shown in the following example, which copies a directory dir to another host: `$ tar zcvf - dir | ssh remote_host tar zxvf -`" (HLW PDF p. 306). Lesson 20's `tar` with `-` for standard output, lesson 33's connection, and no `scp` involved.

### Quoting: the remote shell is a second shell

This is where people lose hours. The command you pass is *re-parsed* by the remote shell, after your local shell has already had a go at it. TLC's example:

```
[me@linuxbox ~]$ ssh remote-sys 'ls *' > dirlist.txt
```

"Notice the use of the single quotes in the preceding command. This is done because we do not want the pathname expansion performed on the local machine; rather, we want it to be performed on the remote system. Likewise, if we had wanted the output redirected to a file on the remote machine, we could have placed the redirection operator and the filename within the single quotes." (TLC p. 191).

Both halves verified here:

```console
$ ssh -o BatchMode=yes 127.0.0.1 'ls /tmp/s34/globdir/*' > dirlist.txt
$ wc -l < dirlist.txt
2
$ ssh -o BatchMode=yes 127.0.0.1 'ls /tmp/s34/globdir/* > /tmp/s34/remote_dirlist.txt'
$ echo "local dirlist lines: $(wc -l < dirlist.txt)"
local dirlist lines: 2
$ cat /tmp/s34/remote_dirlist.txt
/tmp/s34/globdir/a.txt
/tmp/s34/globdir/b.txt
```

In the first, the redirection is outside the quotes and the file is created **locally**; the glob is inside the quotes and expanded **remotely**. In the second, the redirection is inside the quotes and the file is created **remotely** — the local `dirlist.txt` is untouched.

And the failure mode, with no quotes:

```console
$ ssh -o BatchMode=yes 127.0.0.1 echo globdir/*
globdir/a.txt globdir/b.txt
```

Here the local shell expanded the glob before ssh ever started, so the remote shell received two literal paths. It looks like it worked; it worked for the wrong reason, and it will break the moment the two machines have different files.

Rule: **single-quote the remote command, and put anything that must happen remotely inside the quotes.** When you need to interpolate a local variable, use double quotes and escape the remote ones (`"echo \$HOME"`).

## Tunneling

"Part of what happens when you establish a connection with a remote host via SSH is that an encrypted tunnel is created between the local and remote systems. Normally, this tunnel is used to allow commands typed at the local system to be transmitted safely to the remote system and for the results to be transmitted safely back. In addition to this basic function, the SSH protocol allows most types of network traffic to be sent through the encrypted tunnel, creating a sort of virtual private network (VPN) between the local and remote systems." (TLC p. 191).

Local port forwarding is the everyday form — `-L localport:host:port`:

```console
$ ssh -o BatchMode=yes -N -f -L 8099:127.0.0.1:3000 127.0.0.1
$ curl -s -o /dev/null -w 'via tunnel: %{http_code}\n' http://127.0.0.1:8099/linux
via tunnel: 200
$ ss -tln | grep 8099
LISTEN 0      5       169.254.0.21:8099       0.0.0.0:*
LISTEN 0      128        127.0.0.1:8099       0.0.0.0:*
```

Read it as: "connect to 127.0.0.1:8099 on *this* machine, and it will be forwarded through the SSH connection to 127.0.0.1:3000 **on the other end**". `-N` means no command (just forward), `-f` backgrounds it. The proof is the 200 from lesson 32's Next.js server, reached through a port that exists only because ssh is listening on it.

Why it matters: a service bound to `127.0.0.1` on a remote host — a database, an admin panel, a metrics endpoint — is unreachable from outside by design. `-L` makes it reachable to you, encrypted, without changing the remote firewall. This is the single most useful thing SSH does after remote shells.

## scp and sftp

"OpenSSH includes the file transfer programs scp and sftp" (HLW PDF p. 307). TLC explains the syntax: "The first, scp (secure copy), is used much like the familiar cp program to copy files. The most notable difference is that the source or destination pathnames may be preceded with the name of a remote host, followed by a colon character." (TLC p. 192).

```console
$ echo payload > local.txt
$ scp -q local.txt 127.0.0.1:/tmp/s34/remote_copy.txt && ls -l remote_copy.txt
-rw-r--r-- 1 user user 8 Dec 30 20:43 remote_copy.txt
$ scp -q 127.0.0.1:/etc/hostname ./hostname.txt && cat hostname.txt
e2b.local
$ scp -qr globdir 127.0.0.1:/tmp/s34/globdir_copy && ls globdir_copy
a.txt
b.txt
```

`scp` is `cp` with `host:` prefixes, `-r` for directories, and `-q` to silence the progress meter. "As with ssh, you may apply a username to the beginning of the remote host's name if the desired remote host account name does not match that of the local system." (TLC p. 192) — `bob@remote-sys:document.txt`.

`sftp` is the interactive, resumable, listing-capable alternative: "The second SSH file-copying program is sftp, which, as its name implies, is a secure replacement for the ftp program. … sftp has an important advantage over conventional ftp in that it does not require an FTP server to be running on the remote host. It requires only the SSH server." (TLC p. 192).

Batch mode is what belongs in scripts — commands on stdin, no prompts:

```console
$ printf 'pwd\nls\nget /etc/hostname h2.txt\nquit\n' | sftp -q -b - 127.0.0.1
sftp> pwd
Remote working directory: /home/user
sftp> ls
PYTHON_LIVE
sftp> get /etc/hostname h2.txt
sftp> quit
$ ls h2.txt
h2.txt
```

`get` and `put` are the two verbs you need; `-b -` reads the batch from stdin and makes sftp exit nonzero on failure, which is what a script wants.

**`rsync` is not installed here**, and it is the tool HLW recommends for volume: "If you need more features and flexibility than the offerings of scp and sftp (for example, if you're transferring large numbers of files often), have a look at rsync" (HLW PDF p. 308). Its advantage is that it transfers only differences — worth installing on any machine you administer.

## The server side: sshd_config and host keys

"You shouldn't need to change anything in sshd_config, but it never hurts to check. The file consists of keyword-value pairs, as shown in this fragment" (HLW PDF p. 304):

```
Port 22
#Protocol 2,1
#ListenAddress 0.0.0.0
#ListenAddress ::
HostKey /etc/ssh/ssh_host_key
HostKey /etc/ssh/ssh_host_rsa_key
HostKey /etc/ssh/ssh_host_dsa_key
```

"Lines beginning with # are comments, and many comments in your sshd_config might indicate default values." (HLW PDF p. 304). The options HLW singles out are the ones that matter in practice: `HostKey`, `LogLevel`, `PermitRootLogin`, `SyslogFacility`, `X11Forwarding`. `PermitRootLogin no` is the one-liner every internet-facing server should have — and note that the commented-out defaults in the file are documentation, exactly like lesson 22's `systemctl status` showing the vendor defaults.

Host keys live next to it (HLW Table 10-1, p. 305): `ssh_host_rsa_key`/`.pub`, `ssh_host_dsa_key`/`.pub`, and the version-1 `ssh_host_key`. "Normally you won't need to build the keys because the OpenSSH installation program or your distribution's installation script will do it for you, but you do need to know how to create keys if you plan to use programs like ssh-agent." (HLW PDF p. 305) — `ssh-keygen -t rsa -N '' -f /etc/ssh/ssh_host_rsa_key` is the pattern; `-N ''` means no passphrase, which is right for a host key and wrong for a user key.

Starting the server: "Although most distributions ship with SSH, they usually don't start the sshd server by default. On Ubuntu and Debian, installing the SSH server package creates the keys, starts the server, and adds the startup to the bootup configuration. On Fedora, sshd is installed by default but turned off." (HLW PDF p. 306). Modern practice is lesson 21's `systemctl enable --now ssh`; HLW predates it and shows `chkconfig sshd on` plus `service sshd start`.

The client configuration file is `~/.ssh/config`, and it is worth the five minutes:

```console
$ cat /tmp/s34/sshconfig
Host self
    HostName 127.0.0.1
    User user
$ ssh -F /tmp/s34/sshconfig -o BatchMode=yes self 'echo via config alias'
via config alias
```

`Host` blocks let you type `ssh self` instead of `ssh -p 2222 -i ~/.ssh/deploy_key deploy@10.0.0.5`. Anything you put on the command line can live here, and options are merged in a documented order (command line, user config, system config).

## Network servers in general

HLW's chapter 10 opens with the model every daemon follows: "One feature common to most network servers is that they usually operate as multiple processes. At least one process listens on a network port, and when a new incoming connection is received, the listening process uses fork() to create a new child process, which is then responsible for the new connection." (HLW PDF p. 302). That is lesson 26's `fork` and lesson 33's listening socket in one sentence, and the child "often called a worker process, terminates when the connection is closed".

The historical alternative was `inetd`, "a kind of superserver designed to standardize network port access and interfaces between server programs and network ports" (HLW PDF p. 308), which listened on many ports and started the right program per connection. Its access control was TCP wrappers: `tcpd` checks `/etc/hosts.allow` and `/etc/hosts.deny` before handing the connection over. You will rarely meet either today — but you may meet their config files on an old server, and the idea survives as `systemd` socket activation (lesson 21's `.socket` units).

## Security rules of thumb

HLW's chapter closes with the list worth memorising: "Run as few services as possible. Intruders can't break into services that don't exist on your system." and "Block as much as possible with a firewall." (HLW PDF p. 316). The chronic offenders are named too: `ftpd`, "telnetd, rlogind, rexecd" which "pass remote session data (including passwords) in clear-text form" (HLW PDF p. 318), and `fingerd`.

Connect that to lesson 33: `ss -tlnp` is the audit. Every listener is an attack surface, and the one you do not recognise is the one to investigate. SSH is the exception you keep, on port 22, with `PermitRootLogin no` and keys instead of passwords.

## Why it works

SSH is two things layered: an authenticated, encrypted channel (host keys prove the server; user keys or passwords prove you), and a multiplexer that carries *streams* over that channel. A shell session is one stream; `scp` is one stream carrying a file protocol; `-L` is a stream spliced between a local listening socket and a remote destination socket. Because everything is a stream over one connection, one authenticated session can carry a shell, a file copy and three forwarded ports at once.

The trust is asymmetric and that is the point: the server proves itself with a key you have seen before (TOFU — trust on first use, then verify), and you prove yourself to the server. Neither half is optional.

## When to use what

| Need | Command |
| --- | --- |
| Interactive shell | `ssh user@host` |
| One command | `ssh host 'cmd'` |
| Copy a file | `scp file host:path` |
| Copy a directory | `scp -r dir host:path` |
| Interactive file transfer | `sftp host` |
| Differential sync | `rsync -av src/ host:dst/` |
| Reach a remote-only port | `ssh -L 8099:127.0.0.1:3000 host` |
| Verify a host key | `ssh-keygen -lf key.pub`, `ssh-keyscan host` |
| Find a stored key | `ssh-keygen -F host -f ~/.ssh/known_hosts` |
| Simplify repeated options | `~/.ssh/config` `Host` blocks |

## Limits and failure modes

- **Host key changed** is a security event until proven otherwise; do not blanket `StrictHostKeyChecking=no`.
- **`known_hosts` is hashed** — `grep` will not find a hostname.
- **Quoting is double-parsed**: unquoted globs and variables expand locally, not remotely.
- **`ssh host cmd > file` writes locally**; put the redirection inside the remote quotes to write remotely.
- **`scp` has no resume and no partial-diff**; that is `rsync`.
- **`scp` remote paths are relative to your home** unless absolute — the `:` is the separator, and `-` in a filename can confuse it.
- **`ssh -L` binds to localhost by default**; `-g` (or `GatewayPorts`) exposes it to the network, which is a security decision.
- **A forwarded port exists only while the ssh process lives**; use `-f -N` plus a supervisor, or systemd.
- **`sshd` needs its host keys** and generates them on first start, which can be slow — not a great fit for socket activation.
- **`authorized_keys` is the server side of key auth**; putting a key in `~/.ssh/id_rsa.pub` locally does nothing until it is installed remotely (`ssh-copy-id`).
- **`PermitRootLogin yes` plus passwords is how servers get owned.**

## Connections

- **Lesson 33**'s `ss -tln` showed port 22; this lesson explains what is behind it.
- **Lesson 21**'s systemd manages `sshd`, and socket activation is `inetd` reborn.
- **Lesson 19**'s permissions on `~/.ssh` (700) and key files (600) are what sshd enforces.
- **Lesson 20**'s `tar` with `-` is the other half of the `tar | ssh tar` pipeline.
- **Lesson 30**'s quoting rules are half of the remote-quoting problem; the other half is that there are two shells.
- **Lesson 31**'s arrays and `for` loops are how you drive `scp` over a list of hosts.
- **Lesson 38**'s deploy script is `ssh` + `scp` + a trap around a staging directory.

## Check yourself

1. What two problems does SSH solve that `telnet` did not?
2. Where does a host key go after you answer `yes`, and why is the file unreadable to `grep`?
3. `ssh host 'ls *' > out` — where is `out` created, and where is `*` expanded?
4. Why is `ssh host ls *` a bug even when it appears to work?
5. What does `ssh -N -f -L 8099:127.0.0.1:3000 host` let you do that `curl host:3000` does not?
6. `scp` versus `sftp` versus `rsync` — one sentence each.
7. What does `PermitRootLogin no` prevent?
8. Why is `StrictHostKeyChecking=no` dangerous in a script?

### Answers

1. It authenticates the remote host (defeating man-in-the-middle) and it encrypts the whole session, instead of sending login names and passwords in cleartext.
2. Into `~/.ssh/known_hosts`, stored as a hashed `|1|…` entry, so the hostname does not appear literally and `grep` cannot match it — `ssh-keygen -F host` is the lookup.
3. `out` is created locally (the redirection is outside the quotes) and `*` is expanded remotely (inside the quotes) — which is exactly TLC's example.
4. The local shell expands `*` before ssh runs, so the remote command receives literal filenames from *this* machine's directory; the two hosts rarely have the same files.
5. It forwards a port through the SSH tunnel, so you can reach a service bound to the remote host's `127.0.0.1` — no such service is reachable directly from outside.
6. `scp` is `cp` over SSH for simple copies; `sftp` is an interactive/scriptable file transfer session over SSH; `rsync` transfers only differences and can resume.
7. It stops anyone from logging in as root over SSH, so an attacker needs a normal account *and* a privilege escalation before owning the machine.
8. Because it accepts whatever key is presented, which is precisely the man-in-the-middle attack host key verification exists to detect; it also silently masks a legitimately changed key.

## Exercises

1. Generate a throwaway key with `ssh-keygen -t ed25519 -f /tmp/k -N ''` and read its fingerprint with `ssh-keygen -lf /tmp/k.pub`. Explain what the fingerprint identifies.
2. Run `ssh -o BatchMode=yes 127.0.0.1 'echo $HOME'` and `ssh -o BatchMode=yes 127.0.0.1 "echo \$HOME"` and `ssh -o BatchMode=yes 127.0.0.1 "echo $HOME"`. Only one of them sends a literal `$HOME` to the server — which, and why does it still print a path?
3. Reproduce TLC's two redirections: write `dirlist.txt` locally and then remotely, and prove which file was created where.
4. Set up a `~/.ssh/config` `Host` alias with a `User` and `Port`, and confirm `ssh alias` works without flags.
5. Forward a local port to your local web server with `ssh -L`, fetch a page through it, then kill the tunnel and show the fetch fails.
6. `scp` a directory to another path on the same machine, then do the same with `sftp` batch mode. Compare the number of commands.
7. Add a fake entry to `known_hosts` for a host, try to connect, and read the error. Then remove the entry with `ssh-keygen -R host`.
8. Audit your own machine: `ss -tlnp`, list every listener, and decide for each whether it should be running.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Cleartext is fatal | TLC p. 188 | "These programs, however, suffer from the same fatal flaw that the ftp program does; they transmit all their communications (including login names and passwords) in cleartext. This makes them wholly inappropriate for use in the Internet Age." |
| SSH authenticates the host | TLC p. 188 | "It authenticates that the remote host is who it says it is (thus preventing so-called man-in-the-middle attacks)." |
| SSH encrypts | TLC p. 188 | "It encrypts all of the communications between the local and remote hosts." |
| Two parts, port 22 | TLC p. 188 | "SSH consists of two parts. An SSH server runs on the remote host, listening for incoming connections, by default, on port 22, while an SSH client is used on the local system to communicate with the remote server." |
| OpenSSH packaging | TLC p. 189 | "Most Linux distributions ship an implementation of SSH called OpenSSH from the OpenBSD project. Some distributions include both the client and the server packages by default (for example, Red Hat), while others (such as Ubuntu) supply only the client." |
| Try it against localhost | TLC p. 189 | "If you don’t have a remote system to connect to but want to try these examples, make sure the OpenSSH-server package is installed on your system and use localhost as the name of the remote host. That way, your machine will create network connections with itself." |
| Why the prompt appears | TLC p. 189 | "This is because the client program has never seen this remote host before. To accept the credentials of the remote host, enter yes when prompted." |
| Two causes of a key change | TLC p. 190 | "This message is caused by one of two possible situations. First, an attacker may be attempting a man-in-the-middle attack. This is rare because everybody knows that ssh alerts the user to this. The more likely culprit is that the remote system has been changed somehow; for example, its operating system or SSH server has been reinstalled. In the interests of security and safety, however, the first possibility should not be dismissed out of hand." |
| Quoting for remote expansion | TLC p. 191 | "Notice the use of the single quotes in the preceding command. This is done because we do not want the pathname expansion performed on the local machine; rather, we want it to be performed on the remote system. Likewise, if we had wanted the output redirected to a file on the remote machine, we could have placed the redirection operator and the filename within the single quotes." |
| The tunnel is always there | TLC p. 191 | "Part of what happens when you establish a connection with a remote host via SSH is that an encrypted tunnel is created between the local and remote systems." |
| Traffic through the tunnel | TLC p. 191 | "In addition to this basic function, the SSH protocol allows most types of network traffic to be sent through the encrypted tunnel, creating a sort of virtual private network (VPN) between the local and remote systems." |
| scp is cp with host prefixes | TLC p. 192 | "The first, scp (secure copy), is used much like the familiar cp program to copy files. The most notable difference is that the source or destination pathnames may be preceded with the name of a remote host, followed by a colon character." |
| Username prefix | TLC p. 192 | "As with ssh, you may apply a username to the beginning of the remote host’s name if the desired remote host account name does not match that of the local system." |
| sftp needs only sshd | TLC p. 192 | "sftp has an important advantage over conventional ftp in that it does not require an FTP server to be running on the remote host. It requires only the SSH server." |
| Server processes fork | HLW PDF p. 302 | "One feature common to most network servers is that they usually operate as multiple processes. At least one process listens on a network port, and when a new incoming connection is received, the listening process uses fork() to create a new child process, which is then responsible for the new connection." |
| sshd_config is key-value | HLW PDF p. 304 | "You shouldn’t need to change anything in sshd_config, but it never hurts to check. The file consists of keyword-value pairs, as shown in this fragment" |
| Comments show defaults | HLW PDF p. 304 | "Lines beginning with # are comments, and many comments in your sshd_config might indicate default values." |
| Host keys come free | HLW PDF p. 305 | "Normally you won’t need to build the keys because the OpenSSH installation program or your distribution’s installation script will do it for you, but you do need to know how to create keys if you plan to use programs like ssh-agent." |
| Not started by default | HLW PDF p. 306 | "Although most distributions ship with SSH, they usually don’t start the sshd server by default." |
| Pipe through ssh | HLW PDF p. 306 | "You can also run pipelines to and from an ssh command as shown in the following example, which copies a directory dir to another host" |
| Offending line number | HLW PDF p. 307 | "In any case, the preceding message tells you that the bad key is in line 12 of a user’s known_hosts file" |
| Remove the line | HLW PDF p. 307 | "If you don’t suspect foul play, just remove the offending line or replace it with the correct public key." |
| File transfer clients | HLW PDF p. 307 | "OpenSSH includes the file transfer programs scp and sftp" |
| rsync for volume | HLW PDF p. 308 | "If you need more features and flexibility than the offerings of scp and sftp (for example, if you’re transferring large numbers of files often), have a look at rsync" |
| inetd is a superserver | HLW PDF p. 308 | "One traditional way to simplify the use of servers is with the inetd daemon, a kind of superserver designed to standardize network port access and interfaces between server programs and network ports." |
| Fewer services | HLW PDF p. 316 | "Run as few services as possible. Intruders can’t break into services that don’t exist on your system." |
| Firewall everything | HLW PDF p. 316 | "Block as much as possible with a firewall." |
| Cleartext daemons | HLW PDF p. 318 | "telnetd, rlogind, rexecd All of these pass remote session data (including passwords) in clear-text form." |
