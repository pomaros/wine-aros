<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Retained thread identities

The AROS Wine thread registry owns a reference to each pending or live native
execution independently of public Windows handles. Preparing an execution
reserves metadata and an optional typed handle before native resources are
started. Process-local IDs increase monotonically; exhausted IDs/handles
refuse without publishing outputs. The initial process thread can omit a handle.

A prepared handle cannot be acquired until the controller binds an actual
channel and page-aligned TEB. Channel and TEB must be unique among live members.
Binding does not suspend or start native execution: the controller must establish
both native startup and the requested suspension before invoking it. The registry itself does not perform native creation or scheduling; the
transport and native controller integrate those operations as described below. Pending members count toward
process membership so a creation already admitted cannot be ignored by a
concurrent last-thread query.

Abort is permitted only before binding, after the provider has retired partial
native startup resources. It closes a reserved handle if present and removes
registry ownership. Finish is permitted only for a bound member after native
exit/join; it retains the final exit code, publishes readiness and removes the
execution from live lookup/membership. Both operations can free the borrowed
pointer and callers must not use it afterward.

Closing a handle does not cancel execution. Acquired references survive handle
close and registry teardown, allowing waits and exit queries to retain their
object. Access checks use concrete masks, and handles of other types refuse.
Readiness is an explicit exited state;259 is also a valid final exit code.
Last-thread queries use live membership rather than handle or reference count.
Destroy refuses while any pending/live member remains and closes only thread
handles, preserving other object types in the shared table.

Run tools/test-thread.py with a clean patched Wine checkout, fresh output,
Windows ARM64 clang and optional coherent AROS SDK/cross compiler. HOST sanitizer
tests cover admission rollback, ownership, live lookup, retained exit and access
checks. Pinned-header checks verify thread attributes and query layouts; cross
compilation verifies native object compilation. None of these establishes
native scheduling, Windows creation, suspension, waiting or termination.

## Suspended creation and resume transport

Protocol18 transports NtCreateThreadEx (pinned ARM64 syscall0x85). It copies
ULONG access/create flags without stack/structure padding, two stack sizes and
the72-byte PS_ATTRIBUTE_LIST. Unnamed OBJECT_ATTRIBUTES may be null or48 bytes;
security descriptors, QoS, roots, names and flags are refused. Only current
process(-1), CREATE_SUSPENDED1, default stack sizes and ZeroBits0/0x7fffffff/0xffffffff are admitted by the
parser. The controller admits nonzero masks only for supported WoW64 x86
children and bounds every low TEB/stack allocation accordingly.
The two required attributes are CLIENT_ID(size16) and TEB_ADDRESS(size8), in either
order, with null ReturnLength. Output address ranges must be nonnull and disjoint;
actual loads/stores occur in the guest, so unmapped pointers still fault.

The native controller reserves metadata/TEB, starts a restricted pthread and
keeps the parent's creation request pending. Child bootstrap initializes its
own TEB/context without resetting the shared PEB/images, then reports readiness.
The controller suspends that actual channel, completes its readiness reply and
waits for PARKED plus SUSPENDED acknowledgement before publishing the handle and
both outputs to the parent. Protocol1 NtResumeThread(0x52) checks rights and calls
the actual native resume provider. Its ULONG output contains the native prior
count. The child enters real LdrInitializeThunk/NtContinue after resumption.

HOST request/resume tests and native exploratory first-worker evidence are
separate. One actual child reaches its Windows worker and event wait; general
thread waits, termination, failure recovery and complete process acceptance are
not qualified by that capture. Full integration status and receipts live in
[wincompat-aros](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/README.md).

## Last-thread query transport

Protocol1 NtQueryInformationThread(0x25), class12, uses the trusted service
channel for the self pseudo-handle(-2). Public handles require query-limited
rights; query-information rights also imply that permission. The result is
whether the owning registry contains exactly one pending/live execution,
including when queried through a retained exited handle, matching pinned Wine's
process-count semantics. Handle closure does not change this count.

The four-byte size is exact; null data permits a length-only query. Output
ranges are checked for overflow before reply; actual mapped-memory stores occur
in the guest. Successful replies alone copy data and optional ULONG ReturnLength.
The transport zero-extends class and size from their Windows32-bit arguments.
Class0 basic information is supported as described below; other information
classes are explicitly unsupported.

## Native self termination

Protocol1 NtTerminateThread(0x53) admits the self pseudo-handle(-2) only when
the trusted work channel resolves to a live registry member. Exit status is
zero-extended from ULONG. Admission returns that status as the native EXIT
value without marking the object signaled or removing live membership.
The ARM64 guest invokes native EXIT SVC0xa541 after successful admission.
The controller joins the returning native pthread before finishing the object,
which publishes exit status/readiness for retained handle and wait references.
Other-thread termination is explicitly unsupported. Real Wine thread cleanup
runs before its self-termination syscall; it is not bypassed by this transport.

## Basic thread information

Class0 returns the retained native exit status, TEB and process/thread IDs,
plus the native provider's established Windows scheduling profile. The profile
must be recorded after bind and before publication; a missing profile refuses
rather than fabricating affinity or priority. It cannot be overwritten through
this initial API and survives native join. The profile maps Windows normal
priority8 to native priority0, has no dynamic boost and exposes no Windows
priority/affinity mutation APIs. Native allowed CPUs are queried before entry.

The response encodes all48 bytes of THREAD_BASIC_INFORMATION, zeroes padding,
and copies min(requested length,48), matching pinned Wine. A null data pointer
permits a length-only query; success alone updates optional ULONG ReturnLength.
Query-limited access or stronger query-information access is required for public
handles, including retained handles after exit. Self uses the trusted caller.


## Thread object basic information

NtQueryObject/ObjectBasicInformation is supplied for actual registered thread
objects. Public handles report their stored access grant; the current-thread
pseudo-handle resolves through the trusted caller channel and has Windows
THREAD_ALL_ACCESS semantics. HandleCount reflects the existing public handle;
PointerCount reflects retained references including the query lease. Exited
objects remain queryable while a public handle retains them. No object or right
is created by a query. Other object information classes are refused.

The56-byte Windows layout is compile-checked against pinned headers. Other
metadata fields are zero, matching the pinned Wine basic-info implementation.
A short output reports INFO_LENGTH_MISMATCH. Body copies occur only on success;
the optional ULONG ReturnLength is initialized only after its numeric range is
validated, even on a later error. Invalid callers, stale/type-mismatched handles,
invalid ranges and aliased outputs are refused. This is a thread-specific
provider, not general object-type/name/security information support.


## Native global thread identifiers

The Native provider supplies the nonzero32-bit Windows TID to thread_prepare.
The registry admits only IDs at or above its next admissible minimum; successful
preparation advances that minimum beyond the supplied ID. Sparse global IDs
are valid. Reused/backward, zero and wider-than32-bit values are refused. The
provider never rolls back its global allocation after an admission failure.
Registry/handle outputs remain failure-atomic, and creation/resume/join ownership
is unchanged. No fallback process-local allocator exists in the backend.

Production PID and TID allocation uses the same globally serialized Native boot
sequence. Main/child TEB client IDs, thread queries and USER owner metadata use
the supplied TID; Native domain channels remain separate scoped execution keys.
Host fixtures supply explicit deterministic IDs, including interleaved IDs from
a shared sequence across two registries, to check the provider boundary.

## WoW64 worker and alert-array qualification

Queue161 owns six-page TEB snapshots and guarded low stacks; child bootstrap
copies the entire snapshot before publishing readiness and handles. Joined
shutdown retires both allocations through the existing VM ledger. HOST tests
validate snapshots against pinned32/64-bit Windows layouts and failure bounds.
Queue162 transports at most256 copied64-bit TIDs through owned fragments for
NtAlertMultipleThreadByThreadId. All TIDs resolve before any real alert event
is signaled. Unknown IDs and nonzero reserved arguments fail explicitly.
The actual x86 two-worker and ARM64 ten-worker QEMU diagnostics pass with clean
rundown; these supersede the earlier first-worker-only observation above.
Cross-process alerts, mixed-bitness children, nondefault stack hints and native
ARM64 helper threads within a WoW64 profile remain outside this qualification.
