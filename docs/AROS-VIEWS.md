<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Private image views on AROS

Patch0015 implements NtMapViewOfSection and NtUnmapViewOfSection for complete
anonymous SEC_IMAGE snapshots in the current process. The admitted initial
shape has no requested base, extent, offset, ZeroBits, CommitSize or allocation
flags; ViewShare and PAGE_EXECUTE_READ select the loader path. Unsupported
shapes fail explicitly. This does not implement shared writable PE sections,
copy-on-write, arbitrary fixed-address mappings or general mapped data files.

Protocol12 first prepares a native-owned writable/non-executable view. The
controller returns an internal PENDING reply containing base, size and token.
The guest dispatcher requests consecutive224-byte chunks, checks lengths, and
copies them in its own address space. It then requests publication. Only
successful publication writes the final base/size to the Windows caller and
returns NT success. Tokens are monotonic, process-local and bound to the trusted
native channel. Repeated, reordered, foreign and premature requests are refused.
The staging bytes must be independent of the section-handle lifetime.

The native provider copies the PE without relocations: Wine loader.c
build_module/perform_relocations owns DLL relocation. It commits pages RW,
then applies final RO/RW/RX/NOACCESS permissions through the kernel publication
API and registers MEM_IMAGE metadata in the VM ledger. No executable writable
page is admitted. Native VAs are numeric, never dereferenced by the controller.
Private views remain process-owned after section close; unmap accepts an
interior address and retires native mapping and metadata before freeing storage.
Failed release retains ownership for teardown retry. Failed copy or publication
attempts retirement; an unretired pending view blocks another prepare on its
channel and remains owned for cleanup.

`tools/test-view.py` exercises snapshot lifetime, partial transfers, publication
ordering, foreign requests, invalid arguments, unmap, copy/publication failures,
release retry and token uniqueness with sanitizers. Its provider simulates native
mappings; AROS mapping evidence is separate. Native admission uses a dedicated
image region, with64 MiB per-view bound and no address recycling in a process.
Unmapped output-pointer exception conversion remains separate work.
