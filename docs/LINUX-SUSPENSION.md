<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Translated thread suspension in the Linux personality

A translated thread can hold code compilation or invalidation locks that its
suspender needs before returning to translated execution. ARM64 SIGUSR1 must
honor the CHPE CPU area's SuspendDoorbell rather than entering wait_suspend
while InSimulation or InSyscallCallback is set. NtContinue consumes the doorbell
only after both flags are clear, publishes the context to WineServer and waits
for the normal suspend count to reach zero. Native ARM64 threads without a
CHPE doorbell retain the ordinary signal path.

The WoW64 host marks memory notification callbacks through InSyscallCallback.
Allocation, protection, free and unmap pre/post pairs retain the guard across
the enclosed NT operation because translators may retain a lock between those
callbacks. Instruction-cache flush, map notifications and each file-read
notification use individual guards. The blocking file read remains outside
its notification guards. Cross-process work processing also guards translator
callbacks. Nested callbacks restore the previous flag; an outer return with a
pending doorbell captures a context and calls NtContinue after releasing locks.

Linux queue patch0007 changes signal_arm64.c and three WoW64 translation units,
with private helper declarations. FEX binaries and public DLL exports are
unchanged. Preserve the selected cohort's existing objects and recipes when
building this delta. Re-link the deployed ntdll ELF exactly before replacing
signal_arm64.o. Compare the reference WoW64 DLL's loaded sections, including
virtual sizes, RVAs and protections; only its debug-directory timestamp may
differ. Relink with replacement file.o, syscall.o and virtual.o. Record actual
installed files independently of linker timestamps and preserve rollback files.
A compilation receipt is separate from Windows execution.

Use the [Windows context fixture](https://github.com/pomaros/wincompat-aros/blob/main/tests/linux/THREAD-CONTEXT.md)
in both ARM64 and i386 with --jit. Require every context capture, a fixed
counter while suspended, progress after each resume, joined worker and runner
exit0. The default Sleep workload covers a separate ordinary wait path.
These controls do not qualify arbitrary ARM64EC suspension, register editing,
whole-process suspension, every cross-process notification sequence or a
functional application login. Actual Battle.net requires its own run and input
verification.
