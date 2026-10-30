<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Provenance

[upstream.lock.json](../upstream.lock.json) identifies the Wine base.
The Wine mirror retains upstream source and license notices; consult COPYING.LIB
and individual files before deriving changes. The patch queue does not contain
a vendored Wine tree.

Original documentation and standalone integration tooling are Copyright (c)
2026 John Knipper, MIT. Wine-derived code is not covered by that blanket grant.
Every added patch records source URL/revision, authorship, license, purpose,
upstream disposition and validation. Separate third-party notices accompany any
future binary distribution.

D4Mac is an application/dependency reference, not a Wine source distribution.
Its reported export fix and synchronization choices require locating the actual
source changes and checking semantics before reuse. The project does not import
GPTK, Rosetta, game assets, redistributables or Wine prefixes.
