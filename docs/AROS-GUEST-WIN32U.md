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

## Direct PE implementation module

`aros/guest_module.c` replaces both `main.c` syscall thunks and `syscall.c`
Unix table registration in the guest implementation build. The DLL exports the
implementation functions directly. Its process attach disables thread callouts;
actual GUI initialization belongs to NtUserInitializeClientPfnArrays/init_user.
The pinned unsupported-call stubs retain Wine's explicit exception path. This
entry object does not imply a linked or runtime-qualified Win32u DLL.

The guest profile exposes the implementation-side Vulkan wrapper structures,
as it does for the GDI/OpenGL structures. That supplies consistent compilation
interfaces; it neither loads a Vulkan library nor qualifies a graphics driver.

`tools/build-guest-win32u-module.py` compiles the complete profile and records
all per-file outcomes, instead of stopping at the first error. It generates
D3D11/D3D12 and SDK-layer headers with the supplied pinned Wine WIDL into its
own output directory. The original console build's generated headers are read
only. The receipt binds the WIDL/compiler, source commit/tree, included inputs
and generated headers. `PARTIAL_OBJECT_BUILD_NOT_LINKED` is an inventory result,
not a successful module build. Use fresh output paths:

```sh
python3 tools/build-guest-win32u-module.py --wine ../Build/w-gui-win32u-source \
  --generated-include ../Build/w-con-wine-tools/include \
  --widl ../Build/w-con-wine-tools/tools/widl/widl \
  --out ../wincompat-aros/artifacts/win32u-module-fresh
```

The profile has46 source files because one guest module replaces two Unix/PE
entry files. The remaining host-library and private-ntdll dependencies require
actual PE/native providers before linking and execution. Evidence and the
unresolved-provider inventory live in wincompat-aros/docs/desktop/module-evidence.json.
