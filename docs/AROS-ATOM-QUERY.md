<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# NT atom information bridge

NtQueryInformationAtom0xbf reaches the native global-atom table through copied
protocol23, with protocol24 continuations. Only AtomBasicInformation is
implemented, following pinned Wine11.0 unix/sync.c; other classes return
INVALID_INFO_CLASS. The bridge normalizes the atom to16 bits and class/size to32.
No output pointer is dereferenced by the native provider. The ARM64 dispatcher
copies returned bytes and optional ULONG ReturnLength in the guest root.

The native result contains the actual reference count, pinned flag, counted
UTF16 name and terminator. String atoms come from the independent global table;
integer atoms format as #number and have reference1/pinned1. Atom0, absent string
atoms, unsupported classes and short structures preserve their distinct pinned
Wine errors. A zero name capacity returns BUFFER_TOO_SMALL with the header and
full NameLength, preserving the untouched Name storage. Short positive name
capacity follows Wine's truncation/termination behavior, including odd lengths.
ReturnLength follows that implementation: integer results retain the supplied
buffer size, string results report8 plus returned/full name length. Class and
undersized-structure failures leave ReturnLength untouched. The wire sentinel
UINT64_MAX denotes no length store.

A string result is at most518 bytes. The native provider copies an immutable
snapshot and returns224-byte fragments. At most64 snapshots can be outstanding,
with one per actual channel and monotonic nonzero tokens. Deletion/replacement
of an atom cannot alter an admitted snapshot. Foreign tokens cannot consume
another channel; incorrect cursors cancel their own snapshot. Final collection
or thread retirement releases storage. Process teardown requires no outstanding
snapshot. Continuations reuse the checked guest copy loop without counting them
as separate NT calls; registry continuation behavior is preserved.

Null/overflowing numeric output ranges refuse before copying. Overlapping output
and ReturnLength stores refuse rather than changing copy ordering. Unmapped or
read-only nonnull guest pointers can still fault the restricted context; NT
exception conversion is separate qualification. AtomTableInformation, NT atom
creation/deletion/find/pinning and cross-process sessions are not provided by
this bridge; existing server atom requests retain their own semantics.

HOST tests cover metadata, errors, truncation, immutable query after atom
deletion, three chunks, foreign/stale/cursor refusal, snapshot limits,
cancellation and token exhaustion. The real Windows fixture on main and two
workers uses distinct255-character names to check the guest copy loop, untouched
sentinels, optional lengths and errors while retaining all W-CON/GUI mechanism
regressions. Run [test-atom-query.py](../tools/test-atom-query.py). Actual receipts
live in wincompat-aros/docs/desktop/atom-query-evidence.json; none qualifies a
visible window or full GUI application.


## Display initialization profile

The native integration owns a private process-local registry. Its GUI profile
permits Wine's device manager to create metadata under CurrentControlSet,
CurrentControlSet/Control and Hardware/DeviceMap. These are explicit parent
grants; unrelated machine branches retain the read-only profile. Wine supplies
its own values through normal registry calls, rather than receiving a staged
adapter/GUID snapshot. This profile configuration is independent of the NT atom
query protocol and does not establish a native display driver or presentation.
