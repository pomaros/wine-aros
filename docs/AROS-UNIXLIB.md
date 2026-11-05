<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Typed Wine host helpers

The optional WCON_UNIX_HELPERS profile replaces native Unix function pointers
with process-owned numeric helper IDs. NtQueryVirtualMemory classes1000/1001
select native/WoW64 parameter layout through protocolUN (0x554e). The provider
must admit an actual published module. Foreign process handles, malformed
buffers, overlapping outputs, absent providers and unsupported modules fail
before exposing an ID. Feature-disabled dispatch retains the original path.

The first provider implements crypt32 public-root enumeration. It admits a
published crypt32.dll snapshot with matching PE machine/layout and an explicitly
configured public CA bundle. The native controller owns module lifetime and
immutable decoded DER data. The helper ID selects no arbitrary native code.
Attach/detach manage this read-only provider; PFX and unrelated operations are
explicitly unsupported. No signature, chain or HTTPS check is disabled.

ProtocolUN opcode0x1002 transports enumeration in192-byte chunks. A pending
transfer is bound to its native channel, helper ID, monotonic token and exact
cursor, with at most32 pending transfers. Data is copied only in the guest
address space. The final acknowledgement advances the provider after all bytes
have been copied; a short buffer reports required length without consuming a
certificate. Unmap and process teardown cancel leases without consuming data.
Unloaded helper IDs, foreign continuations and premature/replayed acknowledgements
fail explicitly. Input DER is bounded to64KiB per object.

`tools/test-unixlib.py` exercises query shape/refusals, provider errors, short
buffers, ordering, foreign channels, exact transfer data, commit, cancellation
and stale tokens with sanitizers. It compiles feature-enabled and disabled
ARM64 dispatchers. This is HOST evidence, not guest execution.

The original provider and public-root parser live in wincompat-aros. Its genuine
Windows x86 probe uses the private Wine interface with a mapped unresolved
crypt32 PE to isolate transport from public crypto APIs. Actual QEMU transfer,
independent disk reread and the unchanged-PE negative control are recorded in
[program evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/CERTIFICATES.md).
Native64 helper calls, public crypto APIs, encrypted transport and physical M1
execution require separate qualification.

## IPv4 resolver helper

The additional WCON_NET_BSP diagnostic admits actual ws2_32.dll images and
uses a separate WS-tagged numeric capability. ProtocolWN (0x574e), opcode0x1003,
marshals getaddrinfo, gethostbyname and gethostname through the existing native
bsdsocket provider. No native pointer enters the Windows address space. The
controller serializes Windows32/64 addrinfo and hostent layouts using addresses
in the caller's actual output buffer, then uses the bounded transfer/acknowledgement
engine. A short buffer reports required capacity without committing a transfer.
Unload and teardown cancel pending data and retire the per-image result.

The initial request carries at most127 hostname and31 service bytes, plus
explicit presence bits and scalar hints. Oversized inputs fail explicitly.
Only IPv4 is admitted; reverse lookup, nameinfo and other helper functions return
unsupported errors. The stack and controller use CPU0 affinity in this diagnostic;
this does not qualify unpinned SMP networking. DNS provides no AFD socket, TCP,
Schannel or encrypted TLS implementation. Public Windows x86 resolver execution
is recorded by wincompat-aros in docs/desktop/winsock-dns-evidence.json.
