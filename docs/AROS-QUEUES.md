<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native thread queues and shared input

server_queue.c serves get_msg_queue114, get_msg_queue_handle113,
set_queue_mask116, get_queue_status117, get_thread_input188 and the posted-message
profile send_message119/MSG_POSTED, post_quit_message120 and get_message122. Each live thread
has an independently owned queue/input pair, bounded to64 retained queue objects.
Native thread/channel identities come from the actual process registry. Creation
requires a bound desktop, which the input owner retains independently of public
handles. Locators identify real slots in the common session store.

The96-byte queue payload carries actual native monotonic100ns access time,
wake/changed masks and bits, internal bits and zero hook counts. The320-byte
input payload initializes inactive focus/capture/caret/cursor/keys and key epoch1.
Pinned PE assertions bind fields and request/reply IDs. Foreground lookup returns
no input until a real foreground owner exists. Foreign thread lookup does not
create a queue. Querying status before queue creation returns empty state.

A queue handle uses a distinct native type with SYNCHRONIZE behavior. Its
private manual-reset event has no public event handle and cannot be signalled
by NtSetEvent. The existing wait coordinator accepts additional typed handles
through an optional acquire callback returning a retained native capability; ordinary
event/thread admission is unchanged. Closing a handle preserves an admitted
wait's reference. Producer bit bookkeeping updates real shared state and the
wait predicate; it does not create or deliver a Windows message.

A desktop switch replaces the existing input slot and invalidates its old id,
retaining the queue identity. The desktop manager invokes this transfer after
pinning the destination and before releasing the previous binding. Failure
refuses the switch or latches poison before resume. Thread retirement revokes
queue/input slots before dropping desktop ownership and the thread's queue
reference. Public handles can retain the native queue/event after retirement;
retirement does not fabricate a wake. Process rundown closes handles and drains
queues before desktop, class and shared managers. Compound retirement failures
poison the store even if an individual first write could otherwise be retried.

HOST sanitizer tests cover publication, state, real pending/wake/collection,
retention after handle close, masks/status, per-thread identity, desktop
migration and injected retirement failures. The real Windows diagnostic checks
RO queue/input bytes, stable locators, typed queue handle timeout, refusal of
NtSetEvent, mask publication and clean close on main plus two workers. These
state/wait checks are distinct from posted-message qualification below and a full
MsgWait loop.

Synchronous sent-message results, notifications/callbacks, hardware messages,
timers, hooks, attached input groups, foreground activation and input-driver FD
require separate providers. Polling events without an FD follows Wine's early
return. Shared KUSER tick alignment and hung-window timing require separate
qualification. Native presentation and the interactive editor have their own gates.
Run [test-queues.py](../tools/test-queues.py) for mechanism evidence; actual guest
receipts live in wincompat-aros/docs/desktop/queue-evidence.json.


The desktop paint owner publishes QS_PAINT using actual pending region/internal
paint counts. A count change with remaining owners reasserts changed bits; the
last validation clears readiness. Queue retirement first destroys its thread's
windows so their paint sources drain while the queue still exists. Queue manager
lifetime installs/removes the desktop publication callback. WM_PAINT construction reads these native owners after posted/quit messages,
retaining pending regions until update-region validation.


## Cursor query and display count

Request279 supports cursor handle queries/updates and signed display-count
deltas on each independent native input owner. It reads position, clip and
last-change from the retained desktop's owned shared_cursor payload. Cursor
handles must resolve as genuine ICON-type USER objects; invalid/wrong-type
values return ERROR_INVALID_CURSOR_HANDLE. Count overflow returns integer
overflow without changing state. Desktop input migration resets the input
payload; process/thread retirement frees the owning shared slot.

Updates stage the entire input payload and publish before committing private
state. Publication failure poisons the session; stopped-client cleanup continues
retiring queues despite an earlier desktop publication failure, preserving the
failed verdict while draining ownership. Position/clip flags are unsupported
until real hardware-message ownership exists. Native cursor images and
foreground cursor notification are separate from retained handle/count state.


## Owned posted messages

Request119 accepts MSG_POSTED with no send flags into an existing recipient
queue. The recipient is resolved through the native live thread registry;
posting never creates another thread's queue. Each FIFO entry owns complete
binary data, full HWND/64-bit parameters, recipient cursor coordinates and
32-bit monotonic milliseconds. Known abbreviated HWNDs normalize to full USER
identities. Unknown posted handles remain opaque, following Wine's wire
semantics. The manager bounds4096 entries and4MiB of retained variable data;
the wire retains its1MiB complete-request limit.

Request122 filters by message range, queue category and HWND (including child
windows). HWND1/-1 select thread messages. Peek preserves the entry; PM_REMOVE
retires exactly the selected entry. A short response reports full payload size
and STATUS_BUFFER_OVERFLOW without consuming data. The shared changed-bit
clearing rules and pending masks follow Wine. FIFO/hotkey/quit changes publish
QS_POSTMESSAGE, QS_ALLPOSTMESSAGE and QS_HOTKEY through the existing typed wait
predicate. New posts reassert changed bits even when another post is pending.

Request120 stores a separate quit flag/code, replacing an earlier code. Posted
messages have priority; the quit flag ignores the numeric message filter and
sign-extends its exit code. Peek retains it and removal retires it. Window
destruction purges its owning queue's entries before retiring the window; a
purged WM_QUIT becomes the queue quit flag if one does not exist. Thread/process
rundown releases all retained entries before queue/input slots and desktop
ownership. Counters reach zero before successful manager destruction.

Queue publication precedes normal append/removal. Publication failure latches
fail-stop before another client resumes; stopped-client cleanup still drains
entries. A matching paint request constructs MSG_POSTED/WM_PAINT from the native
thread/desktop repaint selector. It preserves update regions on peek/removal;
internal-only hints retire through the producer and clear stale wake state.
Queue snapshots are committed before selection and refreshed after producer
publication so stale bits cannot overwrite a retired owner. Native hardware,
timer and synchronous sent-message delivery are outside this profile.
Actual Windows and HOST results are scoped in
[the posted-message evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/posted-message-evidence.json).

## Caret ownership

Requests196/197 retain the caret HWND/rectangle in the current input's readonly
shared object and hide/state in the native queue. An ordinary window must belong
to this input's thread; input attachment is outside the admitted profile. Moving
a caret retains its extent; same-window replacement retains its origin; hide
counts clamp at zero. Destroying the caret window clears state before retirement.
Publication failures poison the provider; coordinate/count overflow preserves
prior state. These requests do not implement rendering or blink timers.

## Focus and active window

Requests193/194 normalize a live window identity and require the current input's
thread owner. Focus and active HWNDs occupy separate readonly shared fields;
zero clears either and successful replies contain the previous full handle.
Window retirement clears matching input references. Activation remembers the
selected HWND on its owner chain; window-info last_active falls back to the
queried window after a recorded popup's destruction. Publication errors poison
the provider. Foreground selection, input attachment and hardware event delivery
are separate from these operations; no focus messages are fabricated here.

## Native driver readiness

The serialized native producer uses wine_aros_queue_driver to publish its actual
readiness as QS_DRIVER in internal_bits. The retained queue wait handle remains
signaled while any internal source is pending, independently of public masks.
Clearing driver readiness preserves public producers. poll_events/rearm reflects
a still-ready registered native source instead of a Unix fd. This is driver
notification, separate from MSG_HARDWARE construction/acceptance and key state.

## Legacy mouse hardware records

Keyboard and mouse share one ordered hardware list and one stable acceptance-ID
namespace. A mouse producer supplies an actual owning HWND and desktop pixel
coordinates, using internal absolute-movement semantics. Child hit testing stays
in Wine. The queue chooses capture when present, otherwise the supplied HWND;
keyboard focus is not a mouse target. An absent/dead owner or a foreign desktop
is refused. Untargeted injection, relative motion, wheel, raw-input registration
and hooks require separate providers.

One producer request stages every admitted move/button record before publishing
cursor, desktop button state, input lock and queue wake bits. Resource exhaustion
occurs before publication. Partial publication poisons the session and frees
staged records. Movement and button queue bits remain distinct from QS_KEY and
are recomputed when mixed hardware is accepted. Peeking/filtering retains IDs
and ownership; acceptance updates synchronized button state. Window destruction
discards its mouse records, queue retirement drains all hardware.

This server mechanism does not qualify the native driver event translation or
physical pointer delivery. The Windows application and Native producer must be
exercised together under the supervised QEMU profile.

Window destruction counts its successfully removed mouse records in
`hardware_window_retired`, a subset of `hardware_discarded`. Increment occurs
only after the owned record is removed. Focusless keyboard removal and generic
queue retirement do not increment it. This distinguishes invalidated HWND input
from unexplained delivery loss; all hardware still obeys accepted/discarded
accounting and zero pending ownership at process teardown.

## Window and thread timers

Queue164 admits set_win_timer126/kill_win_timer127 for WM_TIMER/WM_SYSTIMER.
Timers belong to their window's same-process thread queue, or the calling queue
for thread timers. Opaque IDs/callback values remain copied integers. Foreign
process ownership refuses. The bounded store holds at most4096 timers; thread
IDs are collision-checked in the Windows-compatible0x101..0x7fff interval.

Native monotonic time determines readiness. The serialized coordinator calls
wine_aros_queues_timers_poll before polling waits, publishing QS_TIMER and the
existing real queue event. GetMessage selects timers after posted/hardware/paint
messages and honors HWND/message filters. Non-removing peek retains the due
state; removal advances to the next future period and coalesces missed periods.
Kill/replacement and HWND/thread teardown retire readiness and owned storage.
Clock/bounds errors refuse; shared-publication errors retain existing fail-stop
rules. No kernel timer copy or new POSIX implementation is introduced.

HOST tests cover deadlines, real waitable readiness, filters/peek/priority,
coalescing, replacement, same-process window-owner routing, thread IDs, overflow,
kill/stale/window/thread cleanup and refusal behavior. Actual x86 Windows window
and thread timers pass the linked component gate. TIMERPROC callback execution,
cross-process timers and native M1 qualification remain separate.
