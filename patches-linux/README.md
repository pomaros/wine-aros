# Patches for Wine's unmodified Linux side on AROS

Wine 11.0 builds as an aarch64-linux-musl program and runs under the
LinuxHost controller of wincompat-aros (src/linux). Only these patches are
needed on top of the pinned Wine source; everything else is stock Wine.

- 0001: an AROS user driver in win32u. Windows are shown as Intuition
  windows by the controller through /dev/aros-display, and AROS input comes
  back as hardware input.
