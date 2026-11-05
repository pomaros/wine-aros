<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Owned process information

`process_info.c` owns mutable NT process policy separately from the immutable
PE image metadata in `image_info.c`. Each Windows process starts with a zeroed
instance and serializes its threads' requests through the native controller.
No native AROS error-dialogue policy is implied.

ProcessDefaultHardErrorMode12 supports query0x19 and set0x1c for the current
process pseudo-handle only. Initial0 and arbitrary ULONG values match pinned
Wine11's process_error_mode and its GetErrorMode/SetErrorMode wrappers. The real
value persists between calls; invalid updates leave it intact. Other process
handles, process-info classes and child inheritance are outside this contract.

Protocol9 carries original handle/class/buffer/ULONG length in words4..7.
Query word8 is the optional ULONG return-length address. Set word8 is the
ULONG copied by guest code; the controller never follows that guest pointer.
Query replies contain status/required/copied in words0..2 and four actual
state bytes at24. Query requires exactly4bytes and reports required4 with
INFO_LENGTH_MISMATCH otherwise. Set's wrong length returns INVALID_PARAMETER,
as pinned Wine does. Numerical pointer bounds and query output/length overlap
are checked; foreign handles return INVALID_HANDLE. Replies clear padding.

The marshaller normalizes enum/ULONG widths and copies the set value only for
a four-byte class12 request. Nonempty native buffers are accessed only in the
guest root. The ordinary query reply copies its four-byte payload and optional
return length. Unsupported sets return an error, never a synthetic success.

`tools/test-process-info.py` checks independent process instances, full-width
values, failed-update preservation and malformed requests under HOST sanitizers,
and compiles the AROS object and ARM64 dispatcher. Public Windows error-mode
probes in wincompat-aros verify actual Get/Set/previous values, invalid NT calls
and restoration under Wine. HOST or object results do not qualify execution.
