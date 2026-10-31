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
The NT dispatcher must copy arguments before calling this helper and copy
successful outputs back afterward. Current-process and ZeroBits=0 admission
belongs to that adapter. The helper is not wired to that path yet.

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
inside AROS. [Evidence](virtual-evidence.json) records this distinction. Guest
NT calls, heap creation and complete Wine process initialization remain pending.
