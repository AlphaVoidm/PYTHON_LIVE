# Devices and mounts: everything is a file, and the minor number decides

"It is easy to manipulate most devices on a Unix system because the kernel presents many of the device I/O interfaces to user processes as files." (HLW PDF p. 65). That sentence is the whole chapter. A disk, a terminal, a printer and a random-number generator all appear in `/dev` as names you can `ls`, `cat` and redirect into — and the *only* thing that distinguishes them is two integers baked into the file.

```console
$ ls /dev | wc -l
128
$ ls -l /dev | awk '{print substr($1,1,1)}' | sort | uniq -c
      9 b
    106 c
      6 d
      7 l
      1 t
```

Nine block devices, 106 character devices, plus directories and symlinks. "If this character is b, c, p, or s, the file is a device." (HLW PDF p. 66) — block, character, pipe, socket. Lesson 7 already met the `p` (a FIFO you can `mkfifo`) and the `s` (a Unix socket); this lesson is about the first two.

| first char | kind | example here | HLW |
| --- | --- | --- | --- |
| `b` | block | `/dev/vda` | "Programs access data from a block device in fixed chunks." |
| `c` | character | `/dev/null` | "Character devices work with data streams." |
| `p` | pipe | `mkfifo p` | "Named pipes are like character devices, with another process at the other end of the I/O stream instead of a kernel driver." |
| `s` | socket | (not in `/dev` here) | "Socket files represent Unix domain sockets" |

```console
$ ls -l /dev/vda /dev/loop0 /dev/null /dev/tty
brw------- 1 root root 254,   0 Jun 15  2026 /dev/vda
brw------- 1 root root   7,   0 Jun 15  2026 /dev/loop0
crw-rw-rw- 1 root root   1,   3 Jun 15  2026 /dev/null
crw-rw-rw- 1 root root   5,   0 Jun 15  2026 /dev/tty
```

## Major and minor: the numbers are the device

"The numbers before the dates in the first two lines of Example 3-1 are the major and minor device numbers that help the kernel identify the device." (HLW PDF p. 67). The major number picks the *driver*; the minor number picks *which thing* that driver talks to. Nothing else about the file matters.

That claim is testable, and `mknod` is the test. "The mknod command creates one device." (HLW PDF p. 66) — actually p. 75: "The mknod command creates one device. You must know the device name as well as its major and minor numbers." (HLW PDF p. 75). Five character devices were created in `/tmp/dv`, all with major 1 and only the minor changed:

```console
$ sudo mknod null c 1 3 && sudo chmod 666 null
$ sudo mknod zero c 1 5 && sudo chmod 666 zero
$ sudo mknod full c 1 7 && sudo chmod 666 full
$ sudo mknod urandom c 1 9 && sudo chmod 666 urandom
$ sudo mknod nomap c 1 200 && sudo chmod 666 nomap
$ ls -l null zero full urandom nomap
crw-rw-rw- 1 root root 1,   7 Dec 30 18:22 full
crw-rw-rw- 1 root root 1, 200 Dec 30 18:22 nomap
crw-rw-rw- 1 root root 1,   3 Dec 30 18:22 null
crw-rw-rw- 1 root root 1,   9 Dec 30 18:22 urandom
crw-rw-rw- 1 root root 1,   5 Dec 30 18:22 zero
```

Five files, identical mode and owner, and five completely different behaviours:

```console
$ echo "swallowed" > null; echo "write status=$?"; wc -c < null
write status=0
0
$ head -c 4 zero | od -An -c
  \0  \0  \0  \0
$ echo x > full; echo "write status=$?"
bash: line 4: echo: write error: No space left on device
write status=1
$ head -c 4 urandom | od -An -tx1
 36 41 49 36
$ head -c 4 nomap; echo "read status=$?"
head: cannot open 'nomap' for reading: No such device or address
read status=1
```

- `1:3` is `/dev/null`: the kernel ignores whatever you write, and reads return EOF immediately ("the kernel decides what to do with any data written to this device" — HLW PDF p. 66).
- `1:5` is `/dev/zero`: an endless stream of zero bytes — the source `dd` uses to make files full of nothing.
- `1:7` is `/dev/full`: every write fails with `ENOSPC`. It exists precisely so that programs can be tested against a "disk full" error without filling a disk.
- `1:9` is `/dev/urandom`: four random bytes, different every time.
- `1:200` has **no driver registered** for that minor, so `open()` fails with `ENXIO` — "No such device or address". The file exists, is readable and writable by everyone, and is still unusable.

You can read the numbers back in hex, which is what `stat` and `ls` disagree about cosmetically:

```console
$ stat -c '%t:%T %F %n' null zero full urandom
1:3 character special file null
1:5 character special file zero
1:7 character special file full
1:9 character special file urandom
```

`%t`/`%T` are major:minor in **hexadecimal**; `ls -l` prints them in decimal. They agree here because the values are small. For a real device like `/dev/vda`, `254:0` decimal is `fe:0` in `stat`.

"Similar devices usually have the same major number" (HLW PDF p. 67), which is why `null`, `zero`, `full` and `urandom` all share major 1 — that major is "the memory/misc character driver", and the minors are the individual personalities.

## Finding the numbers the kernel knows about

"Run cat /proc/devices to see the block and character devices for which your system currently has drivers." (HLW PDF p. 70):

```console
$ head -12 /proc/devices
Character devices:
  1 mem
  4 /dev/vc/0
  4 tty
  4 ttyS
  5 /dev/tty
  5 /dev/console
  5 /dev/ptmx
  7 vcs
 10 misc
 13 input
128 ptm
```

Major 1 is `mem` — exactly the driver the four working nodes above were talking to. This file is the kernel's registry of major numbers currently claimed by loaded drivers, which is why the `/dev` directory can contain a node that no longer works (driver unloaded) and why a driver can exist with no node (see the loop devices below).

`lsblk` is the friendly view of the block side, and it agrees with `/sys` down to the byte:

```console
$ lsblk
NAME MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vda  254:0    0 21.8G  0 disk /
$ lsblk -b -o NAME,MAJ:MIN,SIZE,TYPE,MOUNTPOINT | head -3
NAME MAJ:MIN        SIZE TYPE MOUNTPOINT
vda  254:0   23446159360 disk /
```

## sysfs: the device's family tree

"The base path for devices is /sys/devices." (HLW PDF p. 67). `/sys/block` is the shortcut, and "those are just symbolic links; run ls -l /sys/block to reveal the true sysfs paths" (HLW PDF p. 68):

```console
$ ls -l /sys/block/ | tail -2
lrwxrwxrwx 1 root root 0 Dec 30 18:22 loop7 -> ../devices/virtual/block/loop7
lrwxrwxrwx 1 root root 0 Dec 30 18:22 vda -> ../devices/platform/LNRO0005:01/virtio1/block/vda
$ readlink -f /sys/block/vda
/sys/devices/platform/LNRO0005:01/virtio1/block/vda
$ cat /sys/block/vda/dev
254:0
$ cat /sys/block/vda/size
45793280
$ echo $(( $(cat /sys/block/vda/size) * 512 ))
23446159360
```

"Running cat dev in this directory displays the numbers 8:0, which happen to be the major and minor device numbers of /dev/sda." (HLW PDF p. 68) — on this machine it is `254:0`, and the number matches `/dev/vda`'s `ls -l` entry. `size` is in 512-byte sectors (a fixed kernel unit, not the filesystem's block size), and multiplying gives exactly `lsblk`'s byte count. That three-way agreement — `/dev` node, `/sys` attribute, `lsblk` output — is how you prove you are looking at the same device.

There are **eight loop devices** in `/sys/block` but `/dev/loop0` is the only loop node with data behind it, and `losetup` is not installed. Loop devices are how the book mounts an ISO file as if it were a disc (see below); here the driver exists, the tooling does not.

## Names, and why `sda` is not enough

"Linux assigns devices to device files in the order in which its drivers encounter devices." (HLW PDF p. 71). That is a description of the problem, not a solution: add a disk, and `/dev/sdb` becomes `/dev/sdc`. Ward's scenario — a machine with `sda`, `sdb`, `sdc` where the middle disk is removed, so `sdc` becomes `sdb` and "there is no longer a /dev/sdc" (HLW PDF p. 71) — is why "most modern Linux systems use the Universally Unique Identifier (UUID…)" (HLW PDF p. 72) in `/etc/fstab`.

The naming conventions (HLW 3.4, TLC Table 15-2):

| pattern | what it is | on this machine |
| --- | --- | --- |
| `/dev/sd*` | "SCSI disks" — everything disk-like, including USB and SATA | not present |
| `/dev/vd*` | virtio disks (a VM's paravirtual block device) | **`/dev/vda`**, the root disk |
| `/dev/sr*` | optical; "read only, and they are used only for reading from discs" (HLW PDF p. 72) | not present |
| `/dev/loop*` | loopback block devices for image files | `/dev/loop0`–`loop7` |
| `/dev/ttyS*`, `/dev/tty[0-9]` | serial and virtual consoles | not present |
| `/dev/pts/*` | pseudoterminals | `ptmx` only (no terminal in use) |
| `/dev/tty` | "the controlling terminal of the current process" (HLW PDF p. 73) | present, major 5 minor 0 |

`/dev/vda` is the machine fact that matters: this is a virtual machine on virtio, not a SATA disk, so the `sd*` story in both books does not literally apply. The *principle* — a major number for the driver, a minor for the unit, a trailing digit for the partition — is identical. Also note that `df` calls the root filesystem `/dev/root` while `mount` calls it `/dev/vda`; both are labels for the same mounted filesystem, and `/dev/root` does not exist as a device file at all.

"In addition, we often see symbolic links such as /dev/cdrom, /dev/dvd, and /dev/floppy, which point to the actual device files, provided as a convenience." (TLC p. 171). Here, `/dev/disk/by-id` — the directory udev fills with stable names — **does not exist**, because there is no udevd running in this container (see below).

## Mounting: one tree, devices grafted on

"The first step in managing a storage device is attaching the device to the file system tree." (TLC p. 166). "A mount point is simply a directory somewhere on the file system tree." (TLC p. 169).

`/etc/fstab` is the boot-time list: "lists the devices (typically hard disk partitions) that are to be mounted at boot time" (TLC p. 166) in six fields — device, mount point, type, options, dump frequency, fsck order (TLC Table 15-1, p. 167). This machine's is one comment line:

```console
$ cat /etc/fstab
# UNCONFIGURED FSTAB FOR BASE SYSTEM
```

That is a container: the mounts were done before the shell existed, and none of them will survive a reboot because nothing in `/etc/fstab` asks for them. It explains why `mount` and `findmnt` are the only useful views here:

```console
$ mount | head -4
/dev/vda on / type ext4 (rw,relatime,discard)
devtmpfs on /dev type devtmpfs (rw,relatime,size=2014060k,nr_inodes=503515,mode=755)
proc on /proc type proc (rw,nosuid,nodev,noexec,relatime)
sysfs on /sys type sysfs (rw,nosuid,nodev,noexec,relatime)
$ mount | wc -l
25
```

The format is `device on mount_point type filesystem_type (options)` (TLC p. 168). Twenty-five filesystems, and only the first is a real disk: `/proc`, `/sys`, `/dev`, `/dev/pts`, `/dev/shm`, `/run` and the cgroup hierarchies are all virtual filesystems — the "most of the file systems listed in this example file are virtual" (TLC p. 166) point, made concrete. Lesson 16's `/proc` and lesson 17's resource numbers live in exactly these mounts.

`findmnt` is the same data as a table, which is easier to read for one mount:

```console
$ findmnt -o TARGET,SOURCE,FSTYPE,SIZE,USED /tmp/dv/mnt
TARGET      SOURCE FSTYPE SIZE USED
/tmp/dv/mnt tmpfs  tmpfs    8M    0
```

## Mounting something, for real

No disk image tools (`losetup`, `mkfs.*`) are installed, but you do not need a disk to practise mounting — `tmpfs` is a filesystem that lives in RAM:

```console
$ sudo mount -t tmpfs -o size=8m tmpfs /tmp/dv/mnt; echo "status=$?"
status=0
$ mount | grep dv
tmpfs on /tmp/dv/mnt type tmpfs (rw,relatime,size=8192k)
$ df -h /tmp/dv/mnt
Filesystem      Size  Used Avail Use% Mounted on
tmpfs           8.0M     0  8.0M   0% /tmp/dv/mnt
$ dd if=/dev/zero of=/tmp/dv/mnt/blob bs=1k count=64 status=none
$ ls -l /tmp/dv/mnt; df -h /tmp/dv/mnt | tail -1
total 64
-rw-r--r-- 1 user user 65536 Dec 30 18:22 blob
tmpfs           8.0M   64K  8.0M   1% /tmp/dv/mnt
```

Three commands, three layers of the same truth: `mount` shows the mount entry with its options, `df` shows the *mounted filesystem's* size (8 MiB, not the disk's 21 GiB), and the file you write lands in RAM. `size=8192k` in the mount line is the option being enforced.

Then the failure every administrator meets: "we cannot unmount a device if the device is being used by someone or some process." (TLC p. 169).

```console
$ cd /tmp/dv/mnt && sudo umount /tmp/dv/mnt; echo "status=$?"
umount: /tmp/dv/mnt: target is busy.
status=32
$ cd /tmp && sudo umount /tmp/dv/mnt; echo "status=$?"
status=0
```

Being *in* the directory is enough to make it busy — exactly the book's `umount: /mnt/cdrom: device is busy` (TLC p. 169). An open file descriptor is just as good:

```console
$ sudo mount -t tmpfs tmpfs /tmp/dv/mnt
$ exec 4>/tmp/dv/mnt/open.txt
$ ls -l /proc/$$/fd/4
l-wx------ 1 user user 64 Dec 30 18:22 /proc/166556/fd/4 -> /tmp/dv/mnt/open.txt
$ sudo umount /tmp/dv/mnt; echo "status=$?"
umount: /tmp/dv/mnt: target is busy.
status=32
$ exec 4>&- && sudo umount /tmp/dv/mnt; echo "status=$?"
status=0
```

And notice what happened to `blob` when the tmpfs came down: nothing is left.

```console
$ ls -l /tmp/dv/mnt
total 0
```

That is not data loss — `tmpfs` only ever existed in RAM, and unmounting it discards it. For a *real* disk the opposite concern applies: "Unmounting a device entails writing all the remaining data to the device so that it can be safely removed." (TLC p. 170). The buffering discussion behind that sentence is lesson 17's page cache: writes are acknowledged from RAM and flushed later, so pulling a stick out without unmounting can lose the last few megabytes.

## Bind mounts and read-only

`mount --bind` grafts an existing directory onto another point in the same tree — the cheapest possible demonstration that "mounting" is about *the tree*, not about hardware:

```console
$ sudo mount --bind -o ro /tmp/dv/src /tmp/dv/mnt; echo "status=$?"
status=0
$ findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS /tmp/dv/mnt
TARGET      SOURCE                FSTYPE OPTIONS
/tmp/dv/mnt /dev/vda[/tmp/dv/src] ext4   ro,relatime,discard
$ stat -c '%i %n' src/a.txt mnt/a.txt
32591 src/a.txt
32591 mnt/a.txt
$ echo x > mnt/b.txt
bash: line 2: mnt/b.txt: Read-only file system
$ echo "write status=$?"
write status=1
```

Same inode through both paths (32591) — one directory, two names in the tree. And the `ro` option is not advisory: "File systems can be mounted with various options" (TLC p. 167), and read-only is the one that does what it says, which is why removable media is usually mounted with it.

The two other errors worth knowing by sight:

```console
$ mount -t tmpfs tmpfs /tmp/dv/mnt; echo "status=$?"
mount: /tmp/dv/mnt: must be superuser to use mount.
status=32
$ sudo mount /dev/vdz /tmp/dv/mnt; echo "status=$?"
mount: /tmp/dv/mnt: special device /dev/vdz does not exist.
status=32
```

Mounting is a global, privileged operation — lesson 15's rule again — and a mistyped device name fails before anything is mounted. `mountpoint` answers the yes/no question (exit 0 for yes, 32 for no), and `/etc/mtab` is a symlink to `/proc/self/mounts`, which is why it always reflects this process's view of the tree:

```console
$ ls -l /etc/mtab
lrwxrwxrwx 1 root root 19 Jun 15  2026 /etc/mtab -> ../proc/self/mounts
```

## Device names you cannot invent

There is one last consequence of the numbering scheme: a device file is a *promise* that the kernel will know what to do with those two numbers. On a real system the `/dev` directory is populated by devtmpfs and udev, not by hand — "In modern Linux systems, you do not create your own device files; this is done with devtmpfs and udev" (HLW PDF p. 75). The five nodes created above were an experiment, not a practice, and they were deleted afterwards.

Note also that "Not all devices have device files because the block and character device I/O interfaces are not appropriate in all cases." (HLW PDF p. 67) — network interfaces are the standing example: `eth0` has no `/dev/eth0`, it has `ip link` and a socket API.

## dd: raw blocks

"The dd program performs this task. It copies blocks of data from one place to another." (TLC p. 177), and "dd copies data in blocks of a fixed size." (HLW PDF p. 69). Its option style is deliberately archaic: "Rather than use the dash (-) character to signal an option, you name an option and set its value to something with the equals (=) sign." (HLW PDF p. 69).

```console
$ dd if=/dev/zero of=one.bin bs=1k count=1
1+0 records in
1+0 records out
1024 bytes (1.0 kB, 1.0 KiB) copied, 8.4529e-05 s, 12.1 MB/s
$ ls -l one.bin
-rw-r--r-- 1 user user 1024 Dec 30 18:22 one.bin
```

`1+0 records in` means one full block and zero partial ones. `bs=` is "The block size. dd reads and writes this many bytes of data at a time." (HLW PDF p. 69), `count=` is "The total number of blocks to copy." (HLW PDF p. 69), and `if=`/`of=` default to standard input and standard output, which is why `dd` slots into pipelines.

The book's only genuinely dangerous command is next to it: "it is very easy to corrupt files and data on devices by making a careless mistake." (HLW PDF p. 70). `dd if=/dev/sdb of=/dev/sdc` clones a whole drive; swap those two and you overwrite the source. Nothing about the command line protects you, and there is no undo — which is why the lesson does its cloning into ordinary files:

```console
$ dd if=/dev/urandom of=rand.bin bs=1M count=4 status=none
$ dd if=rand.bin of=copy.bin bs=1M status=none
$ md5sum rand.bin copy.bin
117531b9ef032681d028f5f2d0b4d436  rand.bin
117531b9ef032681d028f5f2d0b4d436  copy.bin
```

Identical checksums prove the copy byte-for-byte, which is the whole point of `dd` for cloning: it does not care about filesystems, inodes or mounts. "If the contents of the file change by even one bit, the resulting checksum will be much different." (TLC p. 180).

## Verifying an image with a block count

TLC's Extra Credit section has one trick worth carrying for life: to checksum a *device* that has an image written at its start, read back only the blocks the image occupies, because "optical media is always written in 2,048-byte blocks" (TLC p. 180). The same arithmetic on an ordinary 100 KiB file:

```console
$ truncate -s 102400 disk.img
$ md5sum disk.img
4c6426ac7ef186464ecbb0d81cbfcb1e  disk.img
$ dd if=disk.img bs=2048 count=$(( $(stat -c %s disk.img) / 2048 )) status=none | md5sum
4c6426ac7ef186464ecbb0d81cbfcb1e  -
```

Same hash from a different path (`-` because it came through a pipe). On real media you would run that second command against `/dev/cdrom` or `/dev/sdX` and compare to the published checksum — which is how you find out that a burn failed, before you discover it during an install.

For ISO files themselves the book's tools are `genisoimage` (make an image from a directory) and `wodim` (write it), with `mount -t iso9660 -o loop image.iso /mnt/iso` to "mount the image file as though it were a device" (TLC p. 179). Neither tool nor `losetup` exists here, so that stays book-only — and audio CDs are still not mountable at all, because they have no filesystem to mount.

## udev: how `/dev` gets filled

"The Linux kernel can send notifications to a user-space process (called udevd) upon detecting a new device on the system" (HLW PDF p. 76). "The devtmpfs filesystem was developed in response to the problem of device availability during boot" (HLW PDF p. 76): the kernel creates the node, then udevd "does not create the device files, but it does perform device initialization and process notification. Additionally, it creates a number of symbolic links in /dev to further identify devices." (HLW PDF p. 76).

The rules live in two places — "The rules files are in the /lib/udev/rules.d and /etc/udev/rules.d directories. The rules in /lib are the defaults, and the rules in /etc are overrides." (HLW PDF p. 78) — and this machine has the first and not the second:

```console
$ ls /lib/udev/rules.d | head -3
55-dm.rules
60-persistent-storage-dm.rules
70-uaccess.rules
$ ls /etc/udev/rules.d
ls: cannot access '/etc/udev/rules.d': No such file or directory
```

`udevadm` — "the udevadm program is an administration tool for udevd" (HLW PDF p. 79) — is not installed, and nothing is listening for uevents (`/run/udev` does not exist). That is why `/dev/disk/by-id` is missing and why the nodes you see were made once at container start and never change. The lesson is that `/dev` on a *laptop* is a live directory maintained by a daemon, while `/dev` in a container is a frozen snapshot; the numbering rules are the same either way.

Terminals are the one device family where the absence is visible: `/dev/pts` contains only `ptmx`, the multiplexer, because no pseudoterminal is allocated for this session — the same fact as lesson 1's missing tty.

## In depth: SCSI, briefly

Section 3.6 (HLW PDF pp. 82–90) is explicitly optional — "You don't need to know any of this information in order to use disks" (HLW PDF p. 82) — but three ideas earn their place:

1. **SCSI is a protocol, not a cable.** "The traditional SCSI hardware setup is a host adapter linked with a chain of devices over an SCSI bus" (HLW PDF p. 82), and the kernel's SCSI layer is what `sd*`, `sr*` and `sg*` hang off — which is why a USB stick appears as a SCSI disk: a bridge driver translates USB storage commands into SCSI ones.
2. **Two access paths to one device.** Reading an optical drive goes through the `sr` driver; writing goes through a generic `sg` device, because "user processes can bypass device class drivers and give SCSI protocol commands directly to devices through their generic devices" (HLW PDF p. 88). Writing is complex enough that the book argues it belongs in user space, where a bug cannot panic the kernel.
3. **The tree has many names for one thing.** "The two points of access (sr and sg) for an optical drive from user space" (HLW PDF p. 89) is the general pattern you already met with `/dev/vda` vs `/sys/block/vda` vs `df`'s `/dev/root`.

`lsscsi` and `lsusb` are both missing here, so the addresses (`[0:0:0:0]`, `host0/target0:0:0/0:0:0:0`) stay book-only.

## Why it works

A device file is a directory entry whose inode says "character/block device, major *m*, minor *n*". On `open()` the kernel looks `m` up in a table of registered drivers, finds the driver's file-operations struct, and calls its `open`; every subsequent `read`/`write`/`ioctl` is dispatched through that same struct. The filesystem containing the node is irrelevant — which is why a node created in `/tmp` behaves exactly like `/dev/null`.

Mounting is a separate mechanism: the kernel keeps one tree, and a mount is an entry that says "when a path crosses this directory, switch to filesystem X's root". `mount` and `/proc/self/mounts` are views of that table. Unmounting is refused while any reference exists (cwd, open file, loop device) because pulling the filesystem out from under those references would leave them dangling — hence "target is busy".

The two mechanisms meet in `dd`: writing to a *block device* bypasses the mounted filesystem entirely and addresses the raw blocks, which is why `dd` can clone a disk and also why a wrong `of=` destroys one.

## When to use what

- "What is this device?" → `ls -l` for type plus major:minor, `stat -c '%t:%T'` for hex, `cat /sys/block/*/dev` for the kernel's answer.
- "Where does this filesystem live?" → `findmnt`, `mount`, `df`.
- "What will be mounted at boot?" → `/etc/fstab`.
- "How do I see free space **of a mount**?" → `df -h <mountpoint>`, not `df -h <directory>` guessing.
- "Clone this disk?" → `dd if=/dev/sdX of=/dev/sdY bs=4M status=progress`, after checking both names three times.
- "Verify a download or a burn?" → `md5sum`/`sha256sum`, and for media the block-count `dd | md5sum` trick.

## Limits and failure modes

- **The numbers, not the name, are the device.** Renaming a node or moving it between directories changes nothing; a node with an unregistered minor is unusable even as root.
- **Device names are not stable** across reboots or hardware changes; use UUID/LABEL in `/etc/fstab`.
- **`mount` needs privilege**, and it is global — one mount affects every process.
- **Unmount fails on any use**: a cwd, an open fd, a loop device, a process's `maps`. `umount -l` (lazy) hides that, it does not fix it.
- **`tmpfs` contents vanish** on unmount or reboot; it is RAM, and it counts against lesson 17's memory budget.
- **Writing to `/dev` files is destructive by design**; there is no undo, no recycle bin, and no confirmation prompt.
- **`df` and `du` disagree** when files are deleted-but-open, or when a filesystem is mounted over a directory with files in it.
- **Containers are frozen snapshots**: no udevd, no `/dev/disk/by-id`, an unconfigured `/etc/fstab`. Do not infer a laptop's behaviour from this machine.
- **`/proc/devices` lists drivers, not nodes**; the two can be out of step in both directions.
- **Audio CDs are not filesystems** and cannot be mounted (TLC p. 169 warning).

## Connections

- **Lesson 7**'s file descriptors are what `/dev` nodes are opened as; **lesson 17**'s page cache is why unmounting matters.
- **Lesson 14**'s mode bits apply to device nodes too: the `crw-rw-rw-` on `/dev/null` is a permission decision, and `brw-------` on `/dev/vda` is why only root reads raw disks.
- **Lesson 15**'s root rule is why `mount`, `mknod` and writing to `/dev/vda` all need privilege.
- **Lesson 16**'s `D` state is often a process blocked in a device driver.
- **Lesson 19** goes deeper into filesystems proper (`/proc/mounts` fields, inodes, `df -i`).
- **Lesson 38**'s deploy script should `findmnt` the target before writing, and `df -h` it before unpacking a release.

## Check yourself

1. Two files in `/tmp` are `c 1, 3` and `c 1, 200`. Both are mode 666. Why does one work and the other give "No such device or address"?
2. What does the first character of `ls -l` tell you, and which four letters mean "device"?
3. `df -h /mnt/x` reports 8.0M while `df -h /` reports 21G. What is at `/mnt/x`?
4. You `cd /mnt/usb` and `umount /mnt/usb` says "target is busy". What are two things you must close or leave before it works?
5. Why is `/etc/mtab` a symlink to `/proc/self/mounts`, and what does that tell you about the mount table's scope?

### Answers

1. The major number 1 is registered (`mem`), but minor 3 is the null personality and 200 has no handler; `open()` returns `ENXIO` before any I/O happens. The file's permissions are irrelevant — the driver lookup fails first.
2. The file type; `b`, `c`, `p` and `s` (block, character, pipe, socket).
3. A separate filesystem mounted there — here a `tmpfs` with `size=8m`. `df` reports the filesystem, not the directory, and the underlying directory's contents are hidden while it is mounted.
4. Any shell working directory inside the mount, and any process (including your own shell) holding an open file descriptor under it; a process's executable or `maps` count too.
5. `/proc` is per-process, so each process sees its own mount namespace's table; the symlink makes `mtab` reflect the caller's namespace rather than a global file that would have to be kept in sync.

## Exercises

1. Create character devices in `/tmp` for major 1, minors 3, 5, 7 and 9, and produce one line of evidence for each behaviour. Delete them afterwards.
2. Read `/sys/block/*/dev` and compare each pair with `ls -l /dev` for the same device. Where they disagree, explain why (hint: hex vs decimal).
3. Mount a `size=4m` tmpfs, fill it until it refuses, and record the exact error. What is the filesystem-level error, and does it match `/dev/full`'s?
4. Mount a tmpfs, `cd` into it, try `umount`, then hold a file open and try again. Record both exit statuses. What does `umount -l` do differently, and why is it not a fix?
5. Use `dd` to copy a 10 MiB file with `bs=512` and again with `bs=1M`. Compare the reported throughput. Why does block size matter for a raw device?
6. Take the 100 KiB file from this lesson and prove its checksum two ways: directly, and through `dd bs=2048 count=50`. Which one would you use on `/dev/cdrom`, and why?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Devices appear as files | HLW PDF p. 65 | "It is easy to manipulate most devices on a Unix system because the kernel presents many of the device I/O interfaces to user processes as files." |
| Device nodes | HLW PDF p. 65 | "These device files are sometimes called device nodes." |
| The kernel decides what a write means | HLW PDF p. 66 | "the kernel decides what to do with any data written to this device" |
| b/c/p/s are devices | HLW PDF p. 66 | "If this character is b, c, p, or s, the file is a device." |
| Block devices | HLW PDF p. 66 | "Programs access data from a block device in fixed chunks." |
| Character devices | HLW PDF p. 66 | "Character devices work with data streams." |
| Pipe devices | HLW PDF p. 67 | "Named pipes are like character devices, with another process at the other end of the I/O stream instead of a kernel driver." |
| Socket devices | HLW PDF p. 67 | "Socket files represent Unix domain sockets" |
| Major/minor identify the device | HLW PDF p. 67 | "are the major and minor device numbers that help the kernel identify the device" |
| Similar devices share a major | HLW PDF p. 67 | "Similar devices usually have the same major number" |
| Not every device has a node | HLW PDF p. 67 | "Not all devices have device files because the block and character device I/O interfaces are not appropriate in all cases." |
| sysfs exists for hardware attributes | HLW PDF p. 67 | "To provide a uniform view for attached devices based on their actual hardware attributes, the Linux kernel offers the sysfs interface through a system of files and directories." |
| Device names can move between boots | HLW PDF p. 67 | "a device may have a different name between reboots" |
| /sys/block entries are symlinks | HLW PDF p. 68 | "those are just symbolic links; run ls -l /sys/block to reveal the true sysfs paths" |
| cat dev gives major:minor | HLW PDF p. 68 | "displays the numbers 8:0, which happen to be the major and minor device numbers of /dev/sda" |
| dd copies fixed-size blocks | HLW PDF p. 69 | "dd copies data in blocks of a fixed size." |
| dd's option style | HLW PDF p. 69 | "Rather than use the dash (-) character to signal an option, you name an option and set its value to something with the equals (=) sign." |
| bs is the block size | HLW PDF p. 69 | "The block size. dd reads and writes this many bytes of data at a time." |
| count limits the copy | HLW PDF p. 69 | "The total number of blocks to copy." |
| dd is dangerous | HLW PDF p. 70 | "very easy to corrupt files and data on devices by making a careless mistake" |
| /proc/devices lists drivers | HLW PDF p. 70 | "Run cat /proc/devices to see the block and character devices for which your system currently has drivers." |
| Partitions get their own nodes | HLW PDF p. 71 | "the kernel makes separate device files, such as /dev/sda1 and /dev/sda2, for the partitions on a disk" |
| sd means SCSI disk | HLW PDF p. 71 | "The sd portion of the name stands for SCSI disk." |
| Names are assigned by discovery order | HLW PDF p. 71 | "Linux assigns devices to device files in the order in which its drivers encounter devices." |
| UUIDs for persistence | HLW PDF p. 72 | "most modern Linux systems use the Universally Unique Identifier (UUID" |
| Optical nodes are read-only | HLW PDF p. 72 | "The /dev/sr* devices are read only, and they are used only for reading from discs." |
| Terminals move characters | HLW PDF p. 72 | "Terminals are devices for moving characters between a user process and an I/O device" |
| /dev/tty is the controlling terminal | HLW PDF p. 73 | "The /dev/tty device is the controlling terminal of the current process." |
| mknod creates a node | HLW PDF p. 75 | "The mknod command creates one device." |
| The mknod arguments | HLW PDF p. 75 | "The b 8 2 specifies a block device with a major number 8 and a minor number 2." |
| udev, not hand-made nodes | HLW PDF p. 75 | "In modern Linux systems, you do not create your own device files; this is done with devtmpfs and udev" |
| The kernel notifies udevd | HLW PDF p. 76 | "The Linux kernel can send notifications to a user-space process (called udevd) upon detecting a new device on the system" |
| devtmpfs is a boot-time answer | HLW PDF p. 76 | "The devtmpfs filesystem was developed in response to the problem of device availability during boot" |
| udevd adds symlinks | HLW PDF p. 76 | "it does perform device initialization and process notification" |
| udev rules live in two places | HLW PDF p. 78 | "The rules files are in the /lib/udev/rules.d and /etc/udev/rules.d directories. The rules in /lib are the defaults, and the rules in /etc are overrides." |
| udevadm is the admin tool | HLW PDF p. 79 | "The udevadm program is an administration tool for udevd." |
| Monitoring uevents | HLW PDF p. 80 | "To monitor uevents with udevadm, use the monitor command" |
| SCSI's shape | HLW PDF p. 82 | "The traditional SCSI hardware setup is a host adapter linked with a chain of devices over an SCSI bus" |
| 3.6 is optional | HLW PDF p. 82 | "You don't need to know any of this information in order to use disks" |
| Generic SCSI devices | HLW PDF p. 88 | "user processes can bypass device class drivers and give SCSI protocol commands directly to devices through their generic devices" |
| sr and sg for optical | HLW PDF p. 89 | "The two points of access (sr and sg) for an optical drive from user space" |
| Mounting attaches a device | TLC p. 166 | "The first step in managing a storage device is attaching the device to the file system tree." |
| fstab lists boot mounts | TLC p. 166 | "lists the devices (typically hard disk partitions) that are to be mounted at boot time" |
| Most fstab entries are virtual | TLC p. 166 | "Most of the file systems listed in this example file are virtual" |
| Mount point definition | TLC p. 169 | "A mount point is simply a directory somewhere on the file system tree." |
| Busy prevents unmount | TLC p. 169 | "we cannot unmount a device if the device is being used by someone or some process" |
| Unmount flushes data | TLC p. 170 | "Unmounting a device entails writing all the remaining data to the device so that it can be safely removed." |
| Mount options vary | TLC p. 167 | "File systems can be mounted with various options" |
| Convenience symlinks | TLC p. 171 | "we often see symbolic links such as /dev/cdrom, /dev/dvd, and /dev/floppy, which point to the actual device files, provided as a convenience" |
| dd copies blocks | TLC p. 177 | "The dd program performs this task. It copies blocks of data from one place to another." |
| Loop-mounting an image | TLC p. 179 | "mount the image file as though it were a device" |
| Audio CDs are not filesystems | TLC p. 169 | "Audio CDs do not contain file systems and thus cannot be mounted in the usual sense." |
| Checksums catch one-bit changes | TLC p. 180 | "If the contents of the file change by even one bit, the resulting checksum will be much different." |
| Optical blocks are 2048 bytes | TLC p. 180 | "optical media is always written in 2,048-byte blocks" |
| The mount listing format | TLC p. 168 | "The format of the listing is as follows" |
| More layers above block devices | HLW PDF p. 90 | "There are more layers on top of the block devices and even more points of access for hard disks" |
