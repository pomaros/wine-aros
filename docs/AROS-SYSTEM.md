<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Wine system metadata

The AROS backend supplies SystemWineVersionInformation (class1000), Wine's
four-string extension to NtQuerySystemInformation. The strings are the pinned
Wine version, the downstream build identity, native OS name and native release.
The controller obtains OS fields by executing the existing AROS POSIX uname
provider. It does not substitute the macOS compiler host's identity.

The integration driver parses the clean backend tree's VERSION, records its Git
commit and constructs `wine-<version>-aros-<commit-prefix>`. Those exact strings
are compiler inputs and receipt fields. The DLL hash is recorded separately;
the build identifier identifies the downstream native backend. The SDK's POSIX
header path and libposixc supply uname; no duplicate OS-information provider is
introduced in Wine or the generic core.

`system.[ch]` builds a failure-atomic native snapshot from four nonempty bounded
strings, each including its terminating NUL. The metadata payload is limited
to232 bytes. Oversized provider data is rejected rather than silently shortened.
This limit is the current one-packet service capacity, not a Windows limit.

Protocol7 keeps original arguments in words4..7. Replies contain NTSTATUS,
required length and copied length in words0..2, followed by bytes24..255. The
ARM64 dispatcher copies output and optional ULONG return length in guest memory.
For a short buffer, the metadata extension returns INFO_LENGTH_MISMATCH and a
NUL-terminated prefix, matching the pinned Wine behavior. Zero capacity writes
no data. Optional return length may be null. Numeric overflow and overlapping
output/result-length ranges are refused before successful-output fields are set.
Classes other than0,23 and1000 return NOT_SUPPORTED. Bad guest mappings still
need future exception-to-NTSTATUS conversion, as with the other pointer protocols.

`tools/test-system.py` covers provider snapshot integrity, every short length,
terminators, optional return length, overflow/alias and unsupported inputs under
HOST sanitizers, plus pinned Windows layout and AROS object checks. A separate
independent debugger capture reads Wine's output buffer after the actual syscall
and stops at its subsequent token query. This is loader progress, not complete
process startup. [Evidence](system-evidence.json).

## Basic system profile

Class0 uses the pinned Wine ARM64 SYSTEM_BASIC_INFORMATION layout (64 bytes).
Only an exact length succeeds; other lengths return INFO_LENGTH_MISMATCH with
required length64 and no partial output. A null full-size output returns
ACCESS_VIOLATION. The dispatcher normalizes the32-bit class and length arguments.

The native integration supplies AvailMem(MEMF_TOTAL), the admitted process CPU
mask, page size4096, allocation granularity65536 and restricted user aperture
[0x10000,0x500000000). PEB.NumberOfProcessors is initialized from the same mask.
Memory means OS-managed memory at process startup, not nominal QEMU RAM.
The page-number fields follow Wine's logical numbering: lowest1, highest total
pages and count highest-minus-lowest. They disclose no native physical address.
KeMaximumIncrement is zero, matching the pinned Wine implementation's unmodelled
timer field. Sparse affinity and rejected profile updates are tested on HOST.
The integration verifies exact lengths, page geometry, processor/PEB coherence
and the original TLS/class/console workload on AROS/QEMU.


## Display UUID entropy

Wine's SystemInterruptInformation (class23) deliberately returns random bytes
in the pinned Unix backend; win32u/sysparams.c uuid_create consumes them for a
version4 display UUID. This backend follows that Wine contract rather than
inventing interrupt counters. Required length is the effective Windows CPU
count from the same basic/PEB profile multiplied by the pinned24-byte interrupt
structure. Short buffers return INFO_LENGTH_MISMATCH and required length with
no partial data. Larger capacities receive only the required bytes. Optional
ULONG length, numeric address bounds and output/length non-overlap follow the
existing copied-output contract.

The native controller uses the shared POSIX getentropy provider, backed by
entropy.resource. No Wine PRNG, constant GUID or compiler-host random source is
introduced. The provider is called anew for each successful request. Native
staging retains the complete result before publication; provider failure returns
UNSUCCESSFUL without copied bytes. Missing providers and requests exceeding the
232-byte packet capacity return NOT_SUPPORTED. The qualified process CPU
profile has one effective CPU, requiring24 bytes; larger packet transport is a
separate extension. The HOST fixture injects a deterministic provider solely to
verify length/call/failure behavior. Actual Windows tests under QEMU verify
native delivery, required size, unaligned output, untouched tails, optional
length and separate reads; they do not establish cryptographic entropy quality.
