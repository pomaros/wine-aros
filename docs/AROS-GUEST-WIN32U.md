<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Isolated guest Win32u build profile

The WoW64 PE guest initializes native ntdll RTL translations once before USER
initialization. The32-bit locale initializer publishes the actual case/ANSI/OEM
NLS mappings to the native PEB; the guest uses RtlInitNlsTables and
RtlResetRtlTranslations with those mappings. A real Unicode case table is
required. Absent ANSI/OEM mappings select Wine's UTF8 table convention. Ordinary
native64 loader initialization is retained. No ASCII-only replacement table is
substituted for Unicode behavior.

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
entry files. The bound profile has no optional host FreeType/EGL/Vulkan library. Host-only
headers and initialization follow those feature guards; no dynamic-loader stub
pretends to load a host library. Font resources use the same Windows font
directory as Wine's Windows font search. UTF-16 diagnostic conversion uses
the genuine ntdll UTF-8 converter, with strict replacement refusal and bounded
output. D3DKMT descriptor transfer returns NOT_SUPPORTED before submitting a
server request because Unix fd integers are not owned native handles.

`tools/link-guest-win32u.py` consumes a matching complete object receipt, adds
the actual server/callback adapters and Wine spec export table, and links
against the existing NT/CRT/kernel32 import libraries. It verifies every spec
name/ordinal, the four explicitly exported implementation helpers, actual
provider DLL export names and the absence of writable executable sections.
Export count is not implementation coverage: Wine's unsupported-call stubs
retain their exception path. The link tool does not execute the DLL.
Evidence lives in wincompat-aros/docs/desktop/module-evidence.json.

## Guest reader/writer locks

The private pthread-shaped adapter uses actual NT SRW locks. Shared acquisition
permits simultaneous readers; exclusive acquisition records the writer's Windows
thread ID to select the corresponding release operation. Try operations return
EBUSY on contention, and destruction checks for live SRW state. Non-default
attributes are refused. This remains a private Wine adapter, not another POSIX
runtime or a public AROS pthread ABI. Blocking operations preserve genuine NT
behavior; queued wake paths require the native keyed-event services and are a
separate qualification gate.

The class fixture tests two shared owners with actual event rendezvous, refused
writer acquisition, exclusive ownership after both workers join, refused readers
while exclusive, and live/idle destruction. Its UTF-8 cases cover accents,
surrogate pairs, embedded NUL, strict/non-strict malformed input, short output
and overflow refusal. The DLL load/unload probe is explicit and separate; the
[process-wide TLS service](AROS-TLS.md) handles ordinary and expansion slots with
loader-lock ownership, acknowledged peer suspension and mapping leases. The
load/unload gate is distinct from GUI initialization.


## Static FreeType backend

`tools/build-guest-freetype.py` builds the pinned unmodified FreeType2.14.3 as
Windows ARM64 static code, records consumed headers/sources and validates every
C object as COFF-ARM64. It retains FTL notices in the source inventory; binary
packaging must carry the FreeType Team attribution. External optional compression
and shaping dependencies are disabled in this initial recipe. COFF timestamps
are recorded, so a successful recipe is not a bit-for-bit archive claim.

```sh
python3 tools/build-guest-freetype.py --wine ../Build/w-gui-win32u-source \
  --freetype ../references/freetype-wincompat --out ../Build/freetype-pe-fresh
python3 tools/build-guest-win32u-module.py --wine ../Build/w-gui-win32u-source \
  --generated-include ../Build/w-con-wine-tools/include \
  --widl ../Build/w-con-wine-tools/tools/widl/widl \
  --freetype-source ../references/freetype-wincompat \
  --freetype-build ../Build/freetype-pe-fresh/build \
  --out ../Build/win32u-freetype-fresh
```

The module receipt binds the archive and FreeType headers. The existing linker
consumes those recorded static libraries automatically. Guest FreeType binds
actual FT functions directly, without dlopen or Unix fd/mmap imports. File-backed
fonts use NT open/section/map/unmap/close ownership; engine code does not fake
missing native services. Font registration from memory uses the same genuine
FreeType engine. Raw file section support, font deployment and real metric/glyph
qualification are separate runtime gates.


## Native window driver

The AROS guest profile installs its own user driver instead of falling back
to nodrv_CreateWindow. Create/destroy/placement callbacks send copied integration
packet31 through the existing per-thread mailbox. The trusted native provider
validates HWND/channel ownership and owns Intuition resources. The [provider
contract](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/NATIVE-WINDOWS.md)
and [evidence](https://github.com/pomaros/wincompat-aros/blob/main/docs/desktop/native-window-evidence.json)
separate window lifetime from software surfaces, messages and input. Missing
pixel/event callbacks are not a usable desktop profile.

## Opaque software surfaces

The AROS user driver creates Wine color DIB surfaces and uploads copied dirty
rectangles through packet31 actions4..9. Tokens bind full HWND/channel/generation;
Native storage/presentation belongs to wincompat-aros. No guest pixel pointer is
passed to AROS graphics. The opaque top-down BI_RGB profile rejects shape bitmap
composition. Generic Wine releases bitmap objects before backend destruction,
which retires only the token and owned clip array. See the integration's
SOFTWARE-SURFACES.md and surface-evidence.json for limits and runtime results.

The native pointer consumer translates event kinds3/4 into genuine internal
INPUT_MOUSE move and left/right/middle button flags. The transport supplies
signed desktop pixel coordinates; it does not use public SendInput normalized
coordinates. Buttons use pinned Intuition input codes and their release bit.
Unsupported kinds/codes remain unacknowledged and raise a status; readiness is
acknowledged only after successful Wine hardware-message admission. Native
subscriptions and source ownership belong to wincompat-aros. Cross-window
deactivation and capture transitions require their own qualification.

## Native position intent

Patch0120 carries WindowPosChanged flags/insert-after through copied action13,
version1. The MIT coordinator preserves SWP_NOZORDER and implements supported
front/back intents. Unsupported topmost/sibling ordering returns an error logged
by the driver; geometry-only action3 remains unchanged. The source-built GUI
cohort, runtime results and limitations live in wincompat-aros desktop evidence.

## Layered software surfaces

The user driver admits layered DIBs and converts their premultiplied BGRA color
into straight-alpha BGRA for the native alpha surface. Wine's1bpp shape clips
transparent pixels; global alpha is applied from the high byte of alpha_bits.
Unsupported non-layered custom shapes remain refused. Presentation and native
composition require separate integration evidence; producing the Windows DIB
alone does not prove that it appears on the display.
