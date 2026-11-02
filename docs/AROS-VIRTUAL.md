<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native reservation ledger

`dlls/ntdll/aros/virtual.c` owns the Wine host backend's private allocation
records. It delegates actual reserve, zero-page commit, decommit and acknowledged
release to callbacks supplied by the domain's native controller. It does not
implement another POSIX provider or substitute malloc for guest mappings.

The controller supplies a pool that excludes loader, TEB and mailbox mappings.
Reservations use64KiB allocation granularity; commit/decommit use4KiB pages.
MEM_COMMIT with a null base also reserves. Existing committed pages retain their
contents. Decommitted pages receive zero-filled backing on recommit, supplied
by the native callback contract. First-fit allocation reuses released holes.

Input/output pointers address native staging values, never Windows memory.
The NT dispatcher copies base/size values before calling this helper and copies
successful outputs back afterward. Protocol2 admission checks current-process,
ZeroBits=0, nonzero/distinct parameter addresses and supported operation flags.
The native controller binds callbacks to the owned AROS domain API.

The supported subset is private reserve/commit, page-range decommit and complete
allocation release with size0. Read/write, read-only and no-access are supported;
execute/guard/cache policies and additional allocation flags are explicitly
refused during allocation. Protection changes on committed pages also admit
execute/read through the native publication callback. Writable executable pages,
guard/cache policy, partial release and mapped-section allocation are unsupported. MemoryBasicInformation queries cover the tracked pool and
registered PE images. This is not a complete NT VM backend.

Every record survives until native release acknowledges retirement. A failed
commit rolls back newly committed pages without decommitting preexisting ones.
Failed rollback/release poisons the ledger: further operations fail, records
remain owned, and destroy can retry release. Initialize zeroed ledger storage;
initialization refuses a ledger containing live records. The native controller
serializes calls; this helper supplies no independent locking.

## Verification

```sh
python3 tools/test-virtual.py --wine ../Build/w-con-wine-source --out /ABS/FRESH \
  --sdk ../Build/wincompat-mem-timeout-candidate/bin/apple-aarch64/AROS/Developer \
  --cross ../aros-crosstools/bin/clang
```

The HOST fixture models callbacks with real byte storage and checks zeroing,
reservation independence, collisions, rounding, overflow, unsupported-policy
refusals, exhaustion, rollback and retained ownership after release failure.
ASan/UBSan run on the host; the optional AROS object compile does not execute
inside AROS. [Evidence](virtual-evidence.json) records this distinction. The linked runtime evidence separately qualifies four actual guest NT memory
calls, stack parameter copies and zero/recommit under coherent AROS/QEMU. Real Wine heap creation/allocation/free and image/heap queries also execute
under AROS, as recorded in [query evidence](query-evidence.json). Complete Wine
process initialization remains pending.


Protocol2 uses the scalar packet fields plus input base/size at byte96/104.
Success replies contain status/base/size at0/8/16. Pointer dereferences occur in
the guest address space; the native decoder sees only copied values. Guest null
or aliased parameter storage is rejected locally. Unmapped or read-only pointer
storage still faults the restricted context; NTSTATUS exception conversion is
not implemented and must not be claimed. General stack arguments, I/O buffers,
remote process operations and recursive dispatch require additional protocols.

## Memory information and image registration

`wine_aros_vm_query` rounds the queried address down to a4K page and returns
consecutive pages with equal state/protection, stopping at the allocation's
end. The original allocation protection is distinct from current page access.
Reserved pages report no current protection; committed no-access pages remain
MEM_COMMIT. Free gaps are reported only inside the controller's known pool.
Unregistered addresses outside that pool are unsupported, never guessed free.

`wine_aros_vm_register_image` copies per-page protections for a PE image already
published by the native controller outside the pool. It neither allocates nor
changes native mappings. Registered images report MEM_IMAGE with SEC_IMAGE
allocation policy and their current section protections. The controller must
forget the record before unmapping; change permissions through the ledger. Destroy releases
private allocations through callbacks and frees image metadata; native image
backing is owned by the enclosing domain, not by this registration. Duplicate,
overlapping, overflowing, misaligned and unsupported-protection registrations
fail. Live image metadata also prevents accidental reinitialization.

Protocol3 admits only current-process MemoryBasicInformation and validates output
capacity, null/overflowing ranges and overlap with the optional result length.
Success replies carry length48 in word1 and the48-byte Windows ARM64 structure
at byte16. The dispatcher copies it to the guest output buffer, then writes the
optional length in the guest root. No guest pointer is dereferenced natively.
Other classes, remote processes and invalid guest pointer exception conversion
remain unsupported. [HOST, replay and runtime evidence](query-evidence.json).

## Protection and loader relocation

NtProtectVirtualMemory uses protocol10: original arguments in words4..8,
copied base/size in words12..13. The current process is the only admitted target.
All three output ranges (base8, size8, old-protection4) must be non-null, numerically
valid and disjoint. Replies contain status, rounded base/size and old protection.
Copyback happens only on success, with a ULONG old-protection write.

The ledger rounds to4K pages and requires a fully committed range inside one
tracked private reservation or image. The old protection describes the first
page. NOACCESS/READONLY/READWRITE/EXECUTE_READ map to native access0/1/3/5.
A successful callback includes TLB invalidation and instruction publication;
changing permissions never replaces or zeroes backing. Equal-permission pages
need no callback. Metadata records each successful operation. A native failure
rolls back changed pages; rollback failure poisons the ledger, prevents further
queries/mutations and preserves ownership for teardown. Outputs remain unchanged
on any failure. Native operations must be serialized by the controller.

The integration copies the main PE without applying its relocation delta.
Wine's actual perform_relocations requests writable sections, fixes addresses,
and restores their original permissions. ntdll is separately relocated by the
bootstrap because its code must execute before Wine initializes the main module.
No executable/writable alias is introduced. A real relocation slot must be
checked before and after Wine runs; service-success logs alone do not prove it.

`tools/test-protect.py` checks image/private protections, rounding, mixed prior
permissions, memory-query consistency, refusal cases, rollback and poisoning
under HOST sanitizers; `test-virtual.py` retains the allocation regression.
[Protection and relocation evidence](protect-evidence.json).

## Read-only mapped data

`wine_aros_vm_register_readonly` registers controller-owned data as MEM_MAPPED
with PAGE_READONLY allocation protection. The existing view metadata list and
retirement function own these records alongside PE image records. Queries
preserve the distinction; attempted writable/executable upgrades fail with
SECTION_PROTECTION before any native change. NOACCESS/READONLY transitions
remain supported. [NLS consumer](AROS-NLS.md).


## Interpreted x64 memory

The reservation ledger takes an explicit execution mode. Native ARM64 refuses
PAGE_EXECUTE_READWRITE. The interpreted-x64 mode admits that logical Windows
protection for private allocations while committing Native pages read/write
and non-executable. Query and protection rollback retain the logical Windows
rights. Image registration and image W+X transitions remain refused. Native
operations receive only no-access, read, read/write or read/execute rights.
This mode is intended for the pinned interpreter, not an ARM64 JIT.

## JIT pages and NtAllocateVirtualMemoryEx (patch129)

When the kernel provides JIT pages (restricted API 34 with a JIT mode), the
controller sets `vm->jit` and PAGE_EXECUTE_READWRITE commits and protects as
native read+write+execute for ARM64 and x64 processes alike: genuinely RWX on
VM guests, switched between writing and executing on the faulting access on
Apple silicon. Without JIT pages the interpreted-x64 mode keeps native data
pages and native ARM64 refuses the protection. Image RWX stays refused.

NtAllocateVirtualMemoryEx is served for the current process. The guest copies
up to four MEM_EXTENDED_PARAMETER records into the packet; only the attribute
flag MEM_EXTENDED_PARAMETER_EC_CODE is admitted, on executable protections,
and a successful call reports it back so the controller marks the range in
its ARM64EC code bitmap. Address requirements, NUMA nodes and other records
return STATUS_NOT_SUPPORTED. NtFlushInstructionCache for the current process
cleans and invalidates by address in the guest, which EL0 may do on AROS.

## Lazy commit (patch131)

With restricted API 34 the controller sets `vm->lazy`: MEM_COMMIT charges
private pages without backing them, as Windows does, and the first access
backs each page through the kernel's fault repair. The bootstrap's repair
asks the controller (command 40), which calls `wine_aros_vm_demand`: a page
committed with an accessible protection is committed natively with that
protection (EXECUTE_READ through a published transition, EXECUTE_READWRITE
as a JIT page); reserved, NOACCESS and unknown pages decline the repair and
reach Wine as an access violation. Protection changes and decommits of
unbacked pages only update the ledger. FEX commits whole reserved regions
when it first touches them and relies on this.

## High window (patch133)

With restricted API 34 the controller adds the kernel's high window
[0x1000000000,0x2000000000) to the pool. Top-down reservations prefer it and
bottom-up ones the main window; ARM64EC code ranges stay in the main window,
which the EC code bitmap covers. FEX reserves about 784 MiB per thread for
its lookup caches.

## Processor number (patch130)

NtGetCurrentProcessorNumber returns the CPU that executed the restricted
thread-info call (API 34), a hint as on Windows.
