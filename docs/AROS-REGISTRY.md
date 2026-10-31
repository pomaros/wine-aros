<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Registry profile and shared handles

The AROS Wine backend owns a process-local, volatile registry profile. Native
provisioning creates keys (including parents) and DWORD values before guest
execution. NtOpenKey and normal-option NtOpenKeyEx search that state, check the provisioned per-key rights, and
returns a shared-table key handle. The default grant is KEY_READ. NtCreateKey
opens existing keys or creates an absent final component with normal or volatile
options, no class/title, and an optional created/existing disposition. Missing
intermediate keys return OBJECT_NAME_NOT_FOUND so Wine's recursive helper can
create them individually. Creation requires a writable native parent grant and
KEY_CREATE_SUB_KEY on a supplied root handle; children inherit the parent grant.
A normal child of an explicitly volatile parent returns CHILD_MUST_BE_VOLATILE;
opening an existing volatile key does not change its storage flag.
Guest growth is bounded to4096 nodes and1MiB of key names, with a32767-character
resolved path limit. Failed rights checks or handle allocation publish no key. Missing keys/parents/values fail in lookup operations. NtQueryValueKey supports
KeyValuePartialInformation for DWORDs, with required length, short-buffer and
partial-copy behavior. Value mutations, other information classes and persistence are not
implemented. Key/value lookup is ASCII case-insensitive; other Unicode names
return NOT_SUPPORTED rather than incorrect case folding.

The console bootstrap profile provisions Session Manager SafeProcessSearchMode
and SafeDllSearchMode as DWORD1. These are actual entries in the profile, not
responses selected solely by syscall number. The real Wine loader reads them
and closes its key. The current user key is provisioned with KEY_ALL_ACCESS
for RtlOpenCurrentUser; parent and machine-key grants remain KEY_READ.
Granting rights does not implement mutation operations. [User identity](AROS-TOKEN.md).
This profile is not a complete Wine prefix or Windows registry.

`object.[ch]` owns a shared process handle namespace. Directory and key IDs are
distinct, monotonically allocated and never native pointers. Typed lookup
prevents a directory from becoming a registry key. NtClose removes the object
and invokes its resource destructor. Type-specific teardown can release directory
locks and keys separately; final process destruction closes any remaining objects.
The counter is retained after destruction to prevent stale-ID reuse. Native
provider state and registry nodes must outlive their open handles.

## Copied counted names

Protocol6 transports up to65534 UTF-16 bytes across128-byte chunks. Words0..14
of the256-byte packet repeat an immutable request header; word14 is total name
length and word15 is the byte offset. The controller uses the admitted service
channel as transfer identity, not any identity supplied in the packet. Offsets
must be sequential and all immutable fields identical. Duplicate starts, changed
headers, invalid lengths and out-of-order fragments drop the pending transfer.

`name.[ch]` owns at most64 pending transfers. Incomplete valid transfers return
STATUS_PENDING; a complete name transfers its native allocation to the registry
operation, which frees it after lookup. Cancellation frees one channel, and
process teardown drains the table after users join. No native guest pointer is
dereferenced. Empty value names are allowed. Guest-side reads still need future
exception-to-NTSTATUS handling for invalid memory, as with other pointer protocols.

The ARM64 dispatcher uses a224-byte aligned stack frame: the original saved
registers/outputs, a128-byte immutable header, and name pointer/cursor. It restores
the header after every acknowledgement and copies only the next chunk. Output
handles and partial-info bytes are written in the guest address space. Returned
lengths are ULONG values. Existing scalar, memory and directory packets retain
their wire layouts; the source ABI of the directory helper consumes the shared
handle table.

## Verification scope

HOST sanitizer fixtures cover the observed132-byte key, the maximum65534-byte
name, 64 simultaneous transfers, transfer limits, cancellation, changed headers,
real state lookups, absent values, access denial, DWORD output/short buffers,
shared IDs and resource teardown. Directory fixtures continue to use real HOST
resources. Pinned Windows ARM64 layout checks and AROS object compilation are
separate from actual execution. The loader exploration observes name assembly,
value reads and close; an independent debugger checks Wine's resulting mode.
[Evidence](registry-evidence.json). Full console execution and process shutdown
remain separate requirements.

## Extended open and maximum access

NtOpenKeyEx uses the same copied-name transport and typed handles. Like pinned
Wine it performs case-insensitive lookup even without OBJ_CASE_INSENSITIVE and
clears its output handle on failure. Normal options are supported; link/backup
options and other object attributes are explicitly refused. The32-bit access
and options arguments are normalized before copying.

MAXIMUM_ALLOWED resolves to the key's actual provisioned rights. Additional
explicit requested rights must also fit that grant; the flag never grants an
unprovisioned write right. Handles opened this way carry the resolved rights,
so later value-query authorization is identical to ordinary handles. Relative
lookup validates a live typed root. No absent key is synthesized.
The GUI font initialization's captured call opens the native user's existing
key with MAXIMUM_ALLOWED, zero object flags and zero options.
