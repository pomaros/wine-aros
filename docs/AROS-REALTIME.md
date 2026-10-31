<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Windows realtime query

NtQuerySystemTime uses protocol20 to request a native UTC realtime snapshot.
The integration calls the existing shared AROS POSIX clock_gettime(CLOCK_REALTIME)
provider, which performs the native epoch/timezone conversion. Wine adds the
Unix-to-Windows epoch offset and converts normalized nanoseconds to100ns ticks.
No separate native clock implementation or kernel ABI is introduced. Clock
precision remains the provider's precision;100ns units do not imply100ns accuracy.

The copied request carries the guest LARGE_INTEGER address as an integer.
The backend validates its numeric range and refuses absent/failed providers,
non-normalized nanoseconds, dates before1601 and signed64-bit tick overflow.
The response contains status and ticks. Only successful replies cause the guest
assembly to store eight bytes in its own address space; native code never
follows the guest pointer. Unmapped/read-only output still requires the broader
exception-to-NTSTATUS work. This path does not implement setting system time or
NtQueryPerformanceCounter, and does not change the monotonic wait/deadline clock.

The sanitized HOST test exercises epoch/subsecond boundaries, signed overflow,
protocol/pointer refusals and provider errors. Native evidence belongs to the
consumer integration's docs/desktop; compiling this code does not prove a
Windows call returns the native clock correctly.
