<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# AROS sections

Patch0014 implements anonymous SEC_IMAGE creation with an existing read-only
file. Protocol11 copies optional MaximumSize (zero for the supported complete
image shape), returns a typed section handle, and marshals image metadata with
an optional SIZE_T return length. Pointer accesses occur in the guest root.
Malformed numeric ranges and unsupported access/options are refused; unmapped
pointer-to-NTSTATUS exception conversion is separate work.

The section snapshots actual backing through retained file reads, handling
partial reads and premature EOF. Admission is bounded to64 MiB. The native
validator checks the complete PE and supplies preferred base/image extent;
image_info.c derives SECTION_IMAGE_INFORMATION from the validated bytes.
Snapshot and file lease survive the original handle close. Final reference release frees
both; map views require independent ownership before outliving that handle.
The native getters are borrowed and are not guest pointers.

`tools/test-section.py` checks snapshot content, partial reads, bad images/EOF,
unsupported shapes, metadata, short and overlapping outputs, stale handles and
exact resource lifetime under sanitizers. It also checks Windows layouts and
optionally cross-compiles AROS objects. The test validator is a stand-in; actual
integration uses the full PE parser and real DLL files.

[AROS runtime evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/section-evidence.json)
confirms Wine create/query, file close and subsequent map request. Mapping,
console execution and complete process shutdown are separate requirements.


Named shared data sections retain an opaque native backing lease. The namespace,
open handles and independent mapping owners retain references; the final release
invokes the provider callback. Mapping owners must acknowledge native unmapping
before releasing their section reference. No native pointer is returned to Wine.
The native provider owns backing destruction and its acknowledgment.

Each handle stores its own access grant. Querying either BasicInformation or
ImageInformation requires SECTION_QUERY. BasicInformation returns the real size,
SEC_COMMIT for data or SEC_IMAGE for images, a null BaseAddress and zero padding.
Data sections refuse ImageInformation with STATUS_SECTION_NOT_IMAGE. Read-only
session sections grant QUERY and MAP_READ only. Private image-view admission
checks read/execute rights. A [separate shared-view path](AROS-VIEWS.md#read-only-shared-data-views)
maps data backing directly read-only with retained ownership.

The native session profile uses the pinned server/mapping.c initial allocation:
session_shm_t plus512 object_shm_t entries, rounded to4K. The PE layout gate checks
both type sizes against server_session.h. This supplies backing geometry, not
class objects, seqlocks or user handle entries. [Native open/query evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/named-section-evidence.json)
covers three Windows threads, separate handle grants, closure and full console
regression. It does not qualify shared mapping or GUI initialization.


## Readonly file data snapshots

Anonymous SEC_COMMIT/PAGE_READONLY sections can retain a whole immutable file
snapshot independently of PE validation. They grant query/map-read rights only;
image information queries report SECTION_NOT_IMAGE and basic information reports
SEC_COMMIT with the page-rounded extent. File references survive closing the
original handle and remain owned until all section handles/views retire.

The raw view producer copies file bytes with zero page padding, transfers the
complete staged view, then publishes real readonly MEM_MAPPED storage. It uses
a distinct callback from executable PE images and shared session backing.
Write/execute promotion is refused by the readonly VM registry. Only whole-file
views at offset zero are supported; concurrent writer coherence, partial/offset
views and file extension are separate work. This profile targets immutable font
and resource data, not general coherent Windows file mappings.


## Anonymous committed shared memory

Unnamed pagefile-backed SEC_COMMIT/PAGE_READWRITE sections use an explicit
Native factory. The copied MaximumSize must be positive and at most64MiB; the
provider creates zero-filled page-rounded backing. A failure publishes no handle.
The section owns its creator lease, handles hold independent access grants and
views retain the section after handle closure. Native unmap acknowledgment
precedes final backing close. Named creation, executable anonymous sections and
file-backed coherent writable sections require separate implementations.

Read/write sections accept standard section handle rights; view admission checks
MAP_READ for readonly and MAP_READ|MAP_WRITE for writable views. Existing session
sections retain query/read-only rights. BasicInformation reports SEC_COMMIT and
the true rounded size; ImageInformation refuses data sections.
