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

The module is a prerequisite for visible/update region ownership. Its HOST and
AROS object evidence does not establish get_visible_region execution, clipping
of native windows, message delivery, painting or presentation. Window linkage,
custom regions, exposure and request serialization require their own integration.
