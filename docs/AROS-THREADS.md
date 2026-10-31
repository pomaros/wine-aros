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
both native startup and the requested suspension before invoking it. The registry
has no thread creation transport or scheduler. Pending members count toward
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
