<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Journal

## 2026-11-12 — Combine source-bound Qt timer yielding with the CEF fallback

The CEF-only application run still spends nearly10seconds out of10 in a Qt
timer-message drain. Linux0014 (source37b511e1) independently opts in through
WINE_AROS_QT_TIMER_YIELD=1, checks Qt5Core identity and original branches, then
applies the existing qt-aros source-correlated eight-byte correction before
TLS/entry initialization. It restores the code-page protection and flushes
the instruction cache; NT failures abort initialization. Vendor files stay
unchanged. This is a binary diagnostic, not a source-built Qt distribution.

All14 Linux patches replay on Wine11.0 to tree00174ca8bb7f. Candidate i386
ntdll c947dc1220c5 rebuilds only loader.o on a matched loaded-section reference.
The HOST tool executes the actual Qt selector on the original DLL, checks
both relative branch targets and exactly eight changed bytes, rejects wrong
identity/signatures and injects protection/cache failures. HOST mprotect models
write permissions only: an initial fixture attempt to request executable
anonymous pages was rejected by macOS, not an AROS runtime failure. CEF selector
regression passes independently. Build and HOST receipts are in
Build/w-wine-qt-cef1; actual application evidence belongs to wincompat-aros.

## 2026-11-12 — Opt-in CEF mapped-image MEM_RESET selection

Linux0013 carries source commita1ca46b6. It changes four writable private data
bytes before CEF TLS/entry initialization, with an explicit environment opt-in
and ASLR-aware instruction/literal/PE fingerprint. The vendor DLL is untouched;
the CEF source defect and source patch are owned by the private cef-aros queue.
This is an application compatibility diagnostic, not a generic Wine-lock fix.

All13 Linux patches replay on pinned Wine11.0 to tree3fbca57394a0. The unchanged
i386 ntdll re-link matches the deployed d96d32336b8a loaded sections except
debug-directory time. Candidate790b5120 replaces loader.o, is copied through the
Native agent and read back byte-identical. The actual selector passes HOST
controls with the exact original vendor image at two addresses, including
wrong identity/signature/writability/opt-in refusals and exact four-byte writes.
Recipe, commands, source/header/object hashes and receipts are retained in
wincompat Build/w-wine-cef-reset1. These are not application acceptance.

AROS/QEMU session cef-loader1 prints actual AROS_CEF selection markers in
multiple CEF processes. Original Qt and CEF stay on disk. The client still has
slow startup, so this marker establishes selection rather than stability or
speed. Continue display/critical-section diagnosis in wincompat-aros; no game
download or upstream submission.

## 2026-11-08 — CHPE suspension and WoW64 memory-callback guards

Linux0007 implements the [translated suspension contract](docs/LINUX-SUSPENSION.md).
The pinned Linux queue replays to treea86b6a939514; source commite983d53f.
The original ntdll re-links exactly to the actual3bb02622160b. WoW64's reference
loaded sections match the deployed691165af519d except the debug-directory
timestamp; code, data, unwind and relocation bytes agree. Candidate ntdll
9e7a32c8c7ff and WoW64ea37c1c19aec are installed after root9/server shutdown,
then independently read back. Moving helper declarations inside the include
guard and rebuilding preserves exact DLL bytes after freezing only COFF/debug
timestamps to the installed values. Build/w-wine-chpe1 retains commands,
all input hashes, replay.json and the final timestamp-frozen DLL.

Under the same QEMU/kernel/controller/musl, root10 i386 job1/Win224 completes32
JIT suspend/context/resume rounds and joins its worker in3575ms; ARM64
job2/Win236 does likewise in2220ms. Both exit0. The preceding unpatched i386
runs stop at rounds4 and9 and reach their180s auxiliary bound. The independent
snapshot shows worker256 holding the invalidation path through
BTCpuNotifyMemoryFree while parent252 waits in CompileBlock/lock_shared.
Deferring only InSimulation would not cover that callback. Runtime evidence is
Build/w-chpe-wine1/result.json. No whole-application speedup or login acceptance
is inferred from these controls; the actual Battle.net run is tracked there
separately. Nothing is submitted upstream.

## 2026-11-07 — Small process relay avoids copying the Wine client

Linux patch0004 and tools/linux-spawn-relay.c add an explicit
WINE_AROS_SPAWN_RELAY opt-in. argv/environment/fd preparation is done in the
parent; a CLONE_VM|CLONE_VFORK callback only fcntls the child descriptors then
execs. The freshly exec'd small relay forks to detach and launches the ordinary
Wine loader, retaining architecture/preloader fallbacks, stdio/session/cwd and
the Wine server socket handshake. No change to the generic kernel fork path.

The first posix_spawn prototype failed Wine service startup: its signal resets
modify musl transport's shared global actions array. That binary is retained
as ntdll-posix-spawn-rejected.so; memory-cow alone passed but did not qualify it.
The revised callback never resets those shared actions. Its ntdll SHA256 is
3bb02622160b1119a8ba4f954a47e2774fe4c386b1ad72d75f33decc08647f24;
source f5054ede, full queue replay6b93ed4385481436d43d45ec87c67a939756eae2.
Five affected ntdll inputs equal the tested source. Build/w-wine-spawn-build1
retains commands, identities, rejected/current Wine logs and mechanism evidence.
Actual Linux relay cases pass261/170ms from a96MiB parent. Revised actual Wine
run passes memory-cow and Agent-style HTTP IPC with exit0; services do not show
the prototype's fatal exits. The isolated locked api36s VM now runs actual
Battle.net via the relay: wrapper248, Agent HTTPready13447ms, client CreateProcess
returns14132ms. Runner READY39144 limit3600s; job3 starts122787, client bound45min.
Actual CEF utility relay forks take6/8ms (storage/network), then exec correctly;
initialization remains slower. The full dark client frame is visible afterwards,
but no login form yet. Login remains pending. See docs/LINUX-SPAWN.md; no native M1 execution or general
Linux fork-COW acceptance.

## 2026-11-05 — Direct Battle.net setup and directory creation descriptors

Queues178–184 carry the redirected device-control failure status, bounded page
commit alignment, real current-process thread opens, layered software surfaces
and placement, and representable directory-creation security. The actual official
setup runs directly in a clean AROS/HVF profile with4096MiB; the former copied
macOS-installed client is not its installation source. The real request for
ProgramData/Battle.net contains an absolute DACL granting inheritable full
control to Users, Administrators and Creator Owner. Its validated normalization
allows the official setup to create that directory and Setup/bna_2/Logs in AROS.
The assembly validator executes on the host; the desktop backend's existing
sanitizer/layout checks pass with layered-placement failure-preservation cases.
Delta replay and runtime scope are recorded in wincompat-aros. Installation,
Windows networking and visible native alpha composition are not qualified.
No upstream submission or push.

## 2026-11-05 — Public Windows FindFirstFile over real native entries

Queue174 admits a genuine single-star all-files search and class63 extended
records, preserving real metadata/UTF16 names, streaming, EOF and close ownership.
The public Windows x86 FindFirstFile/Ex, FindNextFile and FindClose gate passes
under AROS/QEMU/FEX: file size/type, directory type, independent restart, EOF,
missing parent and unsupported non-star filter,59 independently checked stdout
bytes, exit0, no pending/pages. HOST three-chunk extended-record/Unicode checks,
pinned layout assertions, AROS file-object compilation and full174-patch isolated
index replay pass. Other masks and stable file-ID identity are not provided;
unavailable file IDs/reparse/EA/short names are zero. No fake directory entries.

Evidence: wincompat-aros/docs/desktop/find-first-evidence.json. Two earlier
fixture/invocation failures are retained separately: incorrect C escapes and
an extra newline in the console contract. They are not backend acceptance.
An actual-client follow-up captures explorer.exe /desktop from Wine's desktop
initializer; upstream explicitly permits its failure and falls back to native
root creation, so this is not a demonstrated Battle.net child-process blocker.

## 2026-11-05 — Native create-new directories

Queue173 provides real native directory creation with owned leases and preallocated
handle/object state. Genuine ARM64 and x86 Windows CreateDirectory probes pass
under QEMU: exact73-byte stdout, collision/parent/regular-file preservation,
actual child enumeration, closed handles, exit0 and zero pending/pages. Owner
HOST sanitizers and AROS file-object compilation pass. Full173-patch isolated-index
replay matches source93d6bdb0; this is not a new git-am history replay.
The actual installer now creates its cache directories and then reaches the
separate non-NULL security-descriptor boundary for ProgramData/Battle.net.
Evidence: wincompat-aros/docs/desktop/directory-create-evidence.json.
No kernel/FEX edit, publication or native hardware qualification.

## 2026-11-05 — Owned process hard-error mode

The actual installer independently calls NtSetInformationProcess class12,
current process, ULONG value1. Queue172 implements genuine owned query/set state,
default0 as pinned Wine, with copied guest input, exact lengths and invalid-call
preservation. Real Windows ARM64 and x86 GetErrorMode/SetErrorMode probes pass:
initial/change/previous/refusal/restore,61 exact stdout bytes, exit0 and no
pending/pages. HOST independent-process/malformed-request sanitizers, AROS object,
ARM64 dispatch assembly and image-query regression pass. Full172-patch isolated
index replay matches the tested source tree. Evidence belongs to
wincompat-aros/docs/desktop/process-error-mode-evidence.json and the linked
real installer input capture. No kernel/FEX edit, publication or M1 access.
Actual installer file creation/security and browser/HTTPS/login remain separate.

## 2026-11-05 — Windows folder profile and empty registry classes

Queue171 normalizes zero-length NtCreateKey class descriptors before copied
name fragmentation. Genuine Windows ARM64/x86 RegCreateKeyExW(NULL) and A(empty)
create/reopen, refuse nonempty classes without key creation and close all public
handles:62 exact stdout bytes, exit0, no pending/pages. HOST registry/metadata
regressions and full171-patch isolated-index replay pass. Evidence:
wincompat-aros/docs/desktop/empty-registry-class-evidence.json.

The genuine x86 folder probe passes with53 exact bytes, exit0 and complete
cleanup. Same-PE controls isolate empty environment, class marshalling, owned
ProfileList metadata and WINEUSERNAME. Wine GetUserNameW uses WINEUSERNAME;
Shell32 user-profile expansion does not check a failed getter before using its
buffer. The explicit local profile stages Windows base directories and owns
Software ProfileList only; no Battle.net directory or API result is synthesized.
The partial2-class cache is observed then destroyed; standard W-CON's full-cache
assertion is preserved. Evidence:
wincompat-aros/docs/desktop/windows-folder-profile-evidence.json.

NtDeleteKey is separately unsupported; the class gate closes handles and retains
ordinary volatile metadata until profile destruction. The actual installer
valid-path/security rerun, persistent/shared registry, HTTPS/browser/login and
native M1 execution remain separate. All integration is local; no publication.

## 2026-11-05 — Real fonts and DOS64 directory metadata

Queue167..170 and native WineProcess enumerate the real font directory, transport
64-bit metadata and initialize Native RTL translations in the WoW64 GUI adapter.
Genuine Windows x86 GDI font and NT directory probes pass under unmodified FEX;
both ARM64 variants also pass. All four diagnostic profiles independently verify
stdout, exit0 and no pending/retained pages. Evidence belongs to
wincompat-aros/docs/desktop/wow64-gdi-font-evidence.json and
wincompat-aros/docs/desktop/directory-enumeration-evidence.json.

HOST sanitizer stream/lifetime/metadata and file/read/create/write/output checks
pass; the file backend compiles for AROS. Full170-patch isolated-index replay
matches the tested source tree. The native DOS64 library is demand-loaded from
LIBS; adding it as a boot resident was correctly refused by the strict resident
count. Core/boot checks and FEX are unchanged. A future coherent package must
include dos64.library; these mixed-component runs are not coherent qualification.
The first direct console run had a wrong GUI cache expectation, resolved by an
explicit verified absent-cache profile. The output regression tool's stale
marker count is corrected. The lot is integrated locally; nothing is published.
Real Battle.net installer, HTTPS/browser and native M1 acceptance remain separate.

## 2026-11-05 — Native WoW64 font case-table candidate

Candidate167/6f9a794f initializes native RTL translations from the actual NLS
mappings published by the32-bit locale initializer before PE Win32u USER init.
Independent hardware-fault capture proves null-table reads in native
RtlUpcaseUnicodeChar from find_cached_gdi_font. The symbol map was linked from
the exact original DLL bytes. Candidate compiles/links and167 patches replay
to f39ef881daaacc987ff3c5b429452fa14d7b59d5. Independent entry capture confirms
the native uppercase/lowercase slots bind the real NLS mapping after correction.
The public GDI probe moves beyond memory-DC creation, but no complete GDI/font
pass is claimed: ordinary installed fonts require NtQueryDirectoryFile35,
which the current backend lacks. The real synchronous8192-byte class3 request
is captured; real DOS64-backed enumeration is next. See wincompat-aros
docs/desktop/bnet-native-nls-diagnosis.json and font-directory-boundary.json.
This candidate remains on its local work branch pending the runtime gates.

## 2026-11-05 — WoW64 ANSI module conversion scratch buffer

Queue166/7cb4d1b0 initializes the per-thread32-bit StaticUnicodeString pointer
and522-byte capacity. Native64 initialization was already present. The actual
installer null call was independently captured after its dynamic lookup of
TryEnterCriticalSection. Both exports exist; an unchanged Windows probe failed
ANSI kernel32 lookup while Unicode succeeded (exit5007e). With the corrected
TEB, that same PE resolves both module names and the kernel32-to-ntdll forwarder,
calls the actual function recursively, balances cleanup and exits0 with44 stdout
bytes independently reread and zero retained resources. HOST bounds/ABI checks
and the full166-patch replay pass (tree9b788a0785af5abbb3e041a43ece2b309f12e4cb).
Program evidence: wincompat-aros/docs/desktop/wow64-ansi-module-evidence.json.
Actual installer progression, login/HTTPS and native M1 are separate gates.

## 2026-11-05 — Explicit WoW64 ntdll diagnostic layout

Queue165/bf8cd4ba reserves ntdll Unix handle1 for the mapped32-bit DLL; native
ntdll retains handle0. FEX remains unmodified. The bootstrap decoder reads the
explicit pointer32/length@4 layout instead of treating the length as pointer
high bits. Independent installer capture proves that secondary defect and
recovers the original null-execute message. Real Windows x86 AND ARM64 probes
pass384 exact debug bytes, empty write,31-byte independently reread stdout,
exit0 and zero pages/services. HOST helper tests and full165-patch replay pass
(tree c6e298afcd4e44935bf4f6f4e33d8e5b7b1d76ed). Evidence is in
wincompat-aros/docs/desktop/wow64-debug-write-evidence.json. The original
installer failure, login/HTTPS and native hardware are not qualified.

## 2026-11-05 — Real Windows x86 window and thread timers

Queue164/f4073287 owns real monotonic timer deadlines and QS_TIMER/event wakes,
periodic coalescing, filtered/non-consuming retrieval, replacement, allocated
thread timer IDs, cancellation and window/thread teardown. The coordinator
polls actual due state; no fabricated periodic message stream is used.
HOST sanitizer suite12 groups/layout checks pass; full164 replay matches tree
e366efd7471e24e2332c11e127357afeaae9a426. Actual Windows x86 SetTimer/GetMessage/
KillTimer passes QEMU through unmodified FEX for both window and thread timers:
53 stdout bytes independently reread, exit0, zero pages/services/timers, clean
window/class teardown. This is a component diagnostic; Battle.net and native
hardware remain separate. Evidence: wincompat-aros/docs/desktop/window-timer-evidence.json.
Earlier probe profiles omitted GUI classes; their create_class203 refusals were
configuration failures, not missing-module proof. Native last-error propagation
in the PE-mode WoW64 GUI path needs separate follow-up.

## 2026-11-05 — Owned query-only process token handles

Actual installer worker capture identifies NtOpenProcessToken0xb5, process=-1,
TOKEN_QUERY8. Queue163/e6c554dd binds owned token handles to the common table;
rights, failure rollback, duplicate/close and stale identity are enforced.
The x86 Windows probe passes through unmodified FEX: short TokenUser length,
exact SID, refused adjustment rights, query denied on zero-right handle, close
and stale refusal;58 stdout bytes independently reread, exit0, zero resources.
HOST sanitizer/layout controls and full163-patch replay pass, tree
b7fa35582e504d9e3f4e43a06fb47f6d2c30b4ae. QEMU component diagnostic only.
Other token information classes and actual Battle.net/browser/HTTPS/M1 remain
unqualified. See wincompat-aros/docs/desktop/token-handle-evidence.json.

## 2026-11-05 — Real Windows x86 worker lifecycle

Queue161/162 (backend254bfde1) admits observed WoW64 thread masks, owns low
TEB64/TEB32/CPU snapshots and guarded low stacks, and transports bounded copied
thread-alert arrays to real retained alert events. Independent dispatcher
captures identify the actual creation and alert requests before implementation.
The actual x86 file/two-worker/event/resume/wait/join diagnostic passes through
unmodified FEX:66 stdout bytes independently reread, exit0, zero resources.
ARM64 CPU/exception/file regression passes:10 joined workers,105 stdout bytes,
zero pending services/pages. Both are QEMU component diagnostics.
All162 patches replay to dab9de667e51e1a2c0847ae0c3f81f875ca95e4c.
HOST parser/TEB-layout/bounded-VM/alert-fragment sanitizer controls pass.
Mixed-bitness child processes, browser, HTTPS and native M1 remain unqualified.
Evidence: wincompat-aros/docs/desktop/wow64-thread-evidence.json.

## 2026-11-05 — Actual Windows x86 named event lifecycle

Queue160 follows an independent capture of the real installer NtOpenEvent:
root350, access100002,140-byte Local\{C15730E2-145C-4c5e-B005-3BC753F42475}
-once-flag name. Per-open handle rights wrap retained signal state. The opt-in
controller-local ASCII event provider handles Local aliases, fragmented names,
OPENIF, real missing-name errors, manual/auto wait state, reset and closure.

The genuine public Windows x86 event probe passes QEMU: multi-fragment names,
existing-object return, rights, Set/Reset/Wait/Close, last-handle name retirement
and recreation;81 stdout bytes independently reread, exit0 and zero resources.
Event/wait/thread HOST regressions pass, including bounded4096-object teardown.
The thread tool expected eight markers although its unchanged test prints nine;
its count is corrected. Full160 replay matches tree
bafc0c202718a35e4a792b006a09e367cbed98a4 (developmentceaf2665).
Actual ARM64 CPU/exception/console regression is terminal DIAGNOSTIC_PASS:
10 joined workers,105 stdout bytes independently reread and zero resources.

This is not a shared event broker: cross-process/global/inherited events,
non-ASCII names and event/mutant cross-type coalescing need W-OBJ. No Battle.net
window, encrypted TLS or M1 acceptance. Work remains local, no publication.

## 2026-11-05 — Absent CRT inheritance diagnosed by real installer

Independent breakpoint in the exact native dispatcher captures x86 EIP6b2b47,
ECX5: installer's static CRT raises invalid-argument fastfail. Its real
STARTUPINFO at1120e6c has cbReserved2=2 and lpReserved2=1260abe. GetStartupInfoW
copies RuntimeInfo.MaximumLength; the backend fabricated an allocated two-byte
empty string for an absent field. The CRT then reads an invalid inherited
file-descriptor count. Queue159 preserves absent fields as zero Length,
MaximumLength and Buffer in both layouts, retaining explicit empty text semantics.

Sanitized process suite and pinned layout check pass; the new assertions reject
the old serializer. Full159 replay matches tree
ba356b7c9df54846d682176b8d8b11f7934bc66f (development4b1f9468).
The first corrected installer retry failed the desktop barrier before Wine;
its independently stopped CPU is idle, so it does not test this correction.
Actual installer advancement is pending; no Battle.net UI, HTTPS or hardware claim.
All changes remain local under the publication hold.

## 2026-11-05 — Bounded Winsock IPv4 resolver transport

Queue158 adds opt-in WCON_NET_BSP request marshalling for real ws2_32
getaddrinfo/gethostbyname/gethostname. Windows32/64 parameters and hints are
copied into a bounded typed packet; responses use the owned chunk/ack engine.
The helper-disabled network dispatcher is byte-identical to queue157's accepted
root dispatcher. All three assembly profiles and existing sanitized helper
lifetime checks pass. Full158 replay matches tree
b88d512f83aaa16110f3705ed45c7012a41dad65 (developmentc1c79528).

The public Windows x86 Winsock workload passes on QEMU with actual native
DHCP/DNS, independent stdout reread and clean exit. CPU0-only networking,
IPv4-only resolver scope; no AFD/TCP/HTTPS or M1 acceptance. The real installer
passes the former DLL-initialization failure and terminates withc0000409;
its independent debugger reproduction is pending. No publication.

## 2026-11-05 — Typed public-root helper transfers actual x86 data

Queue156/157 adds opt-in helper queries and a bounded root-transfer protocol.
HOST sanitizer checks and both ARM64 assembly variants pass. QEMU's unchanged
x86 transport fixture reads all118 configured roots, writes127103 DER bytes,
checks crc32=315475cc, revokes its helper by module unmap and exits0 with no owned
resources. Independent mtools reread exactly matches Python decoding, SHA256
7a713f238d42397d0360c7f8523d45bedee6824f583372d6afd96a129ea5c1f1.
The same PE rejects a117-root bundle with exit90. The first attempted run failed
the desktop barrier before Wine; its stopped CPU/stack capture is retained,
and a fresh identical-input profile passes. No speculative kernel change.
This qualifies private helper transport, not crypt32 public APIs, X.509, HTTPS,
Battle.net login or native M1. Actual installer retry with the provider is active.
All work stays local under John's publication hold.

## 2026-11-05 — Real NLS tables and owned NtTestAlert provider

Queue154 maps actual sort keys and five normalization forms. A debugger stopped
at native KernelBase init_locale after a low data view exposed its unchecked
sort-table request; the earlier unsupported response left an invalid table.
The expanded view suite passes sanitizer/layout checks. Queue155 routes
NtTestAlert through the existing owned-channel APC provider; absent provider,
pending unsupported work and inactive-channel status pass HOST controls.
Full155-patch replay matches development treebded1962a654b361c6674ac9df9927e39a2d0e47.
QEMU advances beyond NLS and the alert check, then the x86 smoke profile still
terminates with c0000005 before stdout. An exception debugger follow-up is active.
No application completion or Battle.net UI claim. No publication.

## 2026-11-05 — Experimental WoW64 metadata and low-address mapping

Queue147–153 adds PE32 section metadata, normalized32-bit parameters, configured
architecture/emulation queries, owned PEB32, bounded extended allocation, current
thread x86 context groups and image-view ZeroBits validation. HOST component
checks pass under sanitizers; the view suite includes low placements and high
provider rollback. FEX is unmodified. The QEMU trace reaches the translated x86
loader and opens SysWOW64/kernel32.dll; the prior profile refuses its nonzero
ZeroBits map request. Windows application completion and Battle.net UI remain
unqualified. Exact receipts live in wincompat-aros and Build/w-bnet-night.
All work is local: John suspended publication for this run.

## 2026-11-01 — Queue119 passes complete source-built AROS runtime cohort

The Native integration at wincompat-arosd98bdb6 executes against canonical core
537e7f8f with a complete SMP SDK/distribution and declared512MiB reservation.
Actual ARM64 W-CON/TLS, paired dialogue/resize/redraw/document/clipboard, Native
focus/clipboard and unmodified pinned Box64EC x64 console pass coherent QEMU
supervisors with zero owned resources. Selected-source sent/queue HOST sanitizer,
layout and AROS-object checks pass separately. [Evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/coherent-runtime-evidence.json).
No additional Wine patch, translator modification, public pin or upstream change.
A free demo outside mandatory fixture assertions is the remaining delivery step.

## 2026-11-01 — Copied synchronous transport and owned queue provider

Patches117/118 add scalar MSG_OTHER_PROCESS wire adaptation, independent
per-thread send/receive stacks, non-consuming readiness polling and sent delivery
before posted filters. Sanitized adapter/queue HOST gates and the full118-patch
replay pass; tree1ee8c6d872f5ebaafda24a2192ed64513d4f4b41. The actual Native binding
passes the advanced ARM64 W-CON/TLS regression with empty sent rundown. Exact
receipts and paired Windows delivery qualification belong to wincompat-aros.
Abort-if-hung without trusted queue activity and pointer-bearing layouts remain
explicitly unsupported. [Design and checks](docs/AROS-SENT.md).

## 2026-11-01 — Native focus loss and return execute through Wine

Patch107/a8f73ba handles Native deactivation using Wine activation/focus
callbacks and caller-qualified foreground relinquishment. HOST queue/layout/
AROS and full107-patch tree replay pass. Rebuilt Win32u9c7ee02e runs actual
Windows ARM64 physical clicks into a Native window and back: focus, active and
foreground become0, then restore identical handles with preserved text.
Both the focused profile and a composite dialogue/document/clipboard profile
finish strict QEMU PASS;153600pixels match in each.
[Evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/native-focus-evidence.json).
Two simultaneous Windows instances and translated x64 remain open.

## 2026-11-01 — Windows document open/edit/save/reload passes

Patch106/c8760d5 extends synchronous NtCreateFile admission for read-only
existing documents and write-only overwrite while retaining access rights.
HOST create/file-I/O sanitizers, pinned layout and AROS objects pass. Full106
replay equals treef476bc1408e2272f23cd7ff4e031b716c19f1910. Actual ARM64
Windows F4/open, physical edit, F5/save, erase and F6/reload pass through genuine
Wine APIs; Native post-exit reader independently compares all26saved bytes.
Strict QEMU document and W-CON regressions pass;153600visible pixels match.
[Evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/document-evidence.json).
The initial unsupported read-only create request and debugger state are retained.
No guest PE API replacement, kernel change or new Win32u DLL was needed.
Concurrent instances and Windows x64 execution remain open.

## 2026-11-01 — Actual Native publication reaches Windows EDIT

The original Native coordinator uses patch105 inspection to defer copied
clipboard calls during asynchronous sampling. An independent Native client
reads the Windows export then publishes Natif on AROS to unit0. Actual Windows
ARM64 EDIT receives the replacement through physical Ctrl+V; cache invalidation,
exports1/imports1, no feedback, joined workers and zero process resources pass
the strict QEMU diagnostic.153600visible pixels match the captured GDI surface.
No additional Wine patch or frontend DLL change was required.
[Evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-inbound-evidence.json).
Concurrent Windows-instance arbitration and complete W-GUI/x64 remain open.

## 2026-11-01 — Prepare asynchronous clipboard request deferral

Patch105 exposes nonmutating inspection of complete copied server transactions
and classifies clipboard calls requiring Native refresh. HOST sanitizers and
AROS object compilation pass; full105-patch replay exactly matches candidate
12e34765. No frontend DLL changed. Automatic Native-to-Windows refresh and
actual inbound EDIT paste remain unqualified; coordinator integration follows.

## 2026-11-01 — Attribute destroyed-window mouse input; real dialogue passes

Candidate43192aa /patch101 adds hardware_window_retired only after successful
removal of a mouse record by its target-window teardown. Independent Native
ELF/prologue-bound breakpoint identifies an unassigned WM_MOUSEMOVE for the
actual Close-button target, removed by retire_window_messages. The integration
requires complete accounting with no unexplained GUI discard and zero pending
resources; W-CON keeps both discard counters0. HOST queue/layout/AROS and full101
replay pass. Actual QEMU dialogue/profile and W-CON diagnostics both pass.
Main-window uncover matches153600pixels; actual button command/destroy observed.
Win32u frontend100 unchanged. Full application/x64 goal remains incomplete;
[program evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/dialogue-evidence.json).

## 2026-11-01 — Physical mouse reaches genuine Windows EDIT

Candidate5044428 /patch100 translates Native movement and left/right/middle
button make/break events into internal Wine mouse input. HOST mapping binds
actual AROS SDK button constants, rejects unsupported codes unchanged, and
preserves keyboard checks. Full Win32u objects/link and100-patch replay pass.
Actual AROS/QEMU pointer profile observes9 EDIT moves,2left-down,2left-up and
2focus-equal-on-release observations; Home+A yields aWine on AROS. All20Windows
hardware records accepted, none discarded.153600source/display pixels match.
Alt-F4 and independently reread54byte output pass with zero domain/Native
resources. W-CON with the new DLL also passes its component diagnostic.
Cross-window deactivation, capture setter/drag and broader W-APP remain separate.

## 2026-11-01 — Legacy mouse hardware queue and keyboard regression

Candidate00d67d0 /patch99 adds ordered move/button hardware records with genuine
mouse source, stable acceptance IDs, distinct queue bits and supplied-window
targeting instead of keyboard focus. Cursor/button/input/wake publications are
fail-stop; staged allocation precedes them. Window destruction retires its mouse
records. HOST sanitized checks cover16 send-publication and8 acceptance failures,
negative coordinates, extra-info, injected identity, mixed-key/mouse filters and
destruction drain. Pinned layouts/AROS objects and full99 replay pass. Actual
W-CON AROS/QEMU regression DIAGNOSTIC_PASS with2joined workers,68stdout bytes,
exit0 and zero resources. Native mouse driver handoff and application pointer
proof remain unexecuted; capture setter/wheel/relative/raw/hook paths are separate.

## 2026-11-01 — Owned desktop cursor producer

Candidate dff3a97 /patch98 publishes signed cursor coordinates and wrapping
millisecond time while preserving every other desktop field. Sanitized HOST
checks include signed extrema, timestamp wrap, keyboard/generation preservation,
invalid owner and all four shared-writer failures with poisoned-reader refusal
and drained teardown. Desktop/queue regressions and AROS compilation pass.
Full98 replay tree equal; isolated replay clone removed. No mouse message or
physical delivery execution claimed. Next typed mouse records and routing.

## 2026-11-01 — Native roots and Windows path metadata

Candidate6f4a073 /97patches adds valid cached native-root WND_DESKTOP recognition
and NtQueryAttributesFile copied metadata. Independent traces locate
EDIT->main->desktop, then NULL get_win_ptr for the backend-owned root without a
client WND. The fix validates the shared USER identity before recognizing it.
HOST metadata/layout/AROS and file read/create/I-O regressions pass. Full97 replay
tree equal. Actual Windows directory/file/missing-path checks preserve failure
output. Native DOS metadata preflight and full W-CON PASS_COHERENT_AROS:exit0,
two joined workers,68stdout bytes,pending0,retained_pages0. Win32u frontend built
at96 is unchanged by NT-only97. Editor progresses into COM paths, then native
Open/Lock coml2.dll returns NO_MEMORY and PC0 faults. GUI close is unqualified;
inspect native allocation/provider state before changing limits or OS code.

## 2026-11-01 — Native keyboard consumer reaches EDIT

Candidate88387a4 /patch95 adds pProcessEvents, guarded Native FIFO consumption
and physical scan mapping. Mapper HOST/Windows syntax, frontend objects/link and
full95-patch replay tree equality pass. Independent AROS/QEMU observation records
one real physical A as keydown/up/char and EDIT text "aWine on AROS". Activation
required genuine Wine ole32/combase/rpcrt4/coml2, previously absent from the image;
no COM substitute or kernel workaround. Broader input and clean editor lifecycle
remain outside this proof. Strict W-CON regression with the new frontend PASS_COHERENT_AROS,exit0 and
zero domain resources; evidence owned by wincompat-aros.

## 2026-11-01 — Legacy hardware keyboard server path

Candidate6037dc8 /patch94 implements keyboard121/get122 MSG_HARDWARE/accept124.
Source/device flags, stable IDs, peek/continuation, dynamic focus/SYSKEY fallback,
modifier/Unicode/repeat bits, state lock/update and bounded retirement follow the
pinned server path. HOST11 groups/layout/AROS compile pass, including21 compound
publication failures. Missing-focus removal uses the exact node, avoiding an
earlier unassigned-ID0 node; a negative control reproduces the wrong-node bug.
Actual Windows wire down/up are retained across PM_REMOVE peeks, wake a genuine
queue wait and update key state on acceptance. Strict AROS run: enqueued2,
accepted2,discarded0,pending0 and full W-CON/resource PASS. Initial Windows probe
used the wrong class instance; stopped guest inspected and fixture corrected.
Full94 replay tree equal. Integration/editor evidence owned by wincompat-aros.
Native source consumer/scan mapping, mouse, hooks/raw registration and server
repeat timers remain separate. No upstream submission.

## 2026-11-01 — Native keyboard state services

Candidate3a3b2d5 /patch93 provides190/191, per-input comparison snapshots and
desktop state/generation, preserving partial writes and last-pressed clearing.
HOST10 sanitizer groups/layout/AROS compile passes with local/thread/desktop
isolation, synchronization and six compound publication failures. Actual Windows
wire calls plus genuine Win32u NtUserSetKeyboardState pass under coherent AROS
with W-CON and clean process rundown. Full93 replay tree equal. Integration and
editor evidence live in wincompat-aros. Compile failures caught a missing helper
declaration order and mistaken numeric opcode; pinned layout assertion caught
the latter before runtime. Final opcode190/191 is compiler checked. No hardware
121/124 or translated/native key delivery claim; no upstream submission.

## 2026-11-01 — Desktop foreground input provider

Candidate1ba1865 /patch92 implements192 and188/tid0 selection by retained desktop
identity. Ordinary target validation and previous-active/caller-relative flags
follow pinned Wine. Selection uses live input flags, avoiding a stale separate
pointer; window destruction retains selection, migration/input retirement clears
it. One-process profile only; cross-process permission policy not claimed.
HOST9 sanitizer/layout/AROS compile passes, including two inputs/desktops and six
publication failures. Full92 replay tree equal. Actual Windows wire/shared-state
checks and W-CON PASS_COHERENT_AROS; evidence and visual regression are owned by
wincompat-aros. Earlier Windows attempts exposed fixture assumptions about empty
foreground and secondary inputs; backend unchanged after HOST qualification.
Hardware translation/public activation notifications remain separate.

## 2026-11-01 — Real native USB events wake a Windows Wine waiter

Winea314e78,91 patches adds internal QS_DRIVER readiness and source rearm. Original
MIT bounded event FIFO/Intuition ports copy+ReplyMsg, channel/HWND/serial peek/ack,
cleanup and opt-in test supervisor deliver actual QEMU USB click/A down+up to a
Windows probe waiting through real NtWaitForSingleObject. HOST8 queues and FIFO
sanitizers/layout/AROS compile pass. Strict coherent final run PASS: pushed7/acked7,
ports/events/forced/errors0, A/left down/up1 plus full W-CON/font/TLS73/clocks/focus/
caret/surface/message/window/resource gates. Initial runs targeted Shell; debugger
screens/public frame snapshot identify repeated ShowWindow(NULL) as back placement.
Adapter now shows only on transition, checks return and fronts explicitly; zero/
reparent reset shown state. No core/physical changes. Ordinary editor debugger0
retains153600-pixel match. Full91 replay matches; inputs rehashed unchanged.
This is raw source/wake, not Win32 MSG_HARDWARE translation or editor typing.
Own diagnostics/replay cleaned. Evidence docs/desktop/native-event-evidence.json.

## 2026-11-01 — Focus/active input state qualified under AROS/QEMU

Winea8bca33,90 patches implements193/194 with canonical own-thread windows,
independent shared focus/active and owner-chain last-active popup history.
Destroy clears matching input identities; stale popup lookup falls back to self.
HOST7 queue/14 desktop/layout/AROS compile and six publication-failure controls
PASS. Actual Windows state/history/errors/RO snapshots/destruction plus full
W-CON/font/TLS73/clock/caret/surface/message/window/resource regression PASS.
Fresh real editor debugger0 retains153600-pixel GDI/display equality. Full90-patch
replay matches; runtime/editor inputs unchanged. No native hardware input, system
foreground or public focus-message callback acceptance. Own replay/disk cleaned;
no physical target or product pin change. Evidence docs/desktop/focus-evidence.json.

## 2026-11-01 — First visible Wine GDI editor frame under AROS/QEMU

Wine83e5955,89 patches implements actual color DIB surfaces with copied dirty
uploads. Original MIT Native store owns public backing/staging, generations and
complete commits; native window creation replays pre-create pixels. Newly shown
windows enter the native front (ShowWindow NULL alone preserved the Shell above).
HOST sanitizer/AROS compile, frontend1544-export link, actual Windows fragmented/
invalid/pre-create/cancel/rundown and W-CON/font/TLS73/clock/caret/message/resource
regression PASS: surface commits2, all live/bytes/uploads/forced/pending0.
Independent debugger0 reaches editor wait on queue0x330; QMP screenshot shows
real Wine title/nonclient frame. EDIT content is blank; pixel comparison/input/
resize/exposure/overlap/editor/x64 acceptance remain incomplete. Full89-patch
replay matches; runtime/editor inputs unchanged. Disks/replay cleaned.
Evidence: wincompat-aros/docs/desktop/surface-evidence.json.

## 2026-11-01 — Native Windows performance counter qualified

Wine4ad4696,88 patches adds protocol32 NtQueryPerformanceCounter from existing
architectural monotonic microseconds, converted to100ns at Wine10MHz. HOST4
sanitizer markers/AROS compile and strict Windows advancing/optional-frequency/
shared-interrupt-origin/null-output plus W-CON/font/TLS73/caret/native-window/
message/resource gates PASS. Full88-patch replay matches; input hashes unchanged.
Editor debug first launch failed ENOSPC before QMP; failed profile cleaned and a
fresh isolated single-VM diagnostic observes successful QPC calls, pending122
and NT0x5b wait entry. Debugger1 interrupts before return at native PC73144158;
no message-loop wake or GUI acceptance. Both runs terminal and disks cleaned.
Evidence: wincompat-aros/docs/desktop/performance-evidence.json.

## 2026-11-01 — Owned caret state qualified under AROS/QEMU

Wine973a20e,87 patches implements196/197 with per-input HWND/rectangle, hide/state,
shared publication and window retirement. HOST six markers/layout/AROS compile
and strict Windows position/extent/toggle/RO snapshot/retirement plus complete
W-CON/font/TLS73/shared-clock/native-window/message/resource regression PASS.
Full87-patch replay matches and runtime inputs are unchanged. No rasterized
caret/blink, native input or editor acceptance. W-SRF software surface plan records
actual Wine flush coordinates/lifetime and Native opaque pixel format boundary.
Editor debugger0 passes197/queue113 and stops before NT49 NtQueryPerformanceCounter; provider status not observed. Both runs terminal, debugger disk/replay removed.
Evidence: wincompat-aros/docs/desktop/caret-evidence.json.

## 2026-11-01 — Live readonly Windows shared clocks qualified

Wine71d34b3,86 patches publishes owned KUSER_SHARED_DATA at7ffe0000 through
API31 aligned atomic writes. HOST rollover/rollback/intermediate tuple and
failure tests, pinned layout and AROS compile pass. Strict coherent Windows
busy-loop ticks, UTC/interrupt/profile/RO protections and W-CON/font/TLS73/
window/message/resource regressions PASS; updates16617, backing closed.
Independent debugger confirms AP3 readonly EL0 leaf; editor passes its old clock
fault and reaches197 set_caret_info. Full86-patch replay matches. Coordinator
publishing during blocking services is unqualified. No GUI pixels/input/editor
or x64 acceptance. Evidence: wincompat-aros/docs/desktop/kuser-evidence.json.

## 2026-11-01 — Update regions and generated WM_PAINT qualified

Wine94ce36d,85 patches: iterative update selection, screen/clip replies, deferred
NC/erase/client validation and generated WM_PAINT with real owner retirement.
HOST14 desktop/5 queue sanitizer/layout/AROS compile and strict Windows wire
paint/region plus W-CON/font/TLS73/native-window/message/resource gates PASS.
Full85-patch replay matches. Editor passes163/160 then faults at NtGetTickCount
reading7ffe0320. Independent debugger verifies live code/pointer and AP0 leaf;
KUSER data mapping is absent, no native/global permission bypass justified.
No completed user32 loop/pixels/editor acceptance. Evidence and diagnosis in
wincompat-aros/docs/desktop/update-region-evidence.json and tick-data-diagnosis.json.

## 2026-11-01 — Layered attributes and first-set repaint qualified

Wine8987e1a,84 patches: owned key/alpha/flags, style/initialization gates and
first-set staged frame/child redraw; uninitialized layered placement suppresses
repaint. Shared redraw wrapper also balances NULL-HWND desktop leases. HOST
13 desktop/4 queue markers and strict coherent Windows metadata/paint plus
W-CON/font/TLS73/native-window/message/resource gates PASS. Full84-patch replay
matches. Editor passes275 (expected ordinary-window1400), then placement, and
reaches163 NONCLIENT|ERASE update-region (debugger0, exploratory FAIL).
No alpha/color-key composition, native content or full GUI acceptance. Evidence
wincompat-aros/docs/desktop/layered-evidence.json.

## 2026-11-01 — Owned Windows posted messages qualified

Wine8240665,83 patches: native FIFO with owned binary payloads, peek/remove,
complete-size overflow, filters, quit/hotkey state, window purge and bounded
rundown. HOST sanitizer/layout/AROS compile plus6 publication failures pass;
strict coherent QEMU actual Windows1025-byte transport/parameters/filters/quit/
recursive purge plus W-CON/font/TLS73/native-window/resource gates PASS.
Full83-patch replay matches. Actual editor passes119, constructs main native
480x320 HWND0x10028, then unsupported275 layered-info is captured (debugger0,
exploratory FAIL). No pixels, complete user32 loop, input or editor acceptance.
Evidence wincompat-aros/docs/desktop/posted-message-evidence.json.

## 2026-11-01 — Wine driver reaches real Intuition window ownership

Independent debugger captures nodrv_CreateWindow returning0. Wine db51176,
82 patches installs an AROS user driver with copied window lifetime/placement
messages. Native coordinator validates HWND/thread identity and owns real
Intuition top-levels/public titles plus child records. Windows bridge fixture
opens480x320, updates/hides/closes; opened1/closed1/live0/forced0. Strict coherent
QEMU plus W-CON/font/TLS73/file/thread/output/resource regression PASS. Actual
editor creates an internal1x1 native window, then unsupported119 MSG_POSTED
WM_PARENTNOTIFY is captured (debugger0, exploratory FAIL). No pixel, native input
or usable editor claim. Evidence wincompat-aros/docs/desktop/native-window-evidence.json.

## 2026-11-01 — Native redraw transactions qualified

Wine f64393b,81 patches: owned client/window regions, descendant clipping/DPI/RTL,
invalidate/validate/erase/frame/internal flags and transactional publication.
HOST desktop/queues and AROS compilation pass; full81-patch replay matches.
Strict QEMU actual Windows redraw/constant-count QS_PAINT reassertion plus font,
W-CON/TLS/file/thread/output/zero-resource gates PASS. Editor passes165, later
exits2 during window creation; debugger1 waiting on nonreturning termination is
exploratory FAIL, no native GUI claim. Next inspect native driver callback before
presentation implementation. Evidence wincompat-aros/docs/desktop/redraw-evidence.json.

## 2026-11-01 — First real GDI glyph and font metrics under AROS

Wine438bb24,80 patches: readonly font-directory backup-intent admission passes
HOST/native checks. Genuine Windows memory-font probe registers Wine Tahoma,
verifies face/metrics/Unicode extent and obtains gray8 A glyph16x18/133 ink
pixels. Windows writes PGM; maintained read-only extractor binds actual PE,
verifies unchanged stopped disk and saves raw/1x/zoom PNG. Strict coherent QEMU
W-CON/TLS/thread/file/resource gates and full80-patch replay PASS. Independent
native debugger identified14 builtin cached user32 classes with no window users
being checked before owner destruction; cleanup order fixed, all zero-resource
checks and exact atom baseline retained. No native window/presentation/input or
full editor/x64 claim. Evidence: wincompat-aros/docs/desktop/font-glyph-evidence.json.

## 2026-11-01 — Readonly file data views qualified

Backend65cb2c7,79 patches: actual read-share3 admission and immutable whole-file
raw SEC_COMMIT/PAGE_READONLY snapshots, independent of PE validation. Native
producer zero-pads/stages/publishes real RO MEM_MAPPED storage. Genuine Windows
17-byte file/section close-lifetime, exact bytes/padding, nonimage query, readonly
metadata, refused write promotion and unmap/stale checks pass with strict coherent
QEMU W-CON/resource gates. HOST sanitizers/layout/AROS compile and full79-patch
replay pass. GUI font-file opens reach genuine NOT_FOUND; next boundary is fonts
directory read80100000/share3/options4021. Fonts/metrics/glyphs pending; live
writer coherence/offset/writable mappings unsupported. No OS/SDK change.
Evidence: wincompat-aros/docs/desktop/readonly-file-evidence.json.

## 2026-11-01 — Static FreeType binding and new DLL regression

Wine3faced2,78 patches: direct FT bindings and guest NT font mapping compile,
full Win32u links1544 exports and DLLedf6371c loads under coherent AROS with
W-CON/TLS/USER/window/queue/resource gates PASS. Actual GUI reaches builtin
font-file opening after backend initialization; read-share3 is refused by the
existing file admission profile. Raw readonly sections/font deployment and
metrics/glyphs remain pending. Maintained pinned FreeType recipe records42
COFF-ARM64 objects and FTL notices. Object timestamps differ from exploratory
build, but substituting maintained archive produces a byte-identical qualified
DLL. Full78-patch replay passes. Earlier DLL394d33a5 preserved; no OS/SDK changes.
Evidence: wincompat-aros/docs/desktop/font-backend-evidence.json.

## 2026-11-01 — Native cursor query/count qualified

Backend1a63ad0,77 patches: native279 reads retained desktop cursor and owned
input handle/count, validates actual ICON USER identity and publishes staged
shared input updates. Position/clip remain explicitly unsupported. Windows
handle/type/count/RO sequence checks and strict coherent QEMU W-CON/resource
gates pass; HOST independent owners/overflow/three publication failures, layouts,
AROS objects, desktop regression and full77-patch replay pass. LLDB revealed
an existing queue destroy retry loop after poisoned desktop cleanup; retirement
now drains ownership while retaining failure. No physical pointer/native image
or graphical presentation claim. Evidence: wincompat-aros/docs/desktop/cursor-evidence.json.

## 2026-11-01 — Window parent and orphan ownership qualified

Backend646fc87,76 patches: native149 real reparent/top relink, shared DPI
inheritance, cycle/root/orphan checks and irreversible NULL detach retaining
parent ownership. Descendants of orphans reject reparent/new-child admission;
cross-thread input attachment stays explicitly unsupported. HOST sanitizers,
pinned layouts/AROS compile, full76-patch replay and actual Windows ARM64
reparent/tree/detach checks pass with strict coherent QEMU W-CON/resource gates.
Actual GUI main and IME titles pass; prior trace identifies149 during IME
teardown. Firmware timing failures and1024-step trace exhaustion are retained
as observations, not Wine failures. Evidence: wincompat-aros/docs/desktop/window-parent-evidence.json.

## 2026-11-01 — Owned Unicode window text qualified

Wine backend92d8ac1,75 patches: native157/158 exact UTF16 ownership, odd tails,
short reads/full count, clear, replacement preservation and4MiB aggregate cap.
HOST sanitizers/layout/AROS compile, queue regression, full patch replay and
genuine Windows1026-byte fragmented/independent-window fixture pass. Strict
coherent AROS/QEMU passes W-CON and all prior resource gates. First attempt
timed out inside UEFI before AROS boot (independent stopped-guest capture);
unchanged binaries pass fresh retry. Native presentation/input remain pending.
Evidence: wincompat-aros/docs/desktop/window-text-evidence.json.

## Hierarchy and point queries qualified; GUI reaches window title storage

Patch0074 implements parents/tree metadata, linked lists, class/thread/desktop
filters and iterative point candidates with DPI/custom/style rules. HOST checks
nested postorder hits, negative DPI, named-class folding, rights and both short-
reply contracts. Windows reads real parent/tree/list/class/point data after
placement, repeats at144 DPI and verifies disabled-child exclusion. Layout/AROS
compile,74-patch replay, queue regression, PE and coherent QEMU pass; W-CON/prior
gates drain. Actual GUI completes153 then requests set_window_text158 with the
54-byte UTF16 title Wine ARM64 — document probe. No physical input/pixels or
editor/x64 claim. Disk exhaustion initially blocked packaging/replay;233 identical
terminal bundle pairs were deduplicated with both profile locks, matching
SHA/mode/owner and no open consumers. All paths/bytes retained; about5.1GiB
reclaimed and accepted source/SDK/images untouched. Retry receipts remain separate.
Evidence in wincompat-aros/docs/desktop/hierarchy-evidence.json. No core/product pin change.

## Nonzero window placement and paint ownership qualified under QEMU

Patch0073 copies real window/client/visible/surface/valid rectangles and updates
linkage, monitor DPI, SHOW/HIDE and RTL child anchors. Geometry/pending-region
staging rolls back invalid/overflow/allocation failures; queue publication failure
is fail-stop. Exposure conservatively invalidates visible affected-desktop
windows, potentially repainting more pixels than Wine's minimal algorithm.
Pending paint survives a tiny surface, validates on hide/destruction and drives
real QS_PAINT counts/wake events. HOST checks changed-bit reassertion when adding
pending windows, last-owner clearing, rollback and publication failures.
Actual Windows positions/shows main and child, reads child SCREEN[88,68,288,168],
checks actual RO paint readiness and hides/drains. Layout/AROS compile,73-patch
replay, PE and coherent QEMU pass; W-CON/prior gates drain. Actual GUI accepts
its initial[80,60,560,380] placement and reaches153 get_window_children_from_point.
No native OS presentation/pixels, paint-message delivery, editor or x64 claim.
Software-surface profile; pixel-format/layered placement explicitly refused.
OS/product pins unchanged. Evidence in wincompat-aros/docs/desktop/placement-evidence.json.

## Region queries qualified; actual GUI reaches window placement

Patch0072 adds ordered child linkage, owned custom shapes, visible/client/surface
clipping and region queries160/161. Final coverage includes software surface
contributions from children beyond a narrow parent visible rectangle. HOST exercises nonzero sibling order, opaque/
transparent/minimized ancestors, custom/RTL/surface clipping and short replies.
Production algebra runs under AROS with nonzero area/count and overflow checks;
strict WCONREGION marker is required. Windows verifies actual initial empty
visible regions, absent custom/hidden surface state and short-buffer semantics.
Layouts/AROS compile,72-patch replay, queue regression, PE and coherent QEMU pass;
W-CON/prior resource gates drain. A compiled assertion caught the previous name
error:161 is get_window_region,160 is get_visible_region. Initial preflight
refused before QEMU; corrected names/layouts and independent trace correction
are recorded without rewriting original receipts. Actual GUI reaches set_window_pos155:
[80,60,560,380], flags0x3c, monitor96, surface1 and three extra rectangles.
No placed/presented window or editor/x64 acceptance. Pixel-format surface
composition remains explicitly unsupported. Accepted OS/product pins unchanged.

## Region algebra foundation passes HOST and AROS compilation

Patch0071 adds owned canonical y/x-banded union/intersection/subtraction and
checked translation. HOST sanitizers compare1000 rectangle sets against an
independent cell-coverage oracle, exercise aliasing/edge coalescing, five injected
allocator failures, cap exhaustion and preserved state on invalid translation.
Production AROS object compiles;71-patch replay and desktop/queue header
regressions pass. Shared rectangle declaration moves to server_region.h and
input tracking follows it. The initial desktop harness list edit shifted its
positional indexes; compilation refused before running tests. Appending the
header receipt input preserves those indexes; corrected regression passes.
No region API has executed through Wine/AROS, and server161 is not implemented
by this component. Accepted70-patch runtime remains the GUI startup reference.
Native linking/visibility/serialization are next; no native pixels/editor/x64.

## Initial rectangle queries qualified; GUI reaches visible-region calculation

Patch0070 adds owned empty-initial rectangle state and server156 coordinate/DPI
queries. Native geometry-owner API supports subsequent placement integration;
HOST tests populate it for nonzero parent/client/window/screen transforms, RTL,
negative96-to144 DPI, monitor defaults and checked overflow. Actual Windows
checks genuine initial empty rectangles, invalid/stale queries and all spaces.
Layouts/AROS compile,70-patch replay, queue regression, PE and coherent QEMU pass;
W-CON/prior gates drain. Actual GUI then requests get_visible_region161 for
main HWND0x10028,flags0. No nonzero Wine-driven placement or native pixels claim;
server155 linking/exposure/paint invalidation remains separate. Signed64 math
intentionally avoids wrapped coordinates. OS/product pins are unchanged.

## Window metadata qualified; main window requests screen rectangles

Patch0069 implements real get/init/set window information: style/exstyle,
Unicode mode,64-bit id/instance/userdata and class-sized extra bytes. Bounds
validation precedes mutation; unaligned partial accesses preserve neighboring
bytes and return real previous values. Style changes apply Wine's window-edge
rules and retain pending nonclient paint, without pretending to deliver paint.
HOST sanitizers, layouts/AROS compile,69-patch replay, queue regression, PE and
coherent Windows QEMU pass; W-CON/prior resource gates drain. Actual GUI finishes
init_window_info147 and reaches get_window_rectangles156 for main HWND0x10028,
SCREEN-relative3 at96 DPI. Geometry/presentation are next; no visible pixels,
editor/two-instance or x64 acceptance. No OS/product pin change.

## Ordinary window lifecycle qualified; application main HWND allocated

Patch0068 creates real thread-owned window records with class/window references,
desktop pins, zeroed extra bytes, native identity and shared class/DPI payload.
Native queue preparation precedes successful creation. Parent destruction walks
children iteratively; owner destruction clears independent owner relationships.
Thread/process rundown revokes USER/shared identities and releases all owners.
HOST includes six allocation/four retirement publication failures. Layout/AROS
compile,68-patch replay, queue regression, PE and coherent QEMU pass; W-CON/all
prior gates drain. The initial fixture incorrectly supplied a base atom for a
versioned class; debugger captures BAD_HANDLE. Corrected Windows fixture passes
the real full name, verifies main/child/owned metadata and complete teardown.
Actual GUI creates main HWND0x10028 then requests init_window_info147, still
unsupported. No visible pixels/native presentation or editor/x64 acceptance.
Evidence in wincompat-aros/docs/desktop/window-lifecycle-evidence.json. No core/product pin change.

## Client USER identities qualified through genuine Windows requests

Patches0066/0067 add owned client tokens for menu/icon/window-position/
accelerator/input-context objects in the real USER allocator. Generic native
window/hook allocation is refused. Wire277/278 validates fixed request shape;
the controller resolves thread identity from its native channel registry.
Typed free preserves aliases/generation checks. Windows reads real RO entries,
checks wrong/stale frees and deliberately leaves an icon for native stopped-
process rundown. HOST sanitizers, layouts/AROS compile,67-patch replay, desktop
regression, PE and coherent QEMU pass; W-CON/all previous gates drain.
Independent GUI inspection allocates a real icon, resumes callbacks and
requests create_window142 for class PomAROSWineDiagnostic, the application
main window; native creation is the next unsupported service.
The accepted core/SDK/image and product pins are unchanged. Icon pixels,
native presentation, visible editor/two-instance and x64 remain unqualified.

## Monitor topology qualified; GUI reaches icon USER allocation

Patch0065 owns Wine-supplied monitor arrays per station and publishes their
64-bit epoch to all associated desktop shared payloads. Identical data keeps
the epoch; changes/explicit increments advance it; later desktops inherit it.
Staged allocation and fail-stop shared-write handling preserve ownership.
HOST sanitizers include six publication failures; pinned layouts/AROS compile,
65-patch replay, station/queue regressions, PE and coherent QEMU pass. Actual
Windows checks real RO mappings across existing/later desktops. W-CON and all
prior resource gates drain. Actual GUI successfully publishes monitor topology,
then reaches server277 alloc_user_handle, type3 ICON, still unsupported.
No native presentation, visible window/editor or translated x64 acceptance.

## Value deletion qualified; GUI reaches monitor topology publication

Patch0064 adds NtDeleteValueKey using owned counted names, KEY_SET_VALUE and
actual timestamp/value-byte accounting. HOST tests verify a live immutable query
completes after another channel deletes its source value; clock failure preserves
storage. Actual Windows tests delete260-byte names/513-byte data, case/default
values and link targets, preserving old target handles. HOST/layout/AROS compile,
64-patch replay, link/metadata regressions and coherent QEMU pass; W-CON/all prior
GUI gates drain. Actual GUI gets NAME_NOT_FOUND for an absent optional value,
then writes its real modes and asks set_winstation_monitors(server173): primary
raw/virtual1024x768,96 DPI, increment0. Monitor publication remains unsupported.
No fabricated value success or native display/window/editor/x64 acceptance.

## Owned registry links qualified; GUI reaches value deletion

Patch0063 implements normal/volatile symbolic key creation and owned target
resolution. OBJ_OPENLINK selects the final link; intermediate links follow.
Only REG_LINK SymbolicLinkValue may be written on actual link nodes. Existing
handles retain selected targets after retargeting; malformed/dangling/cyclic
lookups refuse and creation through a final dangling link uses the real parent.
HOST sanitizers, pinned layout/AROS compilation,63-patch replay, value/metadata
regressions and real Windows QEMU pass. Native Windows verifies create/collision,
OPENLINK versus ignored OPEN_LINK, retargeted/retained handles, intermediate
lookup, output clearing and cycles. W-CON/prior gates drain on accepted utility51
cohort; no core change. Actual GUI now creates its video links and reaches
NtDeleteValueKey0x8f before execution. No visible window/editor/x64 acceptance.

## Shared64 LUIDs qualified on SMP; display initialization reaches registry links

Generic core GetUniqueID64 uses utility51 vector67 and one resident counter,
serialized by a shared semaphore. It starts above the32-bit range and refuses
sticky exhaustion instead of reusing IDs. Frozen coherent SDK/source d0110a1e1f
build/package and actual QEMU pass; public main64fd7804ff differs only in README
and corrected AROS license comments, verified separately. Old accepted cohort
and product pins stay intact. Patch0062 uses protocol28 and this native provider.
HOST/layout/AROS compile,62-patch replay and actual Windows PE/QEMU pass. Native
workers on CPU0/1 allocate8192 distinct IDs and join; actual Windows main/two
workers verify48 IDs, an extra unaligned output and null refusal. W-CON and all
previous GUI gates drain. Actual GUI gets LUID4294975490 and reaches NtCreateKey
REG_OPTION_CREATE_LINK|VOLATILE(3), refused as unsupported. No visible window,
two independent applications or translated x64 qualification.

## Native display UUID entropy qualified; next request is a LUID

Patch0061 implements Wine SystemInterruptInformation entropy using the existing
native AROS getentropy/entropy.resource provider. HOST injected-provider tests,
pinned24-byte layout/AROS compilation,61-patch replay and genuine Windows QEMU
pass. Windows checks short sizes, unaligned output, untouched tails, optional
length and distinct reads. Provider failure never publishes partial bytes.
W-CON and all previous GUI prerequisites drain. Actual GUI receives SUCCESS for
class23 in uuid_create and proceeds to NtAllocateLocallyUniqueId0x68; no LUID
status has returned. No core/product/M1/GPU/Apple changes or cryptographic-quality
claim. No visible window or full editor/x64 qualification.

## Registry value enumeration qualified; GUI reaches UUID entropy

Patch0060 implements genuine NtEnumerateValueKey Basic/Full/Partial over owned
values, with pinned returned-prefix lengths and short BUFFER_OVERFLOW behavior.
HOST sanitizers/layout/AROS compile,60-patch replay, value regression and actual
Windows QEMU pass. Windows checks543-byte full results,249-byte overflow,23-byte
name prefixes, default values, tiny partial buffers and unchanged error outputs.
HOST verifies snapshots across replacement/handle close. Full W-CON and previous
GUI prerequisites drain. Real GUI passes value enumeration and creates Wine's
virtual-adapter registry path, then SystemInterruptInformation class23 returns
NOT_SUPPORTED inside sysparams.c uuid_create. This Wine class uses entropy,
not actual interrupt counters. SDK-frozen getentropy/entropy.resource exist;
next wire the real provider. No visible window or translated x64 qualification.

## Native registry metadata qualified; GUI reaches value enumeration

Patch0059 preserves key/value name spelling, retains modification timestamps
from the native realtime provider and implements NtQueryKey/NtEnumerateKey over
owned storage. HOST sanitizers/layout/AROS compilation,59-patch replay, existing
value/clock regressions and genuine Windows QEMU pass. Windows verifies real
time bounds, child statistics/order,384-byte enumeration, odd249-byte overflow,
short-header/error output preservation and rights. W-CON and all prior GUI
prerequisites drain cleanly. Independent GUI inspection observes NtEnumerateKey
return INVALID_HANDLE for handle0, then NtEnumerateValueKey0x13 is the next
unimplemented request. No visible window or full editor/x64 claim.

## Native mutants qualified; display initialization reaches key enumeration

Patch0058 provides typed native mutex ownership, Unicode names, recursive waits,
nonowner refusal and abandonment on thread retirement. HOST sanitizers, Windows
layout/AROS compilation,58-patch replay and base wait/queue regressions pass.
Actual Windows workers under coherent QEMU verify one thread exiting while
holding a mutex and its peer receiving abandoned ownership, then releasing it.
W-CON and prior regressions pass with zero retained mutant/domain resources.
Independent debugger captures the actual display_device_init name, successful
creation and acquisition. The next genuine GUI boundary is NtEnumerateKey0x32,
handle0/index0/class1; it is stopped before the unimplemented call returns.
No visible window, cross-process mutex or x64 execution is claimed.

## NT atom query qualified; display metadata permission denial diagnosed

Patch0057 adds real AtomBasicInformation via immutable224-byte copied fragments.
HOST/layout/AROS compile,57-patch replay, Windows PE and coherent QEMU pass.
Main/workers verify255-character names, metadata, optional lengths, sentinels,
truncation and errors; registry65534-byte and all prior regressions remain clean.
The GUI advances past atom0's correct INVALID_PARAMETER, then requests exit3.
Live-byte-verified CRT breakpoints identify sysparams.c1846 !list_empty(&gpus):
add_gpu returned when the private Enum key's parent denied creation. Explicit
GUI profile grants on three parents let Wine create its own metadata; a focused
Native Windows child-create test and full regression pass. The actual GUI then
creates Enum successfully and reaches NtCreateMutant0x7e. No fake GPU/GUID,
physical GPU change, visible window or game qualification is claimed.

## Root properties advance Wine to the NT atom query

Patch0056 owns per-window opaque properties with independent global-atom refs,
Unicode matching, enumeration and removal. HOST sanitizer/layout/AROS compile,
desktop/queue regressions,56-patch replay and coherent QEMU pass. Actual Windows
root HWNDs verify Unicode aliases, opaque64 and zero values, isolation,
enumeration/removal and named-property cleanup; global atom baseline returns23.
The real GUI now gets absent display property0 and reaches NtQueryInformationAtom
0xbf(atom0,class0,size4096,ReturnLengthNULL). Pinned unix/sync.c expects
INVALID_PARAMETER for this input; do not invent a GUID or atom info. The first
capture interrupted with T02 before property handling; isolated fresh capture
reached this boundary, without a speculative guest fix. No visible GUI claimed.

## Native thread queues advance the real GUI to window properties

Patch0055 owns actual queue/input slots, typed synchronization handles and
private manual-reset events, connected to the existing retained waiter. HOST
sanitizers cover real pending/wake/collect, close retention, desktop migration
and six retirement failures. PE/native compilation, base wait/event regressions
and55-patch replay pass. Actual Windows main/workers read RO state, poll empty
queue handles, verify mask publication and refuse NtSetEvent; coherent QEMU
preserves all previous gates and drains every queue/domain owner. The genuine
GUI consumes locator id7/offset1051168 and next asks Desktop0x10020 for property
__wine_display_device_guid (server168). No message delivery/presentation claim.

## Desktop and Message roots in the native USER table

Patch0054 adds real per-desktop root objects, shared window metadata and USER
handles. Detachment follows Wine: creator class references are released and the
desktop owns roots without a reference cycle. Close orders USER revocation,
root slot invalidation and desktop release. Review added fail-stop protection
for the compound retirement after a revoked USER handle; HOST fault injection
covers all four writes and stopped-client cleanup. HOST sanitizer/layout/native
compilation and54-patch replay pass. Actual Windows QEMU checks and the genuine
GUI caller are documented in wincompat-aros/docs/desktop/root-windows-evidence.json;
message queues/presentation are separate work. No upstream submission.

## Window references retain actual class metadata

Patch0053 adds class acquisition/release with real shared locators and creation
metadata. Two HOST references block removal with the pinned class-has-windows
error, preserving atoms, backing and client pointer. Manager teardown preflights
live references. The test also distinguishes versioned registration atoms from
base atoms. HOST sanitizers, Windows layouts, AROS object compilation and full
53-patch replay pass. Coherent AROS/QEMU preserves existing desktop, class,
registry65534-byte, TLS73, Win32u and W-CON gates with clean teardown. No actual
Windows window exercises the new retention branch yet; USER integration and
root HWND creation are pending. Evidence: wincompat-aros/docs/desktop/class-window-evidence.json.

## USER handle ownership mechanism

Patch0052 adds the native USER table needed by window roots, with actual pinned
session-header bytes, shared locators, complete/truncated aliases, revocation
and nonwrapping generations. Sanitizer HOST tests, Windows layout assertions
and AROS object compilation pass. Full52-patch replay matches the source tree.
The manager is not yet integrated into native request handlers or consumed by
a Windows application. Last qualified QEMU desktop cohort remains patch0051.
Evidence: wincompat-aros/docs/desktop/user-handles-evidence.json.

## Desktop ownership and actual Default binding

Patch0051 implements desktop objects, shared metadata, live thread/default
bindings, close protection and guarded invalidation. The real Windows fixture
caught a wrong BUSY status; independent packet inspection confirmed it, and
the corrected warning0x80000011 is checked against pinned ntstatus.h. HOST,
PE/native compilation,51-patch replay and coherent QEMU regression pass.
Windows verifies metadata/epochs, aliases/flags, default/current pins, invalidation,
reuse and inheritance in three threads, preserving all prior regression gates.
Actual Win32u creates/binds Default and registers built-in Desktop/Message
classes. A hardware breakpoint proves the Windows application entry; the next
missing server request is get_desktop_window144(force0). Native windows and
font rasterization are not qualified.
Evidence: wincompat-aros/docs/desktop/desktop-evidence.json.

## Common shared-object ownership qualified

Patch0050 extracts class slot allocation/publication into one session-wide
owner of offsets, IDs, sequences and poison. HOST interleaves actual classes
with another payload, checks retained-slot zeroing, independent lifetime,
ID/sequence/extent limits and every publication failure. Class and store
HOST/layout/native compilation checks and50-patch replay pass. Coherent QEMU
preserves class RO-byte checks, stations, registry65534-byte transfers, TLS73,
Win32u lifecycle and W-CON; no active slots or bookkeeping remain at shutdown.
This is a prerequisite for actual desktop metadata, not desktop/GUI acceptance.
Evidence: wincompat-aros/docs/desktop/shared-objects-evidence.json.

## Window-station lifecycle and actual WinSta0 assignment

Patch0049 adds real station names/handles/flags and process bindings, canonical
object-directory checks and counted NT close protection. HOST/layout/native
checks,49-patch replay and coherent AROS/QEMU pass. Windows exercises Unicode
NLS folding, duplicate handles, shared flags, NtClose/server-close refusal and
rebinding, then preserves the registry/TLS/DLL/class/W-CON regression. Rundown
leaves no station or binding. Actual Win32u creates WinSta0, assigns it and sets
visible flags; the next captured request is get_thread_desktop182, tid1.
No desktop/window/font rasterization is claimed.
Evidence: wincompat-aros/docs/desktop/winstation-evidence.json.

## Typed registry values and immutable query snapshots

Patch0048 stores raw typed values through copied uploads and collects immutable
partial-information snapshots. HOST covers replacement while collecting, foreign
channels, stale tokens and wrong cursors. Coherent AROS/QEMU passes65534 data
bytes with a260-byte name, large/short/overflow queries, replacement, default
values and write denial, plus73 TLS clears, Win32u lifecycle, classes and W-CON.
The source audit aligned mandatory ReturnLength and short header writes with
pinned Wine. Full48-patch replay passes. Native shutdown verifies no retained
query or value bytes. Internal transport chunks no longer consume an artificial
1024-NT-call quota; the existing supervisor bounds runs. Actual init_user passes
Codepages/LogPixels writes and reaches further registry initialization.
Evidence: wincompat-aros/docs/desktop/registry-values-evidence.json.

## Native key creation and real font hierarchy

Patch0047 supplies bounded normal/volatile key creation, parent/root rights,
failure-atomic publication and created/existing dispositions. HOST sanitizer,
PE/native compilation,47-patch replay and coherent AROS/QEMU regression pass.
The actual Wine font helper creates Software/Wine/Fonts and then requests a
REG_SZ Codepages value containing1252,437. The independent debugger captures
that next boundary; no window or font rasterization is claimed.
Evidence: wincompat-aros/docs/desktop/create-key-evidence.json.

## Extended registry opens qualified

Patch0046 admits normal NtOpenKeyEx through the existing owned-name transport,
resolves MAXIMUM_ALLOWED against real provisioned rights and clears failed
output handles. Independent GUI capture identified the current-user-key open
with zero attributes/options. HOST/native compilation,46-patch replay and
coherent AROS/QEMU pass, including granted query rights, denied extra write,
relative missing lookup, TLS, Win32u lifecycle, classes and complete W-CON.
Evidence: wincompat-aros/docs/desktop/open-key-ex-evidence.json.

## Native basic system profile qualified

Patch0045 supplies exact64-byte SystemBasicInformation from AROS-managed memory,
admitted task affinity and the restricted guest aperture. PEB processor count
uses the same profile instead of a constant. Sanitized HOST/layout/native object
checks and full45-patch replay pass. Coherent AROS/QEMU verifies lengths, geometry,
CPU/PEB coherence,73 TLS clears, Win32u load/unload, classes and W-CON with zero
retained resources. See wincompat-aros/docs/desktop/system-basic-evidence.json.
The direct GUI initialization is a separate debugger experiment; no window or
translated x64 execution is claimed.

## Process TLS and actual Win32u load/unload qualified

Patch0044 implements process-wide ThreadZeroTlsCell through the real loader lock,
counted peer parking and acknowledged guest stores. HOST rollback/lease tests,
AROS compilation and ARM64 assembly/layout checks pass. Coherent AROS/QEMU
qualifies73 clears, ordinary/expansion values in main and two workers, maximum
index, dirty scalar padding, SIMD/FP/NZCV preservation and actual Win32u
load/export/RX-query/unload. Classes and W-CON pass with all resources drained.
The full44-patch replay matches. The genuine GUI diagnostic also reaches
Win32u init_user's SystemBasicInformation query under independent GDB; no window
is claimed. See wincompat-aros/docs/desktop/tls-evidence.json and
 direct-init-evidence.json for identities and scope.

## Complete Win32u DLL link and native PE-service proofs

Patch0043 resolves PE font/UTF-8 paths, gates optional host-library code and adds
real SRW-backed guest reader/writer locks. All46 files compile and the DLL links
with1540 original spec names/ordinals and four known implementation helpers.
The link tool checks imports against the actual NT/CRT/kernel32 DLL binaries and
refuses writable executable sections. UTF-8 edge cases and two simultaneous
shared owners/exclusive exclusion pass on AROS/QEMU with class/W-CON regression.
Independent GDB inspection identifies the remaining clean-unload gap:
NtSetInformationThread(ThreadZeroTlsCell), TLS index1. No successful unload or
GUI startup is claimed. See wincompat-aros/docs/desktop/module-evidence.json
and pe-services-evidence.json. Full43-patch replay matches the candidate tree.

## Direct PE module entry and complete input inventory

Patch0042 defines Win32u's guest implementation entry and exposes its Vulkan
wrapper types. The complete builder generates D3D headers using Wine WIDL and
compiles43 of46 sources. FreeType/OpenGL/Vulkan host-library loading remains
unresolved; a link diagnostic lists nine missing providers after real Wine
transport/callback objects and ntdll/ucrtbase/kernel32 import libraries are
included. All42 patches replay identically. This is partial compilation, not a
linked or executed DLL. See wincompat-aros/docs/desktop/module-evidence.json.

## Shared class object provider

Patch0041 handles genuine Wine create/destroy class requests with per-class user
atom references and real shared_object_t/class_shm_t backing. HOST sanitizer
checks, Windows layout assertions, AROS compilation and full41-patch replay
pass. Runtime scope and identities are in
wincompat-aros/docs/desktop/class-evidence.json. No window or GUI completion.

## Read-only shared view integration

Patch0040 maps retained shared sections through the native provider and skips
the guest copy phase. Rights/range admission, rounded partial views, both
inheritance values and release retry are covered by HOST sanitizers. AROS
objects compile and all40 patches replay to the identical candidate tree.
Runtime evidence and limits are recorded in
wincompat-aros/docs/desktop/shared-view-evidence.json. No class/GUI claim.

## Named shared data sections qualified

Patch0039 adds named shared data section ownership and per-handle rights without
replacing the existing object table. Basic query returns real extent/flags;
read-only handles cannot query without QUERY rights, and data is not an image.
Three HOST sanitizer suites, layout gates and AROS compilation pass. All39 patches
replay identically. The native fixture opens/queries through real Wine calls on
main and both Windows workers, then checks resource drain alongside W-CON.
See wincompat-aros/docs/desktop/named-section-evidence.json. Mapping shared views
and allocating Wine class metadata remain pending; no GUI claim.

## Separate user atoms qualified under AROS

Patch0038 adds Wine's separate user atom namespace and28 standard names, sharing
one validated case map with the global table. Four HOST sanitizer suites,
real protocol layout checks and38-patch replay pass. Coherent AROS/QEMU verifies
predefined overlapping numeric IDs with different names,500-byte Unicode user
names, partial replies, shared identity across three Windows threads and user
atom survival after global deletion. Existing global-atom and console workload
checks pass, followed by table/case-map cleanup and zero domain resources.
Evidence: wincompat-aros/docs/desktop/user-atoms-evidence.json. No window/class
objects, shared multi-process session, GUI or x64 claim. Class source inspection
identifies real shared session objects as the next dependency; no fake locators
or successful initialization replies were introduced.


## First successful native Wine server operations

Patch0037 implements global add/find/query/delete atom requests using validated
pinned Wine Unicode lowercase data, standard seed names, preserved spelling and
reference counts. Three HOST sanitizer suites, real Wine layout checks and
37-patch replay pass. The opt-in native provider passes coherent AROS/QEMU:
500-byte accented/Greek names, case variants, full and partial reply payloads,
three Windows threads sharing one atom, reference release and final deletion,
checked server errors, then console exit0 and zero domain resources. This
qualifies actual server operations and native reply fragmentation, not public
GlobalAddAtom, user atoms, shared multi-process session state, windows or x64.
Evidence: wincompat-aros/docs/desktop/server-atoms-evidence.json. No kernel or
Apple changes; private profiles without the provider keep their tested refusal.


## Real Wine server call binding reaches AROS

Patch0036 connects the guest Wine server-call header to checked serialization,
native fragments, reply validation and transaction close before publishing data.
Three HOST sanitizer suites cover actual client/channel success and injected
failures. Nine Win32u objects rebuild with direct AROS client references; all36
patches replay. The Windows fixture passes on coherent AROS/QEMU using genuine
SERVER_START_REQ(add_atom), two vectors/500 bytes and wine_server_call twice on
each of three threads, followed by console file/output/exit checks and zero
resources. Missing-provider NOT_SUPPORTED is expected; no atom is added and no
successful native server operation is claimed. Evidence lives in
wincompat-aros/docs/desktop/server-client-evidence.json. No kernel/Apple changes.


## Native fragmented server channel under QEMU

Patch0035 adds bounded per-channel transactions, monotonic tokens, ordered
192-byte fragments, single execution, reply validation and explicit/thread/process
cleanup. Three sanitized HOST suites and35-patch replay pass. The optional
WineProcess native service and Windows packet helper pass coherent AROS/QEMU:
364-byte request upload, duplicate-offset refusal, expected NOT_SUPPORTED without
a provider, repeat-execute refusal, close/stale token, two workers abandoning
transactions, then console file/thread/output/exit checks and zero resources.
Evidence: wincompat-aros/docs/desktop/server-channel-evidence.json. No successful
Wine server operation, real-provider reply payload, GUI or x64 execution is
claimed. No kernel or Apple changes; no debugger was needed for this passing run.


## Checked Wine server request/reply codec

Patch0034 adds the pointer-descriptor to copied-buffer boundary needed for
Wine server transport. Four HOST ASan/UBSan suites and ARM64 COFF compilation
against genuine Wine layouts pass, including malformed/overlap refusals with
unchanged outputs and preservation of failing server status. All34 patches
replay to the recorded tree. No live runtime code consumes the codec yet;
no additional QEMU, GUI or x64 qualification is claimed. Evidence lives in
wincompat-aros/docs/desktop/server-wire-evidence.json.


## Nested ARM64 guest callbacks qualified under QEMU

Patch0033 supplies a per-thread guest callback chain and NtCallbackReturn
restoration, entering the original ntdll KiUserCallbackDispatcher. Win32u guest
objects bind the helper directly. The33-patch replay and nine-object rebuild
pass. A Windows fixture passes on coherent AROS/QEMU: nested explicit/normal
returns, copied arguments, main plus two worker threads, invalid-entry/stack
refusals, then file/output/exit checks and zero domain resources. Evidence lives
in wincompat-aros/docs/desktop/callback-evidence.json. No debugger was needed;
no speculative kernel or Apple change was made. The callback table is controlled
by the fixture: user32 windows, exception unwind, forced simultaneous overlap,
server transport and x64 execution are not qualified.


## Guest Win32u profile and real NT locks

The explicit guest PE profile builds nine genuine Win32u implementation objects
with Windows SEH metadata. An expanded audit compiles42/47 files; Unix loading,
module entry and generated Direct3D headers require further work. All32 Wine
patches replay to the recorded tree. The actual Windows lock fixture passes on
coherent AROS/QEMU using real ntdll: once, static and recursive locks, attributes
and destruction, then the full console workload with exit0 and zero resources.
Contention, SEH dispatch, a linked GUI module, windows and x64 remain unqualified.
Evidence: wincompat-aros/docs/desktop/guest-profile-evidence.json. The console
source/runtime reference is preserved; the opt-in candidate is a separate clean
Wine worktree. No kernel or Apple changes.


## AROS realtime query

Patch0031 supplies NtQuerySystemTime through protocol20 and a native realtime
provider. The GUI DLL startup exposed the unsupported call under independent
QEMU inspection after ASCII profile correction. Two sanitized HOST suites,
31-patch replay and native controller/dispatcher compilation pass. An actual
Wine call returns status0 and a Windows epoch timestamp matching native realtime;
see wincompat-aros/docs/desktop/realtime-evidence.json. This is a specific NT
service result, not GUI acceptance. The provider uses existing shared POSIX
clock_gettime; monotonic waits and the generic kernel remain unchanged.

## W-CON console qualification complete

The30-patch backend runs the unchanged Windows ARM64 console through real
Wine11.0 on coherent AROS/QEMU without debugger breakpoints. File roundtrip,
two workers with checked values/exit codes, independent stdout reread, process
exit0 and zero domain resources pass. Full integration/runtime/audit evidence
lives in wincompat-aros/docs/console/runtime-evidence.json and ACCEPTANCE-AUDIT.md.
This is one qualified console profile; GUI, x86/x64, games and forced termination
with live peers remain unsupported or unqualified. Private visibility and
integrated source ownership were verified; no external upstream submission.

## Sole-thread process shutdown

Add NULL-handle detach and current-process final-exit phases without bypassing
real Wine DLL process detach. Reject live peers, foreign handles and inconsistent
exit status; native creation refuses once shutdown begins. Three HOST suites,
Windows/AROS compilation and30-patch replay pass. Native debugger evidence
observes actual process detach, exit0, independent stdout reread and zero domain
resources. Full no-debugger qualification remains separate.

## Inherited synchronous output

Add typed output-stream registration with explicit provider-lease ownership,
actual write counts/errors and no seek/section semantics. Three output HOST
suites, two file-I/O regression suites, Windows/AROS compilation and29-patch
replay pass. The native capture verifies stdout handle4 and68-byte write success,
then reaches NtTerminateProcess(NULL,0). Full shutdown/reread remains incomplete.

## Retained basic thread information

Add ThreadBasicInformation with retained exit status/TEB/IDs and provider-supplied
scheduling fields. Preserve pinned Wine's partial and null output behavior.
Eight sanitized HOST suites, Windows layout, AROS objects/assembly and 28-patch
replay pass (tree7cc35a192f2e6bdfc69d28d4b7c82bb0d1bde573). Integration runtime
checks in wincompat-aros verify both Windows exit codes0 and arrival at the
exact PASS stdout request. Native integration fixed an incorrect EXIT-result
field and a null task passed to SetTaskPri. Full stdout/process acceptance is
incomplete.

## Self termination and native worker exit

Add trusted self-termination admission and ARM64 native EXIT. Preserve live
membership until the controller observes native return and joins the worker.
Seven HOST suites, Windows layout, AROS objects/assembly and 27-patch replay pass.
The native capture reaches successful parent WaitAll and checks worker values
100/101; GetExitCodeThread class0 is the next missing query. See wincompat-aros
thread-exit-evidence.json. Full console acceptance remains incomplete.

## Last-thread query transport

Add class12 NtQueryInformationThread using trusted caller identity and actual
registry membership. Check pending creation, handle-close independence, retained
exit handles, query-limited rights and output refusal paths. Six HOST suites,
Windows layout and AROS object/assembly compilation pass in
wincompat-aros/artifacts/w-con-thread-query-checks. Native debugger evidence observes query success/false and arrival at
NtTerminateThread. Actual thread termination remains unqualified.

## 2026-10-31 — Windows event wait releases an actual worker

Patch0025 coordinates retained event/thread waits with non-consuming WaitAll
checks, monotonic deadlines and pre-registration wake generations. HOST tests,
AROS compilation and25-patch replay pass. The native controller creates/resumes
both workers; actual SetEvent releases a worker, which returns0 and reaches
ThreadAmILastThread. Thread exit and full WaitAll acceptance remain pending.
[Contract](docs/AROS-WAITS.md).

## 2026-10-31 — Actual suspended Windows thread reaches its worker

Patch0024 marshals validated thread creation and actual native resume. The
native controller supplies distinct TEB/channel/stack and acknowledges initial
suspension before returning handle/CLIENT_ID/TEB. Independent QEMU debugging
observes successful creation, resume, LdrInitializeThunk, NtContinue and the
actual worker's event wait. Five HOST suites and24-patch replay pass. This is
one exploratory thread-start observation, not full W-CON acceptance.
[Contract](docs/AROS-THREADS.md#suspended-creation-and-resume-transport).

## 2026-10-31 — Thread identity and retained-exit foundation

Patch0023 adds controller-serialized thread metadata with pending admission,
channel/TEB binding, live membership independent of handles, rollback and
retained exit/wait references. HOST sanitizer tests and Windows layout/AROS
object compilation pass. This does not implement native creation or NT thread
transport. [Contract](docs/AROS-THREADS.md).

## 2026-10-31 — Unnamed event creation and signaling transport

Patch0022 admits the kernelbase unnamed OPENIF event shape and SetEvent previous
state output. HOST object/transport/layout and ARM64 compilation checks pass;
22-patch replay matches and the native controller links. Wait scheduling is
not implemented, and native event execution remains a separate pending check.

## 2026-10-31 — Retained event object foundation

Patch0021 adds controller-serialized unnamed event state, rights and references
for the future wait coordinator. HOST sanitizer/layout and AROS object checks
pass;21-patch replay matches. It is not linked into the native controller and
does not dispatch event syscalls or perform Windows waits.

## 2026-10-31 — Synchronous file data candidate

Patch0020 adds bounded NtReadFile/NtWriteFile and FilePositionInformation.
Six HOST suites pass with sanitizers, as do pinned layout and ARM64 compilation
checks. The20-patch replay matches. Native transfer execution is not claimed;
the new DOS50.88 cohort is building with the required SMP configuration.

## 2026-10-31 — File creation contract

Patch0019 marshals the observed NtCreateFile shape, reading ULONG stack slots
without their undefined upper padding. Handle allocation precedes a destructive
provider call. Mock-provider sanitizer tests and directory/read/section/view
regressions pass; all19 patches replay identically. Native atomic create-result
reporting is the next OS facility; no created Windows file is claimed.

## 2026-10-31 — Wine reaches the actual Windows console program

Coherent API30 QEMU memory regression passes with37 required markers and no
retained backing. The actual NtContinue call then restores distinct GP/SIMD/FP/
NZCV values and preserves x18 for FULL; the independent debugger verifies all
registers at RtlUserThreadStart. A separate unmodified run reaches mainCRTStartup
through kernel32 BaseThreadInitThunk. A further capture sees its real NtCreateFile
for \??\C:\w-con-roundtrip.txt: access0xc0100080, disposition5, options0x60.
The two ULONG stack slots contain nonzero upper padding; marshal their low32
bits. No successful create/write/read, stdout, Windows threads or final shutdown
is claimed. See wincompat-aros docs/console/context-evidence.json. All debugger
sessions ended; disposable disks were removed under locks/no-consumer checks.

## 2026-10-31 — Context continuation candidate

Patch0018 adds protocol14 admission, explicit alert-provider checking and
Windows-to-generic ARM64 context conversion. CONTEXT_FULL preserves x18;
X18 selection is explicit. Generic API30 performs the actual exception return.
HOST sanitizer admission tests, pinned layout and AROS object compilation pass;
18-patch replay matches tree1ff6f0ea95a63b5199e6ff8fec26f11c2ad09196. Native
QEMU context and actual Wine execution checks are pending the coherent SDK.
No completed NtContinue or console execution is claimed.

## 2026-10-31 — Wine consumes pinned NLS tables

Patch0017 adds NLS/profile transport, readonly MEM_MAPPED metadata and section
protection refusal. Actual source NLS data is transferred through the existing
staged view protocol. HOST sanitizer NLS/view/protect/virtual tests and AROS
compilation pass;17-patch replay matches. QEMU debugger exit0 verifies four data
mappings, samples/zero padding, LCID0x409, actual locale_init return, PEB pointers
and NlsAnsiCodePage1252. Complete process initialization remains unqualified.
Evidence: wincompat-aros docs/console/nls-evidence.json.

## 2026-10-31 — Mapped identity lets Wine relocate kernel32

Patch0016 keeps native file identity alive through section/view references.
Comparison distinguishes invalid/private/same-view/system-image/native backing.
HOST file tests verify hard links vs equal-byte distinct files; view and directory
regressions pass,16-patch replay matches. Actual AROS Wine performs24 successful
kernel32 protection calls and one independently verified DIR64 relocation.
Later debugger verifies distinct DOS identities for kernel32/kernelbase, then
NtInitializeNlsFiles entry. NLS mapping and console acceptance remain incomplete.
Evidence: wincompat-aros docs/console/identity-evidence.json.

## 2026-10-31 — Private image views map kernel32.dll

Patch0015 prepares/copies/publishes private image views through protocol12,
with owned lifetime and explicit unmap. HOST sanitizer object/failure tests and
AROS compilation pass;15-patch replay matches. An assembly label error was
caught at compilation and corrected. Actual Wine maps kernel32.dll; debugger
verifies headers/section samples and subsequent file-identity query.
Heap/query regression passes coherent AROS. Native view teardown and DLL
relocation/initialization remain unqualified. Evidence lives in wincompat-aros
at docs/console/view-evidence.json; no Windows console acceptance claimed.

## 2026-10-31 — SEC_IMAGE creation and query

Patch0014 snapshots real file backing, validates PE through a native callback,
retains file lifetime and implements SectionImageInformation via protocol11.
HOST sanitizer tests, pinned layout checks and AROS compilation pass;14-patch
replay matches. Actual Wine under AROS creates section24, queries matching DLL
metadata, closes original file20 and requests mapping of24. No mapping/console
claim. Evidence: wincompat-aros docs/console/section-evidence.json.

## 2026-10-31 — Read-only file backing for image sections

Patch0013 adds actual provider-backed files and retained references for section
ownership. HOST read/lifetime and directory regression pass with ASan/UBSan;
AROS objects and pinned layout assertions compile. Thirteen-patch replay has
an identical source tree. Actual AROS/QEMU debugger verifies kernel32.dll open,
handle20 and FILE_OPENED1, then optional FSCTL refusal and SEC_IMAGE request.
Section creation/map, Windows file I/O and console entry remain unimplemented.
Evidence is owned by wincompat-aros docs/console/read-file-evidence.json.

## 2026-10-31 — Wine relocates the main image exactly once

Patch0012 adds NtProtectVirtualMemory protocol10, real permission callbacks,
page rounding/old-protection copyback and rollback with poisoned-ledger handling.
HOST sanitizer protection and allocation-regression tests and AROS objects pass.
Twelve-patch replay matches source06a0cf4. Integration6572b33 adds explicit
unrelocated main-image copying; ntdll remains pre-relocated. HOST PE tests pass.
Initial inspector repeated a hardware breakpoint without stepping; second one
observed relocation/restoration but failed a later guest-root read. Neither is
presented as complete. Targeted inspector selects the stopped RSP thread and
ends successfully at the following NtQueryVirtualMemory in build_ntdll_module.
GDB verifies first RX->RW return0, size4096, oldprotection32; all remaining seven
protect returns are0. Restore flags are RX,RO,RW,RO. Relocation slot0x204003000
changes from0x140002028 to0x204002028, exactly one delta. This is real Wine
relocation, not console entry or DLL-loading acceptance. Exploratory verdict
remains FAIL with final debugger_exit0. Coherent dispatcher heap/query regression
passes,rc0,zero retained pages. All sessions terminal; disposable disks, replay
worktree and HOST temporary binaries removed. No core/SDK/product pin changes.
Evidence: wincompat-aros/docs/console/protect-evidence.json. W-CON remains active.

## 2026-10-31 — Actual image metadata reaches Wine relocation

Patch0011 supplies ProcessImageInformation from the validated native PE and
actual published base, with exact64-byte output and ULONG length semantics.
HOST sanitized field/bounds/failure-atomic tests, pinned layouts and AROS-object
checks pass. Eleven-patch replay matches sourcef73f1a4/tree3a42ca7a3c4e984f52cf320aa27da7c66dba7204.
Integration067dd3c connects the actual console image to protocol9. Independent
GDB sees successful return and all fields match the source PE. It then stops
at NtProtectVirtualMemory; a second capture dereferences base0x204001000,size0x400,
newprotection4 and identifies perform_relocations at caller0x200047308.
This reveals a required bootstrap correction: Wine will apply the main image's
relocation delta, already applied by wcon_pe_materialize. Hand that relocation
to Wine when implementing real protection changes; preserve ntdll pre-relocation.
No relocation success or console entry is claimed. Both exploratory receipts
remain FAIL with debugger_exit0. Coherent dispatcher heap/query regression
passes,rc0,zero pages. Sessions52884/68900/30873 terminal; all disposable disks,
replay worktree and HOST temporary executable removed. No OS/product pin change.
Evidence: wincompat-aros/docs/console/image-info-evidence.json. W-CON stays active.

## 2026-10-31 — Wine opens KnownDlls and reaches process image information

Patch0010 supplies a provisioned NT directory namespace, typed shared handles
and counted-name transport for directory/section lookup. KnownDlls is empty;
missing sections fail actual lookup, no successful mapping is fabricated.
HOST sanitizer tests, Windows DDK layout/constants and AROS object checks pass.
Initial layout check needed the DDK headers and WIN32_NO_STATUS include ordering;
fixed before the retained candidate tests. Ten-patch replay matches source4aa1164.
Integration6b0ab85 provisions the namespace and cleans typed handles before nodes.
GDB observes KnownDlls returnstatus0/handle16, then ProcessImageInformation
(class37,64 bytes) in actual Wine. Exploration is FAIL by design, debugger_exit0.
Coherent dispatcher heap/query regression passes,rc0,zero retained pages.
Sessions67373/74046 terminal, both disposable disks removed, replay worktree and
HOST temporary executable removed. Core/SDK/reference and product pins unchanged.
Next: actual main-image metadata, then DLL file/section loading. W-CON active.
Evidence: wincompat-aros/docs/console/namespace-evidence.json.

## 2026-10-31 — Wine opens its current-user registry key

Patch0009 provides TokenUser and open-existing NtCreateKey with per-key grants.
HOST sanitizer/layout/AROS-object tests pass; nine-patch replay matches source
4e4476c and tree eca0619db45de7b8c1ca001f362f54bc8360fd9e. Integration a192d3f
uses native getuid and provisions the corresponding Wine local-user key.
GDB observes Wine constructing the correct SID path, NtCreateKey returning
status0/handle12, then entry to NtOpenDirectoryObject. The exploration remains
FAIL by design, debugger_exit0; it is not full process acceptance.
Coherent dispatcher heap/query regression passes with rc0 and zero retained
pages. Both sessions are terminal; disposable disks, replay worktree and HOST
temporary executables removed. Core/SDK/image/product pins unchanged.
Next: NT object-directory semantics and actual DLL loading. Full W-CON active.
Evidence: wincompat-aros/docs/console/token-evidence.json.

## 2026-10-31 — Actual metadata reaches Wine, next user token

Added bounded SystemWineVersionInformation copyback, using clean Wine VERSION/
backend identity and native AROS uname. The SDK POSIX include path corrected the
initial compile error; no generic OS change. Actual guest metadata is11.0,
wine-11.0-aros-20c76e92dad6,AROS,1.12. Independent GDB capture at the following
TokenUser query reads those four strings in Wine's buffer. A late live attach
had no endpoint; the preinstalled breakpoint provided the retained evidence.
HOST sanitizer/short-buffer/alias tests, layout and AROS-object checks pass.
Eight-patch replay matches tree97fa7705330d5d2f1e6014475a4422d86912d558;
coherent heap/memory/query regression passes,rc0,zero resources. Full loader and
console acceptance remain incomplete. Next: token identity and user registry.
Evidence: wincompat-aros/docs/console/system-evidence.json and
wine-aros/docs/system-evidence.json. Sessions terminal, disks/replay/temp binary
removed; reference core/SDK/image untouched. No upstream submission.


## 2026-10-31 — Registry profile consumed by the real loader

Added shared typed object handles, channel-owned fragmented names and a volatile
read-only registry profile. Wine sends the132-byte Session Manager name in two
requests, reads both configured DWORDs, closes key8 and reaches system version
metadata. Independent QMP/GDB capture confirms path_safe_mode changed from0 to1.
This is real lookup/copyback/consumption, not full loader or console completion.
HOST sanitizer/layout/cross-object suites and shared-file regressions pass.
Seven patches replay to tree6e287f8406bf052f41bd6479491e0f0d2176529a.
The224-byte dispatcher frame also passes the existing coherent heap/memory/query
runtime with rc0 and zero resources. Next: actual Wine/AROS metadata marshalling.
Evidence: wincompat-aros/docs/console/registry-evidence.json and
wine-aros/docs/registry-evidence.json. Sessions terminal, disks and replay tree
removed; reference SDK/image/core untouched. No upstream submission.


## 2026-10-31 — Real directory backend advances Wine to registry

Added Wine-owned directory identities and copied NtOpenFile/volume-query
protocols, backed by existing AROS DOS Lock/Examine/UnLock. Actual Wine loader
opens C: and queries its device, then reaches NtOpenKey; independent GDB capture
confirms the Session Manager path and retained current-directory handle4.
The132-byte registry name exceeds the initial128-byte directory wire bound,
so larger/segmented owned name transfer is next. No complete console startup.
HOST real-directory tests, sanitizers, layout checks and AROS object compilation
pass. Six-patch replay matches tree0f51736f175c2b8dd982385a09fe3cbbca0eb44f.
Memory/heap/query regression with the extended dispatcher passes coherent QEMU,
62.3s,rc0,zero resources. Held loader runs remain exploratory failures; native
close and final process teardown are not yet proved by that path.
Evidence: wincompat-aros/docs/console/directory-evidence.json and
wine-aros/docs/file-evidence.json. All sessions terminal and run disks removed;
references untouched. No upstream submission.


## 2026-10-31 — Initial Wine process parameter serializer

Added normalized Windows ARM64 process parameters with explicit guest addresses,
UTF-16 strings/environment, real-handle inputs and failure-atomic native staging.
ASan/UBSan tests, pinned Wine layout assertions and AROS object compilation pass.
Five patches replay to tree 7b204ffc2fbda2ee2746471dadd1f368e5cc3736.
Source ddafcb6427be56833fc1ab89e9e721ff7f6fa583. No guest startup claim:
tracked NT allocation, transfer and LdrInitializeThunk integration are next.
Evidence: wincompat-aros/artifacts/w-con-process-params/{result,replay}.json.
Temporary replay worktree removed cleanly; qualified runtime cohorts unchanged.


## MemoryBasicInformation queries execute under AROS

Patch0004 tracks original allocation protection and registered loader images,
marshals48-byte query results through protocol3 and preserves guest-only pointer
stores. HOST sanitizer tests and exact four-patch replay pass. Real Wine queries
identify executable ntdll and writable heap mappings under QEMU, with existing
allocation/free tests and zero-resource teardown. [Evidence](docs/query-evidence.json).

## 2026-10-30 — Private project bootstrap

Created the project documentation and pinned external inspection inputs.
The plan treats the prior upstream POSIX refusal as a delivery constraint:
PomAROS maintains the required facilities, while selected generic improvements
can be offered upstream later with evidence and authorization.

Diablo IV through Battle.net became the stretch target. D4Mac's README supplied
an early mixed-bitness dependency warning; no game or launcher was executed.
The implementation starts with the capability audit and an isolated-process
service-boundary proof. No OS source, target image or accepted SDK was changed.

See the [program roadmap](https://github.com/pomaros/wincompat-aros/blob/main/docs/ROADMAP.md).

Verified both GitHub repositories are private. Local Markdown links and JSON
parse checks passed; source commits, URLs, clean checkouts, disabled upstream
push URLs and agreement of the two Wine locks were checked. The Wine patch
series is empty. These checks qualify setup only, not build or runtime support.


## First AROS ARM64 NT transport

Added the LGPL isolated dispatcher as an ordered patch on Wine11.0, preserving
the PE thunk's two return addresses and copying scalar requests via W-MEM.
Clean replay matches the development tree; assembly compiles for AROS.
Real ntdll NtYieldExecution passes16 calls under coherent two-CPU AROS/QEMU,
with unknown-service refusal and zero ownership after close. This is not full
process initialization or console acceptance. [Evidence](docs/dispatch-evidence.json)
and [ABI/limits](docs/AROS-DISPATCH.md). No external upstream submission.


## Native VM ledger prepared

Added second patch for reserve/commit/decommit/full-release bookkeeping with
native controller callbacks. HOST ASan/UBSan fixture passes, including partial
commit rollback and failed retirement retaining ownership. AROS object compiles;
full two-patch replay equals source tree1200ceb0127f3613264c6712828c811e26ace5a9.
Replay worktree cleaned. [Evidence](docs/virtual-evidence.json). Pointer marshaling,
controller binding and actual NT/heap execution remain pending; no application
qualification claim.


## Real Wine NT memory calls qualified

Protocol2 marshals guest base/size parameters to the native VM ledger and copies
successful outputs back in the guest root. Coherent AROS/QEMU passes four actual
DLL calls (allocate/decommit/recommit/release), checked zeroing on both pages,
16 NT yields, unknown-service refusal, rc0 and zero retained resources. The
runtime uses the qualified API28 cohort, independent of the API29 build.
HOST packet admission/ledger fixtures and AROS object compilation pass; the
three-patch series replays to the same tree, and replay worktree is cleaned.
Full heap/process initialization, invalid-pointer exception conversion and
file/two-Windows-thread console acceptance remain open.

## Position-v1 native ordering

Patch0120 sends WindowPosChanged flags/insert-after via copied action13/version1.
Source abfbf7b builds46 objects and links1544exports; DLL SHA256
b56d6385042f45c0b245d7da5215382cc686e49cc4ad7d36d23cb02284f1440f.
Base tree matches verified119-patch treeb6a1a9f; applying patch120 through a fresh
Git index yields source treec190abecb153326268bf2475996c7dfc92af1a00.
Actual coherent paired GUI PASS218.9s, exact text/button pixels MATCH, both
uncover comparisons0, six resizes, bidirectional clipboard/documents/sent/survivor
and clean shutdown. Each instance runs36 source-exact Wine rectangle assertions
before its GUI entry. Topmost/sibling Native insertion explicitly unsupported.
Receipts and original failed run remain in wincompat-aros artifacts/w-position-vone-*
and docs/desktop/wine-subset-evidence.json. No OS core/product pin changes.
