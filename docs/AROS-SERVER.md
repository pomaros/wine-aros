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

This component is not connected to wine_server_call or the AROS service loop.
It is not a server implementation, Windows execution result or GUI acceptance.
Server object/session semantics, shared section mapping and the transport remain
separate implementation work. Win32u startup additionally maps
`\KernelObjects\__wine_session` and consumes SystemBasicInformation; a successful
transport alone cannot initialize a desktop.
