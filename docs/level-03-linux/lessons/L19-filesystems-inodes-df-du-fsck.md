# Filesystems: partitions, inodes, and where the space went

Lesson 18 ended with a block device; this lesson is about what you put *on* it. "The last link between the kernel and user space for disks is typically the file-system" (HLW PDF p. 101), and the point of one is stated well by Ward: "the filesystem is a form of database; it supplies the structure to transform a simple block device into the sophisticated hierarchy of files and subdirectories that users can understand." (HLW PDF p. 101).

"A traditional Unix filesystem has two primary components: a pool of data blocks where you can store data and a database system that manages the data pool." (HLW PDF p. 120). Everything below — partitions, `df`, `du`, `fsck`, hard links — is about those two halves agreeing with each other.

## The pieces, and what this machine has

| layer | what it decides | tools | here |
| --- | --- | --- | --- |
| partition table | boundaries on the disk | `parted`, `fdisk`, `gdisk` | **all missing**; `/proc/partitions` readable |
| filesystem | how blocks become files | `mkfs`, `mke2fs` | **missing** |
| mount | where it appears in the tree | `mount`, `umount`, `findmnt` | present |
| accounting | how full it is | `df`, `du` | present |
| checking | whether it is consistent | `fsck`, `e2fsck`, `tune2fs`, `dumpe2fs` | **all missing** |

So this lesson can *inspect* a filesystem thoroughly and cannot *create* or *repair* one. Where a demonstration is impossible, the book's own transcript is quoted as the book's; where it is possible, the transcript is real.

## Partitions are not filesystems

"There are many kinds of partition tables. The traditional table is the one found inside the Master Boot Record (MBR)." (HLW PDF p. 94). The other is GPT. "fdisk The traditional text-based Linux disk partitioning tool. fdisk does not support GPT." (HLW PDF p. 95) — which is why Ward uses `parted`, and why it matters that "The basic MBR has a limit of four primary partitions, so if you want more than four, you designate one partition as an extended partition." (HLW PDF p. 96).

TLC's `fdisk` walkthrough (printed pp. 173–175) is the classic menu-driven version: examine with `p`, change the type ID with `t`, and note that nothing happens until `w`:

```console
Command (m for help): w
The partition table has been altered!
```

TLC is explicit that `q` leaves the device untouched, and that "The partition table has been altered!" (TLC p. 175) is the point of no return. HLW's warning complements it: "Changing the partition table makes it quite difficult to recover any data on partitions that you delete because it changes the initial point of reference for a filesystem." (HLW PDF p. 97).

Two invariants worth remembering:

- **The kernel must be told.** fdisk issues one disk-wide system call after the edit; `parted` signals per partition. "Check /proc/partitions for full partition information." (HLW PDF p. 98) — on this machine:

```console
$ cat /proc/partitions
major minor  #blocks  name

 254        0   22896640 vda
```

One device, no partitions: the root filesystem is on the whole disk, which is why `/dev/vda1` does not exist here and why `lsblk` showed `vda … disk /`.

- **Alignment matters on SSDs.** "One of the most significant factors affecting the performance of SSDs is partition alignment." (HLW PDF p. 100) — a partition that does not start on a 4096-byte boundary costs two reads where one would do. `cat /sys/block/<disk>/<part>/start` gives the offset in bytes; on this machine there are no partitions to check, so the check itself is the takeaway.

## Creating a filesystem is a one-way door

"The mkfs utility can create many kinds of filesystems." (HLW PDF p. 103), and TLC's `mkfs -t ext4 /dev/sdb1` transcript (printed pp. 175–176) is the shape of it: block size, inode count, "780 blocks (5.00%) reserved for the super user" (TLC p. 175), journal creation, and the auto-check schedule. Ward explains why that output is worth reading: "The superblock is a key component at the top level of the filesystem database" (HLW PDF p. 103), and `mkfs` writes backups of it in case the original is destroyed.

There is less magic than the name suggests: "mkfs is only a frontend for a series of filesystem creation programs, mkfs.fs, where fs is a filesystem type." (HLW PDF p. 103), and "mkfs.ext4 is just a symbolic link to mke2fs" (HLW PDF p. 104). And the warning deserved bold text: "Creating a new filesystem on top of an existing filesystem will effectively destroy the old data." (HLW PDF p. 103). There is no "format" step that preserves anything.

Ext4's family is backward-compatible in one direction only: "you can mount ext2 and ext3 filesystems as ext4, but you cannot mount ext4 as ext2 or ext3" (HLW PDF p. 102). The reason is the journal, which ext3 added and ext4 refines.

## Mounting, briefly

Lesson 18 did the mechanics. The pieces this lesson adds:

- "On Unix, the process of attaching a filesystem is called mounting." (HLW PDF p. 104), and "The mount point is always a normal directory." (HLW PDF p. 104).
- **Options are policy**: `ro`/`rw`, `noexec`/`exec`, `nosuid`/`suid`, `nodev`, and `errors=remount-ro` on ext4 (HLW PDF p. 109). Lesson 14's setuid bit is why `nosuid` is on for removable media.
- **`remount` changes options without unmounting**, the classic being `mount -n -o remount /` to get a read-only root writable during recovery (HLW PDF p. 109).
- **`/etc/fstab` is the boot-time list** in six fields; the sixth is the fsck order, where "always set this to 1 for the root filesystem and 2 for any other filesystems on a hard disk" (HLW PDF p. 110), and the fifth "should always be a 0" because `dump` is obsolete. `mount -a` mounts everything without `noauto` (HLW PDF p. 111).
- **UUIDs instead of device names**, because names move (lesson 18). `blkid` prints them — "To view a list of devices and the corresponding filesystems and UUIDs on your system, use the blkid (block ID) program" (HLW PDF p. 106) — and `blkid` is not installed here, so `/etc/fstab` (one comment line, lesson 18) is all this machine has to show on the subject.

`/proc/mounts` is the machine-readable version of `mount`'s output, and it has the same six fields as `fstab`:

```console
$ grep ' / ' /proc/mounts
/dev/root / ext4 rw,relatime,discard 0 0
```

Compare that with lesson 18's `mount`, which called the same filesystem `/dev/vda on /`. Both are true: `/dev/root` is the name it was mounted with (a boot-time alias, and no such device file exists), `/dev/vda` is the block device behind it. The lesson is that *the mount table records what it was told*, not what you might prefer.

## df: what "full" means

`df` reports per **filesystem**, not per directory:

```console
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/root        21G  6.6G   14G  33% /
$ df -i /
Filesystem      Inodes  IUsed   IFree IUse% Mounted on
/dev/root      5714800 121478 5593322    3% /
$ df -k / | tail -1
/dev/root       21323168 6832340  14212300  33% /
```

The block counts are in 1024-byte blocks by default — a POSIX-era compromise; "The df program also has a -m option to list capacities in 1MB blocks and a -h option to take a best guess at what a person can read." (HLW PDF p. 113).

Now the arithmetic that confuses everyone, including the book: "the capacity numbers may look a little strange because 71,400 plus 889,124 does not equal 1,011,928" (HLW PDF p. 112). On this machine, 6,832,340 + 14,212,300 = 21,044,640, against a total of 21,323,168 — a gap of **278,528 KiB**, about 272 MiB. "In fact, the space is there, but it is hidden in reserved blocks. Therefore, only the superuser can use the full filesystem space if the rest of the partition fills up." (HLW PDF p. 112). On a stock ext4 that reserve is 5% — TLC's transcript shows it being chosen explicitly: "780 blocks (5.00%) reserved for the super user" (TLC p. 175). The gap here is smaller than 5%, which means this image was created with a reduced reserve; with `tune2fs` and `dumpe2fs` both missing, the exact percentage cannot be read back, and it does not need to be: the lesson is that `Size − Used − Avail` is not zero, and why.

The other reason `df` and `du` disagree is **deleted-but-open files**. A 256 MiB file was written, then removed while a descriptor still held it open:

```console
$ df -k / | tail -1
/dev/root       21323168 7094484  13950156  34% /
$ exec 5<big.bin; rm big.bin
$ df -k / | tail -1
/dev/root       21323168 7094484  13950156  34% /
$ ls -l /proc/$$/fd/5
lr-x------ 1 user user 64 Dec 30 19:11 /proc/$$/fd/5 -> /tmp/fsl/big.bin (deleted)
$ du -sh .
512	.
$ exec 5<&-
$ df -k / | tail -1
/dev/root       21323168 6832340  14212300  33% /
```

`du` says the directory holds 512 bytes; `df` says 262 144 KiB are still gone (7,094,484 − 6,832,340 exactly). The file has no name, so `du` cannot see it, but its blocks cannot be freed while a process can still read them. Closing the descriptor returns the space immediately. This is the number-one cause of "I deleted the logs and the disk is still full" — and `/proc/<pid>/fd` (lesson 17) is where you find the culprit.

## The inode table can fill up while blocks are free

`df` has a second axis. A filesystem has a fixed number of inodes, decided at `mkfs` time, and no amount of free space buys you one more. `tmpfs` lets you set the limit explicitly, which makes the failure reproducible in two commands:

```console
$ sudo mount -t tmpfs -o size=64m,nr_inodes=100 tmpfs /tmp/ino
$ df -h /tmp/ino | tail -1; df -i /tmp/ino | tail -1
tmpfs            64M     0   64M   0% /tmp/ino
tmpfs             100     1    99   1% /tmp/ino
$ for i in $(seq 1 200); do touch f$i || break; done
touch: cannot touch 'f100': No space left on device
$ ls | wc -l; df -h /tmp/ino | tail -1; df -i /tmp/ino | tail -1
99
tmpfs            64M     0   64M   0% /tmp/ino
tmpfs             100   100     0 100% /tmp/ino
```

Ninety-nine empty files, then every `touch` fails with `No space left on device` while **64 MiB are completely free**. `df -h` is blind to the problem; `df -i` names it: 100 of 100 inodes used. On a real ext4 the numbers are larger (5.7 million here) but the failure is identical, and it usually arrives as a mail queue or a session directory full of thousands of tiny files.

## du: the other half

"With no arguments, du prints the disk usage of every directory in the directory hierarchy, starting at the current working directory." (HLW PDF p. 112). `du -s` sums, `du -h` humanises, `du -x` stays on one filesystem. The subtle part is that `du` counts **allocated blocks**, not apparent size:

```console
$ truncate -s 1G sparse.img
$ ls -l sparse.img; du -h sparse.img; du -h --apparent-size sparse.img
-rw-r--r-- 1 user user 1073741824 Dec 30 19:11 sparse.img
0	sparse.img
1.0G	sparse.img
$ fallocate -l 100M alloc.img
$ stat -c '%n: size %s, blocks %b, block size %B' sparse.img alloc.img
sparse.img: size 1073741824, blocks 0, block size 512
alloc.img: size 104857600, blocks 204800, block size 512
```

`sparse.img` has a logical size of 1 GiB and zero blocks allocated — a hole. `stat`'s `%b` is 512-byte blocks regardless of the filesystem's block size (`stat -f -c %s /` says 4096 here), and that factor is where sloppy arithmetic goes wrong. `truncate` makes holes cheaply; `fallocate` reserves real blocks up front, which is how you avoid a database dying mid-write when the filesystem fills.

## fsck: the consistency checker

"Each time the system boots, it routinely checks the integrity of the file systems before mounting them. This is done by the fsck program (short for "file system check")." (TLC p. 176). Ward describes what it actually does: "when you check a filesystem… the fsck program walks through the inode table and directory structure to generate new link counts and a new block allocation map… and then it compares the newly generated data with the filesystem on the disk." (HLW PDF p. 125).

That is the whole idea: rebuild what the metadata *should* say from what the data *does* say, then reconcile. Damage tends to be one of three kinds — link counts that do not match the directory entries, blocks marked free that are in use (or the reverse), and inodes that no name points to. The last are orphans, and "Most fsck programs make these "orphans" new files in the filesystem's lost+found directory." (HLW PDF p. 125); TLC says where to look: "recovered portions of files are placed in the lost+found directory, located in the root of each file system." (TLC p. 176).

The rules that matter:

- **Never on a mounted filesystem**: "You should never use fsck on a mounted filesystem because the kernel may alter the disk data as you run the check" (HLW PDF p. 114). The one exception is a read-only root in single-user mode.
- **`-n` first**: "If you think that something really bad has happened, try running fsck -n to check the filesystem without modifying anything." (HLW PDF p. 115).
- **`-p` for the routine case**: it "automatically fixes ordinary problems without asking" (HLW PDF p. 114), which is what boot does. `-y` answers yes to everything and is the last resort.
- **`-b num`** rebuilds from a backup superblock — "Use fsck -b num to replace the corrupted superblock with an alternate at block num and hope for the best." (HLW PDF p. 115). "And hope for the best" is the author being honest about the odds.
- **Journalled filesystems rarely need it**: "You normally do not need to check ext3 and ext4 filesystems manually because the journal ensures data integrity." (HLW PDF p. 115), and where one is needed, `e2fsck -fy` flushes the journal.
- Nothing here can be run: `fsck`, `e2fsck`, `tune2fs` and `dumpe2fs` are all absent. The lesson states their behaviour and cites it rather than pretending.

## Swap

Not every partition holds a filesystem. "The disk area used to store memory pages is called swap space (or just swap for short)." (HLW PDF p. 117), and the recipe is three steps: `mkswap dev` (which "puts a swap signature on the partition"), `swapon dev`, and an `/etc/fstab` line. A file works too — `dd if=/dev/zero of=swap_file bs=1024k count=num_mb`, `mkswap swap_file`, `swapon swap_file` (HLW PDF p. 118) — which is the trick when you cannot repartition.

This machine has **none**:

```console
$ cat /proc/swaps
Filename				Type		Size		Used		Priority
$ free -h | tail -1
Swap:             0B          0B          0B
```

The header and nothing else. `mkswap` and `swapon` are both missing, so this cannot be changed here — which is convenient, because the consequence of running out of both memory and swap is not gentle: "the Linux kernel invokes the out-of-memory (OOM) killer to kill a process in order to free up some memory" (HLW PDF p. 119). Lesson 17's thrashing section is the same story from the memory side.

## Inside ext4: inodes do all the work

"Inodes are identified by numbers listed in an inode table." (HLW PDF p. 120), and "An inode is a set of data that describes a particular file, including its type, permissions, and… where in the data pool the file data resides." (HLW PDF p. 120). Directories are inodes too: "A directory inode contains a list of filenames and corresponding links to other inodes." (HLW PDF p. 120). For ext2/3/4 "you start at inode number 2" (HLW PDF p. 122) — the root inode — and every path lookup is a chain of name→inode→data hops.

"To view the inode numbers for any directory, use the ls -i command." (HLW PDF p. 123). Here is the whole structure built by hand:

```console
$ echo "the original" > a.txt
$ stat -c 'inode %i  links %h  %s bytes  %n' a.txt
inode 32593  links 1  13 bytes  a.txt
$ ln a.txt b.txt
$ ls -li
total 1
32593 -rw-r--r-- 2 user user 13 Dec 30 19:11 a.txt
32593 -rw-r--r-- 2 user user 13 Dec 30 19:11 b.txt
$ echo "changed via b" >> b.txt; cat a.txt
the original
changed via b
$ rm b.txt
$ stat -c 'inode %i  links %h  %n' a.txt
inode 32593  links 1  a.txt
```

Two names, one inode, one file. "A hard link is just a manually created entry in a directory to an inode that already exists." (HLW PDF p. 124) — and the link count "is the number of total directory entries (across all directories) that point to an inode." (HLW PDF p. 123). `rm` decrements it: the inode (and its data) is freed only when the count reaches zero. "This is also why removing a file is sometimes called unlinking." (HLW PDF p. 124).

You can find every name for an inode, which is exactly what the kernel does on the way in:

```console
$ ln a.txt c.txt
$ find /tmp/fsl -inum $(stat -c %i a.txt)
/tmp/fsl/a.txt
/tmp/fsl/c.txt
```

A symlink is *not* this. It is a separate inode whose data is a path:

```console
$ ln -s a.txt s.txt
$ stat -c 'inode %i  links %h  %F  %n' a.txt s.txt
inode 32593  links 1  regular file  a.txt
inode 32594  links 1  symbolic link  s.txt
```

Directory link counts look strange until the `.` and `..` entries are counted:

```console
$ mkdir d1; ls -ld d1
drwxr-xr-x 2 user user 60 Dec 30 19:11 d1
$ mkdir d1/sub; ls -ld d1
drwxr-xr-x 3 user user 80 Dec 30 19:11 d1
$ ls -ai d1
32595 .
32592 ..
32597 sub
```

A new directory starts at link count 2 — its own name in the parent, plus its `.` — and goes to 3 when it contains one subdirectory whose `..` points back to it. `ls -ai` shows the two entries as ordinary names with ordinary inodes: `.` is 32595 (d1 itself) and `..` is 32592 (the parent). That is why the root inode's link count is one higher than the number of subdirectories you can see; the superblock holds a reference too (HLW PDF p. 124).

## Special-purpose filesystems

"Not all filesystems represent storage on physical media." (HLW PDF p. 116): `proc` on `/proc` (lesson 17), `sysfs` on `/sys` (lesson 18), `tmpfs` on `/run` and `/dev/shm`. "With tmpfs, you can use your physical memory and swap space as temporary storage." (HLW PDF p. 117) — and, as the inode demonstration above showed, with its own `size` and `nr_inodes` limits.

The abstraction layer that makes all of these look alike from user space is VFS: "The Virtual File System (VFS) abstraction layer completes the filesystem implementation." (HLW PDF p. 101), which is why `ls` and `cat` do not care what is underneath. It also explains Ward's caveat that inode numbers and link counts "may not necessarily mean anything" on a filesystem without those internals (HLW PDF p. 125): the fields exist because the interface promises them, not because every filesystem has them.

## Why it works

A directory entry is a name plus an inode number. The inode holds the metadata (mode, owner, times, size, link count) and the mapping from logical file offsets to physical blocks. To open `/home/me/notes.txt`, the kernel starts at inode 2, reads the root directory's data for `home`, follows it to that inode, and repeats — which is why deep paths cost more and why each component needs execute permission on its directory (lesson 14).

Space accounting is a by-product of that structure: free blocks are tracked in a bitmap, used inodes in another, and `df` simply reads the counters from the superblock. Two independent resources — blocks and inodes — means two ways to be full, which is the entire reason `df -i` exists.

Deleting is the reverse: unlink the name, decrement the link count, and free the blocks only at zero. The data outlives the name as long as *anything* holds a reference (a directory entry, or an open descriptor) — the deleted-but-open file in this lesson is not a bug but the same rule.

## When to use what

- "How full is it?" → `df -h` for space, `df -i` for inodes.
- "What is using the space?" → `du -h --max-depth=1 /path | sort -h`, then descend.
- "`df` says full but `du` agrees with nothing" → look for deleted-but-open files in `/proc/*/fd`, and for other mounts underneath (`du -x`).
- "Which names point at this inode?" → `find / -inum <n>`; "hard link or symlink?" → `ls -l` first character and `stat`.
- "Is this filesystem healthy?" → `fsck -n` while unmounted, on a copy if possible, never on a mounted filesystem.
- "Repartition?" → back up first, unmount everything on the disk, and prefer `parted` for GPT.

## Limits and failure modes

- **`df` is per filesystem**, so `df` on three paths on the same filesystem is the same three lines.
- **Reserved blocks** make `Size − Used − Avail > 0`; the shortfall is not corruption.
- **Deleted-but-open files** keep their blocks; `du` cannot see them and `df` can.
- **Inode exhaustion** produces `No space left on device` with gigabytes free — always check `df -i` before believing "full".
- **Sparse files** inflate `du --apparent-size` and `ls -l` and occupy nothing; a backup tool that reads every byte will turn a 1 GiB hole into 1 GiB of real data.
- **`du` and `df` count blocks, not bytes**; `%b` is 512-byte units on every filesystem, `-B`/`--block-size` changes only the display.
- **`fsck` on a mounted filesystem can destroy it**; `-y` can make a bad situation unrecoverable.
- **`mkfs` erases**, and there is no undo.
- **Partition and filesystem are different layers**: growing a partition does nothing for the filesystem inside it until the filesystem is grown too (and no tool here can resize at all).
- **Not every filesystem has inodes**; VFS provides the fields, not the semantics.

## Connections

- **Lesson 18** covered the block device and the act of mounting; this lesson covered what is mounted and how it accounts for space.
- **Lesson 14**'s permission bits live in the inode, along with the owner from lesson 15.
- **Lesson 17**'s page cache is why `sync` and `umount` matter before pulling a device.
- **Lesson 13**'s `find` with `-inum` is the user-space view of the link structure.
- **Lesson 19's own pair**: `mount -t tmpfs -o nr_inodes=` is the fastest way to demonstrate inode exhaustion without buying a disk.
- **Lesson 38**'s deploy script should check `df -h` *and* `df -i` before unpacking, and should look for deleted-but-open files when space does not come back.

## Check yourself

1. `df -h /` shows 21G total, 6.6G used, 14G available. Where did the missing ~272 MiB go?
2. A directory full of small files fails with `No space left on device` while `df -h` reports 40% used. What do you run next, and what are you looking at?
3. You delete a 4 GiB log file and `df` does not change, but `du` says the directory is small. Explain both readings, and how you fix it.
4. What is the difference between `ln a b` and `ln -s a b`, in terms of inodes and link counts?
5. Why does a new directory have a link count of 2, and what makes it 3?

### Answers

1. Into reserved blocks (`Size − Used − Avail` is never zero on ext4) plus filesystem metadata; only root can use the reserve, which is what keeps a server from failing the moment a user fills the disk.
2. `df -i` — the inode table is exhausted. The filesystem has free blocks but no free inode, so no new file (not even an empty one) can be created.
3. A process still holds the file open, so its inode and blocks cannot be freed; `du` cannot see a nameless file, `df` counts blocks. Find the holder in `/proc/*/fd` and restart or signal that process (lesson 16).
4. Hard link: a second directory entry pointing at the *same* inode, so the link count becomes 2 and both names see the same data. Symlink: a new inode of type `link` whose data is the target path, link count 1, and the target can be missing.
5. Its own name in the parent plus its `.` entry. Adding a subdirectory adds that child's `..` entry pointing back, so the count becomes 3 (and so on).

## Exercises

1. Create two hard links and a symlink to one file. Record inode, link count and type for all three; delete the original name and show what still works.
2. Make a 512 MiB sparse file with `truncate` and a 32 MiB fully allocated one with `fallocate`. Compare `ls -l`, `du`, `stat %b` and `df` for both.
3. Mount a `tmpfs` with `nr_inodes=50`, fill it with empty files, and capture the exact error plus both `df` views. Unmount it afterwards.
4. Hold a 100 MiB file open, delete it, and prove the space is not returned until the descriptor closes — using only `df -k` and `/proc/$$/fd`.
5. Use `find / -inum` to locate every name for an inode you created in two different directories. What does the output tell you about `..`?
6. Read `/proc/mounts` and list every field of the root entry. Which field would you change to make `/tmp` `noexec`, and where would you write it so it survives a reboot?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The filesystem is the kernel↔user link for disks | HLW PDF p. 101 | "The last link between the kernel and user space for disks is typically the file-system" |
| A filesystem is a database over blocks | HLW PDF p. 101 | "the filesystem is a form of database; it supplies the structure to transform a simple block device into the sophisticated hierarchy of files and subdirectories that users can understand" |
| Two components of a traditional filesystem | HLW PDF p. 120 | "A traditional Unix filesystem has two primary components: a pool of data blocks where you can store data and a database system that manages the data pool." |
| MBR is the traditional table | HLW PDF p. 94 | "There are many kinds of partition tables. The traditional table is the one found inside the Master Boot Record (MBR)." |
| fdisk has no GPT support | HLW PDF p. 95 | "The traditional text-based Linux disk partitioning tool. fdisk does not support GPT." |
| Four primary partitions | HLW PDF p. 96 | "The basic MBR has a limit of four primary partitions, so if you want more than four, you designate one partition as an extended partition." |
| Editing the table risks the data | HLW PDF p. 97 | "Changing the partition table makes it quite difficult to recover any data on partitions that you delete because it changes the initial point of reference for a filesystem." |
| /proc/partitions shows the result | HLW PDF p. 98 | "Check /proc/partitions for full partition information." |
| SSD alignment matters | HLW PDF p. 100 | "One of the most significant factors affecting the performance of SSDs is partition alignment." |
| ext4 lineage and the journal | HLW PDF p. 102 | "The Third Extended filesystem (ext3) added a journal feature" |
| One-way compatibility | HLW PDF p. 102 | "you can mount ext2 and ext3 filesystems as ext4, but you cannot mount ext4 as ext2 or ext3" |
| mkfs makes filesystems | HLW PDF p. 103 | "The mkfs utility can create many kinds of filesystems." |
| mkfs is a frontend | HLW PDF p. 103 | "mkfs is only a frontend for a series of filesystem creation programs, mkfs.fs, where fs is a filesystem type." |
| The superblock is critical | HLW PDF p. 103 | "The superblock is a key component at the top level of the filesystem database" |
| mkfs destroys old data | HLW PDF p. 103 | "Creating a new filesystem on top of an existing filesystem will effectively destroy the old data." |
| mkfs.ext4 is mke2fs | HLW PDF p. 104 | "mkfs.ext4 is just a symbolic link to mke2fs" |
| Mounting is attaching | HLW PDF p. 104 | "On Unix, the process of attaching a filesystem is called mounting." |
| Mount points are directories | HLW PDF p. 104 | "The mount point is always a normal directory." |
| blkid prints UUIDs | HLW PDF p. 106 | "use the blkid (block ID) program" |
| Writes are buffered | HLW PDF p. 107 | "Linux, like other versions of Unix, buffers writes to the disk." |
| sync flushes them | HLW PDF p. 107 | "you can force the kernel to write the changes in its buffer to the disk by running the sync command" |
| The read-only options | HLW PDF p. 109 | "ro Mounts the filesystem in read-only mode" |
| Remounting | HLW PDF p. 109 | "mount -n -o remount /" |
| fstab's fsck order field | HLW PDF p. 110 | "always set this to 1 for the root filesystem and 2 for any other filesystems on a hard disk" |
| mount -a | HLW PDF p. 111 | "You can also try to mount all entries at once in /etc/fstab" |
| The user option | HLW PDF p. 111 | "This option allows unprivileged users to run mount on a particular entry" |
| df's odd arithmetic | HLW PDF p. 112 | "the capacity numbers may look a little strange because 71,400 plus 889,124 does not equal 1,011,928" |
| Reserved blocks | HLW PDF p. 112 | "In fact, the space is there, but it is hidden in reserved blocks." |
| Reserve is root-only | HLW PDF p. 112 | "only the superuser can use the full filesystem space if the rest of the partition fills up" |
| du walks the tree | HLW PDF p. 112 | "With no arguments, du prints the disk usage of every directory in the directory hierarchy, starting at the current working directory." |
| df/du block-size options | HLW PDF p. 113 | "The df program also has a -m option to list capacities in 1MB blocks and a -h option to take a best guess at what a person can read." |
| fsck is the checker | HLW PDF p. 113 | "The tool to check a filesystem is fsck." |
| Never check a mounted fs | HLW PDF p. 114 | "You should never use fsck on a mounted filesystem" |
| Orphans go to lost+found | HLW PDF p. 114 | "fsck places the file in the lost+found directory in the filesystem, with a number as the filename" |
| fsck -p | HLW PDF p. 114 | "e2fsck has a -p option that automatically fixes ordinary problems without asking" |
| fsck -n first | HLW PDF p. 115 | "try running fsck -n to check the filesystem without modifying anything" |
| Backup superblocks | HLW PDF p. 115 | "Use fsck -b num to replace the corrupted superblock with an alternate at block num and hope for the best." |
| ext3/ext4 rarely need checking | HLW PDF p. 115 | "You normally do not need to check ext3 and ext4 filesystems manually because the journal ensures data integrity." |
| Special filesystems exist | HLW PDF p. 116 | "Not all filesystems represent storage on physical media." |
| tmpfs uses RAM | HLW PDF p. 117 | "With tmpfs, you can use your physical memory and swap space as temporary storage." |
| Swap holds memory pages | HLW PDF p. 117 | "The disk area used to store memory pages is called swap space (or just swap for short)." |
| mkswap writes a signature | HLW PDF p. 117 | "This command puts a swap signature on the partition." |
| Swap in a file | HLW PDF p. 118 | "Use these commands to create an empty file, initialize it as swap, and add it to the swap pool" |
| OOM killer | HLW PDF p. 119 | "the Linux kernel invokes the out-of-memory (OOM) killer to kill a process in order to free up some memory" |
| Inodes are numbered | HLW PDF p. 120 | "Inodes are identified by numbers listed in an inode table." |
| What an inode is | HLW PDF p. 120 | "An inode is a set of data that describes a particular file, including its type, permissions" |
| Directories are inodes | HLW PDF p. 120 | "A directory inode contains a list of filenames and corresponding links to other inodes." |
| Root is inode 2 | HLW PDF p. 122 | "For any ext2/3/4 filesystem, you start at inode number 2" |
| ls -i | HLW PDF p. 123 | "To view the inode numbers for any directory, use the ls -i command." |
| Link count meaning | HLW PDF p. 123 | "The link count field is the number of total directory entries (across all directories) that point to an inode." |
| Hard link definition | HLW PDF p. 124 | "A hard link is just a manually created entry in a directory to an inode that already exists." |
| rm is unlinking | HLW PDF p. 124 | "This is also why removing a file is sometimes called unlinking." |
| fsck rebuilds and compares | HLW PDF p. 125 | "the fsck program walks through the inode table and directory structure to generate new link counts and a new block allocation map" |
| Orphans become lost+found files | HLW PDF p. 125 | "Most fsck programs make these "orphans" new files in the filesystem's lost+found directory." |
| VFS is the standard interface | HLW PDF p. 101 | "The Virtual File System (VFS) abstraction layer completes the filesystem implementation." |
| Inode numbers may be meaningless | HLW PDF p. 125 | "may not necessarily mean anything" |
| fdisk works at a low level | TLC p. 173 | "allows us to interact directly with disk-like devices" |
| The commit is w | TLC p. 175 | "The partition table has been altered!" |
| The 5% reserve, from mkfs output | TLC p. 175 | "780 blocks (5.00%) reserved for the super user" |
| mkfs creates several formats | TLC p. 175 | "which can create file systems in a variety of formats" |
| Boot-time checking | TLC p. 176 | "Each time the system boots, it routinely checks the integrity of the file systems before mounting them." |
| lost+found location | TLC p. 176 | "recovered portions of files are placed in the lost+found directory, located in the root of each file system." |
