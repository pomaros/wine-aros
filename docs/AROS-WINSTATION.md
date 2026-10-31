<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native window-station ownership

The process-owned native server profile implements the pinned Wine requests
create/open/close/get-process/set-process window station and station object
information (170,171,172,174,175,184). This is a handle/name/binding service;
the [desktop provider](AROS-DESKTOP.md) adds desktop objects and bindings.
Native windows, input delivery and font rasterization are separate work.

The compatibility namespace provisions real native NT object directories
`\Sessions\0\Windows\WindowStations` before guest entry. Creation/opening
validates a live typed directory handle, its canonical path and its granted
create/traverse rights. Absolute names may use that same directory prefix.
Station names preserve their UTF-16 bytes. Case-insensitive lookup uses the
validated pinned Wine NLS map already owned by the atom provider; station
identity is independent of atom IDs. The profile owns at most64 live stations.

Each station handle occupies the existing process handle table with a distinct
type, access grant and reference. Handles never contain native addresses and
are not recycled. Rights are limited to the station mask, with MAXIMUM_ALLOWED
resolved to that profile grant; Windows ACL evaluation and generic access-mask
mapping are separate work. A last close unlinks the name and frees its state.
Failure during handle allocation does not leave a named station behind.

The process binding retains a handle through a counted close-protection pin.
Direct NtClose returns HANDLE_NOT_CLOSABLE for that handle; Wine close_winstation
maps the rejection to ACCESS_DENIED. Switching bindings pins the new handle
before unpinning the old one. Process teardown drops the binding and closes
all station handles before their namespace and NLS owner are destroyed.
Normal handle-table rundown intentionally ignores close-protection pins.

Station object information returns is_desktop0, original-case names and shared
flags. Updating flags through one handle is observable through another handle
to the same object. Per-station atom/clipboard/monitor ownership, inheritance,
station enumeration and cross-process sessions are not supplied by this lifecycle
profile. Desktop ownership is provided by the separate linked desktop manager. The initial process binding is correctly null;
Wine's real winstation_init creates and assigns WinSta0 itself.

`tools/test-winstation.py` runs sanitizer ownership tests with an isolated ASCII
folding fixture, Windows PE layout assertions and native AROS compilation.
The actual Windows fixture exercises Unicode folding through the real Wine NLS,
both NT/server close paths, shared flags, rebinding and process teardown, then
preserves the class/registry/TLS/Win32u/W-CON regression. Integration evidence
lives in wincompat-aros/docs/desktop/winstation-evidence.json.


## Monitor topology and desktop epochs

Server request173 copies monitor_info records into the current station's native
storage. Each record has raw/virtual rectangles, flags and DPI; these are Wine-
provided data, not invented native display discovery. Shape must be a multiple
of the pinned40-byte record and is bounded to64 monitors per station. Access to
the current station follows the pinned server's zero-extra-access lookup.
The station retains the array independently of the guest request and tracks
its byte count until replacement or final station retirement.

Monitor serial starts at1 as in Wine. An explicit increment, changed record
count/content or initial absent array advances it; identical nonempty data keeps
it stable. Overflow refuses rather than wrapping. Replies return the actual64-
bit serial. New desktops inherit their station's serial; publication updates
all existing desktop RO payloads associated with that station and leaves other
stations alone. The desktop manager installs/removes its publication callback
with its own lifetime, preventing dangling callbacks into retired managers.

Complete replacement storage is staged before publication. Allocation failure
preserves the old array/serial. A shared desktop write failure poisons the
shared store and both managers; the native controller refuses to resume clients
on a partially published topology. Stopped-client teardown releases arrays,
callbacks, handles and desktop/shared owners. HOST injection covers the first
and later writes across two desktops; genuine Windows tests read the actual
RO payloads for stable/forced/changed serials and new-desktop inheritance.
These mechanisms do not create a visible native window or render pixels.
