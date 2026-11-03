<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Provenance

[upstream.lock.json](../upstream.lock.json) identifies the Wine base.
The Wine mirror retains upstream source and license notices; consult COPYING.LIB
and individual files before deriving changes. The patch queue does not contain
a vendored Wine tree.

Original documentation and standalone integration tooling are Copyright (c)
2026 John Knipper, MIT. Wine-derived code is not covered by that blanket grant.
Every added patch records source URL/revision, authorship, license, purpose,
upstream disposition and validation. Separate third-party notices accompany any
future binary distribution.

D4Mac is an application/dependency reference, not a Wine source distribution.
Its reported export fix and synchronization choices require locating the actual
source changes and checking semantics before reuse. The project does not import
GPTK, Rosetta, game assets, redistributables or Wine prefixes.

## AROS restricted ARM64 dispatcher

Original AROS transport by John Knipper, maintained as a Wine LGPL-2.1-or-later
patch against the locked Wine11.0 base. The ABI references are upstream
include/wine/asm.h (ARM64 syscall thunk), dlls/ntdll/unix/unix_private.h
(TEB-private frame offset) and dlls/ntdll/ntsyscalls.h (service identifiers).
No upstream Unix dispatcher body is copied into MIT or APL code.

Purpose: connect the actual PE thunk to an isolated, copied native-service
transport, preserving Wine's two return addresses. It does not implement Wine
process initialization or arbitrary NT services. See [the ABI](AROS-DISPATCH.md).
Upstream disposition: private PomAROS experiment, not submitted upstream.
Replay and runtime validation are recorded separately in dispatch-evidence.json.


## Native reservation ledger

Patch0002 adds the AROS virtual-memory ledger and its HOST fixture. Original
Wine-backend work by John Knipper under LGPL-2.1-or-later, following the existing
Wine project's licensing. The NT allocation/deallocation contract was checked
against the pinned dlls/ntdll/unix/virtual.c and heap.c. No Unix platform code is
copied into the generic AROS core or MIT runtime. Native memory operations stay
in the core; the ledger owns Wine-specific allocation state and failure policy.
[Contract and limits](AROS-VIRTUAL.md), [HOST/replay evidence](virtual-evidence.json).
Private downstream preparation, not submitted upstream and not guest-qualified.


Patch0003 extends the original LGPL dispatcher and VM backend with copied
base/size parameters for the pinned NtAllocateVirtualMemory/NtFreeVirtualMemory
ABI. Host decode tests include wrong-process, ZeroBits, protocol and alias
refusals. The three-patch replay matches its source tree; coherent AROS/QEMU
executes the real DLL thunks with native mappings. Arbitrary invalid guest
pointer exception conversion and full process startup are outside this result.
See [evidence](virtual-evidence.json); no upstream submission.

## Memory query and loader image metadata

Patch0004 extends the original LGPL-2.1-or-later backend and dispatcher to
MemoryBasicInformation and immutable image metadata registration. NT field
semantics were checked against pinned winnt.h and ntdll/unix/virtual.c; the
Windows ARM64 layout is separately compile-checked by the integration fixture.
No Unix implementation is copied into AROS or MIT integration sources. The
four-patch replay matches its source tree. HOST sanitizer and AROS object checks
pass, and actual ntdll queries execute under coherent QEMU. [Evidence](query-evidence.json).
Private PomAROS downstream work; no external upstream submission.

## Initial process parameter serialization

Patch0005 is original LGPL-2.1-or-later Wine-backend work by John Knipper.
Its field layout and allocation ownership were checked against pinned
include/winternl.h and dlls/ntdll/env.c. No Wine implementation is copied into
MIT/APL sources. Five-patch replay matches the editing tree. HOST sanitizers,
Windows ARM64 layout assertions and AROS object compilation pass; guest startup
integration is pending. [Contract](AROS-PROCESS.md), [evidence](process-evidence.json).
Private downstream preparation, not submitted upstream.

## Directory handle transport

Patch0006 adds original LGPL-2.1-or-later directory backend, marshalling and
HOST fixtures by John Knipper. Layout and NT constants are checked against
pinned winternl.h/winioctl.h; loader behavior is observed in Wine path.c.
No Unix implementation is copied into MIT/APL sources. The MIT integration
provider calls the existing AROS DOS Lock/Examine/UnLock APIs. Six-patch replay
matches the source tree. [Contract](AROS-FILES.md), [evidence](file-evidence.json).
Private downstream work, not submitted upstream.

## Shared objects, names and registry profile

Patch0007 is original LGPL-2.1-or-later Wine-backend work by John Knipper.
It adds shared typed handles, counted-name assembly and a volatile read-only
registry profile. NT layouts/constants are checked against pinned winternl.h;
loader configuration consumption is checked against loader.c. No Wine Unix or
server implementation is copied into MIT/APL sources. The integration provisions
explicit profile values and uses existing native directory services. Seven-patch
replay matches its source tree. Private downstream work, no upstream submission.
[Contract](AROS-REGISTRY.md), [evidence](registry-evidence.json).

## Wine system version metadata

Patch0008 is original LGPL-2.1-or-later backend/transport work by John Knipper.
The four-string extension and short-buffer behavior were checked against pinned
ntdll/unix/system.c; the class/ULONG ABI is compile-checked against winternl.h.
Native OS metadata uses the existing AROS POSIX uname provider in the canonical
SDK. No OS implementation is copied into Wine/MIT integration. Eight-patch replay
matches the source tree. Private downstream work, no upstream submission.
[Contract](AROS-SYSTEM.md), [evidence](system-evidence.json).

## Current user token and user key

Patch0009 is original LGPL-2.1-or-later backend/transport work by John Knipper.
The current-user SID mapping follows pinned server/token.c; TOKEN_USER/SID ABI
is checked against pinned Wine headers. Native UID comes from canonical AROS
POSIX getuid. No Wine implementation is copied into MIT/APL integration.
Nine-patch replay matches the editing tree. Private downstream work, no upstream
submission. [Contract](AROS-TOKEN.md).

## NT object-directory namespace

Patch0010 is original LGPL-2.1-or-later backend/transport work by John Knipper.
The loader's KnownDlls lookup and fallback are inspected in pinned loader.c;
constants/layouts are compile-checked against Wine winternl.h and DDK headers.
No Wine implementation is copied into MIT/APL integration. The integration
provisions actual directory state, independently of DOS filesystem objects.
Ten-patch replay matches the editing tree. Private downstream work, no upstream
submission. [Contract](AROS-NAMESPACE.md).

## Process image information

Patch0011 is original LGPL-2.1-or-later backend/transport work by John Knipper.
PE metadata semantics are inspected in pinned server/mapping.c and
ntdll/unix/virtual.c; query behavior in ntdll/unix/process.c. Structure layout is
compile-checked against Wine winternl.h. No Wine implementation is copied into
MIT/APL integration. The controller supplies its actual immutable PE bytes and
published base. Eleven-patch replay matches the editing tree. Private downstream
work, no upstream submission. [Contract](AROS-IMAGE-INFO.md).

## Virtual protection and relocation ownership

Patch0012 is original LGPL-2.1-or-later ledger/transport work by John Knipper.
It delegates real page changes to the native controller, with rollback and
metadata consistency. The separate MIT PE helper adds unrelocated image copying;
Wine loader.c perform_relocations owns the main-image delta. No Wine source is
copied into MIT/APL files. Twelve-patch replay matches the editing tree; private
downstream work, no upstream submission. [Contract](AROS-VIRTUAL.md#protection-and-loader-relocation).

## Read-only file backing

Patch0013 is original LGPL-2.1-or-later file-object and test work by John Knipper.
The access/share/options and FSCTL constants are checked against pinned Wine
headers; the triggering calls are inspected in loader.c open_dll_file. No Wine
implementation is copied into MIT/APL integration. Thirteen-patch replay matches
tree f0a51a0b095f1802d4e228d4c2fd74cf535c61a5 from source ee33b7a6baa22509b058ad3809599e1a42720699.
Private downstream work, no upstream submission. [Contract](AROS-FILES.md).

## Image section objects

Patch0014 is original LGPL-2.1-or-later backend/transport/test work by John
Knipper. NtCreateSection/NtQuerySection semantics and call shapes are inspected
in pinned ntdll loader.c and unix/virtual.c; ABI constants are compile-checked
against Wine headers. Native integration reuses its own MIT PE parser through
a callback, with no Wine source copied into MIT/APL. Fourteen-patch replay
matches source4080130695395fcde4c57de70c9ad17f96828940 and tree
cd1448cfd1408eba267ba69197fddbf3ee2f1471. Private downstream work only.
[Contract](AROS-SECTIONS.md).

## Private image views

Patch0015 is original LGPL-2.1-or-later protocol/state-machine/test work by John
Knipper. The callback provider reuses the independent MIT PE copier and native
memory API; no Wine implementation is copied into MIT/APL sources. The mapping
shape and relocation ownership are inspected in pinned loader.c load_native_dll
and build_module. Fifteen-patch replay matches source
6b602317f3c241ebf4195f641d2b12a870adba92 and tree
ee4363c2f58c590a5ae52c08609f9dbda4ddc4b1. Private downstream only.
[Contract](AROS-VIEWS.md).

## Mapped-file identity

Patch0016 is original LGPL-2.1-or-later backend/test work by John Knipper.
Status distinctions and system-view semantics are inspected in pinned
ntdll/unix/virtual.c NtAreMappedFilesTheSame. Native integration uses existing
DOS DupLockFromFH/SameLock/UnLock APIs; no third-party implementation is copied
into MIT/APL code. Sixteen-patch replay matches source
5ecbf3db4acce8b8bdc37a8513ed1dd24de3c95a and tree
9e2de75d15b80ca643087fc32b21310b429fdc0f. Private downstream only.
[Contract](AROS-VIEWS.md#mapped-file-identity).

## Pinned NLS data mapping

Patch0017 is original LGPL-2.1-or-later transport/view/ledger/test work by John
Knipper. NLS call behavior and filenames are inspected in pinned ntdll/unix/env.c
and the consumer in ntdll/locale.c. Integration reads original files from the
pinned nls directory, without copying Wine code into MIT/APL. Wine LICENSE and
COPYING.LIB remain authoritative; tools/make_unicode records Unicode/CLDR data
sources. Data is not relicensed or committed as MIT blobs. Seventeen-patch replay
matches sourcef04ad34e91f94edbd54d8eaa2ca646c48461ffe1 and tree
ad035c3ffed1b5f1758ba29364bf8c940b6f6b52. [Contract](AROS-NLS.md).

## ARM64 context restoration

Patch0018 is original LGPL-2.1-or-later transport/admission/test work by John
Knipper. Register selection and alert semantics are inspected in pinned
ntdll/unix/signal_arm64.c NtSetContextThread/signal_set_full_context and
ntdll/unix/server.c NtContinueEx. No Wine implementation enters MIT/APL files.
Generic kernel context restoration has its own OS-owned record, independent
of Windows CONTEXT. Eighteen-patch replay matches source
8fe6a9b9947f4a7e1bcfeb728fc9cb95bd332619 and tree
1ff6f0ea95a63b5199e6ff8fec26f11c2ad09196. HOST admission/layout checks and AROS
object compilation pass. Coherent QEMU checks the generic restore boundary,
actual Wine FULL restore and the unmodified console path through NtCreateFile.
Full Windows file/thread/stdout/shutdown acceptance remains incomplete.
[Contract](AROS-CONTEXT.md).

## File creation transport and provider contract

Patch0019 is original LGPL-2.1-or-later backend, assembly and test work by
John Knipper. Layout/constants come from pinned Windows headers; the request
shape and stack padding were captured from the real console NtCreateFile call.
No Wine implementation is copied into the MIT integration. Nineteen-patch replay
matches source c6092c0022d2422a9e148af3679ada1b9f4d39a3 and tree
622dc32b381d25a7ce55c9299396f0cb0bfc1dcc. HOST contract/regression tests pass; AROS object and transport
compilation are distinct from execution. No native creation provider is supplied.
[Contract](AROS-FILES.md#synchronous-create-contract).

## Synchronous file data

Patch0020 is original LGPL-2.1-or-later transport, file state and tests by John
Knipper. Scalar ABI and information classes are taken from pinned Wine headers;
consumer call shapes are inspected in kernelbase/file.c. No Wine code enters
MIT/APL implementations. Twenty-patch replay matches source
ec232976c273405443515361100fa2c8143c97db and tree
6c07bbccfb112709fabc2bb7ca310178cb59cb80. Six HOST suites and AROS backend/ARM64 transport compilation pass.
Native creation and full roundtrip qualification are pending the coherent SDK.
[Contract](AROS-FILES.md#synchronous-file-data-and-position).

## Retained event objects

Patch0021 is original LGPL-2.1-or-later object/state/test work by John Knipper.
Event types and access constants are checked against pinned Wine headers.
No Wine implementation is copied into MIT/APL code. Twenty-one-patch replay
matches source c04938a621504894225c89864f6c180a9a09ba71 and tree
6c37cee53f788f79a285fdfe39bb3b89913126be. Sanitized HOST object tests and AROS compilation pass; no event
syscall transport or scheduler/wait behavior is claimed.
[Contract](AROS-EVENTS.md).

## Unnamed event transport

Patch0022 is original LGPL-2.1-or-later request/reply, assembly and test work by
John Knipper. The unnamed OPENIF shape is inspected in pinned kernelbase/sync.c;
constant and scalar widths are checked against pinned headers. Twenty-two-patch
replay matches source a13bf1491dcdbcdc74f8bf509cbbd6938ec6c7dd and tree
cb54d2a68920887b918258669f4429711c616c69. HOST event object/transport tests, ARM64/AROS compilation and
native controller linkage pass. Native event/thread execution remains unqualified.
[Contract](AROS-EVENTS.md#unnamed-event-transport).

## Retained thread identities

Patch0023 is original LGPL-2.1-or-later metadata/lifetime and test work by John
Knipper. Native execution ownership is separate from public handles and retained
wait references. Pinned Wine headers provide ABI constants/layout facts only.
Twenty-three-patch replay matches source c75f41b2f88d579fc869e25a67a5be9990206e03
and tree c5ecb5cc588698c967edf08fe2b7302a17d11ae2. HOST sanitizer, Windows
layout and AROS object compilation checks pass. No NT thread transport or
native Windows thread execution is claimed. [Contract](AROS-THREADS.md).

## Suspended thread creation transport

Patch0024 is original LGPL-2.1-or-later AROS request/reply, ARM64 marshalling and
test work by John Knipper. Pinned NtCreateThreadEx syscall0x85 and resume0x52
are verified from the actual built DLL; field widths and attribute layouts
are checked against pinned headers. Twenty-four-patch replay matches source
63f45f4f57f329dce2997d61a8a880f130befc23 and tree
72bb455d7c5299282972b3521e82c59c7bdeb4da. Five HOST suites, Windows
layout and AROS object/assembly compilation pass. An independent native capture
reaches the first Windows worker and its event wait through real Wine startup;
waits/termination/full process acceptance remain incomplete.

## Retained object waits

Patch0025 is original LGPL-2.1-or-later wait coordination/transport and tests by
John Knipper. Pinned Wine headers verify HANDLE, BOOLEAN, timeout and wait-type
layout; kernel API30 provides generation waits and monotonic microseconds.
Twenty-five-patch replay matches source 4ec7bb5e1a8c66be049862d3cdfe5d1c4183fb0b
and tree 9cef5763434c6afbb1f32cea3d8cc47589a637ca. Four HOST suites and
Windows/AROS compilation pass. Native exploration observes successful event
wait and worker return0, stopping at its real exit query. The initial duplicate
NTSTATUS-header inclusion failed compile checks before any guest launch; the
fixture now uses the constants already supplied by winnt.h.
[Contract](AROS-WAITS.md).

## Last-thread query

Patch0026 is original LGPL-2.1-or-later transport and tests by John Knipper.
Pinned Wine ntdll/unix/thread.c and server/thread.c establish query size,
query-limited access and owning-process count semantics; no source is copied
into MIT integration. Six sanitized HOST suites and Windows/AROS compilation
pass. Native debugger evidence observes success/false and arrival at NtTerminateThread;
actual termination and full process acceptance remain unqualified. Replay of
26 patches matches tree9414ad20066f46c11dc1e15b3a9078035b0f7eb1.

## Native self-thread exit

Patch0027 is original LGPL-2.1-or-later admission/ARM64 transport and tests by
John Knipper. Native EXIT is the qualified generic API operation. Seven sanitized
HOST suites and Windows/AROS compilation pass. Twenty-seven-patch replay matches
tree8d36f8a9012807536a33a021f5f34c809462ec99. Independent QEMU debugger evidence
observes successful Windows WaitAll and worker values100/101 after both self
termination requests. Windows exit-code queries/stdout/process cleanup remain
unqualified; this is not full console acceptance.

## Basic thread query

Patch0028 is original LGPL-2.1-or-later response encoding, scheduling metadata
and tests by John Knipper. Pinned Wine headers check the48-byte layout and its
fields; pinned ntdll defines partial/null-buffer behavior. Eight sanitized HOST
suites and Windows/AROS compilation pass. Twenty-eight-patch replay matches
7cc35a192f2e6bdfc69d28d4b7c82bb0d1bde573. Runtime evidence is recorded in
wincompat-aros; compilation and replay do not establish full console acceptance.

## Inherited output stream

Patch0029 is original LGPL-2.1-or-later stream ownership/dispatch and tests by
John Knipper. Three sanitized output suites and two file-I/O regression suites,
Windows/AROS compilation and29-patch replay pass, tree
38918df061ce5038b900bcb5563078a05a48894f. Native evidence observes a real output
binding and successful68-byte NT write, then process-shutdown entry. Independent
reread and full process cleanup remain unqualified.

## Sole-process shutdown

Patch0030 is original LGPL-2.1-or-later shutdown state/ARM64 transport and tests
by John Knipper. Pinned Wine RtlExitUserProcess supplies the two-phase call order;
real LdrShutdownProcess remains in the PE DLL. Three sanitized HOST suites,
Windows/AROS compilation and30-patch replay pass, tree
3d6cff3427168cc61621e394bb0f6040b4ae74bc. Forced termination with live peers is
explicitly unsupported. The no-debugger coherent W-CON runtime qualifies native
process completion, independent stdout reread and zero domain resources; see
wincompat-aros/docs/console/runtime-evidence.json.

## Realtime clock

Patch0031 is original LGPL-2.1-or-later transport, conversion and tests by
John Knipper. It consumes a native UTC snapshot and preserves Wine's Windows
100ns epoch contract without copying third-party implementation code. Two
sanitized HOST suites pass;31-patch replay matches tree
45f49812bc42cdcf7ccd52af9e9f622bfeb0d2b6. Native call evidence and console
regression are recorded separately by wincompat-aros.

## Isolated Win32u guest profile

Patch0032 is original LGPL-2.1-or-later adaptation by John Knipper of the pinned
Wine11.0 headers and a private NT-backed lock adapter. No generic POSIX provider
is imported or duplicated. The explicit opt-in leaves the ordinary Wine host
and PE profiles unchanged. Nine genuine ARM64 COFF objects build, including
Windows SEH metadata; no GUI DLL link/runtime claim follows. The32-patch replay
matches tree3e41adc7379c08fcc727696d38fca5ae194b21cf. Private downstream only;
not submitted upstream. [Contract and reproduction](AROS-GUEST-WIN32U.md).

## Guest ARM64 callbacks

Patch0033 is original LGPL-2.1-or-later ARM64 code by John Knipper, implementing
Wine's callback ABI from pinned include/ntuser.h, ntdll/signal_arm64.c and
ntdll/unix/signal_arm64.c. The original Wine dispatcher remains in ntdll; no
Unix implementation body is copied into MIT/APL code. Nine guest objects rebuild
with a direct helper reference. The33-patch replay matches tree
 af5da2717402499d43c2e23c62e63d80292bbdb4. Native qualification belongs to
wincompat-aros/docs/desktop/callback-evidence.json. Private downstream only,
not submitted upstream. [Contract](AROS-CALLBACKS.md).

## Wine server wire codec

Patch0034 is original LGPL-2.1-or-later code by John Knipper against the pinned
Wine server request/reply layout. It serializes copied protocol bytes without
copying a Unix transport implementation. Four ASan/UBSan HOST suites pass;
real Wine layout wrappers and codec compile as ARM64 COFF. The34-patch replay
matches tree4d01b2bebaa2db259c1079a8ee6dda4badc3c609. It is not wired to the
native transport and has no runtime GUI claim. Private downstream only;
not submitted upstream. [Contract and test tool](AROS-SERVER.md).

## Fragmented server channels

Patch0035 is original LGPL-2.1-or-later code by John Knipper, using the existing
restricted copied-request ABI for a private Wine service. The state machine owns
native buffers by trusted channel and monotonic token; it does not copy another
server implementation. Three sanitized HOST suites pass. All35 patches replay
to tree0d560815f9c8aa86f07fecee2916466534bd4bd8. Native integration and runtime
scope are recorded by wincompat-aros. No successful Wine server operation is
claimed; the provider is deliberately absent. Private downstream, not submitted.

## Guest Wine server client

Patch0036 is original LGPL-2.1-or-later client exchange and guest allocation code
by John Knipper, bound to Wine's pinned public internal request structures.
Three HOST sanitizer suites cover the real client/channel combination and
failure injection; nine Win32u objects rebuild with direct AROS client references.
The36-patch replay matches tree62c4fde602441d17b4d65ce67ddbe24c1ad7d480.
Windows/native evidence and scope are maintained by wincompat-aros. No real
server operation provider is included. Private downstream only; not submitted.

## Global atom server operations

Patch0037 is original LGPL-2.1-or-later provider code by John Knipper based on
Wine11.0 server/atom.c semantics, server/unicode.c NLS format and generated
server protocol layouts. Standard initial atom names/order originate in Wine;
no derived implementation is copied into MIT/APL files. Pinned l_intl.nls stays
an external source input. Three sanitized HOST suites and the PE layout gate
pass. The37-patch replay matches tree84dcd19e4531d91898a483f2bfc26acbb1cf5893.
Native operation evidence lives in wincompat-aros. User atoms and shared
multi-process sessions are outside this provider. Private downstream only.

## Separate user atom namespace

Patch0038 extends the original LGPL-2.1-or-later provider by John Knipper with
Wine's distinct user namespace and28 initial names from server/atom.c. The shared
case map is owned once; entry arrays and lifetimes remain separate. Four HOST
sanitizer suites and PE protocol layout checks cover both namespaces. Native
runtime evidence is in wincompat-aros/docs/desktop/user-atoms-evidence.json.
No class/window lifetime or shared multi-process session claim. Private downstream.
The38-patch replay matches tree08520270c41ebd279112f9fd777edfb663a35dbf.


## Named shared data sections

Patch0039 extends the original LGPL-2.1-or-later section and namespace backends
by John Knipper. Each handle owns its grant/reference; named shared objects hold
an opaque native backing lease. BasicInformation and data/image distinction
follow pinned Wine11.0 virtual.c, with initial session geometry from mapping.c
and protocol types. No Wine-derived implementation is moved into MIT/APL files.
Three sanitized HOST suites, PE layout checks and AROS object compilation pass.
Native Windows open/query and console evidence lives in wincompat-aros.
The39-patch replay matches tree1a1f749d964fbfd7cc146361eefe9d067526c0a3.
Shared view mapping/class initialization remain separate. Private downstream only.

## Retained read-only shared views

Patch0040 is original John Knipper Wine backend work, LGPL-2.1-or-later,
against the pinned Wine11.0 source and patch0039. It adds direct native shared
view publication, range/rights admission and retained leases, with an ARM64
transport success path that never copies into read-only pages. Native mapping
implementation belongs to wincompat-aros; no core or Apple code is imported.
HOST sanitizers, AROS object compilation, complete40-patch replay and runtime
receipts are recorded in wincompat-aros/docs/desktop/shared-view-evidence.json.
Private PomAROS downstream; not submitted upstream.

## Shared class objects

Patch0041 is original John Knipper Wine backend work under LGPL-2.1-or-later.
The ABI and ownership references are pinned server/class.c, server/mapping.c,
server/file.h, dlls/win32u/winstation.c and include/wine/server_protocol.h.
It adds class metadata, user-atom ownership helpers and native shared publication;
no Unix server process or Apple source is copied into the MIT integration/core.
Private downstream, not submitted upstream. [Contract](AROS-CLASSES.md);
HOST/AROS/replay/runtime evidence lives in wincompat-aros.

## Direct Win32u implementation entry

Patch0042 adds the original AROS PE entry with the unsupported-call exception
path derived from pinned Wine syscall.c (Alexandre Julliard2021), preserving
LGPL-2.1-or-later and attribution. Vulkan wrapper type visibility follows the
existing guest GDI/OpenGL profile; no Apple graphics sources are included.
The WIDL-generated D3D headers stay in ignored build output with source/tool
identities. All42 patches replay; compilation/link inventory is explicitly
partial, with no DLL/runtime claim. Private downstream, not submitted upstream.

## PE-side Win32u providers

Patch0043 is original John Knipper Wine backend adaptation under LGPL-2.1-or-later
in the existing Wine sources. Font paths reuse Wine's Windows font directory;
UTF-8 behavior follows pinned ntdll/unix/env.c and calls actual RtlUnicodeToUTF8N.
The private pthread-shaped reader/writer adapter calls genuine NT SRW routines.
Optional-library guards preserve explicit absence; unsupported Unix descriptor
transfer refuses before any server request. No host loader success or native
handle transfer is fabricated. No generic POSIX or Apple sources are imported.
All43 patches replay. The full PE link and separate real Wine service tests are
recorded in wincompat-aros; clean DLL unload is pending real TLS clearing.
Private downstream, not submitted upstream.

## Process-wide dynamic TLS

Patch0044 is original John Knipper Wine backend work under LGPL-2.1-or-later.
Its ABI references are pinned kernelbase/thread.c TlsFree, ntdll/unix/thread.c
NtSetInformationThread, ntdll/unix/virtual.c virtual_clear_tls_index, loader.c
LdrShutdownThread and Wine TEB/PEB definitions. It adds registry snapshots,
channel-bound grants, real counted peer suspension and an acknowledged guest
write protocol under the real loader lock. SIMD/FP and scalar ABI handling are
explicit. No Unix signal/memory implementation is copied into the core or MIT
integration. Native integration owns mapping/retirement deferral. All44 patches
replay, and HOST/AROS/Wine evidence is recorded by wincompat-aros. Private
downstream, not submitted upstream. [Contract](AROS-TLS.md).

## Basic system information

Patch0045 is original John Knipper LGPL-2.1-or-later backend code against the
locked Wine11.0 base. Layout and logical page conventions reference
include/winternl.h and dlls/ntdll/unix/virtual.c. The native provider uses existing
AROS Exec memory and task-affinity services; no host OS provider is copied.
Private PomAROS change, not submitted upstream. HOST, PE-layout, native object,
full patch replay and AROS/QEMU evidence live in wincompat-aros
 docs/desktop/system-basic-evidence.json.

## Extended registry opens

Patch0046 is original John Knipper LGPL-2.1-or-later backend code. Semantics
reference locked Wine11.0 dlls/ntdll/unix/registry.c (NtOpenKeyEx) and the
existing provisioned AROS registry profile. No Windows registry database or
security descriptor implementation is imported. Private PomAROS change, not
submitted upstream. Evidence: wincompat-aros/docs/desktop/open-key-ex-evidence.json.

## Native key creation

Patch0047 is original John Knipper LGPL-2.1-or-later backend code against the
locked Wine11.0 base. Semantic references are win32u/font.c reg_create_key,
ntdll/unix/registry.c NtCreateKey and server/registry.c create_key_object.
It extends the existing process-owned native profile; no registry hive or
Windows security database is imported. Private PomAROS change, not submitted
upstream. Evidence: wincompat-aros/docs/desktop/create-key-evidence.json.

## Typed registry values and copied snapshots

Patch0048 is original John Knipper LGPL-2.1-or-later backend code against the
locked Wine11.0 base. Layout and short-buffer semantics reference winternl.h
and ntdll/unix/registry.c NtQueryValueKey/NtSetValueKey. The transport uses the
existing admitted native channel, copied buffers and process-owned profile.
No guest pointer is dereferenced by native registry code. Private PomAROS
change, not submitted upstream. Evidence: wincompat-aros/docs/desktop/registry-values-evidence.json.

## Window-station lifecycle

Patch0049 is original John Knipper LGPL-2.1-or-later native backend code.
Semantic references are pinned Wine11.0 server/winstation.c, server/handle.c,
win32u/winstation.c and include/wine/server_protocol.h. It shares the existing
native handle/namespace infrastructure and pinned NLS map; no OS kernel or
Windows desktop implementation is imported. Private PomAROS change, not
submitted upstream. [Contract and limits](AROS-WINSTATION.md); integration
receipts in wincompat-aros/docs/desktop/winstation-evidence.json.

## Session-wide shared-object owner

Patch0050 is original John Knipper LGPL-2.1-or-later backend code, extracting
the existing private class publication logic into one session-wide allocator.
Layout references are pinned Wine11.0 server_protocol.h and server/mapping.c.
The native write callback retains the qualified API31 contract; no OS code is
copied. Private PomAROS change, not submitted upstream. [Contract](AROS-SHARED-OBJECTS.md);
evidence: wincompat-aros/docs/desktop/shared-objects-evidence.json.

## Desktop ownership and guarded shared invalidation

Patch0051 is original John Knipper LGPL-2.1-or-later backend code against pinned
Wine11.0. Semantic references are server/winstation.c, server/handle.c and
win32u/winstation.c; layout/status references are server_protocol.h and ntstatus.h.
The implementation shares the existing object table, real thread registry, NLS
map and native shared-session store. No OS graphics driver or window framework
is imported. Private PomAROS change, not submitted upstream.
[Contract](AROS-DESKTOP.md); receipts: wincompat-aros/docs/desktop/desktop-evidence.json.


## Native USER handle table

Patch0052 is John Knipper's LGPL-2.1-or-later Wine backend. ABI and alias
semantics reference pinned include/ntuser.h, include/wine/server_protocol.h and
server/user.c at the locked upstream base. It publishes copied fields through
our existing backing writer and retains native ownership separately. Exhausted
generations retire instead of wrapping. No external patch imported; no upstream
submission. HOST sanitizer/layout checks and AROS object compilation are
separate from future guest/window qualification; see AROS-USER-HANDLES.md.


## Class metadata retained by windows

Patch0053 is John Knipper's LGPL-2.1-or-later backend extension against the locked
Wine base. It follows server/class.c grab_class/release_class/destroy_class and
its versioned-atom/instance rules, retaining native references and copied real
shared locators. No external patch imported; no upstream submission. HOST tests
and pinned Windows status/layout assertions cover the ownership boundary;
window creation requires separate integration.


## Detached desktop and Message roots

Patch0054 is John Knipper's LGPL-2.1-or-later backend extension against the locked
base. Reference contracts are server/window.c:get_desktop_window/create_window/
detach_window_thread, server/winstation.c:desktop_destroy and pinned
window_shm_t/USER/request layouts. It allocates native owners, genuine shared
slots and USER handles; detachment releases temporary class references as in
Wine. No external patch imported and no upstream submission. HOST, PE/layout,
AROS compilation, patch replay and actual guest ownership evidence are reported
separately from drawing, queues and input.


## Thread queue, input and typed waits

Patch0055 is John Knipper's LGPL-2.1-or-later native backend extension against
the locked Wine base. Reference contracts: server/queue.c queue/input creation,
get_msg_queue(_handle), get_thread_input, mask/status handlers; the pinned
shared layouts and win32u/winstation.c readers. It uses real internal event
objects and extends the existing waiter through a typed acquisition hook.
No external patch imported; no upstream submission. HOST synchronization and
fault tests, PE layouts, AROS compilation, full series replay and real Windows
QEMU diagnostics have distinct evidence; no Windows message producer is claimed.


## Native window property containers

Patch0056 is John Knipper's LGPL-2.1-or-later backend extension against the locked
base, following server/window.c set_property/remove_property and handlers166..169,
plus pinned property_data/request layouts. It reuses the native global atom
namespace with explicit references, separate from user/class atoms. No external
patch imported; no upstream submission. HOST/layout/AROS compilation, full patch
replay, Windows QEMU semantics and actual GUI boundary observations have distinct
receipts. No display GUID, driver or presentation success is fabricated.


## Copied NT atom information

Patch0057 is John Knipper's LGPL-2.1-or-later native backend and ARM64 dispatcher
extension against the locked Wine base. Source contracts: ntdll/unix/sync.c
NtQueryInformationAtom/integral_atom_name, server/atom.c get_atom_information,
pinned ATOM_BASIC_INFORMATION and syscall0xbf. Immutable native snapshots and
the copied guest continuation loop retain explicit channel/token ownership.
No external patch imported and no upstream submission. HOST, Windows layouts,
AROS compilation, complete series replay, Windows QEMU and exploratory GUI
observations have distinct evidence; display/presentation is not claimed.


## Native mutant ownership and typed wait commit

Patch0058 is John Knipper's LGPL-2.1-or-later Wine backend and ARM64 bridge.
Reference contracts are pinned ntdll/unix/sync.c mutant APIs, server/mutex.c
owner/sync lifetime, MUTANT_BASIC_INFORMATION and NTSTATUS layouts. Native
probe/commit capabilities extend the existing waiter without event aliases for
mutex ownership. Names use the established copied protocol and real directory
metadata. No external patch imported and no upstream submission. HOST,
PE/layout/AROS compilation, full replay, real Windows workers and GUI boundary
inspection are recorded separately from presentation/editor qualification.


## Native key metadata and modification timestamps

Patch0059 is John Knipper's LGPL-2.1-or-later backend/ARM64 bridge. Contracts
were inspected in pinned ntdll/unix/registry.c enumerate_key, server/registry.c
enum_key/touch_key and ntdll/tests/reg.c. No external patch imported; no upstream
submission. Metadata derives from owned records and a native clock provider;
clock conversion is shared with the qualified realtime API. HOST, layout,
AROS compilation, full replay and real Windows/QEMU evidence are distinct.


## Native value enumeration

Patch0060 is John Knipper's LGPL-2.1-or-later Wine backend and ARM64 bridge.
Pinned contracts were inspected in ntdll/unix/registry.c NtEnumerateValueKey/
copy_key_value_info and server/registry.c enum_value/enum_key_value. Returned-
prefix lengths, unaligned full data offset and short-buffer OVERFLOW follow
those sources. No external patch imported and no upstream submission.


## Native Wine UUID entropy

Patch0061 is John Knipper's LGPL-2.1-or-later backend extension. Pinned contracts
are ntdll/unix/system.c SystemInterruptInformation and win32u/sysparams.c
uuid_create, plus the pinned Windows24-byte structure. Entropy is supplied by
the existing AROS POSIX provider; no external random implementation imported,
no kernel/Apple code changed, no upstream submission. HOST injection is distinct
from native provider execution and from entropy-quality assessment.


## Native LUID provider bridge

Patch0062 is John Knipper's LGPL-2.1-or-later Wine backend and ARM64 bridge.
Pinned source contracts are ntdll/unix/security.c NtAllocateLocallyUniqueId,
server/token.c allocate_locally_unique_id and the Windows8-byte LUID layout.
Native allocation delegates to the common core's utility API; no external
implementation imported and no upstream submission. Bridge HOST tests and
native/Windows qualification are separate evidence classes.


## Owned registry symbolic links

Patch0063 is John Knipper's LGPL-2.1-or-later backend and ARM64 reply extension.
Contracts were inspected in pinned server/registry.c key_lookup_name/create_key/
set_value, server/object.c lookup_named_object, ntdll/unix/registry.c NtOpenKeyEx,
and ntdll/tests/reg.c symbolic-link cases. No external patch imported and no
upstream submission. Targets and handles remain owned native records; no dummy
adapter keys or GUIDs are supplied by the compatibility backend.


## Registry value deletion

Patch0064 is John Knipper's LGPL-2.1-or-later native backend/ARM64 bridge.
Pinned contracts are ntdll/unix/registry.c NtDeleteValueKey and server/registry.c
delete_key_value/delete_value. It uses owned counted names, genuine value
accounting and the native timestamp provider; no external patch imported and
no upstream submission. HOST snapshot interleaving and actual Windows deletion
have separate evidence.


## Station-owned monitor topology

Patch0065 is John Knipper's LGPL-2.1-or-later backend extension. Contracts were
inspected in pinned server/winstation.c set_winstation_monitors and station/
desktop constructors, win32u/sysparams.c producer, monitor_info and desktop_shm_t
layouts. Storage and serials are owned native state with failure-aware shared
publication. No external patch imported and no upstream submission. Wine's
monitor data is distinct from native hardware discovery/presentation.


## Client-owned USER identities

Patches0066/0067 are John Knipper's LGPL-2.1-or-later backend extensions.
Contracts inspected in pinned server/user.c allocation/free/process cleanup,
include/ntuser.h object types and wine/server_protocol.h layouts. Client entries
share the existing allocator and owned token lifetime; no upstream code or
external patch copied and no upstream submission. Generic window/hook allocation
is refused to preserve native typed owner integrity.


## Ordinary window lifecycle

Patch0068 is John Knipper's LGPL-2.1-or-later backend extension. Contracts
inspected in pinned server/window.c create_window/destroy_window/free-window
ownership, class lifetime and DPI handling, plus server_protocol.h wire layouts.
Native records extend the existing root owner representation and share the
actual USER/class/desktop/queue providers. No external patch copied and no
upstream submission. Presentation and cross-thread input attachment are separate.


## Window metadata operations

Patch0069 is John Knipper's LGPL-2.1-or-later backend extension. Contracts
inspected in pinned server/window.c get/init/set_window_info and extended-style
helpers, plus protocol and Win32 index/error definitions. Native scalar/extra-byte
storage extends the owned window records; no external patch imported and no
upstream submission. Painting and activation are distinct subsequent providers.


## Native window rectangle queries

Patch0070 is John Knipper's LGPL-2.1-or-later backend extension. Coordinate,
monitor-DPI and mirroring contracts inspected in pinned server/window.c
get_window_rectangles/client_to_screen_rect/get_window_dpi and server/user.h.
Native storage and checked signed64 arithmetic are original backend code;
signed rounding/overflow refusal intentionally avoid wrapped coordinates.
No external patch imported and no upstream submission. Server155 placement and
nonzero Wine-driven geometry are separate from initial query qualification.


## Region algebra foundation

Patch0071 is John Knipper's original LGPL-2.1-or-later native backend code.
Canonical band and empty-wire contracts were inspected in pinned server/region.c;
the implementation uses an independent y-boundary/interval sweep, without copying
the upstream X11-derived implementation or importing an external patch. Independent
cell-coverage and allocator-failure tests are separate from AROS execution.
No upstream submission. Shared rectangle declaration is reused by desktop code.


## Linked window clipping and region queries

Patch0072 is John Knipper's LGPL-2.1-or-later native backend extension. Contracts
inspected in pinned server/window.c link_window/get_visible_region/clip_children,
get_window_region, get_surface_region and region serialization. The independent
region algebra owns custom shapes and temporary clipping results. No external
patch copied or upstream submission. Compiled protocol assertions correct the
previous interpretation of opcode161: custom/surface region; visible region is160.
Custom pixel-format composition is explicitly unsupported, not approximated.


## Window placement and owned pending paint

Patch0073 is John Knipper's LGPL-2.1-or-later native backend extension. Contracts
inspected in pinned server/window.c set_window_pos, update-region lifetime and
paint count helpers, and server/queue.c queue bits/paint counts. Native placement
uses staged rollback and conservative desktop invalidation rather than copying
Wine's minimal exposure implementation. It may repaint extra valid pixels;
software profile, pending ownership and future message delivery stay explicit.
No external patch imported and no upstream submission.


## Hierarchy and point-hit enumeration

Patch0074 is John Knipper's LGPL-2.1-or-later native backend extension. Contracts
inspected in pinned server/window.c handlers150–154, list/class filtering,
all_windows_from_point and recursive point helpers, plus protocol layouts.
Traversal uses independent iterative native walks and checked DPI arithmetic;
no external patch copied or upstream submission. Root/class atoms are cached
from the real retained class view; no invented window handles or hit candidates.


## Owned Unicode window text

Patch0075 is John Knipper's LGPL-2.1-or-later native backend extension.
Contracts inspected in pinned server/window.c get_window_text/set_window_text
and protocol157/158. Native ownership retains exact UTF16 bytes, including NUL
and surrogate pairs, floors odd input lengths, returns byte prefixes with full
unit counts and frees storage during window/root teardown. Replacement stages
allocation before release; a4MiB per-manager quota bounds aggregate storage.
No external patch imported or upstream submission. This stores titles; glyph
rendering and native presentation are separate.


## Reparent and orphan lifetime

Patch0076 is John Knipper's LGPL-2.1-or-later native backend extension, based on
contracts inspected in pinned server/window.c set_parent_window, set_parent and
is_orphan_window and protocol149. Independent native ownership rejects cycles
and inherited orphan admission; NULL detaches without dropping parent lifetime.
Cross-thread attach_thread_input remains explicitly unsupported. No external
patch copied and no upstream submission.


## Input cursor state

Patch0077 is John Knipper's LGPL-2.1-or-later native backend extension. Contracts
inspected in pinned server/queue.c set_cursor, update_desktop_cursor_handle and
shared desktop/input protocol layouts. Independent native payload ownership
supports query/handle/display-count only; position/clip message production and
native images stay explicit pending work. HOST failure injection with LLDB
identified an existing poisoned-session cleanup retry loop; teardown continues
releasing ownership while retaining failure. No external patch imported or
upstream submission.


## Static guest FreeType

Patch0078 is John Knipper's LGPL-2.1-or-later Wine-specific static FreeType
binding and NT file-map adaptation. Existing Wine FreeType parsing/raster logic
is retained; the separate unmodified FreeType2.14.3 source uses FTL with notices
and attribution recorded by wincompat-aros. No third-party implementation copied
into our MIT tools. The recipe builds actual COFF-ARM64 code and the Win32u linker
records its archive identity. GUI startup reaches real font loading after backend
initialization; read-share3/raw sections and metric/glyph acceptance are pending.
No external patch imported or upstream submission.


## Readonly file data snapshots

Patch0079 is John Knipper's LGPL-2.1-or-later extension to the native NT file,
section and view services. Windows NT section/protection contracts and the
actual FreeType guest file-open request motivate the profile. Native ownership
retains immutable whole-file bytes and publishes them as readonly MEM_MAPPED
views, independently of image validation. Whole-file snapshots are explicitly
distinct from coherent writer-visible mappings. No external patch imported or
upstream submission. Original controller data-view code remains in wincompat-aros.


## Font directory read admission

Patch0080 is John Knipper's LGPL-2.1-or-later native read-directory profile
extension for the actual Wine font-loader request. It retains native filesystem
lookup/access/type checks and does not implement directory enumeration. The
original MIT memory-font probe/controller cleanup/bitmap extractor live in
wincompat-aros; no font binary or third-party implementation copied here.
No upstream submission.


## Native redraw ownership

Patch0081 is John Knipper's LGPL-2.1-or-later native desktop/queue adaptation
of pinned Wine server/window.c redraw semantics. It uses the existing native
canonical region algebra, bounded staged traversal and owned queue publication.
Wine request layouts and flag values are checked against pinned headers. No
external patch imported; no upstream submission. Independent Windows fixture
and controller routing live in wincompat-aros under their existing MIT notices.


## AROS native window driver

Patch0082 is John Knipper's LGPL-2.1-or-later Wine user-driver adaptation.
It uses Wine's driver callback ABI and the existing original copied transport;
no external implementation imported. The independent native Intuition provider,
controller routing and Windows bridge fixture live in wincompat-aros under MIT.
No AROS generic source or Apple platform change; no upstream submission.


## Owned posted messages

Patch0083 is John Knipper's LGPL-2.1-or-later native queue/desktop adaptation
of pinned Wine server/queue.c posted-message semantics. It retains typed thread
ownership, copied data, filters, quit/hotkey rules and window/thread retirement
through the original native region/USER/shared owners. Header assertions bind
all opcodes and layouts. No external patch imported or upstream submission.
Independent Windows fixture/controller changes live in wincompat-aros under MIT.


## Layered window attributes

Patch0084 is John Knipper's LGPL-2.1-or-later native desktop adaptation of
pinned Wine server/window.c layered-attribute semantics. It retains the existing
ordered redraw engine, adds owned scalar metadata and suppresses placement
repaint before attribute initialization. Separating the redraw transaction from
its request wrapper also balances the wrapper's current-desktop lease. No
external patch imported or upstream submission; original controller/Windows
fixture changes remain MIT in wincompat-aros.


## Update regions and generated paint messages

Patch0085 is John Knipper's LGPL-2.1-or-later native adaptation of pinned Wine
server/window.c update selection/validation and server/queue.c WM_PAINT
construction. Bounded iterative walks replace recursive traversal; original
owned region algebra and staged mutation preserve native lifetime/failure
contracts. Layout/flag assertions bind the wire ABI. No external patch imported
or upstream submission; independent Windows fixture/controller routing remain
MIT in wincompat-aros.

## Windows shared user data

Patch0086 is John Knipper's LGPL-2.1-or-later Wine-specific shared-data provider and HOST/layout tests, bound to pinned Wine KUSER_SHARED_DATA definitions and default Windows10 profile. No external patch imported or upstream submission. Independent Native mapping/clock integration and Windows fixture remain MIT in wincompat-aros.

## Thread-input caret state

Patch0087 is John Knipper's LGPL-2.1-or-later native adaptation of pinned Wine
server/queue.c caret-window/info ownership and state transitions. Bounds-checked
arithmetic and shared-publication fail-stop follow native provider contracts.
No external patch imported or upstream submission; independent Windows fixture
and Native routing remain MIT in wincompat-aros.

## Native performance counter

Patch0088 is John Knipper's LGPL-2.1-or-later extension to the Wine NT transport
and native realtime module. The counter's100ns units/fixed10MHz frequency match
pinned Wine dlls/ntdll/unix/sync.c semantics; the architectural source is supplied by the
original MIT integration. No external patch imported or upstream submission.

## Software window surfaces

Patch0089 adds John Knipper's LGPL-2.1-or-later Wine driver callbacks for color
DIB creation, copied dirty pixel uploads, clip ownership and token destruction,
using pinned Wine window_surface lifetime contracts. No external patch imported
or upstream submission. Native copied storage and public-buffer presentation are
independent MIT code in wincompat-aros; static FreeType provenance is unchanged.

## Input focus and activation

Patch0090 is John Knipper's LGPL-2.1-or-later native adaptation of pinned Wine
server/queue.c focus/active input ownership and server/window.c last-active popup
history. Host tests retain shared-publication failure and typed window lifetime
contracts. No external patch imported or upstream submission. Independent
Windows fixture/Native routing are MIT in wincompat-aros.

## Native driver event readiness

Patch0091 is John Knipper's LGPL-2.1-or-later native adaptation of pinned Wine
queue internal driver bits, retained level signaling and event-source rearming.
The HOST fixture binds private QS_DRIVER definitions to server/queue.c and
win32u/message.c and checks mask/status/paint separation. No external patch or
upstream submission. Original event FIFO, Intuition ports, Windows probe and
QMP test supervisor remain MIT in wincompat-aros.

## Desktop foreground input (patch92)

Original Wine-specific backend by John Knipper, LGPL-2.1-or-later, against the
locked Wine11.0 base. The semantic references are server/queue.c192/188,
server/window.c make_window_foreground and dlls/win32u/input.c activation. The
provider selects one input per retained desktop using its foreground shared flag;
queue retirement and desktop migration cannot leave a separately retained stale
selector pointer. It preserves previous-active and caller-relative notification
flags. Ordinary live windows only; threadless roots and pure children fail with
ERROR_INVALID_WINDOW_HANDLE. The admitted service owns one Windows process;
cross-process foreground permission policy is outside this profile. HOST tests
include independent threads/desktops, migration/retirement and six publication
failures. Runtime evidence belongs to wincompat-aros; no upstream submission.

## Keyboard state ownership (patch93)

Wine-specific backend by John Knipper, LGPL-2.1-or-later, against the locked
Wine11.0 base. Pinned semantic references: server/queue.c sync_input_keystate,
get_key_state190, set_key_state191, create_thread_input and dlls/win32u/input.c
NtUserSetKeyboardState/GetAsyncKeyState. Separate copied desktop state and
per-input state preserve partial writes, per-byte desktop synchronization and
last-pressed-bit clearing. The backend preserves the shared keystate lock and
serial layouts; genuine hardware production/consumption is separate. HOST10
sanitizer groups, Windows layouts and AROS compilation qualify the mechanism;
actual Windows evidence is owned by wincompat-aros. No upstream submission.

## Legacy keyboard hardware (patch94)

Wine-specific backend by John Knipper, LGPL-2.1-or-later, against pinned Wine11.0.
Semantic references: server/queue.c queue_keyboard_message, queue_hardware_message,
find_hardware_message_window, get_hardware_message, release_hardware_message,
set/clear_queue_bits and keyboard state synchronization. Typed legacy keyboard
messages preserve source identity,48-byte hardware payload, filtered peek and
continuation, dynamic focus/active fallback and explicit124 acceptance. Per-input
key state stays locked until the last queued key is consumed or discarded; desktop state is
updated on production. Modifier/SYSKEY/Unicode/repeat-bit semantics are preserved.
Quota4096 and monotonic32-bit IDs bound ownership and prevent identity reuse;
exhausted identity space fails allocation. HOST11 sanitizer/layout/AROS checks
include21 compound publication failures and a wrong-node-removal negative control.
No hook/raw-input registration, server repeat timer, mouse/pointer or input-group
attachment claim. Native driver consumption and public message dispatch are
separate integration work. Runtime evidence belongs to wincompat-aros; upstream
has not been modified or submitted to.

## Native keyboard consumer (patch95)

Original Wine-specific backend by John Knipper, LGPL-2.1-or-later, against
pinned Wine11.0. The physical Amiga raw-position table maps to PC set1 scan
codes, preserving make/break and extended distinctions; Wine's own keyboard
tables produce characters. Win32u pProcessEvents drains the copied Native FIFO,
uses genuine foreground/hardware-message paths, and acknowledges only after
successful delivery. A per-thread guard prevents reentrant draining. Unsupported
events fail explicitly. HOST sanitizer/Windows syntax checks cover mapping;
full95-patch replay compares the entire Git tree. One physical A reaches EDIT
under AROS/QEMU after genuine imm32 delayed COM dependencies are staged.
No mouse, deactivation, full keyboard layout or clean GUI lifecycle claim.
Runtime evidence belongs to wincompat-aros. No upstream submission.

## Native desktop sentinel (patch96)

Wine-specific integration by John Knipper, LGPL-2.1-or-later. Independent guest
inspection observed get_win_ptr(EDIT) and get_win_ptr(main) returning valid local
WNDs, then get_win_ptr(desktop root) returning NULL. The native backend owns its
Desktop/Message roots without client WND allocation while retaining their creator
USER identity. Recognize a cached Desktop/Message handle with a live, matching
shared USER entry as Wine's WND_DESKTOP sentinel when its client pointer is NULL.
Unknown/stale handles remain rejected. Existing other-process handling is kept.
This preserves real list_window_parents/GA_ROOT and default system-command
semantics; no Alt-F4 special case, reparenting or forged message is introduced.
Full96-patch replay compares the entire candidate Git tree; compilation and runtime
results are recorded separately in wincompat-aros. No upstream submission.

## Native path attributes (patch97)

Original Wine-specific backend by John Knipper, LGPL-2.1-or-later. Implements
NtQueryAttributesFile0x3d through protocol4 copied names and40-byte basic metadata,
preserving failure output. Reuses canonical path validation and an optional
resource-free native callback. HOST sanitizers, real temporary-directory stat,
invalid argument refusal, full-width timestamp transport, Windows layout and
AROS compile pass. Read/create/I-O regressions pass. Full97 replay tree equal;
actual Windows directory/file/missing-path checks and W-CON PASS under AROS/QEMU.
Native provider/runtime evidence belongs to wincompat-aros. No upstream submission
or complete GUI lifecycle claim.

## AROS desktop cursor producer

Patch0098 adds native-owned cursor position publication and failure/preservation
checks against the locked Wine11.0 source. John Knipper, LGPL-2.1-or-later; no
external source body imported, no external upstream submission. HOST sanitized
desktop and queue regressions, Windows layout checks, AROS object compilation
and full98-patch replay pass. Physical mouse delivery remains unqualified;
[program evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/mouse-cursor-evidence.json).

## AROS legacy mouse hardware ownership

Patch0099 extends the existing native queue with owned legacy mouse records,
source identity, cursor/button publication, filtering, acceptance and target
destruction cleanup. John Knipper, LGPL-2.1-or-later against locked Wine11.0;
upstream queue/input structures guide semantics without importing an external
source body. Sanitized HOST checks include24 publication failures and mixed
keyboard/mouse records; pinned layouts, AROS objects and full99 replay pass.
Physical driver delivery remains a separate gate. No upstream submission.

## AROS native pointer consumer

Patch0100 connects the Wine driver to copied Native movement/button events.
John Knipper, LGPL-2.1-or-later; source conventions from pinned Wine11.0, with
button constants checked against the selected AROS SDK. HOST sanitized mapping,
Windows syntax, complete Win32u objects/link and full100-patch replay pass.
Actual QEMU EDIT mouse/key/lifecycle evidence is maintained by wincompat-aros.
No upstream submission.

## AROS window-retired mouse accounting

Patch0101 attributes only successfully discarded target-window mouse records
to window retirement. John Knipper, LGPL-2.1-or-later against locked Wine11.0.
The change follows an independent live Native breakpoint showing an unassigned
WM_MOUSEMOVE removed by retire_window_messages during actual dialog teardown.
HOST queue/layout/AROS checks and full101-patch replay pass. Win32u frontend
sources remain identical to patch100; its DLL is reused with explicit identity.
No upstream submission.

## Shared Native clipboard adapter

Patch102 adds original John Knipper LGPL-2.1-or-later code against the pinned
Wine11.0 baseline. `server/clipboard.c` and `dlls/win32u/clipboard.c` supply
protocol/semantic references; no Wine body is copied into the MIT provider.
The adapter consumes the separately maintained MIT `service.h` contract from
wincompat-aros. It owns no per-controller clipboard data. Immediate formats,
qualified HWND callbacks, thread-bound ownership, bounded copied replies and
explicit unsupported features are tested by the Native protocol gate.

Full102-patch replay has an identical tree to the candidate. Actual adapter
execution against the resident AROS library is recorded in
[the protocol evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-protocol-evidence.json).
The [separate actual Windows EDIT gate](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-copy-paste-evidence.json)
passes through WineProcess, with a fresh W-CON runtime regression. Synthesis,
notifications, cross-instance HWND routing and Native clipboard synchronization
remain separate work. Upstream disposition: private
PomAROS downstream, not submitted externally.


## Native clipboard publication hook

Patch103 adds an original LGPL-2.1-or-later snapshot/publication hook to the
clipboard adapter. It reads the authoritative Native provider while open,
canonicalizes CF_UNICODETEXT through its first NUL, suppresses unchanged-sequence
publication and invokes a bounded copied-data callback. No device I/O or retained
clipboard byte store is added to the adapter. The original MIT worker and codec
live in wincompat-aros and own asynchronous Native transfer/lifetime semantics.

The full103-patch replay matches the clean candidate tree. The
[actual outbound gate](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-native-publication-evidence.json)
checks real Windows EDIT copy/delete/paste, asynchronous primary-unit publication,
Native reread after producer exit and fresh W-CON worker-enabled regression.
The [Native worker gate](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-worker-evidence.json)
separately checks two posted waiters, isolated and early cancellation, malformed
input recovery and stop/join. Native-to-Windows refresh, cross-instance arbitration,
foreign HWND mapping, notifications and synthesis require additional integration.
No external upstream submission.


## Imported clipboard origin

Patch104 uses the original provider's external-origin metadata to suppress
publication on read-only close after a Native import. Local changes remain
publishable. This consumes the extended MIT service contract rather than
introducing another clipboard store. The Native protocol gate verifies data
retrieval, no feedback and publication after local modification. Full104-patch
replay matches the clean candidate tree. Existing real Windows outbound and
W-CON workloads pass with the rebuilt provider. See
[import evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-import-evidence.json).
Automatic Windows refresh and Native-generation/export arbitration require
additional integration. Private downstream only; no upstream submission.

## Copied clipboard request inspection

Patch105 adds original John Knipper LGPL-2.1-or-later code to inspect a
complete, unexecuted server-channel transaction without mutating it. It checks
channel, token, transfer completeness and request/reply framing before exposing
the opcode. Clipboard refresh classification stays in the Wine adapter. The
coordinator can use this boundary to defer a call while a Native read runs;
this patch alone does not implement that deferral or qualify inbound paste.

HOST ASan/UBSan tests cover partial, repeated, foreign-channel and already
executed inspection alongside existing cancellation and dispatch cases. AROS
object compilation passes. Full105-patch replay matches source tree
f63f7e871731e5765d7165a5e0d977e408a646ec. Receipts live in wincompat-aros
artifacts/w-clp-refresh-channel/{result,replay}.json. No external submission.

## Synchronous document file access

Patch106 is original John Knipper LGPL-2.1-or-later code. It extends protocol4
NtCreateFile admission to synchronous read-only FILE_OPEN/share-read and
write-only FILE_OVERWRITE_IF/no-sharing. Non-destructive opens use the existing
Native read provider; overwrite reserves handle storage before Native mutation.
Read capability is retained and write-only data/section reads are denied. Other
request profiles remain explicitly unsupported. No kernel or guest PE API
replacement is introduced. HOST sanitizers, Windows layout checks, AROS objects
and full106-patch replay pass; actual editor execution has its separate gate
in wincompat-aros. No external source import or upstream submission.

## Native deactivation

Patch107 adds original John Knipper LGPL-2.1-or-later code. Native event kind2
relinquishes the domain's foreground selection only when its HWND remains active
and foreground. A private internal NULL-HWND request clears the caller's own
selected input; public NULL and another input's clear attempt are refused. Wine
activation/focus callbacks update application state instead of Native code
editing Windows focus directly. Native event subscription and proof workloads
remain original MIT integration in wincompat-aros.

HOST queue sanitizers, pinned layouts, AROS objects, full Win32u objects/link and
107-patch replay pass. Actual physical focus loss/return and a composite Windows
dialogue/document/clipboard diagnostic pass QEMU; no two-process focus claim.
Evidence: wincompat-aros docs/desktop/native-focus-evidence.json. No kernel
change, external source import or upstream submission.


## Hybrid startup backend (patches108–110)

Original Wine-backend work by John Knipper, LGPL-2.1-or-later, against the
locked Wine11.0 base; private downstream, no upstream submission. Patch108
admits explicitly validated hybrid machine tags and provisions a bounded
ASCII-to-UTF16 REG_SZ interpreter name. Patch109 separates Native64 registry
view selection from actual key access rights, refusing absent 32-bit views.
Patch110 separates interpreted private x64 executable data from Native ARM64
page access; the kernel W^X policy is unchanged. Box64 sources are unmodified.

HOST sanitizer tests and AROS object compilation pass for reservation, protect
and image-view ledgers at source4b563131. These are not guest execution evidence.
The full110-patch isolated-index replay matches tree
5c8c47787a0c7f386f324249146c3a374b572ed1. Receipts live in the private integration
repository under artifacts/w-xlt-interpreted-{virtual,protect,view}-qualified
and artifacts/w-xlt-interpreted-queue-replay. Actual hybrid startup is tracked
in that repository's roadmap separately from actual Windows x64 execution.


## Anonymous committed sections (patch111)

Original LGPL-2.1-or-later Wine AROS backend work, John Knipper, against the
locked Wine11.0 base; private downstream, no upstream submission. The demand
comes from actual signal_arm64ec.c:create_cross_process_work_list, independently
observed at its Native NtCreateSection call with size16384, PAGE_READWRITE and
SEC_COMMIT/file0. The patch supplies an optional Native backing factory,
per-handle view rights, retained shared lifetime and non-executable mapped VM
metadata. The original MIT Native provider belongs to wincompat-aros.

HOST sanitizers, Windows layouts and AROS object compilation pass for section,
view, namespace, virtual and protection checks at source58ffa8fc. Full111-patch
replay matches treea62c1502d829b1c8052e8f39f134fe6acb790804. Receipts live in
wincompat-aros artifacts/w-xlt-anonymous-*-qualified and
artifacts/w-xlt-anonymous-queue-replay. Actual startup and console qualification
are separate runtime results, not implied by these checks.


## Streamed synchronous file reads (patch112)

Original Wine AROS backend work, John Knipper, LGPL-2.1-or-later, against the
locked Wine11.0 base; private downstream, no upstream submission. Independent
QEMU/RSP observation showed a264-byte NtReadFile at offset120 refused by our
128-byte dispatcher bound, followed by the real kernel32 load errorc000007b.
The patch adds retained, channel/token/cursor-bound Native read leases and
guest fragment copying/IOSB accumulation. Writes keep their explicit128-byte
limit. Native file position reflects actual progress, with leases surviving
handle closure and retiring on short read/EOF/error/teardown.

HOST sanitizer, Windows layout, ARM64 dispatcher assembly and AROS object
checks pass for file-I/O, readonly files, sections, create-file, output and
directory contracts at source6644a427. Full112-patch replay matches tree
c6a9ed26c4cba62614a36bc9779298e1ba95964c. Actual hybrid startup reaches the
x64 fixture's two worker creations, then waits on the unsupported NtQueryObject
used by translator ThreadTerm. This is not completed x64 console qualification.
Evidence lives in wincompat-aros docs/desktop/streamed-read-evidence.json.


## Thread object access query (patch113)

Original LGPL-2.1-or-later AROS Wine backend work by John Knipper, against the
locked Wine11.0 base; private downstream, no upstream submission. Independent
QEMU/RSP capture confirms Box64EC ThreadTerm querying ObjectBasicInformation
for the current Windows thread (pseudo-handle-2,class0,length56). The provider
uses actual thread-table rights, public handle existence and retained reference
counts. Pseudo-handle semantics and zero remaining fields follow the pinned
ntdll/unix/file.c basic-info contract, not a fabricated all-access object.

Source32b9ca40 passes HOST sanitizers, Windows layout, dispatcher assembly and
AROS object checks. A first layout check failed because the fixture used
CreationTime instead of Wine's CreateTime; corrected fresh check passes.
Full113-patch replay matches treef4476c519d748b822c2ac2a68e766f5829cfc255.
Actual x64 workers exit and stdout is written; initial runtime observation failed
reading a stack past its mapped end during termination capture. Corrected
bounded stack capture and final runtime verdict are tracked independently in
wincompat-aros. No guest success is inferred from compilation or that failed run.


## Native global thread identity admission (patch114)

Original LGPL-2.1-or-later Wine backend work, John Knipper, against locked
Wine11.0; private downstream, no upstream submission. Native providers allocate
Windows TIDs explicitly rather than each process starting its own counter at1.
The registry validates the supplied identity/minimum and retains failure-atomic
outputs, handle rights, creation/resume/join and retained object semantics.
All backend consumers/tests change together; no legacy allocator branch remains.

Source7249cbf1 passes HOST sanitizer/layout/dispatcher/AROS-object gates for
thread, wait, exit, TLS, desktop and queues. Tests include distinct interleaved
IDs1001/1002 across process registries and refusal of zero/reused/oversize IDs.
Full114-patch replay matches tree97750a7808aff8e0f46b5ad0ead079d75d52427e.
Actual x64 regression passes with PID8195/TID8196, unchanged pinned translator/PE,
verified stdout/file, two joined workers, exit0 and zero resources. Actual pair
GUI passes with distinct TEB PIDs/TIDs, independent documents and survivor;
advanced ARM64 W-CON passes with73 TLS clears and zero pending/deferred work.
These are component diagnostics, not coherent-distribution acceptance.
Runtime receipts live in wincompat-aros/docs/desktop/thread-identity-evidence.json.


## Shared Native USER provider (patch115)

Original LGPL-2.1-or-later downstream Wine work, John Knipper; no upstream
submission. Source f186aff4 replaces the process-local USER allocator with a
required explicit Native provider. Local table publication/retirement owns the
canonical lease and fails closed on publication or release error. The HOST-only
provider fixture tests two tables, allocation refusal and release failure, with
all existing pinned-byte/alias/generation checks preserved. USER/desktop/queues
HOST sanitizer, Windows layout and AROS-object checks pass. Full115-patch replay
matches tree501cfa87917b438b98cf251e021c2879429d6371. Actual advanced ARM64
W-CON/TLS passes with68-byte stdout, two joined workers,73 clears and zero
pending/resource counts. Pair and foreign-routing acceptance are tracked
separately in wincompat-aros; compilation is not Windows execution.


## Fresh foreign USER query (patch116)

Original LGPL-2.1-or-later Wine downstream work, John Knipper. Generated protocol
get_user_handle_info306, ordinary server handler, AROS provider query and guest
Win32u fresh foreign/missing-entry lookup; no upstream submission. All generated
request definitions/traces/handlers derive from protocol.def. Source918debb7
passes USER/desktop/queues HOST/layout/AROS-object gates and116-patch replay,
tree3f9fdfa5318774895e11991c57767a67f86cca92. Full Win32u guest objects and DLL
link pass; actual ARM64 fixture also passes23 direct query assertions, file/two
workers/68-byte stdout,73 TLS clears and zero resources. Actual paired foreign
metadata queries and message routing have separate wincompat-aros receipts.

## Copied sent transport (patches117/118)

Original LGPL-2.1-or-later Wine downstream additions, John Knipper; no upstream
submission or imported translator code. Patch117 supplies the scalar wire adapter,
owned per-thread send/receive stacks and layout/sanitizer tests. Patch118 supplies
owned queue provider registration and delivery before posted filters. The MIT
Native broker contract is supplied externally by wincompat-aros. Complete118-patch
replay matches tree1ee8c6d872f5ebaafda24a2192ed64513d4f4b41. Adapter and queue HOST
checks pass separately from Native broker IPC and the live-provider ARM64 W-CON/TLS
runtime. See [transport scope](AROS-SENT.md) for unsupported layouts/hung detection.

## Trusted Native queue snapshots (patch119)

Original LGPL-2.1-or-later Wine downstream additions, John Knipper; no upstream
submission. Snapshot iteration reads only Native-owned queue payloads and tests
actual access time, unsignaled/internal-driver-ready state and callback failure.
HOST sanitizer/layout/AROS-object gate passes at source392a92c; complete119-patch
isolated-index content replay matches treeb6a1a9f312211af907a14a49a18a3e71d3488f25.
The live Native service binding passes advanced ARM64 W-CON/TLS. Paired Windows
abort-if-hung and real unresponsive receiver qualification remain separate.

## JIT pages, NtAllocateVirtualMemoryEx and processor number (patches129/130)

Original LGPL-2.1-or-later Wine downstream additions, John Knipper; no upstream
submission. Patch129 maps PAGE_EXECUTE_READWRITE to native JIT pages when the
controller reports them, serves NtAllocateVirtualMemoryEx with the EC code
attribute and flushes instruction caches in the guest; patch130 serves
NtGetCurrentProcessorNumber from the restricted thread-info call. HOST virtual
ledger tests (JIT commits and protections, Ex packets and refusals) pass with
ASan/UBSan and the dispatcher assembles. The full 130-patch replay on Wine 11.0
matches source tree 29478af9860b5f1b4f6d9b06ad93fcd3ee723d58. Runtime evidence
belongs to wincompat-aros (docs/desktop/fex-exploration-evidence.json).

## Lazy commit (patch131)

Original LGPL-2.1-or-later Wine downstream addition, John Knipper; no upstream
submission. The AROS virtual memory ledger charges commits and backs pages on
first access through `wine_aros_vm_demand`. HOST ledger tests (charged commits,
first-access backing with every protection, refusals, protection changes and
decommits of unbacked pages) pass with ASan/UBSan. The full 131-patch replay on
Wine 11.0 matches source tree 1eca9610bfa1380a16b8f71c69f9644900f26f02.

## Handle duplication (patch132)

Original LGPL-2.1-or-later Wine downstream addition, John Knipper; no upstream
submission. NtDuplicateObject within the process: duplicated handles share
their object, destroyed with its last handle; the current-thread pseudo-handle
opens a real thread handle. HOST thread/handle tests pass with ASan/UBSan. The
full 132-patch replay on Wine 11.0 matches source tree
839e2e57981655a28e8e5bd2137bc22c9efbcb49. With it, unmodified FEX runs the x64
reference console to a clean exit on AROS/QEMU (wincompat-aros w-fex-xlt).

## High pool window (patch133)

Original LGPL-2.1-or-later Wine downstream addition, John Knipper; no upstream
submission. The AROS virtual memory pool gains an optional high window:
top-down reservations prefer it, ARM64EC code ranges stay in the main window
covered by the EC code bitmap. HOST ledger tests pass with ASan/UBSan. The full
133-patch replay on Wine 11.0 matches source tree
098d25c85f757ad8df5255a52bb9314301a8803c. With it, unmodified FEX runs the
W-CPU workload (ten threads, SIMD mask 1fff) on AROS/QEMU.

## Venus guest services (patches134-139)

Original LGPL-2.1-or-later Wine downstream additions, John Knipper; no upstream
submission. A Windows program running Mesa's Venus driver, vkd3d-proton and
DXVK needs them: patch134 serves NtGetNextThread from the thread registry
(the loader walks threads to give a DLL loaded at run time its TLS block);
patch135 parks relative NtDelayExecution in the guest with the restricted
clock and WAIT_FOR; patch136 points ntdll's unix call dispatcher at a guest
stub that carries __wine_dbg_write text to the controller and refuses every
other unix call; patch137 answers FileFsDeviceInformation for files and bound
output streams, which the C runtime's GetFileType needs to keep stdout open;
patch138 admits NtContinue contexts marked CONTEXT_UNWOUND_TO_CALL, as C++
exception unwinding leaves them; patch139 sends NtWriteFile requests over 128
bytes in 128-byte chunks. HOST thread, context, output and file tests pass
with ASan/UBSan (the 64-bit flag mask in patch138 is covered by the existing
refusal of 0x100400007). The full 139-patch replay on Wine 11.0 matches source
tree a83665e6ddb6bed697455aff3c5e6882f29a4513. With them, a Windows ARM64
Vulkan triangle and a Direct3D 12 triangle render pixel-exact through Venus on
AROS/QEMU (wincompat-aros W-GFX).

## Unnamed semaphores (patch140)

vkd3d-proton's swapchain limits its frame latency with a semaphore, and
NtCreateSemaphore stopped the Direct3D 12 window program. Patch140 adds
unnamed, process-local semaphores to the AROS process: handle type 13 in
the controller, NtCreateSemaphore, NtReleaseSemaphore (previous count
returned) and a wait capability shaped like the mutant's, where a WaitAll
that names one semaphore several times takes one count per alias and the
capability outlives the public handle. Named semaphores are refused. The
HOST semaphore test passes with ASan/UBSan (clang -std=c11
-fsanitize=address,undefined semaphore.c object.c tests/semaphore.c). The
full 140-patch replay on Wine 11.0 (db11d0fe) matches source tree
67e18ca8872637262481f9cb1441e8b269e75ecc.

## Timer resolution (patch141)

vkd3d-proton's swapchain presenter asks NtQueryTimerResolution before its
first present. Patch141 answers it through protocol33: the controller
returns Wine's fixed periods (156250, 10000, 10000 in100ns units) and the
dispatcher stores the three ULONGs on success. HOST realtime test with
ASan/UBSan; the 141-patch replay on Wine 11.0 matches source tree
f95afafb9f20639b81ec9b1b4ae26a369ae66e73.

## Set timer resolution (patch142)

vkd3d-proton's presenter requests the 1 ms period with
NtSetTimerResolution. Patch142 answers it through protocol34 like Wine: 1 ms
is always in force and reported with every status, and the process's request
is tracked so that a release without a request returns
STATUS_TIMER_RESOLUTION_NOT_SET. HOST realtime test with ASan/UBSan; the
142-patch replay on Wine 11.0 matches source tree
9905564dc0f4b969d8878b38e85f52cf457422fb.

## User atom info (patch143)

A controller reporting its process rundown names the user atoms still
alive: patch143 adds wine_aros_user_atom_info, the user-namespace twin of
the global atom info accessor. HOST server_atoms test with ASan/UBSan; the
143-patch replay on Wine 11.0 matches source tree
4c878109c18efceaae5e1149297794e2f0339ec5.

## ARM64EC guest transport (patch144)

For x64 programs, the guest win32u must load into an ARM64EC process.
Patch144 lets the guest module accept the ARM64EC profile, gives the two
transport entry points their "#"-mangled ARM64EC names and keeps the
callback's copy loop on registers the ARM64EC ABI admits. The tools
compile the objects for arm64ec-windows and link an ARM64X win32u.dll
through winegcc with the ARM64 objects of the same source, as Wine links
its own DLLs (winecrt0 provides the __os_arm64x_* entries). The 144-patch
replay on Wine 11.0 matches source tree
ed3097a715b2b41278bef8b4428a3323a2ef3d91.

## Guest Vulkan stack and presentation (patch145, patch146)

The AROS guest has no Unix side, and Wine's Vulkan stack needs one: winevulkan
calls its Unix half and win32u loads a host libvulkan. Patch145 keeps both
halves of winevulkan in one PE module (tools/build-guest-winevulkan.py compiles
the Unix sources with the guest profile and the loader calls the unix table
directly), exports __wine_get_vulkan_driver from the guest win32u, and makes
the host Vulkan a Windows DLL, Mesa's Venus driver as venusvk.dll. Display
device discovery no longer enumerates Vulkan GPUs, so that a GUI process without
Vulkan does not load it. Patch146 gives the AROS user driver pVulkanInit. Venus
has no presentation protocol, so its host surface is a Win32 surface carrying a
present hook, a private structure also defined in wincompat-aros's Mesa queue;
win32u keeps VK_KHR_win32_surface on the host instance for that surface. The
hook sends each rendered frame to the controller as packet 14, which reads it
through its own alias of the Venus region and writes the Intuition window. Nothing
goes through GDI or the window's DIB. Evidence: wincompat-aros W-GFX, whose gate
compares the window with the exact coverage. The 146-patch replay on Wine 11.0
matches source tree 5339269f289f95f92f1a50a7fdaffaedd108d00a.

