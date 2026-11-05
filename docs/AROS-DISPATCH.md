<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Restricted ARM64 NT dispatch

The AROS backend runs the PE thunk and dispatcher inside the isolated domain.
The native service controller receives copied packets, never a native pointer
to a Windows argument. The transport uses the qualified W-MEM SUBMIT/COLLECT
operations and their ownership, cancellation and output-lifetime checks.

`dlls/ntdll/aros/dispatch_arm64.S` is included in the immutable bootstrap image.
Its relocated guest address is written into the real ntdll PE export
`__wine_syscall_dispatcher` before executable publication. This entry is not a
replacement for Wine's PE functions or process loader.

The Wine ARM64 thunk supplies the syscall number in x8, the caller's return
address in x9 and the thunk continuation in x30. The dispatcher restores the
caller address into x30 and returns to the thunk continuation. It preserves
x18, nonvolatile integer registers, SP and NZCV; it does not touch SIMD/FP state.
It needs 224 bytes of guest stack, aligned to sixteen bytes. The private
TEB syscall-frame pointer at offset0x378 identifies a per-thread mailbox in
a committed dynamic region. Fixed thread stacks are not admitted service
buffers. Each active thread needs its own mailbox; a shared mailbox would race. A rejected
submission returns STATUS_UNSUCCESSFUL. Context restoration, APC dispatch and
nested/reentrant NT dispatch need additional implementation.

The 256-byte request contains little-endian 64-bit words:

| Offset | Value |
|---|---|
| 0 | Service opcode 3 |
| 8 | Wine syscall number |
| 16 | Protocol:1 scalar,2 VM parameters,3 VM query,4 directory open,5 volume query,6 counted registry names,7 system output |
| 24 | Original guest stack address |
| 32–95 | Arguments x0 through x7 |
| 96–111 | Protocol2: base/size; protocols4/6: root handle/attributes; protocol1: zero |
| 112–255 | Protocol-specific copied fields/payload; zero for scalar and VM requests |

Reply word zero is NTSTATUS. Addresses in a request are untrusted numeric guest
addresses. The controller must not dereference them. General stack arguments and buffer copying require additional protocols.
Protocol2 supports NtAllocateVirtualMemory and NtFreeVirtualMemory base/size
parameter copies in the guest root; see [the VM backend](AROS-VIRTUAL.md).
The diagnostic controller implements NtYieldExecution using AROS's scheduler;
the optional VM backend binds private allocation/free to the domain controller.
An unknown service number is rejected. This does not implement the
remaining file/thread/virtual-memory services required for Wine process initialization.

The integration diagnostic and runtime receipts belong to private wincompat-aros.
Qualification must exercise the actual ntdll thunk, its return convention,
service replies and complete domain teardown. A compiled dispatcher is not
runtime qualification or full W-CON acceptance.

Protocol3 handles NtQueryVirtualMemory MemoryBasicInformation. Reply word1 is
48 and bytes16..63 hold the result; the dispatcher writes it and the optional
length only on success, preserving the same thunk return and nonvolatile ABI.
The copied native adapter validates the output shape before any guest stores.
See [query evidence](query-evidence.json) for real image/heap calls under AROS.

## Directory-service packets

Patch0006 adds protocol4 for counted UTF-16 NtOpenFile inputs and successful
handle/IO_STATUS_BLOCK outputs, protocol5 for FileFsDeviceInformation output,
and scalar NtClose dispatch. [The directory contract](AROS-FILES.md) defines
bounds, pointer handling and deliberately unsupported shapes. The assembly
preserves the existing stack/register return convention and uses the same
per-thread admitted mailbox. No native code dereferences a Windows pointer.

## Fragmented registry names

Protocol6 handles NtOpenKey and NtQueryValueKey with native-owned counted-name
assembly. See [registry and shared handles](AROS-REGISTRY.md) for framing, bounds,
copyback, cancellation and profile semantics. Its128-byte chunks accommodate
names larger than one service packet without exposing guest pointers to native
code. File/directory protocol4 retains its smaller one-packet bound.

## System-information output

Protocol7 supports bounded system-information output and optional ULONG length.
The Wine-version extension uses actual pinned version/build and native OS
metadata. [Contract and short-buffer behavior](AROS-SYSTEM.md). Other system
classes are explicitly unsupported. Separate protocol8 supplies
[current-user identity](AROS-TOKEN.md); protocol9 supplies
[process image information](AROS-IMAGE-INFO.md). These bounded classes do not
imply complete token/process/system-query support.

## Virtual protection copyback

Protocol10 copies input base/size values and returns page-rounded base/size plus
ULONG old protection for NtProtectVirtualMemory. All outputs are written only
on success. The [native ledger](AROS-VIRTUAL.md#protection-and-loader-relocation)
checks ownership, committed pages, output aliasing and supported protections,
and delegates real permission/publication changes to the domain controller.

## Context continuation

Protocol14 checks full NtContinue requests and requires an explicit alert
provider when requested. After collection, the guest converts the Windows
context and uses generic API30 restoration. Success transfers execution;
partial/debug contexts and APC delivery remain unsupported.
[Register selection, provider contract and tests](AROS-CONTEXT.md).

## ntdll debug output

The native ntdll Unix handle is0. The loader assigns the mapped x86 ntdll
handle1, selecting its explicit32-bit parameter schema. These reserved handles
are separate from tagged crypt32/ws2_32 helper capabilities. Operation2 copies
debug text through protocol1/opcode0x1001 in192-byte chunks and returns the byte
count; an empty write sends no chunk. Other ntdll Unix operations are refused.
Native arguments contain pointer64/length@8; WoW64 arguments contain
pointer32/length@4. The unmodified translator forwards the original arguments;
neither pointer-value heuristics nor thread bitness choose the schema.
