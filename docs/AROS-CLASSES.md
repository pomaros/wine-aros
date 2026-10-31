<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native Wine class objects

The process-local class provider handles the pinned Wine create_class203 and
destroy_class204 requests over the existing copied server channel. It uses the
existing user atom table for versioned and base names, independent references,
case-insensitive matching and integral atoms. Names, styles, instance values,
class/window extra lengths and opaque client pointers follow the pinned
server/class.c contract. Class extra bytes start at zero. Invalid lengths and
duplicate registrations fail; local classes precede global classes and instance
matching follows the Win32 upper-bit rule. Window-owned class counts and
set/get_class_info require the window provider and are separate work.

Shared storage contains the actual shared_object_t sequence/id wrapper and
class_shm_t payload. The Windows layout gate asserts every encoded offset and
request identifier. Native pointers and compiler struct padding never enter the
backing. The [session-wide store](AROS-SHARED-OBJECTS.md) owns slot allocation,
reuse, publication and identifiers for all object providers. Class records own
atom references and borrow an active slot; they do not maintain a second arena.
Free slots retain their sequence and may serve smaller payloads after complete
zeroing. Exhausting the explicit section extent returns NO_MEMORY.

Publication stores an odd atomic64-bit sequence, then ID and data, then the next
even sequence. Native write_shared supplies atomic aligned eight-byte writes
and full fences. Readers use Wine's sequence/recheck convention. Destruction
publishes ID zero before releasing either atom reference. Reuse changes the
identity and advances the sequence, rejecting stale locators. Failure after
publishing odd poisons the session: the native controller refuses to resume
clients. Teardown releases ownership only with all guest clients stopped.

The integration profile requires --wine-server-classes, --wine-server-atoms,
--wine-server-transport and --wine-shared-session. Its backing uses the existing
API31 core and real read-only Wine section views. It does not initialize the
Win32u DLL, create native windows or share a server between processes.

The HOST suite exercises actual encoded backing, atom/refcount drain,
versioned names, duplicate/instance matching, local/global precedence, zero
extras, invalidation/reuse and failure at every publication write. A separate
Windows ARM64 fixture sends genuine SERVER_START_REQ requests, maps two real
RO views, observes created data and invalidated IDs, and retains the W-CON
file/thread/stdout/exit workload. Runtime evidence belongs to
wincompat-aros/docs/desktop/class-evidence.json. Serial observation after server
replies does not establish a stress test of readers racing a writer on the same
object; that is a separate concurrency gate.


## Window-owned class references

The private class_acquire API resolves the same registered atom and module
instance rules as destroy_class. It returns a counted native class reference
and an immutable copied view containing the real shared id/offset, base atom,
local flag and window-extra size. The caller matches every acquire with a
release after its window stops using that metadata. Versioned classes must be
looked up by the registered version atom; the reply's base atom can differ.

A class with window references rejects destroy_class with the pinned
ERROR_CLASS_HAS_WINDOWS encoding and leaves atoms, shared bytes and client
pointer ownership unchanged. Manager destruction preflights every class and
refuses before mutation if any window references remain. Windows must drain
before classes even during poisoned-session cleanup; releasing existing native
references remains possible after poison. Unknown acquisitions do not alter
outputs. A release validates membership and a positive reference count.

This API prepares actual window ownership. HOST tests retain two references,
check no writes/atom releases on a busy destroy, verify manager teardown refusal,
release them separately and then exercise real invalidation. No native HWND is
created by this API or its HOST test.
