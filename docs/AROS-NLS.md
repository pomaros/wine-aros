<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# NLS data and locale profile

Patch0017 implements NtInitializeNlsFiles, NtGetNlsSectionPtr (case table and
codepages), and NtQueryDefaultLocale. LCID is an explicit process profile;
the initial integration selects en-US (0x0409) for system and user. It does not
infer or claim to mirror the host's language settings.

The native data callback opens the selected real file, reads its complete bytes,
zero-pads the final page, and reserves writable/non-executable staging pages.
The existing protocol12 transfer publishes read-only MEM_MAPPED data before
returning the guest pointer. Missing data, unsupported types, bad ranges and
output overlap fail explicitly. Only the optional size output of initialization
may be null; locale and case/codepage pointer outputs must be present.

NtInitializeNlsFiles selects locale.nls and returns the profile LCID plus mapped
extent. NtGetNlsSectionPtr selects l_intl.nls for type10/id0 or c_NNN.nls for
type11/codepage. Other NLS sections are unsupported. Protocol13 returns the
configured LCID for NtQueryDefaultLocale. Each view has independent lifetime,
can be unmapped through the existing view service and is retired at teardown.
Transfer tokens are bound to channel and syscall; they cannot cross operations.

Readonly data registration reports PAGE_READONLY allocation protection and
MEM_MAPPED, distinct from MEM_IMAGE. Protection changes may hide and restore
read access; writable or executable upgrades return SECTION_PROTECTION.
Kernel APIs provide actual memory and publication; Wine owns the mapping policy.

`tools/test-nls.py` uses real pinned locale.nls bytes with a mock native provider
for selector/transfer/lifetime tests under sanitizers. It does not claim to
validate all NLS formats. View tests cover MEM_MAPPED metadata and protection
refusal; virtual/protection regressions cover unchanged image/private behavior.
Actual AROS evidence must inspect the selected files and Wine's consuming state.

The integration injects locale.nls, l_intl.nls, c_1252.nls and c_437.nls from
the clean pinned Wine nls directory and records their hashes. These third-party
files retain Wine and applicable Unicode/CLDR notices; the integration's MIT
license does not relicense them. No generated NLS blobs belong in the patch repo.
Application profiles may request additional pinned codepages through the
integration driver's --wine-nls-codepage option. The GUI CRT C locale requires
20127 (ASCII); the backend already resolves its c_20127.nls name. This is a
profile data dependency, not a reason to replace Wine's locale implementation.
See [the debugger diagnosis](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/ascii-evidence.json).

## Transport layout

Initial NLS requests use protocol12 with word3=0 and original x0..x7 in words4..11.
NtInitializeNlsFiles0x9e supplies pointer/LCID/optional size outputs in x0/x1/x2.
NtGetNlsSectionPtr0x9b supplies type/id/reserved/output pointer/size in x0..x4.
The shared prepare/chunk/publish protocol retains the original syscall number.
Final replies contain base and mapped extent in words1/2; initialization also
returns LCID in word3. Only final publication success copies those guest outputs.
Protocol13 NtQueryDefaultLocale0x15 uses the original BOOLEAN and LCID pointer,
then returns the profile LCID in reply word1 for a32-bit guest store.
