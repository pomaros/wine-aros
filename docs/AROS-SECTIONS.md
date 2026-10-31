<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# AROS image sections

Patch0014 implements anonymous SEC_IMAGE creation with an existing read-only
file. Protocol11 copies optional MaximumSize (zero for the supported complete
image shape), returns a typed section handle, and marshals image metadata with
an optional SIZE_T return length. Pointer accesses occur in the guest root.
Malformed numeric ranges and unsupported access/options are refused; unmapped
pointer-to-NTSTATUS exception conversion is separate work.

The section snapshots actual backing through retained file reads, handling
partial reads and premature EOF. Admission is bounded to64 MiB. The native
validator checks the complete PE and supplies preferred base/image extent;
image_info.c derives SECTION_IMAGE_INFORMATION from the validated bytes.
Snapshot and file lease survive the original handle close. Section close frees
both; map views require independent ownership before outliving that handle.
The native getters are borrowed and are not guest pointers.

`tools/test-section.py` checks snapshot content, partial reads, bad images/EOF,
unsupported shapes, metadata, short and overlapping outputs, stale handles and
exact resource lifetime under sanitizers. It also checks Windows layouts and
optionally cross-compiles AROS objects. The test validator is a stand-in; actual
integration uses the full PE parser and real DLL files.

[AROS runtime evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/console/section-evidence.json)
confirms Wine create/query, file close and subsequent map request. Mapping,
console execution and complete process shutdown are separate requirements.
