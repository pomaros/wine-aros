<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Guest ARM64 user callbacks

The opt-in Win32u guest profile binds `KeUserModeCallback` to the guest-local
`__wine_aros_user_callback` helper. Link `dlls/ntdll/aros/guest_callback_arm64.S`
inside that guest module. It enters the genuine ntdll KiUserCallbackDispatcher,
which reads PEB.KernelCallbackTable. Both normal callback return and explicit
NtCallbackReturn use the AROS dispatcher to restore the saved caller.

The per-thread chain occupies Wine-private TEB cpu_data[15], offset0x368 inside
GdiTebBatch; the native request mailbox remains at0x378. This reservation applies
only to the AROS ARM64 profile. New threads receive zero-filled TEBs. Each224-byte
frame saves x19–x30, the ABI-preserved halves of v8–v15, the previous chain head
and the caller's return-pointer/length destinations. Nested frames restore their
own caller and chain head. The syscall selector preserves NZCV for ordinary
native transport calls.

Argument bytes are copied below the saved frame and a32-byte header matching
Wine's ARM64 callback dispatcher. Admission checks the callback index (below256),
callback-table entry, required pointers and available committed stack. Pointer
access occurs in the Windows address space. Non-null invalid pointers can fault;
conversion to NTSTATUS and exception unwinding through the helper are not
implemented. Returned callback data has Wine's transient callback-stack lifetime:
consume it before another call reuses that stack. Native services never receive
or dereference these callback pointers.

NtCallbackReturn without a live frame returns STATUS_NO_CALLBACK_ACTIVE. Refused
entry leaves the chain and output destinations untouched. The helper does not
provide native-to-guest scheduling, APCs, exception unwind, a server transport or
window creation. These are distinct contracts, not consequences of this path.

## Reproduction and scope

The wincompat-aros builder `tools/build-wgui-callbacks.py` links the actual helper
into a Windows ARM64 fixture importing the original ntdll dispatcher and
NtCallbackReturn. Its native run uses the matching AROS dispatcher. The fixture
checks explicit and normal returns, nested copied arguments, restored per-thread
chains, invalid requests and stack exhaustion. The original console workload
provides file/output/exit/resource assertions; its two workers also execute the
nested path. This uses a controlled callback table, not user32 window procedures.
See wincompat-aros/docs/desktop/callback-evidence.json for exact execution scope.
