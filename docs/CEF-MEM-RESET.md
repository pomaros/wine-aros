<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# CEF page-discard compatibility diagnostic

Linux patch0013 recognizes one Windows32 CEF108 image at DLL_PROCESS_ATTACH,
before TLS callbacks and the entry point. With WINE_AROS_CEF_MEM_RESET=1, it
selects the existing MEM_RESET allocator fallback by initializing the private
mapped DiscardVirtualMemory pointer to NULL. The vendor file is untouched.
Wine's DiscardVirtualMemory already implements MEM_RESET; this does not change
page-zeroing guarantees, loader-lock semantics or thread notifications.

The affected CEF path lazily resolves GetModuleHandleW/GetProcAddress while
holding its allocator lock. A DLL_THREAD_ATTACH allocator call can hold the
loader lock and wait for that allocator lock. Selecting the fallback before
initialization removes this lookup from allocator operations. This is an
application compatibility diagnostic, not proof of a generic Wine loader defect.
The pinned Chromium source and source patch belong to the private cef-aros queue.

Recognition requires libcef.dll, I386/PE32, timestamp1670868460,
SizeOfImage0x9f84000, the ASLR-adjusted lookup instructions and their exact
Kernel32.dll/DiscardVirtualMemory literals, a writable nonexecutable section
containing the initializer at RVA0x9814618, and its untouched value0xffffffff.
This is a mapped-image fingerprint, not a complete file SHA256 check. Unknown
images are refused. Normal writable image data receives one four-byte store;
no page protection or executable bytes are changed. The selected/refused
AROS_CEF marker records what happened in the actual process.

Run tools/test-cef-mem-reset.py with --wine-source pointing to the patched
Wine checkout, --vendor pointing to the exact original vendor DLL, and --out
pointing to a fresh HOST output directory. It executes the actual selector
against two mapped image addresses and verifies refusal controls and the exact
four-byte mutation. NT/environment interfaces and loader records are stubbed;
AROS copy-on-write, actual module loading and Battle.net behavior require
separate runtime evidence. Compilation and a selection marker alone do not
qualify application stability or speed.

## Combined Qt timer diagnostic

Linux patch0014 recognizes the I386 Qt5Core.dll with timestamp0x6853395a and
SizeOfImage0x554000. WINE_AROS_QT_TIMER_YIELD=1 enables its independent selector.
Both original conditional branches and the loop-exit instruction sequence must
match. Before Qt TLS or entry initialization, two relative displacements are
redirected to the existing loop exit, including its saved return-value load.
The source correction belongs to the private qt-aros queue: repeated native
timer messages yield to the outer Qt event loop instead of continuing its drain.

The diagnostic uses NtProtectVirtualMemory on the single code page, restores
its previous protection and flushes the instruction cache. A protection/cache
failure aborts DLL initialization; unknown images are refused. Vendor files
remain unchanged. Require the actual AROS_QT selection marker and the AROS_CEF
selection marker when evaluating the combined candidate.

Use the same HOST test tool with --qt and the original Qt5Core.dll to execute
the actual Qt selector. It verifies the eight changed bytes and both branch
targets, negative identity/signature controls and injected NT protection/cache
failures. HOST mprotect checks write permissions only; executing vendor code,
Wine translation invalidation, executable protections and client behavior
require the AROS runtime. This diagnostic is not a source-built Qt package.
