<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Registry profile and shared handles

The AROS Wine backend owns a process-local, volatile registry profile. Native
provisioning creates keys (including parents) and DWORD values before guest
execution. NtOpenKey and normal-option NtOpenKeyEx search that state, check
the provisioned per-key rights and return a shared-table key handle. The default grant is KEY_READ. NtCreateKey
opens existing keys or creates an absent final component with normal or volatile
options, no class/title, and an optional created/existing disposition. Missing
intermediate keys return OBJECT_NAME_NOT_FOUND so Wine's recursive helper can
create them individually. Creation requires a writable native parent grant and
KEY_CREATE_SUB_KEY on a supplied root handle; children inherit the parent grant.
A normal child of an explicitly volatile parent returns CHILD_MUST_BE_VOLATILE;
opening an existing volatile key does not change its storage flag.
Guest growth is bounded to4096 nodes and1MiB of key names, with a32767-character
resolved path limit. Failed rights checks or handle allocation publish no key.
Missing keys/parents/values fail in lookup operations. NtSetValueKey stores raw
bytes and a32-bit type, with query/set rights checked
on the actual typed handle. NtQueryValueKey supports KeyValuePartialInformation
with required length, short-buffer and partial-copy behavior. Value types and
bytes are preserved, including empty/default names, zero lengths, odd binary
lengths and strings without synthesized terminators. Other information classes
and persistence are not implemented. Key/value lookup is ASCII case-insensitive; other Unicode names
return NOT_SUPPORTED rather than incorrect case folding.

The console bootstrap profile provisions Session Manager SafeProcessSearchMode
and SafeDllSearchMode as DWORD1. These are actual entries in the profile, not
responses selected solely by syscall number. The real Wine loader reads them
and closes its key. The current user key is provisioned with KEY_ALL_ACCESS
for RtlOpenCurrentUser; parent and machine-key grants remain KEY_READ.
These grants do not implement a Windows security-descriptor evaluator. [User identity](AROS-TOKEN.md).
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

## Copied values and query snapshots

For NtSetValueKey, protocol6 concatenates the counted UTF-16 name and raw data.
Word11 is name length, word9 data length, word14 their sum and word15 the chunk
offset. Each length is at most65534; only the raw data may have odd length.
The existing per-channel transfer validates the complete immutable header and
sequential fragments before a write. The controller never reads the guest data
pointer. TitleIndex0 is supported. Replacement allocates the complete value
before publishing it. Resident value names/data are bounded to4MiB and4096
entries per process; nodes/key names have their separate limits above.

A query builds an immutable partial-information snapshot. Replies contain
status, required bytes, copied bytes and continuation token in words0..3,
followed by up to224 data bytes. Large results retain a native snapshot owned
by the admitted thread channel. Protocol22 fetches identify token and exact
next cursor; they cannot borrow a foreign channel's snapshot. Completion frees
the snapshot, as do cancellation and thread/process teardown. There are at most
64 snapshots, and token IDs never wrap or reuse. A concurrent value replacement
does not alter an in-flight query. ReturnLength is required; aliases with
copied output are refused. Even a buffer smaller than the12-byte header receives the prefix that fits, matching
the pinned Wine path, then returns BUFFER_TOO_SMALL. Arbitrary invalid guest
mappings still require
exception-to-NTSTATUS conversion.

HOST tests exercise65534 bytes, replacement during collection, foreign/stale
identities, wrong cursors, short buffers, default/empty values and cleanup.
The Windows fixture crosses name/data packet boundaries, collects long success
and overflow results, checks case folding, replacement and denied writes, then
runs TLS/class/Win32u/W-CON regression. Evidence belongs in wincompat-aros
 docs/desktop/registry-values-evidence.json.


## Key metadata and enumeration

Protocol27 implements NtQueryKey and NtEnumerateKey over the owned key tree.
The request carries handle, DWORD index/class, output address, DWORD capacity
and required-length address. Basic, Node, Full, Name and Cached information use
the pinned Windows layouts. Enumeration requires KEY_ENUMERATE_SUB_KEYS;
querying metadata requires a valid key without an additional query-value grant.
An index of UINT32_MAX returns NO_MORE_ENTRIES before handle validation, as in
the pinned NT frontend. Other out-of-range indices and invalid handles preserve
both output and required length. Unsupported classes return INVALID_PARAMETER.

Stored ASCII names preserve their creation spelling while lookup remains case
insensitive. Direct children are enumerated in case-insensitive lexical order;
subkey/value counts, maximum name/data lengths and full names derive from actual
owned records. Nonempty creation classes remain unsupported, so class lengths
and maximum class lengths are zero and absent class offsets are UINT32_MAX.
LastWriteTime is retained at provisioning/creation/value replacement. Creating a
child updates its parent. The native controller installs CLOCK_REALTIME before
provisioning, using the same checked Windows1601 conversion as NtQuerySystemTime.
A failed clock read prevents the mutation. Legacy HOST fixtures without a clock
can exercise existing value APIs but metadata explicitly refuses that profile.

Replies share the immutable224-byte collection contract with value queries;
protocol22 continuation additionally binds the original NT service, preventing
cross-service snapshot collection. Snapshot ownership survives public handle
close and is released on completion/cancellation/thread retirement. Successful
selection writes the fitting prefix and required total before reporting short
buffer status. Basic/Node NameLength describes the returned name prefix,
including an odd byte, matching the pinned Wine frontend/server path. Cached
information uses its complete padded structure size. Required-length aliases
with copied output are refused; arbitrary pointer faults require the separate
Windows exception bridge.

The HOST metadata fixture covers case, actual counts/order, mutation clocks,
clock failure, rights, short/error outputs and channel/service-bound snapshots.
Windows checks include native time bounds, metadata through real DLL exports,
384-byte enumeration and odd-length overflow replies. Qualification evidence
belongs in wincompat-aros/docs/desktop/key-metadata-evidence.json.


## Value enumeration

NtEnumerateValueKey shares protocol27's six arguments and protocol22's service-
bound immutable collection. Basic, Full and Partial information select actual
owned values in case-insensitive lexical order, including the default empty
name. KEY_QUERY_VALUE is required. Unsupported classes are rejected before
lookup; invalid handles, denied access and exhausted indices preserve outputs.
Unlike key enumeration, UINT32_MAX does not bypass handle validation.

The pinned frontend returns BUFFER_OVERFLOW whenever capacity is below the
required record, including below the fixed header. The required total includes
the complete original name/data. Basic NameLength, Full NameLength/DataLength
and Partial DataLength describe returned bytes. Full DataOffset follows the
returned name prefix; data immediately follows the complete name without extra
alignment. An odd-sized name prefix is retained exactly. No absent value or
empty-success result is invented. Pending snapshots remain immutable across
value replacement and public handle closure; thread cancellation/teardown drains
them. The HOST metadata fixture exercises these ownership and boundary cases;
the Windows fixture checks all three classes, default names,543-byte results,
249-byte overflow, tiny buffers and refusal output preservation.


## Owned symbolic links

NtCreateKey supports CREATE_LINK and VOLATILE independently (options0..3).
The link is a key node with its own handles, access grant, timestamp and values;
creating it over any existing key returns OBJECT_NAME_COLLISION. Only REG_LINK
SymbolicLinkValue writes are permitted on a link node, matched case insensitively.
REG_LINK values on ordinary keys remain ordinary data. Invalid/dangling target
bytes can be stored, as in the pinned Wine path; following them returns an error
rather than inventing a target. Counted target data excludes its terminator.
Relative targets and embedded/trailing NULs refuse lookup; non-ASCII target names
remain outside this ASCII registry profile. An odd trailing data byte is ignored
when decoding, matching the pinned server's WCHAR-length truncation.

Resolution walks components of the owned key tree and substitutes absolute
counted targets with their remaining path suffix. OBJ_OPENLINK selects the final
link object; intermediate links still follow. REG_OPTION_OPEN_LINK on NtOpenKeyEx
is accepted but ignored, matching Wine's Unix frontend. Case matching, target
access grants, parent creation grants, volatile inheritance and existing quotas
remain enforced. Chains are bounded to32 substitutions; cycles/excessive depth
return INVALID_PARAMETER. Final dangling targets can be created through an
ordinary NtCreateKey if their actual parent exists, as in Wine. Existing handles
retain the originally selected node when a link target changes. Query snapshots
remain immutable, and raw target bytes create no native reference cycle.

The guest reply path clears NtOpenKey output on a native error, as it already does for
NtOpenKeyEx/NtCreateKey. HOST tests cover intermediate/final traversal, create-
through dangling links, collision, retargeted and retained handles, target rights,
malformed/relative/self-loop targets and normal REG_LINK data. Actual Windows
checks exercise creation, OPENLINK versus OPEN_LINK, copied target values,
retargeted handles, intermediate traversal, collision and cycle refusal.
This is process-owned registry behavior; cross-process registry persistence and
links into other NT object namespaces are separate work.


## Value deletion

NtDeleteValueKey uses the existing copied counted-name protocol6 and returns
status only. It requires a live typed key and KEY_SET_VALUE. Lookup is case
insensitive and includes the default empty value name. Missing names return
OBJECT_NAME_NOT_FOUND; invalid handles and denied access preserve storage.
A successful clock sample is required before mutation in a clock-bound profile.
The value is unlinked, its name/data storage accounted and freed, and the key's
LastWriteTime updated. A failed clock read leaves the value, timestamp and byte
accounting intact. There is no implicit creation or absent-value success.

Deleting SymbolicLinkValue leaves the link node present with no destination;
following it fails until another target is set. Handles previously opened to
its target remain valid. Immutable query snapshots own their copied bytes and
survive deletion from another channel, completing through their original token.
The HOST fixture verifies those interleavings and failure cases. Actual Windows
checks a260-byte counted name,513-byte data, case/default values, actual time
bounds, rights/absence, and deleted-link behavior before the original console
regressions. Key deletion is a separate operation.

## Empty creation classes

The Native NtCreateKey marshaller accepts NULL and zero-length UNICODE_STRING
class descriptors. RegCreateKeyExW constructs an empty descriptor for a NULL
Win32 class; RegCreateKeyExA constructs one for an empty ANSI class. The guest
normalizes those cases to the existing classless copied protocol before name
fragmentation. It reads the counted length, never a zero-length Buffer or a
foreign descriptor in the controller. Nonempty classes remain unsupported.

Real Windows class probes verify create/reopen, nonempty refusal without key
creation, and closure of every public handle. Ordinary metadata belongs to the
volatile prefix until its destruction. NtDeleteKey is a separate capability;
no key-deletion semantics are implied by this class transport.
