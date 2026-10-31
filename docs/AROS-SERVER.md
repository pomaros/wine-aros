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

The codec is not connected to wine_server_call. The optional packet channel
below reaches the AROS service loop, but has no server operation provider.
Neither component is a server implementation or GUI acceptance.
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
