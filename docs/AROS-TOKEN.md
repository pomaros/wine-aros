<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Current user identity

The process controller captures the native AROS UID through the canonical POSIX
getuid provider. The Wine backend uses the pinned server/token.c current-user
mapping, S-1-5-21-0-0-0-1000, and provisions the matching volatile registry key.
This maps the current native identity to Wine's local user; it does not encode
arbitrary UIDs in SIDs or implement multiple-user token switching.

NtQueryInformationToken supports TokenUser for current-process and effective-token
pseudo handles. The current-thread token returns NO_TOKEN because impersonation
is absent. Opened token handles, groups, privileges and ACL enforcement are not
implemented. Unsupported requests fail explicitly.

Protocol8 carries original arguments in words4..8. Replies contain status,
required length and copied length followed by a 44-byte TOKEN_USER/SID payload.
The SID pointer refers to the guest output buffer plus16, never native storage.
Short buffers return BUFFER_TOO_SMALL and ULONG required length44. Numeric
pointer overflow and overlapping output/length ranges are refused. Guest-side
memory faults still require future exception-to-NTSTATUS conversion.

The same identity names the provisioned user key. NtCreateKey opens that existing
key and returns a shared-table handle with checked requested rights; absent key
creation and registry mutation are not implemented. See [registry](AROS-REGISTRY.md).

`tools/test-token.py` runs HOST sanitizer tests, pinned Windows ARM64 layout
assertions and optional AROS object compilation. These checks are distinct from
real Wine consumption and complete console execution.

[Recorded evidence](token-evidence.json).
