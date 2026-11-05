<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Query-only process token profile

The initialized provider maps the native current-user identity to the existing
Wine local-user SID and registry key. Pseudo-handle TokenUser remains supported.
An optional shared handle table enables NtOpenProcessToken for the current
process with TOKEN_QUERY or zero access. Each owned handle records its granted
rights. Other desired rights fail explicitly; no adjustment/impersonation or
administrator privileges are fabricated. Query requires TOKEN_QUERY and returns
the same owned-user TokenUser snapshot. Close and duplication use the ordinary
common object table, preserving access and final-destructor lifetime.

Protocol8 marshals creation with a success-only eight-byte output handle.
Current-process-only, pointer overflow and missing-provider guards precede
allocation. Other token queries remain unsupported. This profile provides no
AROS ACL enforcement or general Windows security compatibility.

Run tools/test-token.py against the clean patched source for sanitizer, rights,
handle lifecycle, exhausted-ID rollback and pinned Windows layout checks.
The real x86 QEMU receipt is in wincompat-aros/docs/desktop/token-handle-evidence.json;
it qualifies the stated API mechanism, not Battle.net login or native hardware.
