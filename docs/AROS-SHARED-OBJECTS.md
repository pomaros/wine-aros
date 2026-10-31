<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Shared-session object store

The compatibility session has one allocator, identifier sequence and publication
owner for shared objects. The class provider borrows this store. Other object providers borrow that same
owner rather than maintaining overlapping cursors or independent identifiers. The allocator is a Wine backend library and does
not duplicate OS memory management or replace the native API31 backing.

A slot has the pinned16-byte shared_object_t sequence/id wrapper and at least
544 payload bytes, enough for the complete shared union. Capacity is aligned to
eight bytes and bounded to64KiB per write. Slots are allocated after the actual
session header, within the fixed admitted section extent. Exhaustion returns
NO_MEMORY; growing that section is separate work. Native bookkeeping pointers
are never published. Guest locators use only a byte offset and monotonic id.

All native owners serialize calls. Publication stores an odd atomic sequence,
then id and zero-padded data, then the next even sequence. The callback provides
release ordering and aligned atomic eight-byte writes; a refused initial word
write must leave memory unchanged. Failure after publishing odd poisons the
entire store and requires process termination before guest clients resume.

Update preserves an active object's id. Release publishes id0 and advances the
sequence before an owner discards its reference. Reuse preserves that sequence,
assigns a fresh session-wide id and clears the complete retained capacity, so a
shorter payload cannot expose bytes from its previous owner. A native slot
pointer belongs to one owner and becomes invalid after release; it is not a
persistent handle. Foreign and duplicate releases are refused. Identifiers and
sequences cannot wrap. Destruction runs only after clients stop, invalidates
remaining active slots and frees bookkeeping even on poison.

The class lifecycle no longer owns an arena or reusable slot list. Its class
records own atom references and a borrowed active slot. Removing a class
invalidates the slot before releasing atoms. Session cleanup releases every
class owner before destroying the store and closing the backing.

HOST tests mix a real class owner and another payload owner, checking nonoverlap,
independent lifetime and shared identifiers. Store tests cover cross-size reuse,
zeroed tails, update, foreign/duplicate refusal, id/sequence limits, bounded
extent and each publication failure. PE assertions bind the common wrapper and
class/desktop/queue payload sizes to pinned Wine headers. The AROS/QEMU class
fixture checks the actual read-only shared bytes on three Windows threads and
preserves station/registry/TLS/DLL/W-CON regressions with no active slots at
teardown. The [desktop provider](AROS-DESKTOP.md) also uses this store. Queue protocols
and an interactive GUI require separate implementation and qualification.
