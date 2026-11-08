<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Linux NTSync feature delta

Pinned Wine11.0 contains Linux NT synchronization support in its Unix ntdll
library and wineserver. Building without linux/ntsync.h excludes this code.
The AROS Linux personality provides the device through LinuxHost; its
[mechanism contract and tests](https://github.com/pomaros/wincompat-aros/blob/main/tests/linux/NTSYNC.md)
remain owned by wincompat-aros. The separate Native AROS NT backend is unaffected.

`tools/build-linux-ntsync-delta.py` compiles the two feature-bearing translation
units with HAVE_LINUX_NTSYNC_H and the pinned Linux v6.14 UAPI header. It leaves
the existing source and build trees intact. Both original ELF files must first
re-link byte-for-byte to the deployed references. Candidate links then substitute
only ntdll's Unix sync object and wineserver's inproc_sync object, retaining the
selected cohort's loader, relay and virtual-memory fixes. The receipt binds
source, UAPI, headers, link objects and both reference/candidate hashes.

Supply the pinned Wine source/build, the selected ntdll link-command record,
actual deployed reference files, a cross compiler, a fresh output directory and
an include directory containing only `linux/ntsync.h` from Linux v6.14. Retain
the header's Linux syscall-note license. Other Linux headers resolve from the
selected compiler sysroot; the HOST test's minimal linux/types.h must not be used.

The tool emits COMPILED_NOT_EXECUTED. Stop the owned Wine session before changing
its ntdll Unix library or wineserver, retain both reference files for rollback,
and transfer both candidate files through the verified guest agent. Use the
controller implementing the matching NTSync contract. Runtime checks must prove
actual device use and public Windows wait-all, semaphores, recursive/abandoned
mutexes, APCs and timers in both ARM64 and x86, followed by normal session cleanup.
Library acceptance does not establish Qt responsiveness or Battle.net login;
those require the maintained reproductions and actual client run.
