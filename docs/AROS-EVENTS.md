<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Retained event objects

The Wine-side event object layer is controller-serialized and process-local.
It owns unnamed manual-reset and auto-reset state, concrete access masks and
references retained by a future wait coordinator. Its typed handles use the
same monotonically allocated table as file and registry objects. Numeric IDs
are interpreted in their process table; they are not global object identities.

Create accepts event types0/1, initial state0/1 and concrete EVENT_ALL_ACCESS
bits. Set/reset require EVENT_MODIFY_STATE and optionally return the previous
state. Acquiring a wait reference requires SYNCHRONIZE. Closing a handle or
closing all event handles releases table ownership; retained references keep
state alive until their final release. Failed creation leaves the caller's
output untouched, including handle exhaustion.

Readiness inspection does not consume state. Successful wait consumption clears
an auto-reset event and leaves a manual-reset event signaled. A WaitAll
coordinator must check every retained object first, then consume the satisfied
set within the same serialized operation. The object layer does not perform waits, timeouts, native wakeups or APC
delivery. The transport below exposes creation and signaling.
It is not proof of two Windows threads or of scheduling fairness.

`tools/test-event.py` exercises the actual object code with ASan/UBSan, checks
pinned Windows event types/access bits and optionally compiles AROS objects.
It checks state transitions, repeated manual consumption, one-shot automatic
consumption, rights, invalid/exhausted handles, stale IDs and retained state
after table teardown. Scheduler races and WaitAll completion require their own
coordinator and native tests. See the wincompat-aros thread plan for that work.

## Unnamed event transport

Protocol17 marshals NtCreateEvent, including output handle, concrete access,
event type and initial BOOLEAN. It admits null OBJECT_ATTRIBUTES or a48-byte
unnamed structure with no root/security/QoS and flags0 or OBJ_OPENIF. Kernelbase
sets OBJ_OPENIF even for unnamed CreateEventW; this does not open a named object.
Names, inherited handles and other attribute flags are explicitly refused.

Protocol1 NtSetEvent accepts a typed event handle and optional numeric pointer
to the previous LONG state. The guest stores only four bytes there. The native
backend never dereferences guest pointers. Creation copies its handle back only
on success. NtClose uses the shared handle table and releases event ownership.

HOST tests check these request shapes, refusals before allocation and previous
state replies, and compile the ARM64 transport. The native process controller
links the backend; execution is a separate debugger observation. Signaling does
not yet wake Windows waiters: the wait coordinator is unfinished. Reset is an
internal object operation, not a claimed NtResetEvent syscall implementation.
