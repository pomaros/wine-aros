<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Window property ownership

server_properties.c implements Wine set/remove/get/enumerate property requests
166..169. A native window owner embeds its own property container and destroys
it when the window dies. The desktop provider validates a real root HWND through
the USER table before dispatch; other window owners can reuse the same container.
No property value is interpreted as a native pointer: it is an opaque Windows
64-bit scalar. Zero is a valid stored value, distinct from absence in enumeration.

Named properties use the global atom namespace, independently of user/class
atoms. Unicode matching uses the existing pinned NLS fold map. Each live property
owns one global-atom reference. Name-to-atom temporary references are released
on replacement and failure; removal and window destruction release ownership.
Integral atoms are supported without allocating a name. Setting by name or atom
updates the enumeration string flag to match the latest operation.

Missing properties return success with value0, without creating atoms or
inventing a display identity. Invalid HWNDs use Wine's invalid-window error.
The provider bounds retained slots to1024 per window, reuses the last free slot
as Wine does and preserves existing values/atom references on allocation failure.
Enumeration reports total live count and returns only complete16-byte records
that fit the caller's buffer, in retained slot order. Names are bounded to255
UTF16 units and malformed wire lengths refuse.

HOST sanitizers verify opaque values, namespace isolation, case matching,
replacement, removal, enum truncation, capacity rollback, slot reuse and exact
atom drain. The Windows diagnostic exercises actual root HWNDs, Unicode aliases,
zero values, enumeration and removal, then deliberately leaves a named property
for normal close and process teardown. Native rundown checks the original global
atom baseline before destroying the table. These are property semantics, not
presentation, ordinary window creation, message delivery or application GUI
acceptance. Runtime receipts live in wincompat-aros/docs/desktop/properties-evidence.json.
