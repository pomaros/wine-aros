<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Retained event objects

The Wine event layer is controller-serialized and process-local. It owns manual
and auto-reset state. A typed handle has its own concrete access mask and a
reference to the shared event state. Reopening an event can grant different
rights without changing another handle's rights. Numeric IDs belong to the
owning process table and expose no native pointer.

Create accepts types0/1, initial state0/1 and concrete EVENT_ALL_ACCESS bits.
Set/reset require EVENT_MODIFY_STATE; acquiring a wait reference requires
SYNCHRONIZE. Duplicate handles retain their original rights. Closing public
handles releases table ownership; retained wait references keep the old state
alive until their final release. Failed creation/open leaves output untouched.

Readiness does not consume state. Successful wait consumption clears an auto
reset event and leaves a manual event signaled. The wait coordinator tests a
WaitAll set before consuming it within the same serialized operation. Scheduling,
timeouts and native wakeups belong to the coordinator, not the state object.

## Unnamed transport

Protocol17 marshals NtCreateEvent: output handle, concrete access, event type,
initial BOOLEAN and optional48-byte OBJECT_ATTRIBUTES with no root/name/security/
QoS. Flags0/OBJ_OPENIF are admitted. Protocol1 NtSetEvent and NtResetEvent carry
a typed handle and an optional numeric previous-state pointer; the guest stores
only four bytes. The native controller never dereferences a guest pointer.
NtClose uses the shared handle table.

## Named diagnostic profile

WCON_NAMED_EVENTS routes NtOpenEvent and named NtCreateEvent through protocol6.
The existing owned counted-UTF16 upload engine copies at most128 name bytes per
fragment, bound to its native channel and unchanged request header. The provider
resolves a valid directory capability, validates parent permissions and admits
ASCII event paths in the fixed session-zero namespace. Local\name and name
resolve to the same session object. OBJ_CASE_INSENSITIVE uses ASCII folding.

Create without OBJ_OPENIF rejects an existing name. With OBJ_OPENIF it returns
STATUS_OBJECT_NAME_EXISTS and a real handle without changing type or signal
state. Open of an absent object returns STATUS_OBJECT_NAME_NOT_FOUND. Each
opened handle owns its own rights. Last public-handle closure removes the name
from lookup; outstanding wait references keep the retired event state while a
subsequent create can establish an independent object with the same name.

At most4096 named live objects and1MiB of copied names are owned by a controller.
Teardown closes public handles and checks that names and wait references retire.
Global/cross-process events, inherited handles, security descriptors, non-ASCII
names and generic access mappings are outside this diagnostic. Event/mutant
stores do not coalesce their names; cross-type collision handling across those
stores and shared process identity require a common typed namespace/broker.
No process-local handle is advertised as a cross-process event.

## Verification

`tools/test-event.py` runs sanitized unnamed state/lifetime/transport checks,
pinned Windows layouts and ARM64 assembly; `--named` adds named state, alias,
rights, OPENIF, retained-reference/recreation, refusals and4096-object exhaustion.
Thread and wait regressions cover existing event consumers. Compilation/HOST
checks are separate from execution. The wincompat-aros public Windows x86 probe
uses CreateEventW/OpenEventW/SetEvent/ResetEvent/WaitForSingleObject/CloseHandle,
including a multi-fragment name and exact independently reread stdout. Its
program-level evidence records QEMU execution and explicit scope.
