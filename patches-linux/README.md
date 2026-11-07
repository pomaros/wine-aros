# Patches for Wine's unmodified Linux side on AROS

Wine 11.0 builds as an aarch64-linux-musl program and runs under the
LinuxHost controller of wincompat-aros (src/linux). This Linux queue is separate from the native AROS queue in patches/.
Apply entries in series order on the pinned Wine source. The maintained
LinuxHost build also uses wincompat-aros/third_party/wine/0001 for excluding
controller mappings from Wine address selection.

- 0001: an AROS user driver in win32u. Windows are shown as Intuition
  windows by the controller through /dev/aros-display, and AROS input comes
  back as hardware input.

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

Limits: larger native pages retain the old behavior; persistent dirty-page
history across later protection changes is not implemented. Writes made before
signal setup are not observed. Guard/write-watch precedence is retained in code
but not independently qualified by this gate. CEF and Battle.net acceptance
remain separate. Nothing is submitted upstream.

Queue replay on clean pinned source plus the controller mapping prerequisite
passes at9a31b46787bead2b014a4115fe2937353c4ab446; all three changed ntdll
files equal the tested build inputs.0001 is a raw diff (git apply), while0002
is a mail patch (git am). Build/w-wine-cow-build3/replay.txt retains the check.
