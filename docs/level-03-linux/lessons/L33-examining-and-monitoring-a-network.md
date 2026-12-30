# Examining and monitoring a network

"Even if you're not the system administrator, it's often helpful to examine the performance and operation of a network." (TLC p. 182). This lesson is the toolkit: what a packet is, how it is addressed, how the kernel decides where to send it, and which commands answer "is it up?", "where does it go?", "who is listening?" and "what is actually on the wire?".

Everything here builds on one idea from HLW: a message is chopped into packets, each packet carries a header (addressing) and a payload (your data), and the address has two parts — which machine, and which program on that machine.

## ping: is anything there?

"The most basic network command is ping. The ping command sends a special network packet called an ICMP ECHO_REQUEST to a specified host. Most network devices receiving this packet will reply to it, allowing the network connection to be verified." (TLC p. 182).

"Once started, ping continues to send packets at a specified interval (the default is one second) until it is interrupted." (TLC p. 182). `-c` bounds the count, which is what you always want in a script:

```console
$ ping -c 2 127.0.0.1
--- 127.0.0.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1014ms
rtt min/avg/max/mdev = 0.015/0.029/0.044/0.014 ms
$ ping -c 3 -W 1 169.254.0.22
--- 169.254.0.22 ping statistics ---
3 packets transmitted, 0 received, 100% packet loss, time 2055ms
```

Two facts from that transcript. The loopback answers in microseconds — that is the kernel "talking to itself" (HLW PDF p. 271). And the sandbox's own default gateway does **not** answer ICMP, which is normal and is exactly the case TLC warns about: "It is possible to configure most network devices (including Linux hosts) to ignore these packets. This is usually done for security reasons to partially obscure a host from a potential attacker. It is also common for firewalls to be configured to block ICMP traffic." (TLC p. 182). HLW says the same from the other side: "For security reasons, not all hosts on the Internet respond to ICMP echo request packets, so you might find that you can connect to a website on a host but not get a ping response." (HLW PDF p. 257).

**So a failed ping proves nothing; a successful ping proves a lot.** "A properly performing network will exhibit 0 percent packet loss. A successful "ping" will indicate that the elements of the network (its interface cards, cabling, routing, and gateways) are in generally good working order." (TLC p. 183).

HLW adds the diagnostics that matter more than the on/off:

- "A gap in the sequence numbers, such as the one between 2 and 4, usually means there's some kind of connectivity problem." (HLW PDF p. 257)
- "The round-trip time is the total elapsed time between the moment that the request packet leaves and moment that the response packet arrives." (HLW PDF p. 257)
- Expect "absolutely no packet loss and very low numbers for the round-trip time" on a wired LAN (HLW PDF p. 257).

## traceroute: where does it go?

"The traceroute program (some systems use the similar tracepath program instead) lists all the "hops" network traffic takes to get from the local system to a specified host." (TLC p. 183). It works by sending packets with deliberately tiny TTLs: each router that expires the packet reports itself, so you learn the path one hop at a time — which is lesson 17's TTL field being used as a measuring instrument.

TLC's sample reaches slashdot.org in sixteen hops: "In the output, we can see that connecting from our test system to slashdot.org requires traversing 16 routers." (TLC p. 183). Not every router identifies itself: "For routers that do not provide identifying information (because of router configuration, network congestion, firewalls, etc.), we see asterisks as in the line for hop number 2." (TLC p. 184). The workaround: "In cases where routing information is blocked, we can sometimes overcome this by adding either the -T or -I option to the traceroute command." (TLC p. 184) — TCP or ICMP probes instead of UDP, which often get past a filter that only blocks UDP.

HLW's warning about reading traceroute output is worth keeping: "The output from traceroute can be inconsistent. For example, the replies may time out at a certain step, only to "reappear" in later steps." (HLW PDF p. 258) — routers deprioritise the diagnostic traffic, so a star in the middle is not an outage.

**Neither traceroute nor tracepath exists in this image**, so the hop list in this lesson is the book's, not ours. `ip route get` is the partial substitute available here (below).

## Addresses: what the numbers mean

"Technically, an IP address consists of 4 bytes (or 32 bits), abcd. Bytes a and d are numbers from 1 to 254, and b and c are numbers from 0 to 255." (HLW PDF p. 251). "IP addresses are like postal addresses in some ways. To communicate with another host, your machine must know that other host's IP address." (HLW PDF p. 251).

"The Internet's topology is decentralized; it's made up of smaller networks called subnets." (HLW PDF p. 250) — and a subnet is defined by an address plus a mask, or by CIDR length. HLW's routing discussion turns on the prefix: "It chooses the longest destination prefix that matches." (HLW PDF p. 255).

Private space is where every lab and most home networks live, and the catch is stated plainly: "Hosts on the real Internet know nothing about private subnets and will not send packets to them, so without some help, hosts on private subnets cannot talk to the outside world." (HLW PDF p. 283) — the help being NAT on the router.

## ip: interfaces and routes

"The ip program is a multipurpose network configuration tool that makes use of the full range of networking features available in modern Linux kernels. It replaces the earlier and now deprecated ifconfig program." (TLC p. 184).

```console
$ ip a
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00
    inet 127.0.0.1/8 scope host lo
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc pfifo_fast state UP group default qlen 1000
    link/ether 02:fc:00:00:00:05 brd ff:ff:ff:ff:ff:ff
    inet 169.254.0.21/30 brd 169.254.0.23 scope global eth0
    inet6 fe80::fc:ff:fe00:5/64 scope link
$ ip route
default via 169.254.0.22 dev eth0
169.254.0.20/30 dev eth0 proto kernel scope link src 169.254.0.21
```

"In the preceding example, we see that our test system has two network interfaces. The first, called lo, is the loopback interface, a virtual interface that the system uses to "talk to itself," and the second, called eth0, is the Ethernet interface." (TLC p. 184). Same two here, with a `/30` link-local address typical of a container network instead of a `/24` LAN address.

"When performing casual network diagnostics, the important things to look for are the presence of the word UP in the first line for each interface, indicating that the network interface is enabled, and the presence of a valid IP address in the inet field on the third line." (TLC p. 184). HLW adds the second flag: "The lines containing UP and RUNNING tell you that the interface is working." (HLW PDF p. 260).

`ip -br a` is the one-line version, and it is what belongs in a script:

```console
$ ip -br a
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0             UP             169.254.0.21/30 fe80::fc:ff:fe00:5/64
```

Note `lo` reports `UNKNOWN` — that is normal for loopback and not an error; `state UNKNOWN` on a loopback interface is a red herring that costs people an hour.

### Reading the routing table

Two routes here, and they demonstrate the whole rule:

```console
$ ip route
default via 169.254.0.22 dev eth0
169.254.0.20/30 dev eth0 proto kernel scope link src 169.254.0.21
```

`169.254.0.20/30` is directly connected (`scope link`, no gateway): anything inside `/30` is reached by ARP on `eth0`. Everything else matches `default` and is handed to `169.254.0.22`. HLW's `route -n` output shows the same structure with a `G` flag marking gateway routes: "for 10.23.2.0/24, there is no G in Flags, indicating that the network is directly connected in some way" (HLW PDF p. 255).

Which route wins when both match? "It chooses the longest destination prefix that matches." (HLW PDF p. 255) — `/30` beats `/0`, always. That is why adding a specific route is safe and why a wrong default route only breaks traffic that has no better match.

`ip route get <addr>` shows the decision for one destination: which route, which source address, which interface. It is the fastest way to answer "how *would* this get there?" without sending anything.

## netstat and its successors

"The netstat program is used to examine various network settings and statistics. Through the use of its many options, we can look at a variety of features in our network setup." (TLC p. 184). TLC's `netstat -ie` examines the interfaces; HLW's `netstat -nt`, `-ntl` and `-tan` examine connections: "The Local Address and Foreign Address fields show connections from your machine's point of view" (HLW PDF p. 273), and a listening socket appears as `0.0.0.0:80` with state `LISTEN`.

**`netstat` is not installed here** (it is deprecated in favour of `ss`, which reads the same kernel data faster). Same information:

```console
$ ss -tln
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      511          0.0.0.0:3000       0.0.0.0:*
LISTEN 0      4096         0.0.0.0:111        0.0.0.0:*
LISTEN 0      4096               *:49983            *:*
LISTEN 0      4096               *:22               *:*
```

That is this lesson's own environment: port 3000 is the Next.js preview server, 22 is sshd, 111 is rpcbind. `0.0.0.0:3000` means "any interface"; a `127.0.0.1:...` line would mean localhost only — HLW's point that "A server can restrict the access to certain interfaces" (HLW PDF p. 274).

Add `-p` to see the process, which is the answer to the only question that usually matters:

```console
$ ss -tlnp | sed -n 2p
LISTEN 0      511          0.0.0.0:3000       0.0.0.0:*    users:(("next-server (v1",pid=173980,fd=21))
```

`ss` also filters with expressions rather than flags: `ss -tln 'sport = :3000'` shows one listener, and `ss -tn state established` shows live connections. `ss -s` prints a one-screen summary (`Total: 53`, `TCP: 54 (estab 2, closed 48, ...)`) which is the fastest way to spot a connection leak.

"A remote host connecting to your machine on a well-known port implies that a server on your local machine is listening on this port." (HLW PDF p. 274) — and `ss -tlnp` tells you which server.

## Ports, services and privileges

"TCP provides for multiple network applications on one machine by means of network ports. A port is just a number." (HLW PDF p. 272): the IP address is the building, the port is the mailbox.

Ports have conventions, and the conventional list is a file:

```console
$ grep -E '^(ssh|http|domain)\b' /etc/services | head -3
ssh		22/tcp				# SSH Remote Login Protocol
domain		53/tcp				# Domain Name Server
http		80/tcp		www		# WorldWideWeb HTTP
```

The privilege rule is worth knowing before you write a service: "On Linux, only processes running as the superuser can use ports 1 through 1023. All user processes may listen on and create connections from ports 1024 and up." (HLW PDF p. 275). That is why a hand-started web server gets 8080 or 3000, and why systemd's `CAP_NET_BIND_SERVICE` (lesson 21) exists.

TCP versus UDP in one sentence each: "Where TCP is like having a telephone conversation, UDP is like sending a letter, telegram, or instant message (except that instant messages are more reliable)." (HLW PDF p. 276). DNS and NTP use UDP; HTTP, SSH and everything you care about losing bytes in uses TCP.

## Names: /etc/hosts, resolv.conf, nsswitch

"One of the final basic tasks in any network configuration is hostname resolution with DNS." (HLW PDF p. 268). "On most systems, you can override hostname lookups with the /etc/hosts file." (HLW PDF p. 269):

```console
$ cat /etc/hosts
127.0.0.1        localhost
::1              localhost ip6-localhost ip6-loopback
127.0.1.1        e2b.local
192.0.2.1        events.e2b.local
$ getent hosts e2b.local
127.0.1.1       e2b.local
$ cat /etc/resolv.conf
nameserver 8.8.8.8
```

The order in which these are consulted is not magic; it is a file. "Putting files ahead of dns here ensures that your system checks the /etc/hosts file for the hostname of your requested IP address before asking the DNS server." (HLW PDF p. 271) — that line lives in `/etc/nsswitch.conf` as `hosts: files dns`. Swap it and a hosts entry stops winning, which is the classic "my /etc/hosts change had no effect" bug.

`getent hosts` is the tool that shows what the *resolver* returns, using the same order as applications — unlike `ping name` or `curl`, it does not add its own behaviour. HLW's `host` command is the DNS-only view, and it is missing here; `getent hosts` is the substitute.

HLW's advice on `/etc/hosts` hygiene is blunt: "Don't put anything in there to boost performance; doing so will burn you later." (HLW PDF p. 271), with the rule of thumb that a host with a DNS entry has no business in `/etc/hosts`.

## Who owns a connection: lsof, and `ss -p`

HLW's lsof section: "In Chapter 8, you learned that lsof can track open files, but it can also list the programs currently using or listening to ports." (HLW PDF p. 310), filtered as `lsof -i`, `lsof -i:port`, `lsof -iTCP:80`, and with `-n -P` to stop it reverse-resolving everything: "Use the -n option to disable name resolution" (HLW PDF p. 311).

**`lsof` is missing in this image**, and `ss -p` covers the important half (`ss -tlnp` above). For the "which process holds this file" half, `/proc/*/fd` is the fallback that always exists.

## Watching the wire: tcpdump

"If you need to see exactly what's crossing your network, tcpdump puts your network interface card into promiscuous mode and reports on every packet that crosses the wire." (HLW PDF p. 312). Filters are built from primitives — `tcp`, `udp`, `port 80`, `host x`, `net n` — combined with `and`, `or`, `!` and parentheses. "If you plan to do any serious work with tcpdump, make sure to read the manual page, especially the section that describes the primitives." (HLW PDF p. 313).

HLW's ethics note is not optional reading: capture only your own traffic, and be careful, because "you can also make tcpdump print the entire packet contents" (HLW PDF p. 313).

**tcpdump is not installed here** (and promiscuous mode needs root anyway), so this lesson demonstrates the *idea* with tools that are: `ss` for the connection table, `nc` for a synthetic stream, and `curl` for a request.

## netcat: the network swiss army knife

"netcat can connect to remote TCP/UDP ports, specify a local port, listen on ports, scan ports, redirect standard I/O to and from network connections, and more." (HLW PDF p. 314).

Listen on one side, connect on the other:

```console
$ ( printf 'hello from listener\n' | nc -l -p 45001 -q 1 & ); sleep 0.5; nc -q 1 127.0.0.1 45001
hello from listener
```

Two processes, one TCP connection, and standard I/O on both ends — which is why netcat is the shortest possible test of "is this port reachable and does it speak". The `-q 1` is a GNU-netcat convenience: quit one second after EOF. HLW warns about the alternative behaviour: "netcat only terminates when the other side of the connection ends the connection, which can confuse things if you redirect standard input to netcat." (HLW PDF p. 314).

A port scan in four lines of shell, using `-z` (zero-I/O probe):

```console
$ for p in 22 3000 45001; do nc -z -w1 127.0.0.1 $p && echo "port $p open" || echo "port $p closed"; done
port 22 open
port 3000 open
port 45001 closed
```

That is the manual version of what Nmap automates: "The Network Mapper (Nmap) program scans all ports on a machine or network of machines looking for open ports, and it lists the ports it finds." (HLW PDF p. 314). Nmap is not installed here, and scanning networks you do not own is both rude and often illegal.

Connecting where no protocol exists gives a clear failure, which is itself a useful diagnostic:

```console
$ curl -s -m 2 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:49999; echo "rc=$?"
000
rc=7
```

`rc=7` is curl's "couldn't connect" — the port is closed or nothing is listening. Compare `curl` to a port that *is* open: `curl -s -o /dev/null -w '%{http_code}' localhost:3000` returns `200` because lesson 32's Next.js server is there.

## Sockets: what a connection actually is

HLW's last two sections are the conceptual payoff. "sockets bridge the gap between the kernel's transport layer and the user-space application layer" (HLW PDF p. 319), and a server uses two of them: "Notice that this type of server involves two kinds of sockets: a listening socket and a socket for reading and writing." (HLW PDF p. 320). The master process `accept()`s a connection — which *creates* the read/write socket — then `fork()`s a child to serve it, while the listening socket stays put. That is lesson 26's fork plus lesson 18's file descriptors, applied to the network.

Not all sockets involve the network:

```console
$ ss -xl | head -4
Netid State  Recv-Q Send-Q                              Local Address:Port   Peer Address:Port
u_str LISTEN 0      0                            /run/systemd/private 416               * 0
u_str LISTEN 0      0      /run/systemd/userdb/io.systemd.DynamicUser 418               * 0
$ ls -l /run/systemd/private
srwx------ 1 root root 0 Jun 15  2026 /run/systemd/private
```

"Processes can use regular IP networking over localhost (127.0.0.1) to communicate, but instead, typically use a special kind of socket, which we briefly touched upon in Chapter 3, called a Unix domain socket." (HLW PDF p. 321). The `s` in `srwx------` is lesson 19's file-type letter, and the permissions on the socket file are the access control: "First, they allow developers the option to use special socket files in the filesystem to control access, so any process that doesn't have access to a socket file can't use it." (HLW PDF p. 322).

"It's important to remember that a Unix domain socket is not a network socket, and there's no network behind one." (HLW PDF p. 322) — no IP address, no route, no firewall. And the performance reason: "because the Linux kernel does not have to go through the many layers of its networking subsystem when working with Unix domain sockets, performance tends to be much better." (HLW PDF p. 322). That is why D-Bus, systemd's journal, Docker's daemon and PostgreSQL's local connections all use them.

`ss -x` lists them; `ss -xl` restricts to listeners. The named ones have a path, the anonymous ones show as `*` — "You can identify the unnamed ones because you'll see socket in the NAME output column." (HLW PDF p. 323), which is what `lsof` prints.

## NetworkManager and configuration, in one paragraph

HLW spends several sections on how addresses get configured, and the shape of the story is worth one paragraph because it explains why the files you find depend on the machine. "NetworkManager is a daemon that the system starts upon boot." (HLW PDF p. 264) — it watches for interface events, picks a connection from its list, and applies DHCP, Wi-Fi credentials and DNS together. Its configuration lives in `/etc/NetworkManager`, per-connection files in `/etc/NetworkManager/system-connections`, and interface-specific policies in `NetworkManager.conf`. On servers you may still find `ifup`/`ifdown` and `/etc/network/interfaces`, or `ifcfg-*` files on Red Hat systems. HLW's whole argument is that manual configuration does not scale to laptops that join different networks, which is why a manager exists at all — and that argument is why the commands in this lesson mostly *inspect* rather than *configure*.

## Why it works

Every command in this lesson reads a small number of kernel tables. `ip a` dumps interface configuration; `ip route` dumps the forwarding table the kernel consults for each packet; `ss` asks the socket layer for its connection table (which is why `netstat` is redundant); `ss -x` asks the same layer about the local socket namespace. `ping` and `traceroute` are the only ones that *send* anything, and they send ICMP — the diagnostic protocol of lesson 17.

That is also the debugging order: interface up? address present? route exists? port listening? process identified? packets visible? Each step is one command, and the first "no" is your bug.

## When to use what

| Question | Command |
| --- | --- |
| Is the link up, with an address? | `ip a`, `ip -br a` |
| Where would a packet go? | `ip route`, `ip route get ADDR` |
| Is the host reachable? | `ping -c 3` |
| Which path? | `traceroute` / `tracepath` |
| What is listening? | `ss -tlnp` (or `netstat -tlnp`) |
| Who owns this connection? | `ss -tp`, `lsof -i` |
| Is this port open? | `nc -z host port`, `curl` |
| What is on the wire? | `tcpdump -i eth0` |
| What does the name resolve to? | `getent hosts`, `host`, `dig` |
| Which local sockets exist? | `ss -x` |

## Limits and failure modes

- **A failed ping proves nothing** — ICMP is blocked routinely; a hung ping and a filtered ping look identical.
- **Successive `ping` counts are not a guarantee** of application reachability: TCP could still be refused.
- **traceroute stars are not outages**; routers deprioritise or drop diagnostics.
- **`lo` reporting `state UNKNOWN` is normal.**
- **A listening `0.0.0.0` versus `127.0.0.1` socket** decides whether the network can reach your service at all.
- **Below port 1024 needs privilege** (or a capability).
- **`/etc/hosts` only wins if `nsswitch.conf` says `files` before `dns`.**
- **`netstat`, `ifconfig`, `route` are deprecated/gone** on modern images; `ss` and `ip` are the replacements, and the flags are *not* the same.
- **Promiscuous capture needs root** and may be blocked in a container.
- **Scanning hosts you do not own is hostile** and often illegal.
- **Unix sockets are files**: permission bits decide who may connect, and a stale socket file after a crash is why services fail to restart.

## Connections

- **Lesson 17**'s IP/TCP headers are what every tool here displays; TTL is what traceroute manipulates.
- **Lesson 18**'s file descriptors and `/proc` are what `ss` and `lsof` read.
- **Lesson 19**'s file types include `s` for socket and `p` for fifo — both revisited here.
- **Lesson 21**'s `CAP_NET_BIND_SERVICE` is why services can have low ports without root.
- **Lesson 26**'s `fork`/`exec` is exactly what a listening server does with `accept()`.
- **Lesson 32**'s `nc -l -p …` and fifos are the local half of this story: one couples processes, the other couples hosts.
- **Lesson 34** puts SSH on top of all of it.

## Check yourself

1. Why is a failed `ping` not evidence that a host is down?
2. What does `ping` print that a single "reply" does not?
3. `ip route` shows `default via 169.254.0.22` and `169.254.0.20/30 … scope link`. Which wins for `169.254.0.21`?
4. `ss -tln` shows `0.0.0.0:3000` and `127.0.0.1:53`. What is the practical difference?
5. Why can a normal user listen on port 8080 but not on port 80?
6. What does `getent hosts` show that `ping` conceals?
7. In one sentence, what is a Unix domain socket, and one reason to prefer it?
8. Why is `ss -x` a different list from `ss -tn`?

### Answers

1. Because ICMP echo is commonly blocked by firewalls and by hardening, and hosts that answer TCP perfectly well may ignore ICMP entirely.
2. Packet loss percentage, gap in sequence numbers, and round-trip statistics (min/avg/max/mdev) — the difference between "works" and "works reliably".
3. The `/30` route: the kernel picks the longest matching prefix, and `/30` is 30 bits against `default`'s 0.
4. `0.0.0.0:3000` is reachable from any interface and any remote host; `127.0.0.1:53` is reachable only from the same machine.
5. Ports 1–1023 are privileged; binding them requires root or `CAP_NET_BIND_SERVICE`.
6. The resolver's answer, using the configured order (`files` then `dns`), without exposing network behaviour — so a stale `/etc/hosts` entry is visible instead of hidden behind a timeout.
7. A socket with a path in the filesystem, used for local IPC only, with no IP layer — faster, and access-controllable by file permissions.
8. `ss -tn` lists TCP connections over IP; `ss -x` lists Unix domain sockets, which never touch the network.

## Exercises

1. `ip -br a`, `ip route`, `ss -tln` on your own machine. Write one sentence per line of output explaining what it is.
2. Ping your default gateway and `127.0.0.1` five times each. Compare loss and RTT, and explain any difference.
3. Use `ip route get 8.8.8.8` and `ip route get 127.0.0.1`. Explain the two answers.
4. Run `ss -tln` before and after starting a local server on port 8000. What changed?
5. Start `nc -l -p 45000` in one terminal and `nc 127.0.0.1 45000` in another. Type a line, then ctrl-D, then ctrl-C. Explain what ends when.
6. Scan ports 1–1024 of `127.0.0.1` with `nc -z -w1` in a `for` loop, but time it first and decide whether a real scanner would be better.
7. Find a Unix socket on your system with `ss -xl`, `ls -l` it, and explain what its permission bits protect.
8. Add an entry to `/etc/hosts` for a fake name, verify with `getent hosts`, then remove it and verify again.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Inspecting is useful to everyone | TLC p. 182 | "Even if you’re not the system administrator, it’s often helpful to examine the performance and operation of a network." |
| ping sends ICMP echo | TLC p. 182 | "The most basic network command is ping. The ping command sends a special network packet called an ICMP ECHO_REQUEST to a specified host. Most network devices receiving this packet will reply to it, allowing the network connection to be verified." |
| ICMP may be blocked | TLC p. 182 | "It is possible to configure most network devices (including Linux hosts) to ignore these packets. This is usually done for security reasons to partially obscure a host from a potential attacker. It is also common for firewalls to be configured to block ICMP traffic." |
| ping repeats until stopped | TLC p. 182 | "Once started, ping continues to send packets at a specified interval (the default is one second) until it is interrupted." |
| 0 percent loss is normal | TLC p. 183 | "A properly performing network will exhibit 0 percent packet loss. A successful “ping” will indicate that the elements of the network (its interface cards, cabling, routing, and gateways) are in generally good working order." |
| traceroute lists hops | TLC p. 183 | "The traceroute program (some systems use the similar tracepath program instead) lists all the “hops” network traffic takes to get from the local system to a specified host." |
| Sixteen routers | TLC p. 183 | "In the output, we can see that connecting from our test system to slashdot.org requires traversing 16 routers." |
| Asterisks | TLC p. 184 | "For routers that do not provide identifying information (because of router configuration, network congestion, firewalls, etc.), we see asterisks as in the line for hop number 2." |
| -T and -I | TLC p. 184 | "In cases where routing information is blocked, we can sometimes overcome this by adding either the -T or -I option to the traceroute command." |
| ip replaces ifconfig | TLC p. 184 | "The ip program is a multipurpose network configuration tool that makes use of the full range of networking features available in modern Linux kernels. It replaces the earlier and now deprecated ifconfig program." |
| lo and eth0 | TLC p. 184 | "In the preceding example, we see that our test system has two network interfaces. The first, called lo, is the loopback interface, a virtual interface that the system uses to “talk to itself,” and the second, called eth0, is the Ethernet interface." |
| What to look for | TLC p. 184 | "When performing casual network diagnostics, the important things to look for are the presence of the word UP in the first line for each interface, indicating that the network interface is enabled, and the presence of a valid IP address in the inet field on the third line." |
| netstat's purpose | TLC p. 184 | "The netstat program is used to examine various network settings and statistics." |
| Packets | HLW PDF p. 247 | "A computer transmits data over a network in small chunks called packets, which consist of two parts: a header and a payload." |
| Packets interleave | HLW PDF p. 248 | "Packets allow a host to communicate with others “simultaneously,” because hosts can send, receive, and process packets in any order, regardless of where they came from or where they’re going." |
| Network stack | HLW PDF p. 248 | "A fully functioning network includes a full set of network layers called a network stack." |
| IPv4 basis | HLW PDF p. 250 | "The Internet as we currently know it is based on the Internet Protocol, version 4 (IPv4), though version 6 (IPv6) is gaining adoption." |
| Subnets | HLW PDF p. 250 | "The Internet’s topology is decentralized; it’s made up of smaller networks called subnets." |
| Address is four bytes | HLW PDF p. 251 | "Technically, an IP address consists of 4 bytes (or 32 bits), abcd." |
| Addresses are postal | HLW PDF p. 251 | "IP addresses are like postal addresses in some ways. To communicate with another host, your machine must know that other host’s IP address." |
| Longest prefix wins | HLW PDF p. 255 | "It chooses the longest destination prefix that matches." |
| No G means directly connected | HLW PDF p. 255 | "for 10.23.2.0/24, there is no G in Flags, indicating that the network is directly connected in some way" |
| ping explained | HLW PDF p. 256 | "ping (see http://ftp.arl.mil/~mike/ping.html) is one of the most basic network debugging tools. It sends ICMP echo request packets to a host that ask a recipient host to return the packet to the sender." |
| Sequence gaps | HLW PDF p. 257 | "A gap in the sequence numbers, such as the one between 2 and 4, usually means there’s some kind of connectivity problem." |
| RTT definition | HLW PDF p. 257 | "The round-trip time is the total elapsed time between the moment that the request packet leaves and moment that the response packet arrives." |
| Not all hosts answer | HLW PDF p. 257 | "For security reasons, not all hosts on the Internet respond to ICMP echo request packets, so you might find that you can connect to a website on a host but not get a ping response." |
| traceroute is ICMP-based | HLW PDF p. 257 | "The ICMP-based program traceroute will come in handy when you reach the material on routing later in this chapter." |
| traceroute is inconsistent | HLW PDF p. 258 | "The output from traceroute can be inconsistent. For example, the replies may time out at a certain step, only to “reappear” in later steps." |
| host resolves names | HLW PDF p. 258 | "To find the IP address behind a domain name, use the host command" |
| MAC addresses | HLW PDF p. 259 | "All devices on an Ethernet network have a Media Access Control (MAC) address, sometimes called a hardware address." |
| Frames | HLW PDF p. 259 | "Devices on an Ethernet network send messages in frames, which are wrappers around the data sent." |
| UP and RUNNING | HLW PDF p. 260 | "The lines containing UP and RUNNING tell you that the interface is working." |
| NetworkManager is a daemon | HLW PDF p. 264 | "NetworkManager is a daemon that the system starts upon boot." |
| DNS is a basic task | HLW PDF p. 268 | "One of the final basic tasks in any network configuration is hostname resolution with DNS." |
| /etc/hosts overrides | HLW PDF p. 269 | "On most systems, you can override hostname lookups with the /etc/hosts file." |
| files before dns | HLW PDF p. 271 | "Putting files ahead of dns here ensures that your system checks the /etc/hosts file for the hostname of your requested IP address before asking the DNS server." |
| hosts hygiene | HLW PDF p. 271 | "Don’t put anything in there to boost performance; doing so will burn you later." |
| loopback loops back | HLW PDF p. 271 | "The lo interface is a virtual network interface called the loopback because it “loops back” to itself." |
| Ports are numbers | HLW PDF p. 272 | "TCP provides for multiple network applications on one machine by means of network ports. A port is just a number." |
| Local/foreign view | HLW PDF p. 273 | "The Local Address and Foreign Address fields show connections from your machine’s point of view" |
| Listening implies a server | HLW PDF p. 274 | "A remote host connecting to your machine on a well-known port implies that a server on your local machine is listening on this port." |
| Interface restriction | HLW PDF p. 274 | "A server can restrict the access to certain interfaces" |
| Privileged ports | HLW PDF p. 275 | "On Linux, only processes running as the superuser can use ports 1 through 1023. All user processes may listen on and create connections from ports 1024 and up." |
| TCP vs UDP | HLW PDF p. 276 | "Where TCP is like having a telephone conversation, UDP is like sending a letter, telegram, or instant message (except that instant messages are more reliable)." |
| Private addresses need help | HLW PDF p. 283 | "Hosts on the real Internet know nothing about private subnets and will not send packets to them, so without some help, hosts on private subnets cannot talk to the outside world." |
| lsof lists ports | HLW PDF p. 310 | "In Chapter 8, you learned that lsof can track open files, but it can also list the programs currently using or listening to ports." |
| lsof -n | HLW PDF p. 311 | "Use the -n option to disable name resolution" |
| tcpdump promiscuous | HLW PDF p. 312 | "If you need to see exactly what’s crossing your network, tcpdump puts your network interface card into promiscuous mode and reports on every packet that crosses the wire." |
| Read the manual | HLW PDF p. 313 | "If you plan to do any serious work with tcpdump, make sure to read the manual page, especially the section that describes the primitives." |
| tcpdump contents | HLW PDF p. 313 | "you can also make tcpdump print the entire packet contents" |
| netcat capabilities | HLW PDF p. 314 | "netcat can connect to remote TCP/UDP ports, specify a local port, listen on ports, scan ports, redirect standard I/O to and from network connections, and more." |
| netcat termination | HLW PDF p. 314 | "netcat only terminates when the other side of the connection ends the connection, which can confuse things if you redirect standard input to netcat." |
| Nmap scans ports | HLW PDF p. 314 | "The Network Mapper (Nmap) program scans all ports on a machine or network of machines looking for open ports, and it lists the ports it finds." |
| Sockets bridge kernel and app | HLW PDF p. 319 | "sockets bridge the gap between the kernel’s transport layer and the user-space application layer" |
| Two sockets | HLW PDF p. 320 | "Notice that this type of server involves two kinds of sockets: a listening socket and a socket for reading and writing." |
| Local sockets instead of TCP | HLW PDF p. 321 | "Processes can use regular IP networking over localhost (127.0.0.1) to communicate, but instead, typically use a special kind of socket, which we briefly touched upon in Chapter 3, called a Unix domain socket." |
| Not a network socket | HLW PDF p. 322 | "It’s important to remember that a Unix domain socket is not a network socket, and there’s no network behind one." |
| Filesystem access control | HLW PDF p. 322 | "First, they allow developers the option to use special socket files in the filesystem to control access, so any process that doesn’t have access to a socket file can’t use it." |
| Performance | HLW PDF p. 322 | "Second, because the Linux kernel does not have to go through the many layers of its networking subsystem when working with Unix domain sockets, performance tends to be much better." |
| Unnamed sockets appear as socket | HLW PDF p. 323 | "You can identify the unnamed ones because you’ll see socket in the NAME output column." |
