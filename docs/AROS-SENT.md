<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Copied synchronous messages

Patches117/118 implement the scalar MSG_OTHER_PROCESS transport and attach an
owned sent-message provider to the Native thread queues. The independent MIT
broker contract comes from wincompat-aros; it is included at build time rather
than copied into Wine. Wine source additions retain LGPL-2.1-or-later licensing.

The adapter maintains independent per-thread source-result and receiver stacks.
Non-consuming readiness polling publishes QS_SENDMESSAGE and terminal stack-head
QS_SMRESULT through queue bits. get_message delivers sent work before posted
filters and internal-only handling. Early replies remain immutable; final reply
removes the receiver frame. Timeout, cancellation and destination retirement
preserve the corresponding Wine status semantics.

Only scalar custom messages and the explicitly admitted zero-argument system
notifications are supported. Pointer-bearing message layouts are refused.
SEND_MSG_ABORT_IF_HUNG requires a trusted activity provider; an absent provider
returns unsupported rather than inventing recipient responsiveness.

Run tools/test-sent.py for sanitizer/HOST, wire layout and optional AROS-object
checks. Queue provider ordering and ownership are checked by tools/test-queues.py.
Neither tool qualifies Windows execution. Native binding, actual paired Windows
message execution, regression receipts and remaining clipboard gates belong to
[wincompat-aros evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/sent-adapter-evidence.json).

Patch119 exposes active Native queue snapshots: actual channel/thread identity,
shared access time converted from100ns units to microseconds, and the real
wake-mask/changed-mask/internal-bit signal expression. Snapshot callbacks cannot
mutate the queue list; errors stop publication and propagate to the coordinator.
The Native service owns cross-client activity and canonical WINDOW resolution.
