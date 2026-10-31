<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native mutants and ownership-aware waits

mutant.c implements process-local NT mutex objects for create/open, release,
MutantBasicInformation and the existing single/multiple-object waits. Handles
have a distinct native type and independent access grants. The owner is the
actual Windows thread ID resolved from the admitted native channel, never a
thread ID supplied in guest memory. Acquisition is recursive for that owner;
other threads wait. Release by a nonowner fails without changing ownership.
The basic query returns1 minus recursion, OwnedByCaller and AbandonedState.
Generic access mappings, SYNCHRONIZE and query rights follow the pinned mutex
contract; release checks ownership, as Wine's server path does.

The waiter admits retained capabilities with pure probe and serialized commit
callbacks. WaitAll probes every predicate before changing any object, including
all recursion increments requested through aliases of one mutex. Only then are
mutants acquired and auto events consumed. WaitAny returns the first satisfied
index. A commit violating its successful probe is fail-stop; guests cannot
receive a partially acquired WaitAll. Queue handles retain their private manual
event through this same interface. Event/thread predicates and the retained
terminal-result/wake retry protocol preserve their prior semantics.

Ownership holds a native reference independent of public handles. Thread
retirement marks its mutants abandoned, drops ownership and permits another
thread to acquire with STATUS_ABANDONED_WAIT_0, clearing abandonment exactly once.
Existing waits retain objects across handle close. Named lookup disappears
with the last public handle while owned synchronization state can survive until
thread retirement, mirroring Wine's separate mutex/sync lifetime. Stopped-client
rundown refuses while external wait capabilities remain, then closes handles
and drops remaining ownership before namespace/thread storage disappears.

Create/open names use the copied counted-name protocol6, including empty names
for unnamed creation. Global table entries own UTF16 names with pinned NLS
case matching. Actual directory handles and existing ASCII namespace parents
are validated; Unicode leaf names are supported. Requested creation requires
parent create-object rights; relative roots also require those granted handle
rights. The profile bounds objects to4096 and name storage to1MiB, with a guarded
INT32_MAX recursion ceiling. Security descriptors/QoS and ACL evaluation are
unsupported, and child-process handle inheritance is not qualified. Cross-process
named synchronization and namespace symbolic-link aliases are separate work.

Release protocol25 returns the optional signed LONG previous state in the guest
root, including the pinned server-path result on an ownership error. Query
protocol26 copies an exact8-byte basic structure and optional ULONG length only
after success; unsupported classes and size mismatch preserve outputs. Create/
open clear their output handle before validation, and informational NAME_EXISTS
still publishes the actual handle. Null/overflowing output ranges refuse;
exception conversion for unmapped/read-only guest pointers remains separate.

HOST tests exercise Unicode names, aliases, initial-owner/open behavior,
recursion, nonowner release, retained waits after close, atomic WaitAll with an
auto event, duplicate-object acquisitions, abandonment and full rundown. Real
Windows tests use genuine NT DLL exports and two actual workers: one exits
while owning the mutex, and its peer acquires the abandoned state and releases
it. Base wait/queue regressions remain mandatory. Receipts live in
wincompat-aros/docs/desktop/mutant-evidence.json. This is synchronization
qualification, not a native display driver or an interactive application.
