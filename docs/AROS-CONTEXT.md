<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# ARM64 context continuation

Protocol14 admits `NtContinue` with `CONTEXT_ARM64_FULL`, optionally including
`CONTEXT_ARM64_X18`. The controller receives only the numeric address, flags
and alertable BOOLEAN; it never dereferences the Windows context. Unsupported
partial/debug register sets fail explicitly. Invalid pointers which fault in
the guest require the separate NT exception translation work.

An alertable request requires an explicit provider check for the current
service channel. No provider means NOT_SUPPORTED. A pending APC is neither
consumed nor silently discarded: delivery is unsupported and the provider must
refuse restoration. The initial process profile admits no successful user-APC
producer (queue calls, asynchronous I/O and timer APCs are unsupported); its
provider checks the live native thread and observes an empty queue by that
profile's construction. Admitting a producer requires serialized queue checking
and actual APC delivery; this implementation does not establish general APC
semantics. FALSE skips the alert check, as in Wine.

After collecting a successful admission reply, the guest copies registers into
an800-byte generic ARM64 context on its own stack. Integer selection preserves
x18 unless the X18 flag is present, matching pinned Wine. Scalar loads preserve
SIMD state during conversion. API30 RESTORE_CONTEXT performs the actual transfer
through exception return; success never returns to the dispatcher. Rejection
returns STATUS_INVALID_PARAMETER through the ordinary Wine thunk. Kernel-owned
TLS/root and exception metadata are never taken from Windows CONTEXT.

The generic record includes31 GP registers, SP, PC, NZCV,32 full SIMD registers,
FPCR and FPSR. Source memory, PC, SP and PSTATE are checked in the generic kernel.
The initial provider cannot restore a context while a native service, callback,
fault or wait is active. Guest callers must synchronize context memory against
concurrent writers. NtContinueEx, partial contexts, debug registers and
NtSetContextThread are separate unsupported surfaces.

`tools/test-context.py` checks controller admission, BOOLEAN width, missing
providers, pending-APC refusal without consumption, error propagation, flags
and message clearing under HOST sanitizers; it also verifies pinned Windows
layout and optionally compiles an AROS object. These checks do not execute
exception return. The [QEMU evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/context-evidence.json)
records the separate generic register test, actual Wine FULL restoration with
distinct GP/SIMD/FP/NZCV values and x18 preservation, and the unmodified console
path to NtCreateFile. Explicit X18 replacement is admitted by HOST checks;
the Wine runtime capture covers FULL with X18 unselected. Neither observation
qualifies APC delivery, file I/O, Windows threads or complete shutdown.
