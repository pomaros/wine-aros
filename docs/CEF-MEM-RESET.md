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
