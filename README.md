<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Wine for AROS

Private downstream patch queue and integration project for Wine on AArch64 AROS.
This repository holds our changes; upstream Wine is cloned separately and pinned
in [upstream.lock.json](upstream.lock.json). The qualified profile executes one
unchanged Windows ARM64 console on AROS/QEMU, including file/thread/output checks
and clean shutdown. See the [acceptance audit](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/ACCEPTANCE-AUDIT.md).
Broader application, GUI and x86/x64 compatibility are not qualified.
The GUI integration backend requires utility.library51/GetUniqueID64; its
qualified core/SDK cohort is recorded in the [LUID evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/luid-evidence.json).

The program-level [plan](https://github.com/pomaros/wincompat-aros/blob/main/docs/PLAN.md)
and [roadmap](https://github.com/pomaros/wincompat-aros/blob/main/docs/ROADMAP.md)
live in wincompat-aros. Read them before adding build or runtime code.

The [shared-clock test tool](tools/test-kuser.py) checks atomic publication on HOST, pinned Windows layout and optional AROS compilation; runtime evidence lives in [wincompat-aros](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/kuser-evidence.json).

The copied [clipboard adapter](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-protocol-evidence.json)
executes against the Native resident service in a QEMU protocol gate. The [actual Windows EDIT gate](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-copy-paste-evidence.json)
also passes physical copy/delete/paste and normal rundown through WineProcess.
[Asynchronous Windows-to-Native publication](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-native-publication-evidence.json)
also passes an independent unit0 reread after the Windows producer exits.
The [transactional Native import and origin guard](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-import-evidence.json)
passes Native component tests. [Actual Native-to-Windows EDIT refresh](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/clipboard-inbound-evidence.json) passes physical paste with one import and no export feedback. Actual paired Windows transfer, canonical ownership and old-owner notification pass their bounded runtime gate. The provider contract is supplied by wincompat-aros, not duplicated
in the Wine source tree.

The [actual Windows document gate](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/document-evidence.json) passes physical open/edit/save/reload with exact independent Native byte verification and W-CON regression. It qualifies a bounded fixture, not complete application compatibility.

[Actual Native/Windows focus transitions](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/native-focus-evidence.json) pass physical loss/return and a composite dialogue/document/clipboard workload through the rebuilt Win32u. Two-process focus remains separate.

The [complete source-built technical cohort](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/coherent-runtime-evidence.json)
passes actual ARM64 console/TLS, paired GUI/dialogue/resize/document/clipboard,
Native clipboard/focus and pinned translated x64 console under coherent AROS/QEMU.
Queue119 and the selected SDK also pass sent/queue sanitizer, layout and AROS-object
checks. Free interactive demo delivery and broader Windows/CPU compatibility
remain separate from these scripted qualification profiles.

The [directory-security execution check](tools/test-directory-security.py) runs
the actual guest assembly validator on an AArch64 Darwin host. Its scope is the
[documented single-user creation policy](docs/AROS-FILES.md#directory-creation-security-in-the-single-user-profile),
not a general Windows ACL implementation or an installer qualification.

The [Linux display event contract](docs/LINUX-DISPLAY.md) covers pixel input,
activation acknowledgment and message-queue rearming in the Linux personality.

The [Linux NTSync feature delta](docs/LINUX-NTSYNC.md) enables pinned Wine's
existing fast synchronization code for the Linux personality, with byte-exact
reference re-links and separate Windows integration checks.

The [Linux translated suspension contract](docs/LINUX-SUSPENSION.md) protects
JIT and memory-notification critical sections through the CHPE doorbell.

## Ownership

The [CEF page-discard diagnostic](docs/CEF-MEM-RESET.md) selects the existing
MEM_RESET fallback in a recognized mapped CEF image, with explicit opt-in and
an actual-process marker. Its [HOST control](tools/test-cef-mem-reset.py) is
separate from AROS application qualification.

- Wine host backend, loader, exception, server and desktop integration patches
  belong here, with an explicit ordered series and per-patch rationale.
- Generic kernel and shared POSIX work belongs in the canonical aros-core.
- Independent compatibility-process services belong in wincompat-aros.
- Apple platform code belongs in the private native product.

See [retained/named events](docs/AROS-EVENTS.md) for controller-local event rights and explicit shared-broker limits.

See [typed host helpers](docs/AROS-UNIXLIB.md) for the opt-in public-root transport and its explicit limits.

See the [experimental WoW64 backend](docs/AROS-WOW64.md) for the32-bit process and mapping profile.

The [process-info HOST tool](tools/test-process-info.py) checks isolated hard-error-mode state, invalid updates and ARM64/AROS compilation; see [the wire contract](docs/AROS-PROCESS-INFO.md).

The [directory/metadata HOST tool](tools/test-directory.py) checks real create/collision/parent semantics, copied streaming, lifetime, full-width metadata and ARM64 dispatch compilation; AROS runtime evidence belongs to wincompat-aros.

See [development](docs/DEVELOPMENT.md), [patch series](patches/series),
[provenance](docs/PROVENANCE.md), [upstream defects fixed](docs/BUGS.md),
[AROS NT transport](docs/AROS-DISPATCH.md),
[native reservation/query ledger](docs/AROS-VIRTUAL.md),
[initial process parameters](docs/AROS-PROCESS.md),
[file handles](docs/AROS-FILES.md),
[retained event objects](docs/AROS-EVENTS.md),
[retained thread identities](docs/AROS-THREADS.md),
[process-wide TLS clearing](docs/AROS-TLS.md),
[object waits and deadlines](docs/AROS-WAITS.md),
[image sections](docs/AROS-SECTIONS.md),
[private image views](docs/AROS-VIEWS.md),
[NLS data and locale profile](docs/AROS-NLS.md),
[ARM64 context continuation](docs/AROS-CONTEXT.md),
[registry and shared handles](docs/AROS-REGISTRY.md),
[Wine system metadata](docs/AROS-SYSTEM.md),
[Windows realtime clock](docs/AROS-REALTIME.md),
[isolated Win32u guest profile, static FreeType recipe and builder](docs/AROS-GUEST-WIN32U.md),
[guest ARM64 callbacks](docs/AROS-CALLBACKS.md),
[Wine server wire codec](docs/AROS-SERVER.md),
[native shared class objects](docs/AROS-CLASSES.md),
[common shared-object store](docs/AROS-SHARED-OBJECTS.md),
[window-station ownership](docs/AROS-WINSTATION.md),
[desktop ownership and bindings](docs/AROS-DESKTOP.md),
[native region algebra](docs/AROS-REGIONS.md),
[USER handle ownership](docs/AROS-USER-HANDLES.md),
[thread queues and input ownership](docs/AROS-QUEUES.md),
[copied synchronous message transport](docs/AROS-SENT.md),
[window properties](docs/AROS-PROPERTIES.md),
[NT atom information](docs/AROS-ATOM-QUERY.md),
[native mutants and typed wait capabilities](docs/AROS-MUTANTS.md),
[native local identifiers](docs/AROS-LUID.md),
[current user identity](docs/AROS-TOKEN.md),
[NT object namespace](docs/AROS-NAMESPACE.md),
[process image information](docs/AROS-IMAGE-INFO.md), and [journal](NOTES.md).

The [native keyboard mapper check](tools/test-native-keyboard.py) verifies physical scan mapping on HOST and Windows syntax; runtime delivery evidence belongs to wincompat-aros.

Patches0175–0177 extend the AROS backend for larger browser PE images,
place overflow images in tracked free gaps of the low allocation pool, and copy
NtAddAtom/NtFindAtom names through protocol35. Image snapshots are bounded at
512MiB; raw/shared views keep their existing bounds. These changes are backend
implementation work, not fixes to upstream Wine. Actual application, networking
and browser acceptance is recorded separately in wincompat-aros.

## License

Original standalone tooling and documentation use [MIT](LICENSE).
Wine-derived patches retain upstream file licensing, generally LGPL-2.1-or-later;
this repository's license does not relicense Wine. Record each imported patch's
origin and license before including it.

The position-v1 patch0120 preserves Wine placement flags and insert-after intent
for supported Native front/back ordering. A fresh coherent paired GUI passes
both overlap/uncover cases and zero-resource shutdown, with source-exact selected
Wine rectangle assertions. Topmost/sibling ordering remains unsupported. Runtime
and replay identities live in wincompat-aros desktop/wine-subset-evidence.json.
