<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Process-wide dynamic TLS clearing

The backend handles NtSetInformationThread with the current-thread pseudo-handle,
ThreadZeroTlsCell10, an ULONG index and length4. The requested index is cleared
in every bound live process TEB. Ordinary slots0..63 and expansion slots64..1087
follow the pinned Wine virtual_clear_tls_index contract. Other thread handles
and information classes return NOT_SUPPORTED; malformed length/index and null
argument storage are refused. The ARM64 transport normalizes both32-bit scalar
arguments before publication.

## Ownership and publication

Protocol21 begins by returning a channel-bound monotonic token and the actual
guest ntdll RtlEnter/LeaveCriticalSection addresses. These are guest code
addresses resolved from the validated ntdll image. The guest acquires PEB.LoaderLock
before asking for a thread snapshot. Holding this recursive lock excludes
LdrShutdownThread's expansion-slot free/null sequence and handles DLL-detach
reentrancy. Nested NT calls needed by lock acquisition occur before the native
exclusive transaction begins.

The controller snapshots bound live thread metadata, adds one counted suspension
per peer and waits for actual PARKED/SUSPENDED acknowledgement. Existing counts
and independent wait reasons are preserved. While the exclusive transaction is
live, native integration defers peer requests, thread publication and TEB
retirement. A bound thread cannot lose its TEB mapping during the guest write.
Expansion storage cannot change through a resumed peer or deferred VM request.

The guest receives at most28 numeric TEB addresses per reply and performs the
stores in its own address space. Absent expansion arrays are skipped. A barrier
orders clearing before each acknowledgement. No native service dereferences a
guest pointer. The controller resumes peers only after the last batch is
acknowledged; the guest then releases LoaderLock and returns NT status. All
SIMD registers, FPCR/FPSR and the transport's NZCV state survive the RTL calls.

## Cancellation and failures

One grant per channel is allowed. Foreign/stale tokens and malformed cursors
are refused. Cancellation from the owner's stopped native request may retire
its lease; external cancellation requires a stopped or retired owner. Native
integration must honor this precondition for cancel/destroy. It must not call
cleanup concurrently with a guest that can still perform an exposed write.

Unexposed grants/park waits have a bounded control deadline. An expired exposed
batch with a live owner fails closed: peers and mapping leases are retained,
so the native controller must fail-stop rather than resume normal dispatch.
Owner retirement permits cleanup. A failed owned suspension release also
requires fail-stop. Teardown runs after guest clients have stopped and leaves
no grants, exclusive transaction or deferred native work.

## Evidence and limits

The HOST sanitizer suite exercises35 real registry entries, multi-batch cursor
acknowledgement, delayed park acknowledgement, preserved pre-existing suspension
counts, refusal, freeze rollback, timeout/owner retirement and cancellation.
AROS objects, ARM64 transport assembly and actual Wine layout assertions are
separate build checks. The PE test uses ordinary and expansion values in main
and two workers, clears the highest expansion index, and checks scalar padding,
SIMD/FP/NZCV preservation and the genuine Win32u load/export/query/unload path.
It retains the original console file/thread/stdout/exit workload.

The coherent AROS/QEMU gate does not qualify arbitrary invalid-pointer exception
conversion, queued loader-lock contention, faulted-copy recovery or a stress test
of every creation/retirement interleaving. Those remain separate gates. Generic
SMP park acknowledgement comes from the existing core API31 cohort.
[Integration evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/tls-evidence.json).
