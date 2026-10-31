<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Initial process parameters

`dlls/ntdll/aros/process.[ch]` serializes normalized Windows ARM64
RTL_USER_PROCESS_PARAMETERS into native staging memory. The caller supplies
UTF-16 strings, a double-NUL-terminated environment and actual numeric handle
identities. All pointer fields in the result are relative to an explicit guest
base. Native staging pointers are never installed into the guest structure.
No guest memory is dereferenced by this helper.

Measure with `wine_aros_params_size`, reserve/commit sufficient memory through
`wine_aros_vm_allocate`, then build with that returned base. Transfer the bytes
through the owned service boundary and store the guest base in
PEB.ProcessParameters. This ownership is required because Wine's
`init_user_process_params` copies parameters into its heap and releases the
original block through NtFreeVirtualMemory(MEM_RELEASE).

The allocation must remain tracked until Wine releases it or process teardown
reclaims it. An untracked bootstrap reservation is not an acceptable substitute.
The helper itself does not allocate guest memory, assign handles, initialize a
PEB/TEB, load an image, or call LdrInitializeThunk.

Strings exclude their terminator, cannot contain NUL and have at most 32766
UTF-16 code units. Every serialized string has a NUL and an eight-byte-aligned
buffer. Environment length includes its final double NUL, with no trailing
entries after an earlier double NUL. Empty strings and environment are valid.
AllocationSize/Size cover parameters and strings; EnvironmentSize covers the
separate trailing environment bytes, following the pinned Wine layout.

Failed validation or native allocation leaves output untouched. Serialization
uses temporary native storage so input/output aliasing cannot corrupt sources.
The native caller must supply accessible, stable input buffers for their stated
lengths. Layout assertions compile against actual Windows ARM64 Wine headers;
HOST sanitizers check relocation, Unicode preservation, bounds and refusals.
`tools/test-process.py` also optionally cross-compiles the helper for AROS.
Compilation and HOST tests do not establish process startup under AROS.

[Evidence](process-evidence.json). Private downstream work, no upstream submission.
