<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Isolated guest Win32u build profile

`WINE_AROS_GUEST` explicitly enables the Win32u implementation declarations in
Windows PE code. It does not enable `WINE_UNIX_LIB` or its Unix CRT assumptions.
Wine class/window/message/GDI logic can therefore retain Windows pointers in the
isolated address space. Native presentation, input, session ownership and server
requests require separate service boundaries. The [guest callback helper](AROS-CALLBACKS.md)
provides nested calls into the original ntdll callback dispatcher.

The private `dlls/win32u/aros/guest/pthread.h` adapter uses real ntdll run-once
and critical-section routines. It is neither a public pthread ABI nor another
AROS POSIX provider. Normal mutex callers must not re-enter; recursive callers
use the Windows critical-section ownership semantics. Failed NT operations raise
an NT status, rather than returning fabricated success. Contended run-once needs
keyed-event NT services, which the native backend does not implement.

The Windows CRT supplies wide-character functions. Parameterless Win32u
exception blocks compile as Windows SEH with the MSVC ARM64 target and
`-fms-extensions -fasync-exceptions`. Generated unwind metadata and a reference to
`__C_specific_handler` establish code generation only, not exception dispatch
or recovery under AROS.

## Reproduction

Apply the complete patch series to the pinned Wine base, then run:

```sh
python3 tools/build-guest-win32u.py --wine ../Build/w-gui-win32u-source \
  --generated-include ../Build/w-con-wine-tools/include \
  --out ../wincompat-aros/artifacts/guest-win32u-fresh
```

Use a fresh output directory. Generated headers must come from the matching
Wine build; the receipt hashes all included inputs and compiler tools. The
nine selected objects cover class, window, message, painting, DC, GDI objects,
font, default window procedure and DIB DC. Warnings and unresolved symbols are
recorded. This tool neither links a DLL nor executes Wine.

The separate wincompat-aros `tools/build-wgui-locks.py` fixture exercises the
adapter using genuine ntdll and then executes the existing console workload.
It checks repeated once calls, static mutex initialization, recursive ownership,
invalid attributes and destruction. It does not exercise contention or SEH.
See wincompat-aros/docs/desktop/guest-profile-evidence.json for runtime evidence.
