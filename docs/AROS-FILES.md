<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# AROS directory services

The Wine backend `dlls/ntdll/aros/file.[ch]` owns Windows directory handle
identities and UTF-16 NT path interpretation. Native callbacks own actual AROS
resources. The controller supplies one table per compatibility process and
serializes operations; numeric guest addresses are never native pointers.

The initial surface admits NtOpenFile for absolute `\??\C:\` paths, case-insensitive
object attributes, FILE_TRAVERSE|SYNCHRONIZE access and
FILE_DIRECTORY_FILE|FILE_SYNCHRONOUS_IO_NONALERT options. The service opens a
real directory or returns a failure. It does not create files, grant data/write
access, implement relative handles, security descriptors or arbitrary options.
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
