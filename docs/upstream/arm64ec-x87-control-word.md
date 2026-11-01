<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# ARM64EC: x87 control word is 0 after an exception resume

For John. Wine maintainers do not accept LLM-generated code (copyright and
licensing status of LLM output), so no patch is prepared for upstream. These
are the facts for a bug report, or for a fix written by a human.

## Defect

`context_arm_to_x64()` in `dlls/ntdll/unwind.h` (upstream master 2528aff2,
2026-10-30, line 174) starts with `memset(ec_ctx, 0, ...)` and never sets
`AMD64_ControlWord`. The ARM64 context has no x87 state, so the converted x64
context carries control word 0: 24-bit precision control and every x87
exception unmasked. `capture_context()` in `signal_arm64ec.c` uses the
Windows default `0x27f` ("hard-coded x87 control word") for the same reason.

`dispatch_emulation()` (KiUserEmulationDispatcher) converts the ARM64 context
with this function before `BeginSimulation`. An emulator that loads the x87
state from `ContextAmd64` (Box64EC does, in `x87_context_to_emu`) therefore
runs the x64 thread with control word 0 after any exception, APC or
NtContinue that resumes x64 code through the emulation dispatcher.

## Observed effect

A Windows x64 console under Box64EC: after a vectored handler continues an
access violation, `fild 7; fild 3; fdivp; fstp qword` yields 7/3 rounded to
24 bits instead of the correctly rounded double, and `fnstcw` reads 0.

## Suggested direction

Set `AMD64_ControlWord = 0x27f` in `context_arm_to_x64()`, matching
`capture_context()`. A complete fix would preserve the emulator's actual x87
control word across the round trip; the ARM64 context cannot carry it.
