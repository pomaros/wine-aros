<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native desktop ownership and thread bindings

The process-local native server profile owns Wine desktop requests177..184:
create/open, input-desktop selection, close, thread get/set and desktop object
information. Desktop handles use a distinct type in the common process handle
table. Desktops retain their station independently of station handles and use
one named-object lifetime per station. Names preserve UTF-16 bytes, with optional
case folding through the existing pinned NLS map. The profile bounds desktops
and bound threads to64 each. ACL evaluation and generic access mapping are not
implemented; access grants are constrained to the desktop mask.

Creation requires WINSTA_CREATEDESKTOP on the actual process station handle.
A desktop allocates a genuine shared-object slot from the session-wide store.
Its304-byte desktop_shm_t payload contains flags, cursor, keystate and monitor/
keystate epochs. Pinned Windows layout checks bind every encoded offset. New
cursor/keys are zero, epochs are1, and root/virtual flags follow the Wine creation
and inheritance rules. The rest of the shared union is zeroed by the store.
Updates preserve object identity and use the common seqlock publication path.
Locators contain actual backing offsets and IDs, never native addresses.

Thread queries validate real admitted live IDs/channels through thread.h.
A thread without a desktop initially returns no handle/locator. The first
assignment establishes a process default and assigns it to existing unassigned
bindings; later threads inherit it. A process-default reference and every thread
binding hold counted handle pins. Switching a thread preserves the default
reference and refuses changing desktop while that thread has window users.
Window providers must call the private desktop_user retain/release API for
actual window ownership; window creation itself is separate work.

Server close_desktop returns DEVICE_BUSY for a pinned handle, while direct
NtClose returns HANDLE_NOT_CLOSABLE. DEVICE_BUSY is the warning NTSTATUS
0x80000011; the PE layout gate checks the native constant against Wine headers.
Last close invalidates shared identity before freeing desktop/station ownership.
The handle table's pre-close guard can return a publication error and leave the
handle intact. A refused initial write leaves state unchanged; an odd-sequence
failure poisons the store. The native controller checks poison before every
service completion, including NtClose, so it cannot resume after a torn publish.
Forced process rundown skips the close guard with all clients stopped and
records any invalidation failure instead of reporting a clean result.

Thread retirement releases its binding before its registry record disappears.
Process teardown drops all thread/default pins and desktop handles before
stations and the shared store are destroyed. Input selection tracks the actual
owned desktop for a visible station. It supplies object identity, not physical
keyboard/mouse routing or foreground window behavior. Object-info queries return
flags and original-case names, including station-qualified desktop names.

HOST sanitizer tests exercise defaults, inheritance, busy-window-user protection,
station lifetime, close-guard retry and poisoned publication cleanup. The real
Windows ARM64 fixture reads RO-mapped metadata, checks epoch/key initialization,
Unicode alias lookup, flag publication, default/current pins, stale-ID invalidation,
slot reuse and bindings in three actual Windows threads, then runs the full
station/class/registry/TLS/Win32u/W-CON regression. Evidence belongs in
wincompat-aros/docs/desktop/desktop-evidence.json. These gates do not qualify
native window/input surfaces, queued messages, desktop windows, font rasterization,
clipboard, cross-process sessions or translated x64 execution.
