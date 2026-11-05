<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Image and shared data views on AROS

Patch0015 implements NtMapViewOfSection and NtUnmapViewOfSection for complete
anonymous SEC_IMAGE snapshots in the current process. The admitted initial
shape has no requested base, extent, offset, CommitSize or allocation flags;
ViewShare and PAGE_EXECUTE_READ select the loader path. Image views accept
ZeroBits counts1–21 or contiguous inclusive address masks of at least65535.
The provider must return a complete image below that limit; a high placement
is retired before copy or publication. Raw/shared data mappings reject ZeroBits. Unsupported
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

## Mapped-file identity

Patch0016 compares registered image provenance for NtAreMappedFilesTheSame.
Missing/free addresses return INVALID_ADDRESS; private allocations return
CONFLICTING_ADDRESSES. Two addresses in one image return success. Different
images involving an explicit bootstrap system image return NOT_SAME_DEVICE,
matching Wine's system-view distinction. Other published views compare their
retained section/file backing through the native identity callback.

Views acquire a section reference before preparing their native mapping, release
it on prepare failure or acknowledged retirement, and retain it across Windows
section-handle closure and failed native release. The file lease therefore
outlives every view. The native provider compares DOS locks from actual file
handles; paths and byte equality are not identities. A missing or mismatched
identity provider returns NOT_SUPPORTED, never a guessed success.

HOST tests distinguish a hard link from an equal-byte separate file using
actual device/inode identity after all public handles have closed. View tests
cover same-image, system-image, private-allocation and missing-address cases.
AROS evidence covers one actual DOS-to-DOS inequality as well as system-image
comparison and kernel32 relocation; positive native alias identity remains
separate. [Integration evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/identity-evidence.json).

## Read-only shared data views

The shared-section provider maps retained native backing directly; the ARM64
transport publishes base/size without a writable guest copy phase. Each view
owns its section reference until acknowledged native unmapping. Read access
and PAGE_READONLY are required. Zero requested size selects the remainder of
the section; offsets must be 64 KiB aligned, lengths round to pages and may
not exceed the section. Requested addresses and allocation flags are refused.
Both inheritance values are accepted for the current process; process creation
and inherited view duplication are separate work.

The native integration reserves the backing extent, attaches that backing and
commits only the selected pages read-only. Prefix/suffix reservations prevent
access outside partial views; their hidden reservation metadata is not exposed
as a Windows allocation. The visible range is registered MEM_MAPPED and cannot
be upgraded to write or execute. This uses extra virtual address space for
partial views, with the same bounded arena and no recycling as image views.
Guest invalid-pointer exception conversion and general file-backed sections
remain outside this profile. Initial zero reads do not qualify concurrent
server updates, class allocation or session seqlock semantics.


## Writable anonymous shared views

The shared-view callback receives explicit Windows protection and allocation
flags. Data views admit PAGE_READONLY or PAGE_READWRITE when the handle grants
the corresponding access. MEM_TOP_DOWN requests use the Native controller's
descending shared-view address range. Other allocation flags are refused.
The controller attaches the actual shared backing, commits pages with Native
read or read/write access, and registers MEM_MAPPED metadata. Writable mappings
may switch between no-access, read and read/write; executable promotion is
refused. The readonly session mappings cannot gain write rights.

## NLS sort and normalization data

NtGetNlsSectionPtr maps sortdefault.nls for type9/id0 and normalization files
for type12/forms1,2,5,6,13. Each mapping follows the same copied snapshot and
publication protocol as locale/case/codepage data. Unknown forms are refused
before invoking the data provider. Files come from the pinned Wine NLS source;
missing data produces a failure rather than a synthetic table.
