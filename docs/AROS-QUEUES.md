<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native thread queues and shared input

server_queue.c serves get_msg_queue114, get_msg_queue_handle113,
set_queue_mask116, get_queue_status117 and get_thread_input188. Each live thread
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
checks do not qualify native message delivery or a full MsgWait loop.

The profile has no message payload lists, PostMessage/SendMessage, timers,
hooks, attached input groups, foreground activation or input-driver FD. Polling
events without an FD follows Wine's early return. Shared KUSER tick alignment,
hung-window timing and native queue producer/wake integration need separate
qualification. Presentation, text and the interactive editor remain later gates.
Run [test-queues.py](../tools/test-queues.py) for mechanism evidence; actual guest
receipts live in wincompat-aros/docs/desktop/queue-evidence.json.


The desktop paint owner publishes QS_PAINT using actual pending region/internal
paint counts. A count change with remaining owners reasserts changed bits; the
last validation clears readiness. Queue retirement first destroys its thread's
windows so their paint sources drain while the queue still exists. Queue manager
lifetime installs/removes the desktop publication callback. This is native source
ownership and wake signaling, separately from WM_PAINT message construction.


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
