<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Upstream Wine defects fixed in this queue

Every defect in upstream Wine code that we find and fix is listed here. Gaps
in our own AROS backend (`dlls/*/aros/`, `server/aros`) are ordinary queue
work and are not listed. The fix lives in our patch queue and never waits on
upstream. Wine maintainers do not accept LLM-generated code (wine-devel,
"AI Assisted Code Contributions Policy" and "Question about AI-generated code
policy", checked 2026-11-02), so we open no merge request there. When the
lock moves to a newer Wine, check each entry: drop our patch if upstream
fixed the defect.

| ID | Defect | Fixed by | Present upstream |
|---|---|---|---|
| WINE-1 | ARM64EC x87 control word is 0 after an exception resume | [0126](../patches/0126-ntdll-arm64ec-default-x87-control-word.patch) | yes, master 2528aff2 (2026-10-30) |
| WINE-3 | ARM64 suspension can strand translator compilation/invalidation locks | [Linux0007](../patches-linux/0007-wow64-defer-suspension-through-emulator-critical-sections.patch) | reproduced at pinned11.0; later upstream not checked |
| WINE-2 | First writes leave WRITECOPY protection metadata unchanged | [Linux0002](../patches-linux/0002-ntdll-track-first-write-copy-faults.patch), [0003](../patches-linux/0003-ntdll-retain-private-page-history.patch) | reproduced at pinned11.0 db11d0fe; later upstream not checked |
| WINE-4 | ntoskrnl attaches with a null kernel pool after HeapCreate fails | [Linux0015](../patches-linux/0015-ntoskrnl-check-pool-creation.patch) | reproduced with pinned Wine 11.0 |
| WINE-5 | Kernel driver data requires an executable pool at process attach | [Linux0016](../patches-linux/0016-ntoskrnl-separate-data-pool.patch) | yes, pinned Wine 11.0 |

## WINE-4 — Failed kernel pool creation during process attach

On the installed ARM64 system without executable heap support, ordinary Windows
heap allocation succeeded and HeapCreate with HEAP_CREATE_ENABLE_EXECUTE returned
NULL. Wine continued driver initialization. Its device service later used the
invalid handle and started the debugger on an unhandled read at address 0x8a0.

Linux0015 checks the pool before registering callbacks. Wine's loader calls
process detach after a failed attach, so that path also checks the heap.
All three device service processes now report STATUS_DLL_INIT_FAILED on the
same system. The console exits zero and LinuxHost drains its workers. Starting
the services still requires a usable executable pool.

## WINE-3: Suspension strands a translator code-invalidation lock

Pinned ARM64 usr1_handler suspends a translated thread without honoring CHPE
InSimulation or SuspendDoorbell. WoW64 memory callbacks also run without a
suspension guard, including native NT calls inside translator invalidation
locks. A requesting translated thread can then wait indefinitely on a lock held
by its suspended target before it can query or resume that target. Linux0007
implements safe-point deferral and guards these callbacks; see the
[suspension contract](LINUX-SUSPENSION.md). Windows JIT stress execution and
actual application results are recorded separately in wincompat-aros. This is
reproduced with pinned11.0; later upstream revisions are not assessed.

## WINE-1: ARM64EC x87 control word is 0 after an exception resume

`context_arm_to_x64()` in `dlls/ntdll/unwind.h` (line 174 at master 2528aff2)
starts with `memset(ec_ctx, 0, ...)` and never sets `AMD64_ControlWord`. The
ARM64 context has no x87 state, so the converted x64 context carries control
word 0: 24-bit precision control and every x87 exception unmasked.
`capture_context()` in `signal_arm64ec.c` uses the Windows default `0x27f`
("hard-coded x87 control word") for the same reason.

`dispatch_emulation()` (KiUserEmulationDispatcher) converts the ARM64 context
with this function before `BeginSimulation`. An emulator that loads the x87
state from `ContextAmd64` (Box64EC does, in `x87_context_to_emu`) therefore
runs the x64 thread with control word 0 after any exception, APC or
NtContinue that resumes x64 code through the emulation dispatcher.

Observed with a Windows x64 console under Box64EC: after a vectored handler
continues an access violation, `fild 7; fild 3; fdivp; fstp qword` yields 7/3
rounded to 24 bits instead of the correctly rounded double, and `fnstcw`
reads 0. Found by the wincompat-aros W-CPU workload.

Fix: set `AMD64_ControlWord = 0x27f` in `context_arm_to_x64()`, matching
`capture_context()`. A complete fix would preserve the emulator's actual x87
control word across the round trip; the ARM64 context cannot carry it.

## WINE-2: first writes retain WRITECOPY metadata

Wine11.0 get_unix_prot grants native write permission for VPROT_WRITECOPY,
so no fault records the transition to a private writable Windows page.
VirtualQuery and VirtualProtect's old-protection result remain8 instead of4
after a write (80 instead of40 for executable copy views). The pinned
kernel32 virtual tests document these transitions with todo_wine checks.
A standalone PE32 reproduces both image and file-view cases under LinuxHost.

Blizzard CEF108's V8 flags-freezing helper successfully makes its flags page
readonly, then checks that old protection equals PAGE_READWRITE. Both standalone
renderers trap at libcef RVA016d00e1 on that check. The small memory fixture
reproduces the incorrect metadata without CEF.

Linux0002 tracks first writes after signal setup on4KiB hosts. Actual focused
AROS tests now pass; [queue notes](../patches-linux/README.md) record binaries,
evidence and limits. Linux0003 preserves observed private-page history through
reprotection; its expanded focused test passes. Larger host pages and unobserved
pre-signal writes remain outside the fix. No claim of full COW semantics or Battle.net
login acceptance follows from this bounded fix.
