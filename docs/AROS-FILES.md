<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# AROS file services

The Wine backend `dlls/ntdll/aros/file.[ch]` owns Windows directory handle
identities and UTF-16 NT path interpretation. Native callbacks own actual AROS
resources. The controller supplies one table per compatibility process and
serializes operations; numeric guest addresses are never native pointers.

The initial surface admits NtOpenFile for absolute `\??\C:\` paths, case-insensitive
object attributes, FILE_TRAVERSE|SYNCHRONIZE access and
FILE_DIRECTORY_FILE|FILE_SYNCHRONOUS_IO_NONALERT options. The service opens a
real directory or returns a failure. This directory shape does not grant file-data access or implement relative
handles, security descriptors or arbitrary options.
Traversal-only opens do not request file-data read/write/delete access; no
broader Windows sharing enforcement is claimed.

C: denotes the configured volume. The integration provider roots relative names
at the disposable QEMU volume `VMWORK0:`, obtains a shared DOS Lock, verifies its
directory type with Examine, and closes it with UnLock. Missing paths, wrong
types and native failures do not create Windows handles. UTF-16 is converted
to UTF-8 without truncation; malformed surrogate pairs, parent/dot components,
embedded NUL, alternate volume syntax and doubled separators are refused.

The copied request has a128-byte name field. Longer names and unsupported
namespace/object shapes fail explicitly. This bound is a transport limitation,
not Windows path compatibility. The loader's132-byte Session Manager registry
name is handled by the segmented registry transport in
[the registry contract](AROS-REGISTRY.md). The directory wire bound remains.

Protocol4 carries original NtOpenFile scalar arguments plus copied
OBJECT_ATTRIBUTES fields and the counted UTF-16 name. Success copies a numeric
handle and IO_STATUS_BLOCK(FILE_OPENED) back in the guest address space.
Protocol5 implements FileFsDeviceInformation for live directory handles,
representing the configured mounted filesystem volume as FILE_DEVICE_DISK.
The output is eight bytes and IO_STATUS_BLOCK.Information is8. Other classes
are unsupported. NtClose retires the numeric identity and releases its native
resource; stale identities fail. Process teardown closes all remaining objects.

Directory initialization takes the process shared handle table from object.[ch];
key and directory handles share NtClose without identity collisions.
The native provider must acquire a resource only on success and complete its
release before returning. Handles increase monotonically, do not expose native
addresses and are not recycled; exhaustion fails. A destroyed table retains its
counter so old handles cannot alias later opens. Unsupported or malformed calls
zero the reply and leave successful-output fields absent. Native failure does
not write guest output buffers. Numeric output ranges and overlap are checked;
full guest pointer exception-to-NTSTATUS conversion remains outside this surface.

`tools/test-file.py` runs actual HOST directory-resource tests with sanitizers,
Windows ARM64 layout assertions and optional AROS object compilation. Native
loader exploration separately establishes real AROS directory open, volume query
and handle copyback; it does not prove complete loader startup or native process
shutdown. [Evidence](file-evidence.json).

## Read-only files and retained backing

Patch0013 accepts the loader's existing-file shape: GENERIC_READ|SYNCHRONIZE,
FILE_SHARE_READ|FILE_SHARE_DELETE, synchronous nonalert non-directory options.
The native provider opens the actual file and reports its size; failure never
allocates a successful NT handle. WINE_AROS_FILE is distinct from directories.

The optional open/read/close callback trio must be complete or entirely absent.
Acquire/release references keep backing alive after NtClose and file-table
cleanup; the final reference closes the native resource. Controller serialization
is required. Native read checks returned lengths and arithmetic overflow. This
is a section-provider API, not an implementation of guest NtReadFile.
NtFsControlFile validates the regular-file handle and returns NOT_SUPPORTED:
there is no object-ID provider. No synthetic file identity is returned.

`tools/test-read-file.py` exercises real HOST temporary-file reads, short reads,
EOF, stale handles, shape refusals and backing lifetime under sanitizers, plus
Windows layout checks and optional AROS compilation. The integration debugger
confirms the actual kernel32.dll open and next SEC_IMAGE request; section
creation and native guest data reads are not established by that observation.
[Integration evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/read-file-evidence.json).

The optional same_file callback compares native backing objects. A retained
file can be compared after public handle close; absent or incompatible providers
return NOT_SUPPORTED. Native object identity is distinct from path/content
equality. [Mapped-image usage](AROS-VIEWS.md#mapped-file-identity).

## Synchronous create contract

Protocol4 marshals NtCreateFile with normal attributes0x80 and synchronous
nonalert non-directory options0x60. FILE_OVERWRITE_IF admits access0xc0100080
(read/write) or0x40100080 (write-only), with no sharing. FILE_OPEN admits
access0x80100080 (read-only), share1, and uses the existing non-destructive open
provider, returning FILE_OPENED. Write-only objects reject reads, including
retained section-data reads, before invoking the Native callback. Allocation size, EA and security inputs are unsupported.
Stack CreateOptions and EaLength are ULONG: only their low32 bits are read;
the upper halves of the eight-byte ARM64 slots are unspecified.

The optional overwrite_file provider must implement exclusive, atomic
create/truncate and supply FILE_CREATED or FILE_OVERWRITTEN with zero length.
A separate existence check followed by Open is insufficient. The native provider requires DOS50.88 OpenWithInfo and a handler supporting
its atomic outcome packet; the integration candidate uses FAT. Missing
capability returns NOT_SUPPORTED. Native qualification is separate from the
HOST contract evidence. No Windows file creation or I/O is qualified by HOST tests.

The controller reserves all object/handle storage before invoking the provider.
Failure removes the unpublished handle without closing an unacquired resource;
invalid successful provider results close their backing and fail. Retained
references survive guest handle closure. `tools/test-create-file.py` exercises
this contract with a mock provider, sanitizers, pinned Windows layouts, ARM64
assembly compilation and optional AROS objects. Native read-only file tests are
separate. See wincompat-aros docs/console/create-contract-evidence.json.

## Synchronous file data and position

Protocol15 implements NtReadFile and NtWriteFile using copied native staging
buffers. Writes retain a128-byte per-call limit; larger reads stream through
channel-bound Native leases in128-byte fragments. Requests are never silently
truncated. Event/APC/context/Key inputs are unsupported. Null ByteOffset
or -2 selects the file object's current position; nonnegative explicit offsets
also update that position after a successful operation. Negative append offsets
are unsupported. Native offsets may have a tighter limit (the DOS provider uses
32-bit Seek/Read/Write); unrepresentable operations fail explicitly.

Reads copy only the actual returned bytes. A nonzero-length read returning zero
bytes reports STATUS_END_OF_FILE with zero Information; zero-length reads succeed.
Short successful writes advance by the actual count, and grow the tracked size
only for bytes written. Read-only handles reject writes before the provider.
Failed or malformed provider replies leave the logical position unchanged for
that fragment; prior successful fragments retain their actual progress.
Native providers must not claim more bytes than requested.

Protocol16 supports NtQueryInformationFile/NtSetInformationFile for the eight-byte
FilePositionInformation class only. The position belongs to the retained file
object, independent of the native descriptor's incidental Seek position during
section reads. Seeking past EOF is allowed; native I/O limits still apply.
The guest stores IOSB status/information after service completion, and copies
read/query output only on success. Access to unmapped guest buffers still faults
the restricted context; general Windows pointer-exception delivery is separate.

`tools/test-file-io.py` runs the actual backend against a mocked byte provider,
including transfer contents, short reads/writes, EOF, zero length, explicit and
current offsets, read-only denial, provider failures, stale handles and cleanup.
It also compile-checks pinned layouts and ARM64 transport; this is not native
Windows execution. Integration evidence belongs to wincompat-aros.

## Inherited output streams

file_bind_output registers a distinct typed output handle with provider write
and release callbacks. The provider lease transfers only on successful insertion;
allocation/handle exhaustion leaves it with the caller. Windows close or file
teardown releases exactly once. A borrowed native Output() lease need not own
the underlying handle; the native caller closes it after the compatibility
process returns.

The existing copied protocol15 transports synchronous write bytes and returns
actual provider counts/errors. Output streams refuse reads, explicit offsets,
async/event/APC requests, and oversized/invalid buffers. They cannot be acquired
as section backing or seekable files. Short successful writes are preserved;
counts larger than the request are rejected. Test with tools/test-output.py and
retain the existing tools/test-file-io.py regression for ordinary files.

Readonly opens accept the existing read/delete share profile5 and the font
loader's read/write share profile3. Desired access remains GENERIC_READ plus
SYNCHRONIZE with synchronous/non-directory options. Actual native open/size/read
and NOT_FOUND results remain authoritative; this does not qualify general
cross-process Windows sharing enforcement.

Font directory opens additionally admit GENERIC_READ|SYNCHRONIZE, share3/5
and DIRECTORY|SYNCHRONOUS options with optional OPEN_FOR_BACKUP_INTENT.
The native filesystem still performs actual lock/examine checks; backup intent
does not bypass native access. Enumeration uses the separate copied directory protocol below.

## Path attributes

NtQueryAttributesFile0x3d reuses protocol4 name copying. Original attributes and
output pointers occupy words4/5; root, flags, name length and structure length
occupy words12..15. Exactly40 reply bytes are copied on success; failure preserves
the guest output. Flags0/OBJ_CASE_INSENSITIVE and NULL RootDirectory are admitted.
The existing bounded absolute C: namespace and UTF16/UTF8 validation apply.

Optional query_attributes returns four64-bit timestamps and32-bit attributes;
serialization clears padding and never copies native pointers. It retains no
native handle. The AROS provider uses Lock/Examine64/UnLock for directory, normal
and read-only attributes. The UTC volume profile converts DOS write time; missing
creation/access/change metadata is zero. Actual Windows/native proof belongs to
wincompat-aros; unsupported relative roots, long paths and full timestamp metadata
are not claimed.


### Retained large reads

Read subop1 of protocol15 retains the file object and captures the starting
offset. The trusted Native channel, a monotonic token and exact delivered cursor
identify continuation subop2. Closing the public handle cannot invalidate the
accepted read. Each provider call transfers at most128 bytes; guest code copies
only those bytes and reports the accumulated count in the Windows IOSB.
Short reads end successfully; EOF after a copied prefix ends with that prefix.
Initial EOF returns STATUS_END_OF_FILE. Provider failures retire the lease,
with the guest reporting prior bytes alongside the failure. Foreign, reordered
and replayed continuations are refused. Teardown releases canceled leases;
normal process exit requires an empty read list before teardown.

## Copied directory enumeration

NtQueryDirectoryFile0x35 uses protocol0x4449. Suboperation1 snapshots up to64KiB
of FileDirectoryInformation1, FileBothDirectoryInformation3 or
FileIdExtdBothDirectoryInformation63 records from a
real native iterator; no filesystem enumeration is synthesized. Only synchronous
requests with NULL event/APC/context and either NULL search expression or an
exact single-star all-files mask are admitted. Other patterns are refused; the
backend never returns an unfiltered directory for an unsupported filter.
Single-entry and restart flags are normalized BOOLEANs. File names are strict
UTF8-to-UTF16 conversions, records have8-byte offsets, and provider metadata is
serialized explicitly with zero padding. File sizes and allocation must fit a
Windows signed64-bit LARGE_INTEGER. Unsupported timestamps and short names are
zero; class63 also zeroes unavailable reparse tags and file IDs. Stable file-ID
identity/open-by-ID are not provided. Native iterator keys and pointers never
cross the wire.

Each file object owns its cursor and pending entry, so duplicate handles share
position. A snapshot retains that object until all copied bytes are collected,
including when every public handle is closed during the transfer. At most32
transfers exist per controller, with one active transfer per directory object.
Monotonic tokens, trusted channel and exact byte cursor bind suboperation2.
Foreign, reordered or replayed requests are refused. Each reply copies at most
128bytes; the guest marshaller validates bounds and updates the real IOSB.
Normal process exit requires no outstanding directory transfers; teardown
cancels leases. A first truncated entry reports BUFFER_OVERFLOW and retains the
entry for retry. End of enumeration returns NO_MORE_FILES.

The native provider owns a DOS lock and DOS_FIB, using dos64.library's Examine64
and ExNext64. File EOF and block counts remain64-bit; allocation uses the real
volume's bytes-per-block. dos64.library is a normal demand-loaded dependency,
not an extra boot resident. Qualified boot-resident checks remain intact.

NtQueryFullAttributesFile0xbe shares protocol4 copied-name validation with the
basic metadata query. It returns the56-byte FILE_NETWORK_OPEN_INFORMATION:
four timestamps, allocation, EOF, attributes and zero padding. Basic queries
retain their40-byte layout. Both obtain metadata from the same native provider.

`tools/test-directory.py` records sanitizer-backed HOST cursor/lease/stream and
full-width metadata checks plus ARM64 assembly compilation. `tools/test-file.py`
adds pinned Windows layouts and optional AROS-object compilation. These checks
do not establish AROS runtime support. Genuine Windows directory/GDI integration
and actual application results are recorded by wincompat-aros.

## Create-new directories

Protocol4 admits synchronous NtCreateFile FILE_CREATE directory requests with
FILE_ATTRIBUTE_NORMAL, read/synchronize access, read sharing, and options0x21
or0x200021. The optional directory provider creates a real native directory and
returns an owned close-compatible lease. Handles and objects are reserved before
the provider mutates the filesystem. Success reports FILE_CREATED; a collision
preserves the existing file or directory, and missing parents report PATH_NOT_FOUND.
No directory is precreated to satisfy an application request. Non-NULL security
descriptors, arbitrary access/dispositions, deletion and asynchronous requests
require separate support.

The native provider preallocates its cursor/FIB before DOS CreateDir and uses the
same close and enumeration lifetime as opened directories. HOST checks cover
creation/collision, preserved file bytes, absent parents, rejected request shapes,
handle exhaustion without mutation and duplicate-handle close ownership. Actual
ARM64/x86 Windows creation evidence belongs to wincompat-aros.

## Directory creation security in the single-user profile

An absolute revision1 descriptor with no owner, group or SACL can be normalized
when its DACL is equivalent to the profile's default full access for its current
local user. Accepted revision2 ACLs contain only inheritable full-control grants
to Builtin Users, Builtin Administrators, Creator Owner or Everyone, and include
a full-control Users/Everyone grant. Both GENERIC_ALL and FILE_ALL_ACCESS are
accepted. This does not infer Administrators membership or support impersonation.
Deny ACEs, partial rights, other subjects, self-relative descriptors, missing
applicable grants and malformed bounds are refused before directory creation.
Descriptors requiring distinct access for multiple Windows users need an ACL
provider; this normalization makes no such claim.

The guest validates the descriptor in its own root, then uses the existing
Native directory-creation operation. No descriptor pointer reaches Native and
no ACL is silently discarded when it would restrict the supported local user.
[The assembly execution check](../tools/test-directory-security.py) executes the
same validator on an AArch64 Darwin host, including reordered grants and
negative cases. Actual installer evidence belongs to wincompat-aros.
