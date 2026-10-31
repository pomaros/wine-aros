<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# NT object directory namespace

The Wine backend owns a process-local namespace independent of native DOS paths
and registry keys. Trusted provisioning inserts absolute ASCII directory names
with explicit rights; their parents must exist. Root exists at initialization.
The integration provisions an empty `\KnownDlls` directory. It contains no
preloaded DLL sections; file-based DLL loading is a separate provider.

NtOpenDirectoryObject and NtOpenSection use protocol6 counted-name assembly.
Absolute names and relative names rooted at an actual object-directory handle
are looked up in the namespace. Case-sensitive and OBJ_CASE_INSENSITIVE lookup
are supported for ASCII. Other flags/Unicode case folding are unsupported.
The dispatcher validates OBJECT_ATTRIBUTES and copies the resulting handle only
on success. Numeric invalid output ranges fail before handle allocation; guest
mapping faults still need exception-to-NTSTATUS conversion.

Opening a directory checks the requested rights against its provisioned grant
and creates a unique shared-table handle of OBJECT_DIRECTORY type. Filesystem
directory and registry handles cannot be used as namespace roots. NtClose and
typed teardown release handles before namespace nodes; unrelated handles survive
typed cleanup. This is not a full Windows security/ACL implementation.

Section lookup in this directory-only namespace returns OBJECT_NAME_NOT_FOUND
or OBJECT_PATH_NOT_FOUND for absent names, and OBJECT_TYPE_MISMATCH for a name
that actually denotes a directory. It never fabricates a section mapping.
Wine can therefore attempt its normal filesystem DLL search when KnownDlls has
no matching section. Creating/querying/enumerating NT objects, named sections,
symlinks and cross-process namespace sharing are separate work.

`tools/test-namespace.py` checks real state lookup, case rules, relative roots,
rights, type separation, missing section names, stale handles and cleanup under
HOST sanitizers. Pinned Windows layout/constant assertions and AROS compilation
are separate from real Wine execution. [Evidence](namespace-evidence.json).
