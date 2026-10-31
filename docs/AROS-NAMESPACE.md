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

Trusted provisioning can bind an existing section object to an absolute name.
The namespace retains one reference; each successful NtOpenSection creates a
separate SECTION handle with its own granted rights and reference. Removing
namespace nodes does not invalidate open section handles or independent view
references. A directory cannot be used as a section, and a section cannot be a
namespace parent. Missing names retain NAME_NOT_FOUND/PATH_NOT_FOUND behavior.

The explicit native session profile provisions `\KernelObjects\__wine_session`
using actual owned shared backing. Read/query grants do not permit write or
execute access. It supplies a real named section object with [read-only views](AROS-VIEWS.md#read-only-shared-data-views).
Class allocation and cross-process session sharing are separate capabilities.
The default empty KnownDlls directory remains unchanged.

`tools/test-namespace.py` checks real state lookup, case rules, relative roots,
per-handle rights, type separation, missing section names, stale handles,
shared section basic information and retained ownership after name/handle
closure under
HOST sanitizers. Pinned Windows layout/constant assertions and AROS compilation
are separate from real Wine execution. [Evidence](namespace-evidence.json).
