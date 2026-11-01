<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Native Wine rectangle regions

server_region.c owns canonical half-open rectangle regions for window clipping
and invalidation. Representation consists of nonempty, disjoint x intervals
within y bands; touching intervals merge, and adjacent identical bands coalesce.
Empty regions have no rectangles. Serialization for Wine's single-empty-rectangle
wire convention belongs to the server request provider, not the algebra.

Union, intersection and subtraction sweep the combined y boundaries and merge
intervals within each band. Inputs may overlap or contain empty rectangles;
inverted rectangles are invalid. The result is staged independently of its
inputs, permitting destination/input aliasing. Allocation, malformed input and
capacity failures preserve the complete destination. Translation checks all
bounds before mutation and returns INTEGER_OVERFLOW if signed32 coordinates
would overflow. Region storage is bounded to4096 rectangles per operand/result.
The API requires initialized native-owned destination storage; it never follows
guest pointers. Controller operations are serialized.

The dedicated [test driver](../tools/test-regions.py) builds an ASan/UBSan HOST
fixture with allocation failures injected into the production module's malloc/
realloc call sites. It checks1000 deterministic rectangle sets against an
independent cell-coverage oracle for each boolean operation, aliasing, band
invariants, edge merging, five allocation failures, result-cap exhaustion and
failure-atomic translation. Optional AROS compilation builds the production
object without allocator hooks. Desktop/queue regressions verify the shared
rectangle declaration after its move to this header.

## Window integration

Windows own optional custom regions independently of their visible/surface
rectangles. Absence and an explicitly empty shape remain distinct. Native
placement primitives retain ordered linked children, implement TOP/BOTTOM/
TOPMOST/NOTOPMOST and preserve linked TOPMOST through scalar metadata changes.
Destruction unlinks records and frees their custom region with other ownership.

Server160 get_visible_region computes visibility through ancestors, including
hidden/minimized parents. It intersects window/client/surface bounds and custom
shapes, subtracts linked children and preceding opaque siblings as requested,
and maps results to screen coordinates. Top-level siblings are left to native
presentation, matching Wine's boundary. Top clipping ownership follows the
surface flag. Empty results serialize one zero rectangle; insufficient reply
capacity reports BUFFER_OVERFLOW and the true total size without a partial region.

Server161 get_window_region returns a custom shape or software surface region.
A missing custom region returns no payload/size0; an explicit empty region returns
a zero rectangle/size16. RTL queries mirror custom shapes without modifying
owned state. Software surface queries intersect visible bounds/custom shape and union visible
direct-child contributions clipped to the parent client/custom region;
hidden windows have no returned surface. Custom pixel-format composition remains
explicitly unsupported until its producer and child-hole semantics are supplied.
The native shape/link/surface helpers are placement foundations, not server155
exposure/invalidation or native presentation.

HOST tests populate nonzero native geometry to verify sibling order, parent/
child/custom/surface clipping, transparent siblings, minimized ancestors, RTL,
short replies and complete rundown. The AROS process profile additionally runs
nonzero production region algebra with area/count checks and an overflow
preservation check. The actual Windows fixture verifies real initial empty
visible regions and absent custom/surface state through requests160/161; it does
not establish nonzero Wine-driven placement or presentation.
