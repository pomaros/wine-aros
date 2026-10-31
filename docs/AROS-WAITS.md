<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Retained object waits

Protocol19 serves NtWaitForSingleObject(4) and NtWaitForMultipleObjects(0x5b)
for up to16 distinct event/thread or explicitly attached typed waitable handles. The controller validates and retains
all objects with SYNCHRONIZE access before evaluating a predicate. WaitAny
returns the first ready index. WaitAll checks every object before consuming any
auto-reset event; manual events remain signaled. Public handle closure does not
invalidate an already registered wait.

The initial profile supports non-alertable immediate polls, infinite waits and
relative Windows100ns timeouts. Absolute deadlines and APC delivery refuse.
Relative duration rounds up to microseconds and begins at serialized service
admission; overflow refuses. An initial satisfied predicate succeeds even for
an immediate poll. Pending waits use an immutable absolute deadline in the same
monotonic microsecond epoch as restricted CLOCK/WAIT_FOR. At/after expiration,
timeout wins over a newly observed signal. Once terminal, a result cannot be
replaced by a later signal or timeout.

The guest captures its channel and wake generation before registration. After
collecting STATUS_PENDING it parks with WAIT or WAIT_FOR, using the remaining
duration. After any return it captures a fresh generation before collecting the
retained result. A kernel wake is notification only; it does not imply a Windows
wait predicate succeeded. The generation closes the signal-before-park window.
Repeated collections preserve the original deadline rather than restarting it.

The controller serializes predicate evaluation, event consumption and timeout
completion. Each terminal record wakes its owner once, retaining references
until collection or cancellation. Failed wake delivery preserves the result
and retries without consuming an auto event again. Each channel has at most one
outstanding wait; IDs are monotonic and never reused. Native thread retirement
cancels its outstanding wait. Process teardown releases all remaining records.

The AArch64 native bridge reads CNTVCT/CNTFRQ in the API30 CLOCK epoch. POSIX
CLOCK_MONOTONIC/GetUpTime has a different origin and cannot be substituted in
these absolute reply deadlines. Other native targets must supply a matching
clock/wake provider rather than assume this architectural-counter profile.

Run tools/test-wait.py with a clean patched Wine checkout, fresh output,
Windows ARM64 clang and optional coherent AROS SDK/cross compiler. HOST sanitizer
tests cover predicates, retention, timeout races, late signals, failed-wake
retry and teardown. The native exploratory capture observes two created/resumed
workers and one successful event-wait return followed by worker return0 and
ThreadAmILastThread. It does not qualify both worker exits, native WaitAll,
stdout or full process shutdown. Evidence lives in wincompat-aros.


The optional extra_acquire callback admits another native handle type through
a retained capability with probe/commit/release operations. Probes include the
number of earlier aliases in a WaitAll, allowing recursion limits to be checked
before any mutation. [Mutants](AROS-MUTANTS.md) acquire ownership only on commit;
abandoned results propagate through WaitAny/WaitAll. [Queue handles](AROS-QUEUES.md)
retain their private manual-reset event through the same callback contract.
The base waiter has no dependency on their implementations. A broken native
commit contract fails before guest completion rather than returning a partial
WaitAll. Wrong-type handles still fail admission.
