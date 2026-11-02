<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Wine downstream workflow

1. Read the wincompat-aros plan and roadmap. Select the pinned upstream commit
   from upstream.lock.json and the exact core/SDK cohort selected by W-AUD.
2. Clone Wine separately. For the initial baseline:

   ```sh
   git clone --filter=blob:none --depth 1 --branch wine-11.0 https://github.com/wine-mirror/wine.git ../references/wine-wincompat
   git -C ../references/wine-wincompat remote rename origin upstream
   git -C ../references/wine-wincompat remote set-url --push upstream https://invalid.invalid/fetch-only
   ```

   If the checkout already exists, inspect it; do not overwrite it. Verify HEAD
   against the lock. A shallow clone is sufficient for inspection, but fetch
   additional history when a change needs ancestry analysis.
3. Use a separate worktree/branch for development on the verified base. Apply
   patches in patches/series order using git am. The series contains relative
   patch filenames, one per line; blank lines and # comments are ignored.
4. Write focused commits in the Wine worktree and export them with git
   format-patch into patches/. Record motivation, host-independent tests,
   licensing and, for an upstream defect, its [BUGS.md](BUGS.md) entry.
   Avoid generated source dumps.
5. Replay the full series on a clean pinned base before publication. Record
   replay/build/test results and the resultant commit/tree identity.
6. Use separate out-of-tree build directories. Host tools and AROS artifacts
   must be distinguished by binary format and architecture. A configure pass
   or successful link does not establish runtime support.

Do not patch Wine around a defective shared POSIX provider. Fix that provider
in its canonical owner, or implement a Wine-specific native backend when the
semantics are genuinely Wine-specific. A defect in upstream Wine code is
fixed in this queue and listed in [BUGS.md](BUGS.md). Wine refuses
LLM-generated code, so nothing is submitted upstream; product delivery never
waits on upstream.
