<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native local unique identifiers

NtAllocateLocallyUniqueId uses copied protocol28: original numeric output in
word4, NTSTATUS in reply word0 and the full64-bit LUID in word1 after success.
The guest dispatcher writes the eight bytes in the guest root. Null/overflowing
addresses fail before consuming an identifier. Missing providers return
NOT_SUPPORTED; exhaustion propagates LUIDS_EXHAUSTED; a provider reporting
success with zero is rejected. Errors publish no identifier. Arbitrary guest
mapping faults still require the separate Windows exception bridge.

The native controller uses utility.library51 GetUniqueID64 rather than a
per-controller counter. The library resident owns one counter for the boot;
its shared semaphore serializes allocation across native tasks/processors.
Values start above the entire32-bit legacy range, avoiding reserved low LUIDs.
Exhaustion is sticky, so wrapping cannot reissue an earlier identifier. The
utility resident does not expunge when a caller closes its library reference.
No new shared POSIX provider, disk-backed counter or Windows-side random ID
is introduced. Generic utility sources belong to aros-core; the Wine-specific
status/copy bridge belongs to this patch queue.

The native diagnostic prepares two tasks pinned to distinct processors, gives
each4096 allocations through separately opened library references, joins both
and checks monotonicity and disjoint sequences. Its persistent counter is OS
service state; caller tasks, CPU masks and library references must be released.
The real Windows fixture allocates from main and two workers, compares48 IDs,
checks per-thread monotonicity, unaligned output and null-pointer refusal.
HOST tests cover bridge errors and counter boundaries separately. Compilation,
HOST provider injection, native SMP execution and actual Windows execution
require distinct receipts; preparation of these tests is not a native pass.


The coherent QEMU qualification covers both native processors and genuine
Windows main/worker calls, with all previous console/GUI prerequisite gates.
Its SDK remains pinned to the qualified core commit; public integration adds
only README/license comments, checked separately. Two independent interactive
applications and presentation remain separate acceptance. Evidence is indexed
in wincompat-aros/docs/desktop/luid-evidence.json.
