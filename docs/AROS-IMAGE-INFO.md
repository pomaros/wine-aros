<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Process image information

The backend snapshots SECTION_IMAGE_INFORMATION from the immutable native PE
file and the actual mapped base after successful PE validation/materialization.
It records entry address, reserved/committed stack sizes, subsystem and versions,
image/DLL characteristics, ARM64 machine, code presence, dynamic-image flag,
file size and checksum. ZeroBits and native-image LoaderFlags are zero; all
padding is initialized. CLR and flat images are refused. This metadata helper
neither validates section contents nor loads, relocates or publishes an image;
those remain prerequisites supplied by the integration's PE loader.

The snapshot owns its bytes and retains no file pointer. Failed initialization
leaves its destination intact. Header range, signature, machine, optional-header
format, image extent and address overflow checks bound all reads. The dynamic
image flag follows pinned Wine's DYNAMIC_BASE/code-or-relocations rule; it is not
an assertion that every preferred-address image was physically relocated.

Protocol9 handles NtQueryInformationProcess class37 for the current-process
pseudo handle only. Successful output is the pinned ARM64 64-byte structure.
Any other buffer size returns INFO_LENGTH_MISMATCH, with optional ULONG required
length64 and no partial structure. Other classes, opened process handles and
cross-process information are unsupported. Numeric invalid or overlapping
output ranges fail before successful-output fields are set. The dispatcher
performs the guest copy; invalid guest mappings still need future NT exception
conversion.

`tools/test-image-info.py` checks every field using distinct fixture values,
actual loaded-base addressing, truncated headers, overflow, failure atomicity,
size mismatches, optional length and invalid request parameters under HOST
sanitizers. Pinned layout assertions cover every structure field; AROS object
compilation is distinct from execution. [Evidence](image-info-evidence.json).
