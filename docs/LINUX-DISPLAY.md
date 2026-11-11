<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Linux personality display events

The AROS user driver in Linux0001 sends window commands to LinuxHost through
/dev/aros-display and reads fixed-size native input/activation records. Mouse
coordinates passed to NtUserSendHardwareInput are screen pixels; SendInput’s
normalized0–65535 coordinate convention does not apply to this driver boundary.

Wine uses the device as the message queue’s driver wake descriptor. Its
ProcessEvents result acknowledges that records were consumed so wineserver can
clear QS_DRIVER and rearm the descriptor. Returning FALSE after consuming only
activation records leaves that wake pending. A zero-duration message wait can
then repeatedly see the internal driver wake without any requested Windows
message, preventing an event loop from becoming idle.

Linux0005 reports a drained batch whenever read returns bytes, including
activation and discarded/unsupported records. Linux0006 also acknowledges an
empty descriptor (EAGAIN): another GUI thread can consume the records before
this thread handles its notification, because the descriptor is process-wide. Whether a record becomes a Windows
hardware-input message is separate from acknowledgment of the descriptor.
The public visible-window zero-wait reproduction and Qt periodic fixture live
in wincompat-aros/tests/linux. They require actual Native execution and complete
results, not just a successful DLL build.

`tools/build-linux-driver-delta.py` re-links the original win32u byte-for-byte,
then compiles only driver.o from the selected frozen source. Its receipt binds
all link objects and compile dependencies. It is a diagnostic component delta;
a coherent distribution needs the maintained Linux patch queue replay and its
normal integration gates.

## Opt-in message timing

`WINE_AROS_TRACE_MESSAGES=1` enables bounded per-thread message and
WH_GETMESSAGE hook timing (256 slots, at most36 reports per slot, ten-second
intervals). Message samples separate the get-message server call and inclusive
hook time. Hook samples separate start-chain RPC, nested next-hook RPC,
callback and finish-chain RPC. The callback includes the nested next-hook
calls; these fields must not be added together as exclusive costs. Recursive
hooks can also overlap. Durations are wall time with millisecond resolution,
including scheduling delays, and do not measure CPU utilization. No message
contents are retained. These diagnostics do not change hook selection or
execution and are disabled unless explicitly requested.
