<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native USER handle ownership

server_user.c owns USER identities separately from the NT handle table. A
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
at generation0xfffe is retired permanently, preventing full stale-handle revival.
The maximum session table contains32744 entries. Records and lookups use a
bounded linked list; workloads with large handle populations may need an
indexed representation. Retired entries consume capacity until process teardown.

The [test driver](../tools/test-user-handles.py) runs ASan/UBSan HOST checks,
pinned Windows layout assertions and optional AROS compilation. It checks exact
published bytes, real shared locators, aliases, wrong type/stale rejection,
65534 generations without wrap, borrowed-slot validation and injected failures
at staging, publication and revocation. HOST mechanism evidence is distinct from QEMU consumption of the real RO table
by the Windows fixture and native Desktop/Message root ownership.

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
