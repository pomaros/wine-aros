<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native USER handle ownership

server_user.c publishes canonical USER identities supplied by a required Native
provider, separately from the NT handle table. It has no process-local identity
allocator fallback. A
native window record borrows an owner pointer and an optional active shared-object
slot from the same store. No native pointer enters guest memory. The process
controller must serialize operations and revoke handles before releasing their
owners or slots; the manager does not own payload lifetime.

Entries occupy the fixed session header, using the pinned32-byte user_entry
layout: offset0, tid8, pid12, shared id16 and release-atomic uniq24. Allocation
stages locator/identity before publishing type/generation in uniq. Revocation
publishes type0 before discarding the native owner. Any failed backing write
poisons the common store; native lookups fail closed and clients must stop.
Stopped-client destruction frees bookkeeping even after publication failure.
The backing header must be zero-initialized before manager admission.

Handles use Wine's first index0x20, stride2 and16-bit generation. Lookup accepts
Wine's truncated and0xffff-generation forms, including its odd aliases, while
checking type and the generation of complete handles. The native owner is
returned only inside the controller. Unlike Wine's wrapping free-list, an entry
at generation0xfffe is retired permanently by the shared provider, preventing
full stale-handle revival.
The maximum session table contains32744 entries. Records and lookups use a
bounded linked list; workloads with large handle populations may need an
indexed representation. Local records retain borrowed owners only; provider
generation tombstones survive individual process teardown.

The [test driver](../tools/test-user-handles.py) runs ASan/UBSan HOST checks,
pinned Windows layout assertions and optional AROS compilation. It checks exact
published bytes, real shared locators, aliases, wrong type/stale rejection,
65534 generations without wrap, borrowed-slot validation and injected failures
at staging, publication and revocation. HOST mechanism evidence is distinct from QEMU consumption of the real RO table
by the Windows fixture and native Desktop/Message root ownership.

## Shared provider contract

Initialization copies explicit allocate/release operations and their trusted
Native context. Allocate returns a canonical complete index/generation together
with its ownership lease. Local bookkeeping is indexed by that returned index;
multiple process tables can consume one shared allocator without aliases.
Allocation/publication failure releases the acquired lease before returning.
Unusable canonical identities or a failed release poison the local shared store.

Revocation publishes inactive type0 before releasing the canonical lease. Local
owners remain inaccessible if provider release fails; stopped-client destruction
retries cleanup and reports failure rather than claiming a clean teardown.
Callbacks must be serialized, failure-atomic and valid through manager destruction.
Native service/client detach must follow USER manager cleanup, not precede it.

The HOST fixture supplies an explicit test provider. Two separate tables share
it to check distinct identities, private-owner lookup boundaries and reuse.
Injected allocation refusal leaves output/backing untouched; injected release
failure poisons the table and stopped-client cleanup releases the lease. The
production provider belongs to wincompat-aros's resident Native service.

## Client-owned objects

Server277/278 allocates/frees menu, icon, window-position, accelerator and input-
context identities (types2/3/4/8/17). These entries retain their own native token,
with no shared payload locator; guest object storage stays guest-owned. Native
window and hook types are rejected by this interface so a generic object cannot
impersonate a native window owner. All entries share the same allocator,
generations and publication policy. Typed free verifies that the selected entry
is client-owned. The stopped-process controller revokes remaining client entries
before checking that the USER table has drained and destroying its backing.

Requests use the pinned64-byte fixed server union, without extra data or reply
payload. The controller resolves the caller's thread identity from its native
channel registry before dispatch; no guest-supplied identity is accepted. Each
reply carries the actual allocation/free status and successful allocation handle.
These identities do not render icon pixels or create visible windows.


## Fresh foreign identity queries

get_user_handle_info is appended to the generated server protocol at opcode306,
with pinned request/reply layout checks and a matching ordinary wineserver
handler. WINE_AROS_GUEST Win32u retains the local current-process entry fast path;
foreign or missing entries query the Native canonical provider afresh. Temporary
entries contain copied PID/TID/type/generation and zero payload locator/id.
GetWindowThreadProcessId therefore revalidates a foreign complete generation on
each call rather than relying on a potentially stale local mirror.

The required provider query operation implements explicit Wine aliases and type
filtering without acquiring an owner pointer or lifetime lease. Native resolves
the trusted caller separately from the queried object's owner. Query fails if
the process table is poisoned. It does not grant foreign object mutation or
synchronous message delivery. Existing opcodes retain their indices; generated
protocol definitions and the guest profile must come from the same Wine source.
