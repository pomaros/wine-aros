# Patches for Wine's unmodified Linux side on AROS

Wine 11.0 builds as an aarch64-linux-musl program and runs under the
LinuxHost controller of wincompat-aros (src/linux). This Linux queue is separate from the native AROS queue in patches/.
Apply entries in series order on the pinned Wine source. The maintained
LinuxHost build also uses wincompat-aros/third_party/wine/0001 for excluding
controller mappings from Wine address selection.

- 0001: an AROS user driver in win32u. Windows are shown as Intuition
  windows by the controller through /dev/aros-display, and AROS input comes
  back as hardware input.

- 0018: presents Vulkan swapchain images through that display descriptor.
  Set `AROS_VULKAN_ICD` to the patched Linux Mesa Venus ICD selected by
  `VK_DRIVER_FILES`. Wine registers the callback while the Vulkan loader
  creates its headless surface and realizes the selected device's surface.
  The driver then uses the existing display protocol for each BGRA frame.
  Wine retains its default Vulkan behavior when the callback is unavailable.
  The M1 AGX window diagnostic and the comparison on Linux ARM64 are
  recorded in the wincompat-aros journal.

- 0002: first-write tracking for Windows copy-protection metadata. On4KiB
  hosts, a successful write fault changes WRITECOPY to READWRITE (also retaining
  execute permission). Initial views are armed after signal setup, allowing
  native ntdll bootstrap writes. MAP_PRIVATE supplies data isolation; the
  handler does not emulate Linux fork copy-on-write. See WINE-2 in
  [BUGS.md](../docs/BUGS.md). Wine-derived code remains LGPL-2.1-or-later.

Actual LinuxHost/api36s focused PE32 gate: image/file transitions, untouched
neighbor, executable copy view, repeated writes and file isolation pass with
MEMORY-COW PASS failures=0. Input: Wine worktree a2b325f9, delta
Build/w-wine-cow-build3/ntdll.so SHA256
d4d931aee10f89efcdd4154698436d4157e833a7e48d901d239c095fccf6b5f4.
The baseline object has identical allocated sections and associated normalized
relocations to the installed w-unix-wine build. Only virtual.o and server.o
are replaced; the original guest DLL is preserved in Build/w-wine-cow-build1.
Guest log: Build/w-linux-launch/memory-cow5-current.log; independent probe:
wincompat-aros/tests/linux/win-memory-cow.c.

Limits of0002 alone: larger native pages retain the old behavior; persistent
dirty-page history needs0003 below. Writes made before
signal setup are not observed. Guard/write-watch precedence is retained in code
but not independently qualified by this gate. CEF and Battle.net acceptance
remain separate. Nothing is submitted upstream.

Queue replay on clean pinned source plus the controller mapping prerequisite
passes at9a31b46787bead2b014a4115fe2937353c4ab446; all three changed ntdll
files equal the tested build inputs.0001 is a raw diff (git apply), while0002
is a mail patch (git am). Build/w-wine-cow-build3/replay.txt retains the check.

- 0003: keep an internal private-page bit after an observed copy fault, preserve
  it through protection changes, and exclude it from VirtualQuery protection
  grouping. Reapplying copy protection to an already-private page immediately
  reports READWRITE/EXECUTE_READWRITE, matching the pinned Wine tests. This avoids
  retrapping the same loader pages when protection is toggled. Access checks on
  FILE_MAP_COPY allocations remain unchanged. LGPL-2.1-or-later, Wine-derived.

Source commit415cbdd9; tested Build/w-wine-cow-build4/ntdll.so SHA256
de82411da59e952f77ec406bacdcf686c2cd95820ac46ef54fb9bcef4a28eb87.
Expanded PE32 SHA828f624214ef16172f569151828a9f5de162705855e387b70839dc4123979e43
passes twice in one maintained Wine session, including readonly-to-copy private
history. Build/w-linux-launch/probe-runner1-current.log retains results. The
runner records3.538/3.585seconds from CreateProcess return to child completion;
this excludes initial Wine bootstrap and is not a whole-application speed claim.
The queue replays at5597fd05c1a2c3c70933bbdab02c1e8c8a0398a7 with tested
ntdll sources equal; Build/w-wine-cow-build4/replay.txt. Larger host pages,
pre-signal writes and independent guard/write-watch runtime tests remain outside
this acceptance. No general Linux MAP_PRIVATE or fork COW claim.

- 0004: opt-in process creation through a small exec relay, avoiding two eager
  copies of the Wine application's address space. The borrowed-VM callback only
  preserves required descriptors and execs; the relay detaches from its own
  small image. No kernel fork COW claim. Source, deployment, mechanism/Windows
  gates and the rejected posix_spawn variant are documented in
  [LINUX-SPAWN.md](../docs/LINUX-SPAWN.md).

- 0007: defer translated thread suspension through the CHPE doorbell and guard
  WoW64 memory callbacks until translator locks are released. See
  [the suspension contract](../docs/LINUX-SUSPENSION.md) and WINE-3.

- 0008: optional bounded wineserver refusal diagnostics. Set
  `WINE_AROS_TRACE_DENIED=1` before wineserver starts to retain up to 2,000
  denied access/security/sharing requests and their replies. This includes the
  access-check reply's access status when the request itself succeeds. Normal
  operation is unchanged without the environment variable. No credentials or
  payload bytes are added beyond Wine's existing request/reply dump formats.

The diagnostic `Build/w-wine-access1` re-links the installed server reference
byte-for-byte (`989fb8c8...`) before replacing only request.o. Candidate
`16d7037d...` runs in the isolated `accessdiag1` Wine session. The identical
file-replacement probe exits 0; its intentionally open destination generates
`set_fd_name_info() = ACCESS_DENIED`, while closed replacement and backup
readback still pass. This establishes diagnostic coverage, not resolution of
Battle.net's 2123 error. Keep captured paths and security descriptors private.

- 0009: opt-in `WINE_AROS_TRACE_MESSAGES=1` counters around NtUserPeekMessage.
  At most256 thread slots per process report an initial marker and36 interval
  summaries each. Summaries contain elapsed time, call count, empty results,
  removed timer/paint/WM_USER+1/other messages, unremoved peeks and maximum
  inclusive call duration. No message payloads are logged. Recursive calls
  contribute to inclusive durations; these are wall times, not CPU samples.
  This is diagnostic instrumentation, not an upstream defect fix. Wine-derived
  code retains LGPL-2.1-or-later. The selected win32u delta must preserve the
  previously deployed driver object and re-link the reference byte-exactly.
  Build/w-wine-message3 records that check; application execution is separate.

- 0010: split the same opt-in message diagnostics into initial driver processing,
  queue processing (including hooks/callbacks), and return processing (including
  empty-queue surface flush/yield). Report each maximum plus total inclusive
  time. These wall times can overlap recursive calls; they do not attribute CPU
  time. Build/w-wine-message4 preserves the byte-exact reference relink check.

- 0011: further split message diagnostics into `get_message` server roundtrips
  and WH_GETMESSAGE hook callbacks. Totals and maxima are inclusive wall times;
  recursive calls may overlap. This distinguishes server waits from application
  hooks without logging message payloads. The same environment switch and
  reporting bounds apply. Build/w-wine-message5 records reference equivalence.

- 0015 checks kernel pool creation before ntoskrnl registers its handlers.
  The full Linux queue with its mapping prerequisite replays onto db11d0fe
  with tree `5a4956a465f902b9d5de8f35bdbf3b53f0c21051`. The locally rebuilt
  ARM64 baseline has byte-identical PE code to the installed reference.
  An installed ARM64 console with the changed module reported all three service
  initialization failures and exited without a guest crash. See WINE-4.

- 0016 creates an ordinary heap for driver data and creates the executable
  heap only when a driver explicitly requests one. Legacy nonpaged executable
  requests retain their original meaning. I/O request packets and PnP IDs use
  non-executable storage. The allocator honors zero initialization and page
  alignment. On installed ARM64 the regression probe checked 150 data blocks,
  both executable requests returned NULL, and the console and its services
  completed with clean shutdown. Full queue tree
  `ad75be31d7daaaaa1ed3834d498ab3119efb9751`.

- 0017 gives ordinary AROS GDI window surfaces a Wine session section for
  each allocation. Foreign window DCs map the owner's pixels and use the
  visible region returned by wineserver. The owning process handles queued
  presentation. Resized surfaces have distinct generations. Layered surfaces
  keep the existing rendering path.

  The maintained two-process PE32 test passed on installed M1 generation 12.
  The worker and owner both read the green pixel 46be14 after the foreign
  draw. The parent read its own blue pixel dc3c1e. Windows returned zero,
  and a direct scanout capture showed both rectangles. The control on the
  previous driver failed at the foreign draw. The complete queue and mapping
  prerequisite replay to tree 702501a61033743ea75f228348d4ddcb676e4586.
