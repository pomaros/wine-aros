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


## Desktop-owned root windows

An explicit roots attachment supplies the USER and class managers from the
same shared store. Request144 get_desktop_window returns the actual roots for
the caller's bound desktop. Force0 does not create objects; force1 creates
missing Desktop/Message roots and preserves any root already created. Creating
roots requires DESKTOP_CREATEWINDOW on the actual bound handle. The provider
validates the live thread/channel and32-bit process/thread identities.

Each root has a real USER handle and a store-owned window_shm_t with the class
locator and initial per-monitor DPI context0x12. The desktop root carries Wine's
POPUP/VISIBLE/CLIPSIBLINGS/CLIPCHILDREN styles; Message omits VISIBLE. Initial
geometry is empty; this provider has no presentation driver. USER entries retain
the actual creator's pid/tid. Native root records detach from the creator and
report no current thread owner, matching Wine's detach_window_thread behavior.

Class acquisition is temporary during creation. Detachment releases it, so
roots do not block unregistering the creator's classes. Their shared class
locators remain id/offset pairs; readers must reject invalidated identities.
This root exception does not remove class references held by ordinary windows.
The desktop owns roots without a desktop-reference cycle. Last desktop close
revokes root USER identities, invalidates root slots, then invalidates the
desktop itself. Forced stopped-client teardown drains root storage before
USER/class/shared managers. A root publication/revocation failure poisons the
common store or marks desktop failure before the controller can resume clients.
If USER revocation succeeded before a shared-slot write fails, the compound
retirement poisons the store even when that failed write was its first slot
update; rollback would otherwise leave a revoked handle with live backing.
HOST tests inject failures at USER revocation and all three slot-retirement
writes and require stopped-client cleanup without resuming lookups.

HOST tests check backing bytes, styles/DPI, repeated calls, default inheritance,
separate desktops, class detachment and ordered invalidation. The Windows
fixture issues actual requests and reads USER entries/window payloads through
its read-only Wine mapping; workers see their own inherited desktop roots.
Root ownership is separate from ordinary window creation, geometry changes,
drawing, fonts, input and interactive GUI acceptance. Explorer process creation is not supplied by this API.


Root windows embed [property containers](AROS-PROPERTIES.md). Property requests
validate the actual USER handle, then use independent global atoms and opaque
Windows values. Root destruction releases every remaining property atom after
revoking USER/shared identities. A missing display-device property returns the
ordinary absent value; the provider does not manufacture a display GUID.

## Ordinary window lifecycle

Requests142/143 create and destroy thread-owned windows in the same USER table
as Desktop/Message roots. Creation resolves the real class (including instance),
retains its window reference and returns its guest client pointer and extra-byte
count. Each record owns zero-initialized extra bytes, a window shared payload,
style/extended style, instance, native thread/process identity, desktop and
parent/owner relations. The class locator and DPI context are published through
the real shared store before USER identity publication. Desktop CREATEWINDOW
access is required; parent and current desktop must agree. A null ordinary
parent selects the current desktop root. Storage is bounded to4096 ordinary
windows per process profile.

The native queue manager installs a creation callback which prepares the actual
thread queue. HOST desktop fixtures use an explicit mechanism-test callback;
only AROS integration exercises the queue provider. Cross-thread child creation
requires attach_thread_input and is explicitly unsupported in this profile.
Child DPI inherits its parent; top-level DPI follows Wine's requested awareness
and default per-monitor context. Window users pin the creator's desktop binding
against switching until the last window is removed.

Destruction revokes children in iterative postorder, bounding native stack use
for deep trees. Owner relationships do not make owned windows children: owner
references are cleared on owner destruction, and owned windows retain their own
lifetime. USER revocation precedes shared payload invalidation and release of
properties, class references and desktop users/references. Destroy handle0 and
thread retirement remove the thread's remaining windows; stopped-process teardown
removes all ordinary windows before roots and desktop bindings. Failures after
irreversible publication/revocation poison the session; stopped-client cleanup
releases native bookkeeping. Six creation and four destruction write failures
are covered separately from ordinary lifecycle tests.

These records are initially unlinked window state. Geometry, z-order, painting,
message delivery and native presentation are separate operations; successful
creation alone does not display a window.

## Window scalar metadata

Server146/147/148 reads, initializes and mutates native window fields. Supported
indexes cover style, extended style, identifier, instance, Unicode mode and
opaque64-bit user data. Style words remain32-bit; identifier/instance/user data
retain all64 bits. WNDPROC at this boundary is Wine's Unicode-mode flag rather
than a callable native address. Last-active replies identify the window itself
until activation ownership is implemented.

Class-sized extra bytes support unaligned little-endian reads/writes up to eight
bytes, preserving neighboring bytes. Returned previous values are zero-extended
for partial extra-byte accesses. Size/index validation precedes mutation; invalid
indexes return the pinned Win32 error, and zero-byte reads at the end are valid.
Built-in scalar indexes ignore the extra-byte size field as Wine does. Detached
desktop-root mutation through set_window_info is denied.

Initialization and style changes retain PAINT_NONCLIENT for later delivery.
Style mutation fixes WS_EX_WINDOWEDGE using modal/static/frame rules. Extended
style updates preserve TOPMOST on linked windows and clear layered state when
the layered flag is removed. Creation currently produces unlinked records;
linking, activation, actual paint delivery and native presentation have separate
ownership and qualification requirements. Metadata changes do not manufacture
painted pixels or messages.

## Rectangle state and queries

Server156 reads the native window/client rectangles in client, window, parent
or screen coordinates. Storage starts empty at creation. A native geometry-owner
API copies complete parent-coordinate rectangles and monitor DPI, validates
ordered window bounds and preserves state on invalid inputs. This API is a
foundation for the placement provider; it does not implement server155, linking,
exposure, paint invalidation or presentation.

Screen conversion accumulates ancestor client origins up to the desktop root.
Client/window-relative queries remove their corresponding origin; RTL mirrors
the opposite rectangle using Wine's client/window width rule. Parent-relative
queries account for parent RTL. DPI follows the window awareness context and
the top-level ancestor's monitor DPI; requested DPI0 uses that monitor's value.
Intermediate arithmetic uses signed64 values and symmetric nearest rounding,
including negative off-screen coordinates. Results outside signed32 coordinates
return INTEGER_OVERFLOW with no partially copied geometry. This intentionally
avoids wrapping arithmetic rather than exposing wrapped native coordinates.

HOST tests populate native geometry and verify nonzero parent chains, negative
coordinates, all four spaces, RTL,96-to144 scaling, default monitor DPI, invalid
input preservation and overflow. Genuine Windows integration verifies the true
initial empty rectangles through the copied server protocol. Nonzero Wine-driven
placement, z-order/paint invalidation and native presentation require subsequent
integration; empty initial reads are not an interactive-window qualification.


[Region ownership and queries](AROS-REGIONS.md) add ordered child linking,
custom shapes and visible/software-surface clipping. Native placement helpers
copy actual geometry/region ownership; the placement transaction owns exposure and pending paint invalidation
separately from these helpers. Custom pixel-format composition refuses
explicitly rather than returning a surface without required holes.

## Placement and pending paint ownership

Server155 copies window/client/visible/surface/valid rectangles from Wine and
updates the software-surface profile. It validates shape, monitor DPI, parent
RTL conversions and sibling insertion before completing the request. Rectangles
are already resolved by Win32u; SWP move/size decisions are not recomputed from
stale native coordinates. SHOW/HIDE updates style, and RTL parent width changes
shift linked children while retaining their right-edge anchors. Reply fields
report actual style, extended style and visible clipping-surface owner.

Placement stages native geometry/linkage and independent pending update regions
while clients are stopped in the controller. Invalid input, coordinate overflow
or staging allocation failure restores the previous geometry/linkage and keeps
old pending regions. Only after successful staging are update-region ownership
and paint counts committed. An irreversible queue publication failure poisons
the session; clients must stop rather than observe a partially published result.

Exposure is conservatively implemented by invalidating visible windows on the
affected desktop when a redraw-requiring placement changes geometry, visibility,
order, frame or valid-pixel coverage. This can repaint more than Wine's minimal
exposure algorithm, but preserves pixels requiring repaint. Pending regions use
window coordinates and are cropped to window/ancestor client bounds; a temporary
small surface does not discard pending window pixels. NOREDRAW suppresses fresh
exposure while retaining/cropping owned updates. Hiding a parent validates its
newly hidden descendants. Layered software placement admits paint flag4 only on WS_EX_LAYERED windows,
and retains it with the geometry transaction. Custom pixel-format placement
remains unsupported.

Native region update/validation APIs retain per-window paint ownership. The queue
manager publishes QS_PAINT from the thread's actual pending window/internal-paint
counts and signals its existing wait event. Count changes reassert changed bits;
removing one pending window keeps paint readiness while others remain. Validation
clears the bit after the last owner drains. Thread queue retirement removes its
windows before releasing queue/input backing; stopped-process teardown releases
all regions and references. These bits do not themselves deliver WM_PAINT.

HOST tests verify hidden/show/move/resize/hide, preserved updates across a tiny
surface, zero valid-pixel coverage, rollback, RTL anchors, queue changed/wake bits,
wait-event readiness and publication fail-stop. Actual Windows fixture issues
placements, checks screen rectangles and reads real QS_PAINT shared state through
show/hide. Native presentation and paint-message delivery require subsequent
providers and acceptance beyond placement/queue ownership.

## Hierarchy and point queries

Requests150–154 enumerate parents, window lists, class-filtered siblings,
point-hit candidates and fixed tree metadata. Parent links exist before a window
is linked; ordinary enumeration follows the real linked child/sibling order.
Tree queries retain that distinction: an unlinked window reports its parent and
owner but has no previous/next sibling. Recursive lists use preorder and point
candidates use descendants-before-parent order, without native stack recursion.
A query beginning at an unlinked sibling has no fabricated linked successors.

List filters use actual native thread identities and explicit desktop handles
require READOBJECTS. Class filters use retained base atoms and real Unicode NLS
lookup, including start-after-child behavior. Lists151/152 report the true count
and BUFFER_TOO_SMALL without partial handles when capacity is insufficient.
Parents150 and point candidates153 instead return the available byte prefix and
retain the complete count. Fixed tree fields always contain full USER handles.

Point queries convert requested screen DPI to the starting window's parent and
then traverse child coordinates with each window's DPI context. Half-open visible
bounds, custom shapes, pure disabled child exclusion, minimized/disabled descent
rules and combined layered/transparent exclusion follow Wine. A transparent-only
window remains a hit candidate. Signed64 scaling and checked32-bit coordinates
avoid wrap for off-screen inputs. The traversal stages its full result before
copying replies and changes no window state.

HOST checks include nested postorder hits, negative DPI coordinates, named-class
folding, thread/desktop rights, linked/unlinked metadata, custom/style exclusions
and both short-buffer contracts. Windows fixture reads real parent/tree/list/
class/point responses after nonzero placement and repeats point search at144 DPI.
These results are hierarchy data, not physical pointer delivery or presentation.


## Owned window text

Requests157/158 retain an owned UTF16 byte sequence on each real window/root.
Embedded NUL and surrogate units are data; no terminator is appended. SET floors
an odd request byte length to complete WCHAR units and zero length clears.
GET reports the full UTF16 unit count while returning the available byte prefix,
including odd reply capacities. This matches the pinned server wire contract.

Each request is bounded by the1MiB transport and each desktop manager by4MiB
aggregate retained text. Replacement allocates/copies before releasing the old
payload; allocation or quota refusal preserves its data and accounting. Window
and root destruction release text, and successful manager rundown requires a
zero retained-byte count. This ownership is independent of native glyph rendering
and presentation.


## Parent and orphan lifetime

Request149 validates both USER identities and rejects roots, ancestor orphans
and parent cycles. Reparent remains within one desktop; differing native input
threads are explicitly unsupported until input attachment is implemented. A real
parent change inherits nonroot parent DPI in the shared window payload while
retaining the class locator, then relinks the window at its new parent's top.
Publication failure poisons the session before mutating native hierarchy.

A NULL parent unlinks the window and marks it orphaned while retaining its old
parent pointer. Orphan status propagates through ancestors for reparent/new-child
admission and cannot be reversed. Recursive destruction follows owned parent
relations even when the window is no longer linked in Z order. Rectangles and
owner stay unchanged by this server operation, as in pinned Wine.


## Redraw transactions

Request165 applies client-relative invalidate/validate regions to window-relative
pending paint ownership. Whole-client/frame clipping includes visible ancestors;
child propagation follows clipping/minimize/child flags, RTL input mirroring and
parent-to-child DPI conversion. Internal, nonclient, erase and delayed-erase
flags follow pinned Wine precedence. UPDATENOW/ERASENOW synchronization belongs
to the frontend.

A bounded iterative traversal stages owned input/update regions for the entire
affected subtree. Allocation and coordinate errors precede mutation; successful
staging commits all owners before queue publication. Publication failure poisons
the session. A new region or internal owner reasserts QS_PAINT even if another
owner disappears in the same transaction and the aggregate count is unchanged.
The wire admits at most4096 rectangles; hidden-window requests are successful
no-ops before region parsing, matching Wine. This service does not deliver
WM_PAINT or present a native window.


## Layered window attributes

Requests275/276 retain color key, alpha and original flags on the native HWND
owner. A query requires an initialized layered state. A mutation requires
WS_EX_LAYERED; invalid/uninitialized HWNDs use Wine's INVALID_WINDOW_HANDLE
status. LWA_ALPHA updates alpha, a first mutation without that flag initializes
alpha0, and subsequent mutations without it preserve alpha. Color key and all
flags are copied on every successful mutation. Clearing WS_EX_LAYERED resets
initialization; re-enabling it requires a fresh mutation.

An uninitialized layered window suppresses automatic placement repaints, as
needed by the UpdateLayeredWindow path. The first attribute mutation stages a
full-frame/all-children invalidate/erase through the native redraw transaction.
Geometry/allocation refusal preserves attributes and pending paint; publication
failure stops the session. Later attribute mutations do not invent additional
server redraws. Hidden windows retain attributes without creating paint owners.
These are metadata/paint ownership semantics, not color-key/alpha composition.

The redraw transaction is independent of request165's desktop-selection rules.
A NULL-HWND request borrows and releases its current desktop on every path;
implicit desktop redraws cannot retain a permanent desktop lease.


## Update-region delivery and validation

Request163 selects pending nonclient, erase, paint or internal-paint work from
the requested window and continuation subtree. Owned linked-tree preorder,
visibility/minimized gates, WS_CLIPCHILDREN and ALLCHILDREN/NOCHILDREN rules
follow the pinned server. Nonclient-only work waits for repainting ancestors
that do not clip children. Continuation handles must belong to the requested
subtree; selection does not consume a region.

The reply contains the selected full HWND, requested pending flags and its
owned update rectangles in screen coordinates. CLIPCHILDREN subtracts visible
child/custom shapes when the selected window clips children. A clipped-empty
region is encoded as one empty rectangle. Short replies report full byte size
without validating paint. NOREGION selects flags without returning or validating
geometry. Even a zero-flag selection can return the requested window's existing
region, as in Wine. DELAYED_ERASE acknowledges a prior failed erase and survives
a short reply independently of validation.

All response geometry and fallible region work precedes validation. PAINT or
INTERNALPAINT validates the selected window and subtracts its original pending
region from non-clipping ancestors. NONCLIENT intersects pending data with the
client rectangle; ERASE retires erase/delayed flags (the desktop is fully
validated). Empty regions normalize pending paint flags. Successful staging
commits affected owners and republishes queue counts; partial publication
fail-stops the session. Coordinate/allocation errors preserve pending geometry.

WM_PAINT selection is a separate native tree query for the current thread and
desktop. The first pending parent precedes its children; a transparent candidate
defers to a pending opaque sibling. The HWND filter applies after global
selection, preserving parent-before-child ordering. Selection consumes only an
internal-paint hint, republishes derived owner counts and retains real update
regions for request163/BeginPaint validation. No C recursion is used.

## Hardware cursor position publication

The trusted desktop producer publishes signed pixel coordinates and a wrapping
32-bit millisecond timestamp through `wine_aros_desktop_cursor_position`. The
shared desktop owns the cursor; callers receive copied snapshots. Updating the
position preserves clip bounds, flags, keyboard bytes and keyboard generation.
The coordinator serializes this operation with other desktop publications.

A failed shared publication poisons the desktop and shared owner, including an
initial write refusal. Readers and later updates fail; the stopped-client
teardown drains retained desktop references. This primitive does not implement
clipping, target selection, pointer message production or physical delivery.
