# Booting: firmware, kernel parameters, and the GRUB that isn't here

Everything in lessons 1–19 assumed a running system. This lesson asks how it got that way — "how the kernel moves into memory up to the point where the first user process starts" (HLW PDF p. 127) — and the practical payoff is stated by Ward up front: "Your ability to identify each stage of the boot process will prove invaluable in fixing boot problems and understanding the system as a whole." (HLW PDF p. 127).

The chapter has an awkward property in a container: there is no boot loader, no `/boot`, and no firmware to talk to. What *is* available is the kernel's own account of its boot, and it is unusually good here — a complete, timestamped trace of all seven stages.

## The seven stages, with this kernel's clock

"Upon startup, the Linux kernel initializes in this general order" (HLW PDF p. 129):

1. CPU inspection
2. Memory inspection
3. Device bus discovery
4. Device discovery
5. Auxiliary kernel subsystem setup (networking, and so on)
6. Root filesystem mount
7. User space start

Here is that list, filled in from `dmesg` on this machine:

| stage | line | timestamp |
| --- | --- | --- |
| — | `Linux version 6.1.158+ … #1 SMP PREEMPT_DYNAMIC` | `0.000000` |
| — | `Command line: clocksource=kvm-clock … root=/dev/vda rw …` | `0.000000` |
| 1 CPU | `smpboot: Allowing 2 CPUs, 0 hotplug CPUs` | `0.016773` |
| 2 memory | `Memory: 3183312K/4193912K available (14338K kernel code, … )` | `0.050657` |
| 1 CPU, detailed | `smpboot: CPU0: Intel(R) Xeon(R) Processor @ 2.60GHz` / `Total of 2 processors activated (10400.04 BogoMIPS)` | `0.059781` |
| 5 subsystems | `NET: Registered PF_NETLINK/PF_ROUTE protocol family` | `0.062325` |
| 3/4 devices | `virtio_blk virtio1: [vda] 45793280 512-byte logical blocks (23.4 GB/21.8 GiB)` | `0.098246` |
| 6 root fs | `EXT4-fs (vda): mounted filesystem with ordered data mode. Quota mode: none.` | `0.342916` |
| — | `Freeing unused kernel image (initmem) memory: 2436K` | `0.344186` |
| 7 user space | `Run /sbin/init as init process` | `0.345290` |
| 7 user space | `systemd[1]: systemd 252.39-1~deb12u2 running in system mode` | `0.445950` |

Two observations from the timestamps. First, the disk's sector count in the kernel log — `45793280 512-byte logical blocks` — is the same number lesson 18 read out of `/sys/block/vda/size`; the log and sysfs are the same fact. Second, the whole kernel-side sequence takes **0.345 seconds**, and the root filesystem is mounted before the first process exists. Everything else in this course happened after `0.345290`.

"Traditional Unix systems produce many diagnostic messages upon boot that tell you about the boot process." (HLW PDF p. 128). "The dmesg command uses the kernel ring buffer, which is of limited size" (HLW PDF p. 128) — here 933 lines, covering this machine's entire lifetime including runtime events:

```console
$ dmesg | tail -2
[32257.422509] random: crng reseeded due to virtual machine fork
[32290.539925] /dev/vdz: Can't open blockdev
```

That second line is the failed `mount /dev/vdz` from lesson 18, recorded by the kernel nine hours after boot. `0.345290` and `32290` are both in this one buffer, which is why the tool is called *kernel* log and not *boot* log.

The other recommended source, "the kernel system log file… often in /var/log/kern.log" (HLW PDF p. 128), does not exist here:

```console
$ ls /var/log/kern.log /var/log/messages
ls: cannot access '/var/log/kern.log': No such file or directory
ls: cannot access '/var/log/messages': No such file or directory
$ journalctl -b -q -k | wc -l
0
```

The journal exists but this user cannot read the kernel's entries from it: `journalctl -b` prints a hint that "Users in groups 'adm', 'systemd-journal' can see all messages", and then only the caller's own session lines. So `dmesg` — the ring buffer, readable by anyone — is the only working view. On a laptop the two sources would agree; here one of them is a dead end and the lesson says so rather than pretending.

## Kernel parameters

"When running the Linux kernel, the boot loader passes in a set of text-based kernel parameters that tell the kernel how it should start." (HLW PDF p. 130). They are preserved for you in `/proc/cmdline`:

```console
$ cat /proc/cmdline
clocksource=kvm-clock i8042.noaux i8042.nokbd init=/sbin/init ip=169.254.0.21::169.254.0.22:255.255.255.252:instance:eth0:off:tap0 ipv6.autoconf=1 ipv6.disable=0 loglevel=1 panic=1 pci=off quiet random.trust_cpu=on reboot=k rootflags=discard pci=off virtio_mmio.device=4K@0xc0001000:6 root=/dev/vda rw virtio_mmio.device=4K@0xc0002000:7 virtio_mmio.device=4K@0xc0003000:8 virtio_mmio.device=4K@0xc0004000:9
```

Everything the book says about the format is visible in it: "simple one-word flags, such as ro and quiet, or key=value pairs" (HLW PDF p. 130). Reading it as an administrator:

- **`root=/dev/vda rw`** — "one that is critical is the root parameter. This is the location of the root filesystem; without it, the kernel cannot find init" (HLW PDF p. 130). Note it is a *device name* here, not a UUID — lesson 19's point about names moving is exactly why UUIDs are the desktop norm. And it is **`rw`, not `ro`**: "The ro parameter is normal; it instructs the kernel to mount the root filesystem in read-only mode upon user space start." (HLW PDF p. 131). This image decided not to be normal.
- **`init=/sbin/init`** — overrides the default init path; this is the parameter you change to `init=/bin/sh` to get a shell with no services at all.
- **`quiet`, `loglevel=1`, `panic=1`, `reboot=k`** — console noise, printk level, "reboot on panic", and the reboot method. This is why a boot on a normal distro shows a splash instead of 900 lines.
- **`pci=off`, `virtio_mmio.device=4K@0xc0001000:6` (four times)** — a virtual machine describing its own paravirtual devices. `pci=off` also appears **twice**, which is harmless and also a hint that this command line was assembled by a script rather than typed by a human.
- **`i8042.noaux i8042.nokbd`** — "no auxiliary port, no keyboard": a server with no keyboard controller to probe.

"Upon encountering a parameter that it does not understand, the Linux kernel saves the parameter. The kernel later passes the parameter to init" (HLW PDF p. 131) — which is how `-s`, or any option meant for `systemd`, reaches user space unchanged.

There is even a copy of the firmware's handoff in sysfs:

```console
$ cat /sys/kernel/boot_params/version
0x020c
$ wc -c < /sys/kernel/boot_params/data
4096
```

`0x020c` is the boot protocol version, and the 4096-byte `data` blob is the zero page the boot loader filled in — device tree, memory map, command line pointer. It is the machine-readable form of everything above.

## Boot loaders: the chicken-and-egg problem

"The task of a boot loader sounds simple: It loads the kernel into memory, and then starts the kernel with a set of kernel parameters." (HLW PDF p. 131). The difficulty is that the kernel and its configuration live *on a filesystem the boot loader must read before any kernel exists*, using firmware drivers because the real ones are not loaded yet. "Most modern boot loaders can read partition tables and have built-in support for read-only access to filesystems." (HLW PDF p. 132) — that capability is the whole trick.

What a boot loader is for, beyond loading (HLW PDF p. 132):

- "Select among multiple kernels."
- "Switch between sets of kernel parameters."
- Let you edit a kernel name or parameters by hand — a rescue boot without a rescue disk.
- Boot other operating systems.

The main options: "GRUB. A near-universal standard on Linux systems" (HLW PDF p. 132), plus LILO/ELILO, SYSLINUX, LOADLIN, efilinux, coreboot and the kernel's own EFISTUB. The book uses GRUB exclusively.

### BIOS and UEFI are two different mechanisms

**BIOS/MBR.** "the Master Boot Record (MBR) includes a small area (441 bytes) that the PC BIOS loads and executes after its Power-On Self-Test (POST)" (HLW PDF p. 145), and "this is too little storage to house almost any boot loader" (HLW PDF p. 145). So it is multi-stage: the 441 bytes load the rest from the gap before the first partition (or from a BIOS boot partition on a GPT disk). "In all cases except where you have an ESP, the PC BIOS loads 512 bytes from the MBR, and that is where GRUB starts." (HLW PDF p. 147).

**UEFI/ESP.** "there is always a special filesystem called the EFI System Partition (ESP), which contains a directory named efi" (HLW PDF p. 145), "A boot loader file has an .efi extension and resides in one of these subdirectories" (HLW PDF p. 146) — `efi/grub`, `efi/microsoft`, `efi/apple` — and you "must provide a boot loader written for UEFI" (HLW PDF p. 146) rather than BIOS code. The firmware itself can navigate that filesystem, which removes the multi-stage dance.

**Secure boot** is UEFI's extra gate: "When active, this mechanism in UEFI requires boot loaders to be digitally signed by a trusted authority in order to run." (HLW PDF p. 143). An unsigned GRUB simply does not run, which is why distributions ship signed loaders or shims.

**Chainloading** is how one loader starts another: "You can get GRUB to load and run a different boot loader on a specific partition on your disk by chainloading." (HLW PDF p. 144), with "The +1 option to chainloader tells it to load whatever is at the first sector of a partition." (HLW PDF p. 144). That `+1` is the MBR's 441 bytes again, from the other direction.

**Which is this machine?** BIOS-style, or at least not UEFI:

```console
$ ls /sys/firmware
acpi
memmap
$ ls -d /sys/firmware/efi
ls: cannot access '/sys/firmware/efi': No such file or directory
```

A UEFI-booted Linux always has `/sys/firmware/efi`. Its absence, plus `BIOS-provided physical RAM map` / `BIOS-e820:` lines in `dmesg`, means this VM came up through a BIOS-style path. That is also consistent with lesson 19's finding that the disk has no partition table at all: there was nothing for a boot loader to read here.

## GRUB, in detail enough to repair a machine

"GRUB stands for Grand Unified Boot Loader." (HLW PDF p. 133). "To access the GRUB menu, press and hold SHIFT when your BIOS or firmware startup screen first appears." (HLW PDF p. 133), then "Press ESC to temporarily disable the automatic boot timeout after the GRUB menu appears." (HLW PDF p. 134). Press `e` on an entry to see the commands that will run, edit them, and boot — "doing so is usually the easiest way to temporarily fix an erroneous boot" (HLW PDF p. 136).

The confusion in that editor is the word *root*. "GRUB really is an entirely separate world." (HLW PDF p. 135) — its own `ls`, its own `insmod`, its own device names, and its own root:

> "Only the root kernel parameter will be the root filesystem when you boot your system." (HLW PDF p. 136). Every other `root` is "the GRUB root, which exists only inside of GRUB" (HLW PDF p. 136).

GRUB's devices are `(hd0)`, `(hd0,msdos1)`, `(hd0,gpt2)`: "the first hard disk found is hd0, followed by hd1, and so on" (HLW PDF p. 136), and "The msdos prefix on the partitions tells you that the disk contains an MBR partition table" (HLW PDF p. 137). At the `grub>` prompt, `ls` lists devices, `ls -l` shows filesystem types and UUIDs, `echo $root` and `set` show variables — "You can also view all currently set GRUB variables with the set command" (HLW PDF p. 138) — and `$prefix` tells you where GRUB expects its configuration. `ls ($root)/boot` reads a real filesystem from a loader that is not an operating system.

**Configuration** is generated, not edited: "The GRUB configuration directory contains the central configuration file (grub.cfg) and numerous loadable modules with a .mod suffix." (HLW PDF p. 139), and "The grub-mkconfig command itself is a shell script that runs everything in /etc/grub.d." (HLW PDF p. 140). To add entries durably, "you should put your customizations into a new custom.cfg file in your GRUB configuration directory" (HLW PDF p. 140) rather than editing `grub.cfg`, which will be regenerated.

**Installation** is the dangerous part: "Installing GRUB is more involved than configuring it." (HLW PDF p. 141), and "Incorrectly installing GRUB may break the bootup sequence on your system" (HLW PDF p. 142) — the book's advice is to back up the MBR with `dd` (lesson 18) *before* running `grub-install /dev/sda`. On UEFI the equivalent is `grub-install --efi-directory=… --bootloader-id=…` plus `efibootmgr` to announce the loader to the firmware.

**How GRUB works**, compressed from the book's nine steps (HLW PDF p. 146): firmware finds and runs boot code; the GRUB core loads and initialises; it finds its boot partition and reads `grub.cfg`; it gives you a chance to change the configuration; it executes that configuration, loading modules as needed; and finally a `linux` command loads the kernel with its parameters.

### What is actually on this machine

```console
$ ls -la /boot
total 4
drwxr-xr-x  2 root root   60 May  8  2026 .
drwxr-xr-x 19 root root 4096 Jun 15  2026 ..
$ ls /etc/grub.d
ls: cannot access '/etc/grub.d': No such file or directory
```

`/boot` is empty: no `vmlinuz`, no `initrd`, nothing for GRUB to load. `grub-mkconfig`, `grub-install`, `update-grub`, `efibootmgr` and `/usr/lib/grub` are all absent, as is `/boot/efi`. The `dmesg` trace above therefore describes a boot performed *outside* this container, by a host whose files this container cannot see. That is why every GRUB transcript in this section is the book's, quoted as the book's, and why nothing here can be edited, regenerated or reinstalled.

## The initial RAM filesystem

The kernel must mount the root filesystem, but the driver for that disk might be a loadable module — a chicken-and-egg problem one layer down. "On some machines, you may need to load these kernel modules before the true root filesystem is mounted." (HLW PDF p. 129). The workaround is a small filesystem loaded into memory alongside the kernel: "The boot loader might also need to load an initial RAM filesystem image into memory before loading and executing the kernel." (HLW PDF p. 147) — the `initrd` line in a GRUB entry, or `initramfs`.

There is no initrd here (`/boot` is empty, and `dmesg` contains no `Initramfs` line), because the virtio block driver is compiled into this kernel rather than loaded as a module. That is a legitimate configuration, and it is exactly what the initramfs exists to avoid having to arrange.

## The handoff to user space

The book warns that the moment is hard to spot: "However, the following memory management messages are a good indication that the user-space handoff is about to happen" (HLW PDF p. 130) — messages such as `Write protecting the kernel read-only data`. This kernel *does* say it explicitly:

```console
[    0.344186] Freeing unused kernel image (initmem) memory: 2436K
[    0.344814] Freeing unused kernel image (text/rodata gap) memory: 2044K
[    0.345283] Freeing unused kernel image (rodata/data gap) memory: 1848K
[    0.345290] Run /sbin/init as init process
[    0.445950] systemd[1]: systemd 252.39-1~deb12u2 running in system mode (+PAM +AUDIT … )
```

`Run /sbin/init as init process` is stage 7 in one line, and it names the same binary the `init=` parameter asked for. From there, TLC's description of the old world still describes the shape: "When a system starts up, the kernel initiates a few of its own activities as processes and launches a program called init. init, in turn, runs a series of shell scripts (located in /etc) called init scripts, which start all the system services." (TLC p. 100). Modern systemd replaces the scripts with units, but "init runs things" is unchanged — and that is the next lesson.

Before init starts anything, though, the root filesystem is checked: "Each time the system boots, it routinely checks the integrity of the file systems before mounting them." (TLC p. 176). The `ro` mount in the kernel parameters is what makes that safe — lesson 19's `fsck`, wired into the boot sequence you are watching here.

## What is not observable from inside

It is worth being explicit, because boot is the topic where hand-waving is most tempting:

- **The firmware screen, the GRUB menu and the `grub>` prompt** cannot be reached from a running container. There is no reboot button here that comes back.
- **`systemd-analyze`** would normally answer "how long did boot take, and what was slow" — it fails:

```console
$ systemd-analyze time
Failed to connect to bus: No such file or directory
```

No bus, so no boot timing. `dmesg` timestamps are the honest substitute.
- **Nothing here can be repaired** by editing kernel parameters, because there is no loader to edit.

## Why it works

The firmware's job is to find and run code from a fixed location (MBR sector, or an `.efi` file on the ESP) using only its own drivers. The boot loader's job is to turn that into "a kernel with parameters", using its own minimal filesystem code. The kernel's job is to take over the hardware — CPU, memory map, buses, devices — mount a root filesystem, and then *leave* by starting PID 1, freeing its own init memory as it goes.

Each stage trusts the previous one and hands over a specific structure: firmware → boot code at a fixed address; boot code → the zero page at `/sys/kernel/boot_params` with the command line; kernel → an `init` process with a clean address space. Failures are almost always one of these handovers: no boot code (unbootable disk), no kernel found (bad `$prefix`), wrong root (typo in `root=`), or no init (broken `init=`).

The command line is the single most useful object in the whole chain, because it is the one thing you can change at the `grub>` prompt with no tools at all, and it carries `root=`, `init=`, `ro`/`rw` and `quiet` — every one of which is a possible cause of a machine that will not come up.

## When to use what

- "What happened during boot?" → `dmesg`, with `-T` for wall-clock times, `-w` to follow.
- "What parameters did it boot with?" → `cat /proc/cmdline`.
- "BIOS or UEFI?" → `ls /sys/firmware/efi`.
- "How do I change a kernel parameter for one boot?" → GRUB menu, `e`, edit, boot. Not permanent.
- "How do I make it permanent?" → `/etc/default/grub` + `grub-mkconfig -o /boot/grub/grub.cfg` (or the distro's `update-grub`).
- "`grub-install`?" → only when repairing or duplicating a boot disk, after a backup, and never as an experiment.

## Limits and failure modes

- **The ring buffer is finite and circular**; old boot messages eventually scroll out under load. `journalctl -k` or `kern.log` is the durable copy on a normal system.
- **`dmesg` timestamps are seconds since boot**, not wall clock; `dmesg -T` converts at the cost of precision.
- **`/proc/cmdline` is read-only** — it is a record, not a setting.
- **`ro` is normal and `rw` is a choice**; booting `rw` skips the safe `fsck` window.
- **Device names in `root=` are fragile**; a UUID survives hardware changes.
- **A broken `grub.cfg` is recoverable at the `grub>` prompt; a broken boot loader is not**, which is why `grub-install` has a warning block instead of a tip.
- **Secure boot failures look like "nothing happens"**, not like an error message.
- **Containers inherit a boot they did not perform**; nothing about `/boot` here describes the host.
- **`systemd-analyze` needs a bus**; without one it cannot answer, and "Failed to connect to bus" is not a boot problem.

## Connections

- **Lesson 18**'s `/dev/vda` and **lesson 19**'s ext4 mount are stages 4 and 6 of this timeline.
- **Lesson 16**'s PID 1 is stage 7; `/proc/1/comm` says `systemd`.
- **Lesson 17**'s `dmesg`/ring buffer is the same buffer used here, and its page-fault and memory numbers appear in the `Memory:` line.
- **Lesson 19**'s `fsck` and `/etc/fstab`'s sixth field are why the root is mounted `ro` first.
- **Lesson 21** picks up where `Run /sbin/init as init process` leaves off: what init actually does, units and targets.
- **Lesson 38**'s deploy script can read `/proc/cmdline` and `/sys/firmware/efi` to know what kind of machine it is on.

## Check yourself

1. Name the seven kernel initialisation stages in order, and say which one needs an initramfs and why.
2. What are the two meanings of "root" in a GRUB configuration, and which one points at your filesystem?
3. Why is `root=/dev/sda1` worse than `root=UUID=…`, and what could break it?
4. How do you tell whether a Linux system booted through UEFI?
5. The kernel logs `Run /sbin/init as init process`. What happens if that file is missing or `init=` names a nonexistent path?

### Answers

1. CPU, memory, bus discovery, device discovery, auxiliary subsystems, root mount, user space start. Stage 6 can need an initramfs when the driver for the root disk is a loadable module rather than built into the kernel.
2. The GRUB root (`$root`, e.g. `(hd0,msdos1)`) is where GRUB looks for kernel and initrd files; the kernel parameter `root=` is the filesystem the *Linux kernel* mounts. Only the latter is your running root.
3. Because `sd*` names depend on discovery order (lesson 18): adding or removing a disk renumbers them, and the parameter then names the wrong filesystem — or none.
4. `/sys/firmware/efi` exists (and the firmware entries are in `efibootmgr`); its absence means BIOS-style boot, as on this machine.
5. The kernel panics with something like "No working init found" / "Kernel panic - not syncing: Attempted to kill init", because PID 1 is mandatory and there is nothing else to run. Recovery is editing the parameter at the GRUB prompt.

## Exercises

1. Read `/proc/cmdline` and classify every parameter: flag, `key=value`, or something passed through to init. Which ones would you remove on a server, and why?
2. Dump `dmesg` with timestamps and mark the seven stages from this lesson's table. How many milliseconds pass between the root mount and the user-space start?
3. Check `/sys/firmware/efi` on any machine you have access to. If it exists, list `/boot/efi/EFI` and identify each loader by directory name.
4. On a machine with GRUB, press `e` at the menu (do not change anything), and write down every `root` reference in the entry and what each one means.
5. `dmesg | grep -i` for `vda` and compare the sector count with `/sys/block/vda/size` and `lsblk -b`. Why do all three agree?
6. Make `dmesg` show a runtime message of your own: run a failing `mount` of a nonexistent device and find its line in the buffer.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Boot knowledge pays off in diagnosis | HLW PDF p. 127 | "Your ability to identify each stage of the boot process will prove invaluable in fixing boot problems and understanding the system as a whole." |
| The chapter covers kernel-side boot | HLW PDF p. 127 | "how the kernel moves into memory up to the point where the first user process starts" |
| Boot produces diagnostic messages | HLW PDF p. 128 | "Traditional Unix systems produce many diagnostic messages upon boot that tell you about the boot process." |
| dmesg is a limited ring buffer | HLW PDF p. 128 | "The dmesg command uses the kernel ring buffer, which is of limited size" |
| Employers: kern.log | HLW PDF p. 128 | "Look at the kernel system log file." |
| The seven stages | HLW PDF p. 129 | "Upon startup, the Linux kernel initializes in this general order" |
| Root mount precedes init | HLW PDF p. 129 | "the kernel must mount a root file-system before starting init" |
| Modules may be needed early | HLW PDF p. 129 | "On some machines, you may need to load these kernel modules before the true root filesystem is mounted." |
| Memory messages mark the handoff | HLW PDF p. 130 | "the following memory management messages are a good indication that the user-space handoff is about to happen" |
| Memory-protection messages mark the handoff | HLW PDF p. 130 | "Write protecting the kernel read-only data" |
| The boot loader passes kernel parameters | HLW PDF p. 130 | "the boot loader passes in a set of text-based kernel parameters that tell the kernel how it should start" |
| Flags and key=value | HLW PDF p. 130 | "simple one-word flags, such as ro and quiet, or key=value pairs" |
| root= is critical | HLW PDF p. 130 | "one that is critical is the root parameter" |
| ro is the normal choice | HLW PDF p. 131 | "The ro parameter is normal; it instructs the kernel to mount the root filesystem in read-only mode upon user space start." |
| Unknown parameters go to init | HLW PDF p. 131 | "Upon encountering a parameter that it does not understand, the Linux kernel saves the parameter." |
| -s means single-user | HLW PDF p. 131 | "the kernel passes the -s to the init program to indicate that it should start in single-user mode" |
| A boot loader's task | HLW PDF p. 131 | "The task of a boot loader sounds simple: It loads the kernel into memory, and then starts the kernel with a set of kernel parameters." |
| Loaders read filesystems | HLW PDF p. 132 | "Most modern boot loaders can read partition tables and have built-in support for read-only access to filesystems." |
| Kernel selection | HLW PDF p. 132 | "Select among multiple kernels." |
| Parameter sets | HLW PDF p. 132 | "Switch between sets of kernel parameters." |
| GRUB is everywhere | HLW PDF p. 132 | "A near-universal standard on Linux systems" |
| GRUB's name | HLW PDF p. 133 | "GRUB stands for Grand Unified Boot Loader." |
| Reaching the menu | HLW PDF p. 133 | "To access the GRUB menu, press and hold SHIFT when your BIOS or firmware startup screen first appears." |
| ESC stops the timeout | HLW PDF p. 134 | "Press ESC to temporarily disable the automatic boot timeout after the GRUB menu appears." |
| Editing is the quick fix | HLW PDF p. 136 | "doing so is usually the easiest way to temporarily fix an erroneous boot" |
| GRUB is its own world | HLW PDF p. 135 | "GRUB really is an entirely separate world." |
| Only root= is the filesystem | HLW PDF p. 136 | "Only the root kernel parameter will be the root filesystem when you boot your system." |
| The other root is GRUB's | HLW PDF p. 136 | "the GRUB root, which exists only inside of GRUB" |
| GRUB device names | HLW PDF p. 136 | "the first hard disk found is hd0, followed by hd1, and so on" |
| msdos means MBR | HLW PDF p. 137 | "The msdos prefix on the partitions tells you that the disk contains an MBR partition table" |
| set lists variables | HLW PDF p. 138 | "You can also view all currently set GRUB variables with the set command" |
| grub.cfg lives with modules | HLW PDF p. 139 | "The GRUB configuration directory contains the central configuration file (grub.cfg) and numerous loadable modules with a .mod suffix." |
| grub-mkconfig runs grub.d | HLW PDF p. 140 | "The grub-mkconfig command itself is a shell script that runs everything in /etc/grub.d." |
| custom.cfg for additions | HLW PDF p. 140 | "you should put your customizations into a new custom.cfg file in your GRUB configuration directory" |
| Installing is harder | HLW PDF p. 141 | "Installing GRUB is more involved than configuring it." |
| Bad installs break boot | HLW PDF p. 142 | "Incorrectly installing GRUB may break the bootup sequence on your system" |
| Secure boot gate | HLW PDF p. 143 | "When active, this mechanism in UEFI requires boot loaders to be digitally signed by a trusted authority in order to run." |
| Chainloading | HLW PDF p. 144 | "You can get GRUB to load and run a different boot loader on a specific partition on your disk by chainloading." |
| +1 means the first sector | HLW PDF p. 144 | "The +1 option to chainloader tells it to load whatever is at the first sector of a partition." |
| MBR is 441 bytes | HLW PDF p. 145 | "includes a small area (441 bytes) that the PC BIOS loads and executes after its Power-On Self-Test (POST)" |
| 441 bytes is not enough | HLW PDF p. 145 | "this is too little storage to house almost any boot loader" |
| The ESP exists | HLW PDF p. 145 | "there is always a special filesystem called the EFI System Partition (ESP), which contains a directory named efi" |
| .efi files in subdirectories | HLW PDF p. 146 | "A boot loader file has an .efi extension and resides in one of these subdirectories, along with other supporting files." |
| UEFI needs UEFI loaders | HLW PDF p. 146 | "you must provide a boot loader written for UEFI" |
| GRUB's first step | HLW PDF p. 146 | "The PC BIOS or firmware initializes the hardware and searches its boot-order storage devices for boot code." |
| BIOS loads 512 bytes | HLW PDF p. 147 | "In all cases except where you have an ESP, the PC BIOS loads 512 bytes from the MBR, and that is where GRUB starts." |
| initramfs is loaded with the kernel | HLW PDF p. 147 | "The boot loader might also need to load an initial RAM filesystem image into memory before loading and executing the kernel." |
| init starts the services | TLC p. 100 | "When a system starts up, the kernel initiates a few of its own activities as processes and launches a program called init." |
| fsck runs before mounting | TLC p. 176 | "Each time the system boots, it routinely checks the integrity of the file systems before mounting them." |
