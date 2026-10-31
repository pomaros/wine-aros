<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Journal

## 2026-10-30 — Private project bootstrap

Created the project documentation and pinned external inspection inputs.
The plan treats the prior upstream POSIX refusal as a delivery constraint:
PomAROS maintains the required facilities, while selected generic improvements
can be offered upstream later with evidence and authorization.

Diablo IV through Battle.net became the stretch target. D4Mac's README supplied
an early mixed-bitness dependency warning; no game or launcher was executed.
The implementation starts with the capability audit and an isolated-process
service-boundary proof. No OS source, target image or accepted SDK was changed.

See the [program roadmap](https://github.com/pomaros/wincompat-aros/blob/main/docs/ROADMAP.md).

Verified both GitHub repositories are private. Local Markdown links and JSON
parse checks passed; source commits, URLs, clean checkouts, disabled upstream
push URLs and agreement of the two Wine locks were checked. The Wine patch
series is empty. These checks qualify setup only, not build or runtime support.


## First AROS ARM64 NT transport

Added the LGPL isolated dispatcher as an ordered patch on Wine11.0, preserving
the PE thunk's two return addresses and copying scalar requests via W-MEM.
Clean replay matches the development tree; assembly compiles for AROS.
Real ntdll NtYieldExecution passes16 calls under coherent two-CPU AROS/QEMU,
with unknown-service refusal and zero ownership after close. This is not full
process initialization or console acceptance. [Evidence](docs/dispatch-evidence.json)
and [ABI/limits](docs/AROS-DISPATCH.md). No external upstream submission.


## Native VM ledger prepared

Added second patch for reserve/commit/decommit/full-release bookkeeping with
native controller callbacks. HOST ASan/UBSan fixture passes, including partial
commit rollback and failed retirement retaining ownership. AROS object compiles;
full two-patch replay equals source tree1200ceb0127f3613264c6712828c811e26ace5a9.
Replay worktree cleaned. [Evidence](docs/virtual-evidence.json). Pointer marshaling,
controller binding and actual NT/heap execution remain pending; no application
qualification claim.
