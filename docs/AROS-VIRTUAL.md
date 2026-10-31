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
refused. Partial release, mapped sections, virtual-memory query and protection
changes require additional implementation. This is not a complete NT VM backend.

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
calls, stack parameter copies and zero/recommit under coherent AROS/QEMU. Heap
creation and complete Wine process initialization remain pending.


Protocol2 uses the scalar packet fields plus input base/size at byte96/104.
Success replies contain status/base/size at0/8/16. Pointer dereferences occur in
the guest address space; the native decoder sees only copied values. Guest null
or aliased parameter storage is rejected locally. Unmapped or read-only pointer
storage still faults the restricted context; NTSTATUS exception conversion is
not implemented and must not be claimed. General stack arguments, I/O buffers,
remote process operations and recursive dispatch require additional protocols.
