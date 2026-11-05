<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Experimental WoW64 backend

The AROS bootstrap can pair native ARM64 ntdll/wow64/wow64win with an I386
ntdll and an unmodified FEX WoW64 module. Original bootstrap integration and
low-address PE mapping live in wincompat-aros. Cross-compilation, HOST checks,
translated loader execution and a completed Windows application have distinct
acceptance scopes; this backend alone does not qualify Battle.net.

The backend supports PE32 section metadata and normalized32-bit process
parameters. ProcessWow64Information returns the bound process-owned low PEB.
SystemSupportedProcessorArchitectures reports the configured native/emulated
machines; SystemEmulationBasicInformation returns the configured32-bit address
limit. These values are enabled per profile rather than globally advertising
an emulator that is absent.

MEM_ADDRESS_REQUIREMENTS carries a copied24-byte structure through the native
transport. Allocation clips its inclusive bounds and alignment to admitted
address windows. Existing VM protection, rollback and poisoning rules apply.
ZeroBits accepts counts1–21 and contiguous masks; unsupported masks fail.
Image views independently validate the final complete image against ZeroBits
before any guest copy or publication. The provider selects the placement.

The ARM64 dispatcher supports ThreadWow64Context only for the current thread
with an owned I386 CPU area. It copies the requested control, integer, segment,
floating-point, debug and extended-register groups through staged storage, and
marks set-context state for emulator reload. Foreign-thread context remains unsupported. Same-process initially suspended
x86 children now receive owned low TEB64/TEB32, CPU context and guarded stacks
through the original controller. Two real x86 workers execute, synchronize and
join through unmodified FEX in QEMU; mixed-bitness child processes remain pending.

Each owned32-bit TEB initializes StaticUnicodeString to its own261-WCHAR
StaticUnicodeBuffer, with zero length and522-byte capacity. Nonallocating
ANSI filename/module conversions use this storage. Main and worker TEBs share
the same bounded builder; no pointer references another thread's scratch area.

Sort keys and all five normalization forms map their real pinned NLS files.
The original bootstrap's WoW64 data arena keeps these snapshots below4GiB for
both architectures. Native data pointers must survive32-bit thunk conversion.
NtTestAlert uses the same owned-channel APC provider as alertable NtContinue;
an absent provider, inactive channel or unsupported pending APC fails explicitly.
The selected profile admits no APC producers; adding one requires a real queue
and delivery implementation before the empty-queue provider can be retained.

The HOST image, process, system, VM and view tools exercise these components
with sanitizers and Windows ABI layout assertions. They do not execute x86.
The exact guest progress and application evidence belong to the
[program roadmap](https://github.com/pomaros/wincompat-aros/blob/main/docs/ROADMAP.md).
