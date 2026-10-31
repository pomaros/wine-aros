<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Wine server wire boundary

Wine's client request contains a64-byte fixed union and up to five local
pointer/length descriptors. `server_guest.h` adapts the real Wine structure to
`server_wire.c`, which packs the fixed bytes followed by the concatenated data.
Compile-time assertions bind union sizes, descriptor count and length offsets
to the pinned Wine headers. Descriptor pointers are not serialized. Opaque
client_ptr_t values inside protocol records retain their Wine meaning; native
services must not dereference them as native pointers.

The packer validates descriptor count, summed32-bit length, arithmetic,
required pointers, output capacity and overlapping inputs/outputs before
writing. Reply unpacking validates the exact packet length and advertised
reply capacity before committing the fixed header or variable data. Refusal
leaves destinations and the request length output untouched. A valid failing
server NTSTATUS is preserved: codec success says nothing about operation success.

The caller owns all buffers. The codec allocates no memory and imposes no hidden
payload limit beyond Wine's32-bit lengths and explicit buffer capacities. A
transport must define admission limits, fragmentation, per-channel request
ownership, cancellation and bounded reply lifetime. It must retain the original
reply capacity until validation and copy all data before retiring guest storage.
Pointer range checks do not prove mapping/access permissions; non-null invalid
guest addresses can fault until exception conversion is implemented.

## Reproduction and implementation boundary

```sh
python3 tools/test-server-wire.py --wine ../Build/w-gui-win32u-source \
  --out ../wincompat-aros/artifacts/server-wire-fresh
```

The tool runs the actual codec with HOST ASan/UBSan and builds ARM64 COFF objects
for the codec and real Wine request adapter. Tests cover ordered five-part
payloads, empty segments, overflow, malformed sizes, truncation, overlap,
unchanged outputs after rejection and preservation of server errors.

The guest profile connects the codec to wine_server_call through the optional
packet channel below. AROS providers are explicit: the atom provider
supplies six operations when enabled; other operations remain unsupported.
The channel/codec alone is not a server implementation or GUI acceptance.
Server object/session semantics, shared section mapping and the transport remain
separate implementation work. Win32u startup additionally maps
`\KernelObjects\__wine_session` and consumes SystemBasicInformation; a successful
transport alone cannot initialize a desktop.

## Fragmented native channel

`server_channel.c` owns at most32 transactions, one per admitted thread channel.
Each request/reply buffer is bounded to1MiB including its64-byte fixed header.
Channel identity comes from the native work record. Begin returns a monotonically
increasing token that is never reused within the channel manager lifetime.
Messages use opcode30/version1 and five operations: begin, ordered write,
execute, ordered read and close. Each packet carries at most192 payload bytes.
The header defines exact offsets. Wrong-channel/stale tokens cannot select a
transaction. Busy begin preserves the existing transaction. Malformed fragments
do not advance offsets; explicit close or thread cancellation releases storage.

Execute seals the request before calling its provider: no repeated call can
execute it twice, including after a provider error. Header/body lengths and reply
capacity must agree. Provider output must be a complete bounded Wine reply before
read is enabled. Missing providers return STATUS_NOT_SUPPORTED. Codec/channel
success must not be confused with the server's NTSTATUS in the reply itself.
Providers receive native-owned copied bytes, cannot retain them, and run under
controller serialization. Asynchronous operations require a separate lifetime
contract; cancellation here does not interrupt an executing provider.

`server_packet_arm64.S` copies a guest packet through the admitted per-thread
mailbox and the existing restricted submit/collect API. It has one synchronous
exchange per thread; APC/reentrant use while collection is pending is unsupported.
The opt-in wincompat-aros `--wine-server-transport` compiles the native channel
into WineProcess and binds requests only after thread admission. Worker retirement
cancels its transaction; process teardown frees any remaining storage. Existing
console invocations without this option retain their original source cohort.

`tools/test-server-channel.py` runs ASan/UBSan HOST tests of the actual channel
with an injected test provider: interleaved channels, exact fragmented payloads,
provider error preservation, stale tokens, at-most-once execute, admission bounds,
cancellation and malformed provider replies. The wincompat-aros builder
`tools/build-wgui-server-transport.py` produces the separate Windows fixture for
native submission, ordered fragments, expected missing-provider refusal and
worker-abandonment cleanup. See wincompat-aros/docs/desktop/server-channel-evidence.json.
This fixture does not perform a successful Wine server operation or qualify
native reply-data delivery from a real provider.

## Guest Wine call binding

With WINE_AROS_GUEST, include/wine/server.h binds wine_server_call to
`__wine_aros_server_call`. The ordinary Wine PE/Unix profiles retain their
existing import. Link server_guest.c, server_wire.c, server_client.c and
server_packet_arm64.S into the guest module. The wrapper uses genuine ntdll
RtlAllocateHeap/RtlFreeHeap for bounded scratch buffers and the pinned Wine
request structure, including data vectors and the original reply capacity.

The exchange writes sequential fragments, executes once, reads a bounded reply
with matching token/size/count metadata, and closes the native transaction
before publishing its length. Only then does the codec commit the Wine reply
union/data; the wrapper returns the actual server NTSTATUS. Transport errors
leave the caller's request union unchanged and release guest scratch buffers.
If a begin acknowledgement is lost, its token cannot be recovered by the caller;
thread/process retirement releases that admitted native transaction. The client
has no automatic retry that might execute a non-idempotent server operation twice.

`tools/test-server-client.py` exercises the actual client and channel together
under HOST sanitizers with an injected provider. It checks successful fragmented
reply delivery, preserved server errors, failures at each exchange step, malformed
metadata, explicit close and retirement after a lost begin acknowledgement.
The Windows fixture built by wincompat-aros/tools/build-wgui-server-client.py
uses SERVER_START_REQ(add_atom), two variable-data vectors and wine_server_call
on the main thread and both console workers. Without a provider it must return
STATUS_NOT_SUPPORTED, preserve the request and permit a subsequent call. This
qualifies the call/transport refusal path, not successful atom operations or GUI.

## Global and user atom provider

`server_atoms.c` handles Wine add_atom, find_atom, delete_atom and
get_atom_information, add_user_atom and get_user_atom_name requests. The maintained Windows layout fixture checks
request IDs and all consumed/produced field offsets against pinned Wine headers.
`--wine-server-atoms` additionally requires transport and pinned NLS staging;
without this option the channel retains its missing-provider refusal profile.

Initialization validates the little-endian l_intl.nls lowercase table across
all65536 UTF16 code units and expands it into a native lookup table. Comparison
uses Wine's single-code-unit lowercase mapping, not host locale or ASCII-only
folding. It preserves the first inserted spelling. The table starts with Wine's
23 standard global names, reserves0xc000 and reuses vacant string-atom slots.
Adding an existing name increments its reference count; deletion frees only the
last reference. Integer #n names follow Wine's parsing rules; direct query/delete
of an integer atom returns the server's invalid-handle result. Queries return
count, pinned=0, full name length and as many original name bytes as the caller
can accept, including an odd-byte truncated buffer. Wine's incomplete final
request WCHAR is ignored. Empty/oversized names and absent atoms return real
server errors in a valid reply, not transport errors.

The native controller owns separate global and user tables sharing one validated
case map. The user table starts with Wine's28 standard names in their original
order. Numeric atom IDs intentionally overlap between namespaces:0xc001 names
StdExit globally and USER32 in the user table. User additions preserve first
spelling and references, and name queries return total and copied byte counts.
There is no public server request to delete a user atom; session teardown frees
its entries. Window/class-owned atom release will require their object lifetimes.
Both tables are shared by admitted thread channels and destroyed after they
drain. This establishes one-process session behavior;
a shared multi-process session service is separate work. Class/window
objects, shared-session mappings and desktop initialization are not implemented
by this provider. Table initialization is bound to the same pinned NLS file
staged for Wine; corrupt index structures fail before publishing the table.
The reference count refuses overflow rather than invoking signed C overflow.

`tools/test-server-atoms.py` tests the actual native provider with pinned NLS
under HOST ASan/UBSan. The Windows fixture built by wincompat-aros's
`tools/build-wgui-server-atoms.py` uses genuine Wine server request macros/client
code and ntdll heap routines, exercising long Unicode names, native reply
fragmentation, case identity, shared references across Windows threads, partial
queries and removal through actual AROS services. Evidence and exact limits:
wincompat-aros/docs/desktop/server-atoms-evidence.json. This is not a completed
Wine server or GUI qualification.

User namespace extension evidence is recorded separately in
wincompat-aros/docs/desktop/user-atoms-evidence.json. The same fixture retains
the global-atom workload and checks predefined overlapping IDs, long Unicode
user names, partial replies and persistence after the global atom is deleted.
