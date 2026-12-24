---
sidebar_position: 2
---

# Mesh

<img className="topic-logo" src="/assets/topics/mesh.svg" alt="" />

A domain is set up in two steps: `model.setGeometry(geometry)` describes the domain and names its boundaries,
and `model.setMeshConfig(meshConfig)` says how to mesh it, with quadrilateral or triangle elements of a given
order and size. The mesh is generated at the first solve. A mesh made elsewhere, imported from
[Gmsh](https://gmsh.info/) or generated with the [mesh generators](../api/mesh-generators.md), is given directly
with `model.setMesh(mesh)`.

```javascript
// A 4 by 2 rectangle, meshed with 8 × 4 quadratic quadrilaterals
model.setGeometry({ rectangle: [4, 2] });
model.setMeshConfig({ elements: "quadrilaterals", elementOrder: "quadratic", divisions: [8, 4] });
model.addBoundaryCondition("top", { type: "convection", h: 1, ambientTemperature: 20 });
```

The boundary conditions are keyed by the names of the boundaries, which the geometry defines.

## Geometry

### Line

`{ line: length }` is a 1D domain from $x = 0$ to $x = length$. Its boundaries are `"left"` ($x = 0$) and
`"right"` ($x = length$).

```javascript
model.setGeometry({ line: 0.15 });
model.setMeshConfig({ elementOrder: "quadratic", divisions: 20 }); // 20 quadratic elements
```

### Rectangle

`{ rectangle: [width, height] }` is the rectangle $0 \le x \le width$, $0 \le y \le height$. Its boundaries are
`"bottom"` ($y = 0$), `"right"` ($x = width$), `"top"` ($y = height$) and `"left"` ($x = 0$).

![Boundary names of the line and the rectangle](/assets/fundamentals/mesh-boundaries.svg)

### Polygon with holes

`{ shape, holes: [polygon, ...], points: [[x, y], ...] }` is any 2D domain. The shape is written as a **path**: a
`start` point and the list of its boundaries, each running from where the previous one ended to its `to` point.
The last boundary may leave out `to`: it then closes the shape back to `start`. Every corner is written once.

```javascript
// An L-shaped domain: a 2 by 2 square without its top right quarter
model.setGeometry({
  shape: {
    start: [0, 0],
    boundaries: [
      { name: "bottom", to: [2, 0] },
      { name: "right", to: [2, 1] },
      { name: "step", to: [1, 1] },
      { name: "step", to: [1, 2] }, // The same name: one boundary of two segments
      { name: "top", to: [0, 2] },
      { name: "left" }, // No "to": closes the shape back to [0, 0]
    ],
  },
});
model.setMeshConfig({ elements: "triangles", elementOrder: "quadratic", size: 0.1 });
```

- Boundaries with the same name form one boundary of the model, so a side made of several segments, or two
  sides with the same condition, share a name. A `to` may also be a list of points, a polyline, for a side with
  many points (`to: [[2, 1], [1, 1], [1, 2]]`).
- A polygon whose edges all have one name is written `{ name, points: [[x, y], ...] }`; this is the usual form
  of a hole. A plain list of `[x, y]` points is a polygon in the boundary `"boundary"` (a shape) or `"hole"` (a
  hole). The points may run in either direction around the domain.
- `holes` are polygons inside the shape. A hole must lie inside the shape and not inside another hole;
  otherwise `setGeometry` throws a `FEAScriptError` of code `"INVALID_INPUT"` that says which point is outside.
- `points` are points inside the domain, or on its boundary, that must become nodes, for example where a result
  is read. A point outside the domain is an error.
- The polygons must be simple: an edge that crosses or touches another one, a repeated edge, or a path that does
  not end at its start, stop `setGeometry` with an `"INVALID_INPUT"` error listing every problem.
- The domain is one shape. A domain made of four-sided pieces can also be given as
  [quadrilateral blocks](#quadrilateral-blocks), for a quadrilateral mesh. Other kinds of boundary segments (arcs,
  for example) can be added to a boundary later; the path form stays the same.

A plate with a circular hole, approximated by 32 segments:

```javascript
const circle = (cx, cy, r, n) =>
  Array.from({ length: n }, (_, i) => [
    cx + r * Math.cos((2 * Math.PI * i) / n),
    cy + r * Math.sin((2 * Math.PI * i) / n),
  ]);
model.setGeometry({ rectangle: [2, 1], holes: [{ name: "hole", points: circle(1, 0.5, 0.2, 32) }] });
```

### Quadrilateral blocks

`{ blocks: [...] }` describes a domain made of convex four-sided pieces that meet edge to edge, such as an
L-shape or a T, so that it can be meshed with quadrilaterals (since FEAScript 0.5.0). Each block is meshed with
its own [mapped grid](#quadrilateral-elements), and the nodes of the edges two blocks share are merged into one
mesh.

```javascript
// An L-shape of three unit blocks: A at the bottom left, B to its right and C above B
model.setGeometry({
  blocks: [
    {
      start: [0, 0],
      boundaries: [
        { name: "bottom", to: [1, 0] },
        { to: [1, 1] },
        { name: "top", to: [0, 1] },
        { name: "left" },
      ],
    },
    {
      start: [1, 0],
      boundaries: [{ name: "bottom", to: [2, 0] }, { name: "right", to: [2, 1] }, { to: [1, 1] }, {}],
    },
    {
      start: [1, 1],
      boundaries: [
        { to: [2, 1] },
        { name: "right", to: [2, 2] },
        { name: "top", to: [1, 2] },
        { name: "step" },
      ],
    },
  ],
});
model.setMeshConfig({ elements: "quadrilaterals", elementOrder: "quadratic", size: 0.1 });
```

The edges that A shares with B, and B with C, have no name. The boundaries of this domain are `"bottom"`,
`"left"`, `"top"`, `"right"` and `"step"`, the edge of C from (1, 2) to (1, 1).

- A block is a polygon of exactly four points, in any of the [three forms](#polygon-with-holes) of a shape. In
  the path form a boundary may leave out its name. The points may run in either direction.
- An edge that two blocks share is inside the domain and has no name; naming it is an error. The
  `{ name, points }` form gives its name to the outer edges of the block only. An outer edge without a name is in
  the boundary `"boundary"`.
- The blocks must be convex, must not overlap, and must meet corner to corner, along whole edges: an edge either
  is an edge of another block or touches no other block except at its corners. They must be joined through their
  shared edges into one domain.
- Two blocks that share an edge have the same elements along it, and so do the opposite edges of a
  block. With `size`, each chain of edges that must match takes the largest `round(length / size)` of its edges.
  `divisions` takes one `[nx, ny]` for every block, or a list of one `[nx, ny]` per block, `nx` along the first
  edge of the block (from its first point) and `ny` along its last. Divisions that do not match along a chain
  throw `"INVALID_INPUT"`, naming both edges.
- Blocks take no holes or points, and are meshed with quadrilaterals only; for triangles, give the domain as one
  shape.

### Boundary names

The boundary conditions are keyed by name, for every kind of geometry and mesh:

| Geometry or mesh          | Boundary names                                                              |
| ------------------------- | --------------------------------------------------------------------------- |
| `{ line }`                | `"left"`, `"right"`                                                         |
| `{ rectangle }`           | `"bottom"`, `"right"`, `"top"`, `"left"`                                    |
| `{ shape, holes }`        | The names given to the boundaries (`"boundary"` and `"hole"` without names) |
| `{ blocks }`              | The names given to the outer edges (`"boundary"` without a name)            |
| [Gmsh mesh](#gmsh-meshes) | The names of the 1D physical groups                                         |

:::note
The [Euler–Bernoulli beam](../models/euler-bernoulli-beam.md) model does not use these names: its boundary
conditions are keyed by node number, so that supports and loads can also be placed at interior nodes.
:::

The numeric keys of FEAScript 0.3 keep working as aliases, with a deprecation warning: `"0"` and `"1"` for the
ends of a line, `"0"` (bottom), `"1"` (left), `"2"` (top) and `"3"` (right) for a rectangle, and the physical tag
minus one for a Gmsh mesh. They are removed in a later release; use the names.

## Mesh configuration

`setMeshConfig` takes how the geometry is meshed:

| Property       | Type                   | Description                                                                                                                                                                                                                                                                          |
| -------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `elements`     | `string`               | `"quadrilaterals"` (default) or `"triangles"`. A line has 1D elements, whatever the value                                                                                                                                                                                            |
| `elementOrder` | `string`               | `"linear"` (default) or `"quadratic"`                                                                                                                                                                                                                                                |
| `size`         | `number` or `function` | The length of an element side. For triangles, also a function `(x, y)` of position, for a mesh size that varies                                                                                                                                                                      |
| `divisions`    | `number` or `array`    | Instead of `size`: the number of elements of a line, or `[nx, ny]` along the bottom and the left side of a quadrilateral, for an exact element count; for blocks, one `[nx, ny]` or a list of one per block. Each number can be an object, for [graded divisions](#graded-divisions) |
| `minAngle`     | `number`               | Triangles: the smallest angle of the elements, in degrees (default `20`)                                                                                                                                                                                                             |
| `maxNodes`     | `number`               | Triangles: the limit on the number of vertices before the refinement stops with a `"MESH_TOO_FINE"` error (default `100000`)                                                                                                                                                         |

### Quadrilateral elements

`elements: "quadrilaterals"` meshes a rectangle, or any convex shape of exactly four points, with a grid of
`nx × ny` elements mapped onto the shape by its corners (a bilinear map): the rows of nodes run from the bottom
side to the top side, and the columns from the left side to the right side. Each side is divided into
`round(length / size)` elements, the longer of two opposite sides deciding, or into the `divisions` given. A
shape with more than four points, with holes or with embedded points cannot be meshed with quadrilaterals in
this version; use triangles, or split the domain into [quadrilateral blocks](#quadrilateral-blocks).

A trapezoid, or any convex four-sided shape, is a polygon of four points:

```javascript
// A trapezoid of base 4 and height 2, whose sides lean at 60° and 75° to the base
model.setGeometry({
  shape: {
    start: [0, 0],
    boundaries: [
      { name: "bottom", to: [4, 0] },
      { name: "right", to: [3.464, 2] },
      { name: "top", to: [1.155, 2] },
      { name: "left" },
    ],
  },
});
model.setMeshConfig({ elements: "quadrilaterals", elementOrder: "linear", divisions: [6, 4] });
```

![A 6 by 4 mesh of quadrilaterals mapped onto a trapezoid](/assets/fundamentals/skewed-mesh.svg)

#### Graded divisions

Near a wall or a corner the solution often changes fast, and smaller elements are needed there only. Each number of
`divisions` can also be an object `{ count, ratio, symmetric }` (since FEAScript 0.5.0):

```javascript
// 20 elements along x, the last one 10 times as long as the first, and 8 even ones along y
model.setMeshConfig({ divisions: [{ count: 20, ratio: 10 }, 8] });

// A channel between two walls: small elements at the bottom and the top
model.setMeshConfig({ divisions: [40, { count: 16, ratio: 8, symmetric: true }] });

// A line, with small elements at its right end
model.setMeshConfig({ divisions: { count: 20, ratio: 0.1 } });
```

| Property    | Type      | Description                                                                                                                                            |
| ----------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `count`     | `number`  | Required. The number of elements                                                                                                                       |
| `ratio`     | `number`  | The length of the last element over that of the first, from `1e-6` to `1e6` (default `1`, even elements)                                               |
| `symmetric` | `boolean` | The elements mirror each other about the middle, and `ratio` is the length of the middle element over that of the first and the last (default `false`) |

![Quadrilaterals graded with a ratio of 10, symmetric with a ratio of 10 and symmetric with a ratio of 0.1](/assets/fundamentals/graded-mesh.svg)

The lengths form a geometric series: with $n$ elements and the ratio $r$, each element is $r^{1/(n-1)}$ times as long
as the one before it. A line is graded from its left end, a rectangle from its lower left corner,
and a four-point shape or a block from its first point. The middle nodes of quadratic elements stay in the middle of each side.

With [blocks](#quadrilateral-blocks), the elements on a shared edge must match from both sides. A block that starts
from the other end of the edge needs the inverse ratio there. Gradings that do not match throw `"INVALID_INPUT"`, with
the two edges and the ratio needed.

For triangles, give a `size` function instead.

#### Node numbering

The nodes of a quadrilateral mesh are numbered column by column: along the left side first, then towards the
right side. The node in column $i$ and row $j$ (both starting from zero) has the index

$$
\text{index} = i \cdot n_y + j,
$$

where $n_y$ is the number of nodes along the left side ($n_y = ny + 1$ for linear elements and
$n_y = 2 \cdot ny + 1$ for quadratic elements). In 1D, the nodes are numbered from left to right. This is also
the order of the entries of the solution vector returned by `solve()`.

### Triangle elements

`elements: "triangles"` meshes any shape, with holes and embedded points, by Delaunay refinement: the points of
the geometry are triangulated, and vertices are inserted until every element has angles of at least `minAngle`
and an area of at most that of the equilateral triangle of side `size`. A function of position grades the mesh,
for example towards a corner where the solution varies fast:

```javascript
// Element side 0.01 at the re-entrant corner (1, 1), growing to 0.05 away from it
model.setMeshConfig({
  elements: "triangles",
  elementOrder: "quadratic",
  size: (x, y) => Math.min(0.05, 0.01 + 0.2 * Math.hypot(x - 1, y - 1)),
  minAngle: 30,
});
```

The refinement always ends for a `minAngle` below 20.7 degrees, and in practice up to about 33. A larger
angle, or a very small `size`, can make it pass `maxNodes` (default 100,000 vertices), which stops it with a
`FEAScriptError` of code `"MESH_TOO_FINE"`. The node and element counts are logged at the `"basic"` level.

#### How the mesh is built

The generator starts from the points given, triangulates them (a constrained Delaunay triangulation, with the
edges of the shape and of the holes forced in) and then inserts vertices one pass at a time: a boundary edge
is split at its midpoint when a vertex lies inside its diametral circle, and a triangle that is too skinny or
too large gets a vertex near its short edge (its off-center). The triangulation is rebuilt after each pass, so
the result is always a proper triangulation: every edge is shared by two triangles, or by one on the boundary,
and no vertex lies in the middle of another triangle's edge. The algorithm, the software it uses and the
references are on the [mesh generators](../api/mesh-generators.md#algorithm-and-software) page.

No element has two sides on the boundary, except at a corner of less than twice `minAngle`. The refinement can
leave such a triangle in a corner of the domain. With velocity set on both walls, five of the six velocity nodes
of a quadratic triangle would then be fixed, and the [creeping flow](../models/creeping-flow.md) near the corner would
be wrong. The generator splits it with a vertex in the middle of its inner side, and refines the halves again. A
sharper corner keeps its triangle, since its halves would have angles below `minAngle`.

Because the boundary edges are split at their midpoints, a rectangle given by its four corners is meshed with
a symmetric pattern of right triangles, built from halves and quarters of its sides: a valid mesh, with all
angles at 45 or 90 degrees, but a very regular one. For a mesh of well-shaped triangles of varied orientation,
give the boundaries points along the sides at about the element size; the refinement then starts from a boundary
that already has the right size:

```javascript
// The 4 by 2 rectangle with a point every 0.5 along its sides
const along = (from, to, count) =>
  Array.from({ length: count + 1 }, (_, i) => [
    from[0] + ((to[0] - from[0]) * i) / count,
    from[1] + ((to[1] - from[1]) * i) / count,
  ]);
model.setGeometry({
  shape: {
    start: [0, 0],
    boundaries: [
      { name: "bottom", to: along([0, 0], [4, 0], 8).slice(1) },
      { name: "right", to: along([4, 0], [4, 2], 4).slice(1) },
      { name: "top", to: along([4, 2], [0, 2], 8).slice(1) },
      { name: "left", to: along([0, 2], [0, 0], 4).slice(1) },
    ],
  },
});
model.setMeshConfig({ elements: "triangles", size: 0.5, minAngle: 30 });
```

For a rectangle or a four-sided shape, quadrilaterals are the simpler choice; the triangle generator is for the
shapes a grid cannot cover.

The nodes of a triangle mesh are numbered in the order the generator creates them. This is the order of the
values of each field of the result; the coordinates of the nodes are in `result.mesh.nodes`.

## Gmsh meshes

Unstructured 2D meshes made with Gmsh are read with [`importGmshMesh`](../api/gmsh-import.md) and given to the
model with `setMesh`:

```javascript
const mesh = await importGmshMesh(meshFile);
model.setMesh(mesh);
```

The mesh dimension and the element order are detected from the file, and the mesh is returned in the
[mesh format](#mesh-format). Supported Gmsh meshes:

- `.msh` file format version 4.1 or 2.2, ASCII (2.2 since FEAScript 0.5.0)
- 2D meshes only
- Quadrilaterals or triangles, linear or quadratic:

  | Gmsh element      | Gmsh type | FEAScript element        |
  | ----------------- | --------- | ------------------------ |
  | 3-node triangle   | 2         | Triangle, linear         |
  | 4-node quadrangle | 3         | Quadrilateral, linear    |
  | 6-node triangle   | 9         | Triangle, quadratic      |
  | 9-node quadrangle | 10        | Quadrilateral, quadratic |

- All elements of a mesh must have the same shape and the same order (mixed meshes are not supported).
- Elements of other types, such as the tetrahedra of a 3D mesh or 8-node quadrilaterals, are left out with a
  warning and listed in `mesh.importReport.skippedElements`. The flat faces of a 3D mesh can be solved this way;
  2D elements that are not in a plane, or a mesh with no usable element left, throw `UNSUPPORTED_MESH`, naming
  what was left out.

### Boundaries of a Gmsh mesh

Boundaries are taken from the **1D physical groups** (`Physical Curve` or `Physical Line` in a `.geo` file),
and keyed by their names. 2D physical groups (for example a `Physical Surface`) do not define boundaries, but
one is needed: once any physical group is defined, Gmsh saves only the elements that belong to one, so without a
`Physical Surface` the file has no 2D elements (unless `Mesh.SaveAll = 1`). For a rectangle whose lines 1, 2, 3,
4 are the bottom, right, top and left sides:

```
Physical Line("bottom") = {1};
Physical Line("right") = {2};
Physical Line("top") = {3};
Physical Line("left") = {4};
Physical Surface("domain") = {1};
```

```javascript
model.setMesh(mesh);
model.addBoundaryCondition("bottom", { type: "constantTemperature", temperature: 200 });
model.addBoundaryCondition("top", { type: "convection", h: 1, ambientTemperature: 20 });
```

A group without a name is keyed by its tag minus one. The tag minus one is also kept as a deprecated alias of
every name, the key of FEAScript 0.3.

### Sets of a Gmsh mesh

The other physical groups become named sets of the mesh: each `Physical Point` a node set, in `mesh.nodeSets`, and
each `Physical Surface` an element set, in `mesh.elementSets`, keyed by name (or by tag, for a group without a
name). For a domain in two materials with a point embedded in it:

```
Physical Surface("steel") = {1};
Physical Surface("copper") = {2};
Physical Point("sensor") = {7};
```

```javascript
const mesh = await importGmshMesh(meshFile);
mesh.elementSets.copper; // The elements of surface 2 (from 0)
const [sensor] = mesh.nodeSets.sensor; // The node of point 7
console.log(mesh.nodes.x[sensor], mesh.nodes.y[sensor]);
```

Generate the mesh in the supported format with:

```bash
gmsh rect.geo -2 -format msh41 -o rect.msh
```

Add `Recombine Surface{1};` in the `.geo` file for quadrilaterals, and `Mesh.ElementOrder = 2;` for quadratic
elements.

## Meshes from other tools

[`importMesh`](../api/mesh-import.md) reads Abaqus and CalculiX (`.inp`) and VTK (`.vtu`) meshes, besides those of
Gmsh. The boundaries of an `.inp` file are its surfaces and its sets of line elements. Those of a `.vtu` file are the
line cells that an integer cell array marks. Added in FEAScript 0.5.0.

## Mesh format

Every mesh has the same form, whatever made it: [`generateTriangleMesh` and
`generateQuadrilateralMesh`](../api/mesh-generators.md), [`importMesh`](../api/mesh-import.md), and
`model.getMesh()`, which generates the mesh of a model from its geometry and mesh configuration if needed. So a
mesh can be inspected, plotted, saved as JSON or reused in another model, and boundary conditions are written the
same way whatever made the mesh. `setMesh` takes the same form.

```javascript
{
  version: 1, // The version of the mesh format
  dimension: 2, // 1 or 2
  nodes: { x: [...], y: [...], z: null },
  elementBlocks: [
    { type: "triangle", order: "quadratic", dimension: 2, connectivity: [[0, 5, 12, 1, 6, 7], ...] },
  ],
  boundaries: {
    inlet: { dimension: 1, sides: [[0, 1], [4, 1], ...], nodes: [0, 5, 9, ...] },
  },
  nodeSets: { sensor: [42] },
  elementSets: { steel: [0, 1, 2, ...], copper: [...] },
}
```

| Property        | Description                                                                                                                                                                        |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`       | The version of the mesh format, `1`. A saved mesh keeps it, so that later versions of FEAScript can read it; a mesh of a later version than FEAScript reads throws `INVALID_INPUT` |
| `dimension`     | `1` or `2`                                                                                                                                                                         |
| `nodes`         | The coordinates of the nodes: `x`, and `y` in 2D. `y` is `null` in 1D and `z` is `null` in 1D and 2D                                                                               |
| `elementBlocks` | The elements, one block per element type, each with its `type`, `order`, `dimension` and `connectivity` (the nodes of each element). A mesh has one block in this version          |
| `boundaries`    | The boundaries by name, the keys of `addBoundaryCondition`: the element sides on each boundary (`sides`, `[element, side]` pairs), their `nodes`, and the `dimension` of a side    |
| `nodeSets`      | Named sets of nodes, e.g. from the `Physical Point` groups of a Gmsh mesh                                                                                                          |
| `elementSets`   | Named sets of elements, e.g. from the `Physical Surface` groups of a Gmsh mesh                                                                                                     |

All indices start at 0: a node is its position in `nodes.x`, and an element its position in the element blocks,
taken one after another. A boundary has the dimension of an element side: points (0) in 1D and edges (1) in 2D.
Its `nodes` are in increasing order.

### Element types

The `connectivity` of an element lists its nodes in this local order. The reference coordinates $\xi$ and $\eta$
run from 0 to 1, and the sides are numbered as shown:

| `type`          | `order`     | Nodes | Local node order                                                                                                     | Sides                                                    |
| --------------- | ----------- | ----- | -------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| `line`          | `linear`    | 2     | 0 at $\xi = 0$, 1 at $\xi = 1$                                                                                       | 0: node 0, 1: node 1                                     |
| `line`          | `quadratic` | 3     | 0, 1, 2 at $\xi = 0, \tfrac12, 1$                                                                                    | 0: node 0, 1: node 2                                     |
| `quadrilateral` | `linear`    | 4     | Column by column: 0 $(0, 0)$, 1 $(0, 1)$, 2 $(1, 0)$, 3 $(1, 1)$                                                     | 0: $\eta = 0$, 1: $\xi = 0$, 2: $\eta = 1$, 3: $\xi = 1$ |
| `quadrilateral` | `quadratic` | 9     | Column by column: 0, 1, 2 at $\xi = 0$; 3, 4, 5 at $\xi = \tfrac12$; 6, 7, 8 at $\xi = 1$, each from $\eta = 0$ to 1 | As the linear quadrilateral                              |
| `triangle`      | `linear`    | 3     | 0 $(0, 0)$, 1 $(0, 1)$, 2 $(1, 0)$                                                                                   | 0: $\eta = 0$, 1: $\xi = 0$, 2: the hypotenuse           |
| `triangle`      | `quadratic` | 6     | 0 $(0, 0)$, 1 $(0, \tfrac12)$, 2 $(0, 1)$, 3 $(\tfrac12, 0)$, 4 $(\tfrac12, \tfrac12)$, 5 $(1, 0)$                   | As the linear triangle                                   |

The coordinates are $(\xi, \eta)$. This order differs from the one of Gmsh and VTK, so `importGmshMesh` reorders
the nodes of each element. Tetrahedra and hexahedra will follow with 3D.

### A mesh made by hand or saved as JSON

`setMesh` checks a mesh in this form before using it, so a mesh can be built by hand, or saved as JSON and loaded
again. The `nodes` of a boundary, the `dimension` of a boundary, and the sets may be left out. Every coordinate must
be a finite number, and every node must be in an element. An element that runs clockwise (or towards smaller x in 1D)
is turned in a copy, so the mesh of the result can list its nodes in another order than your mesh. The unit square in
two linear triangles, with T = 0 on the left side and T = 1 on the right:

```javascript
model.setMesh({
  version: 1,
  dimension: 2,
  nodes: { x: [0, 1, 1, 0], y: [0, 0, 1, 1], z: null },
  elementBlocks: [
    {
      type: "triangle",
      order: "linear",
      dimension: 2,
      connectivity: [
        [0, 2, 1],
        [0, 3, 2],
      ],
    },
  ],
  boundaries: {
    left: { sides: [[1, 1]] },
    right: { sides: [[0, 2]] },
    walls: {
      sides: [
        [0, 0],
        [1, 2],
      ],
    },
  },
});
model.addBoundaryCondition("left", { type: "constantTemperature", temperature: 0 });
model.addBoundaryCondition("right", { type: "constantTemperature", temperature: 1 });
model.addBoundaryCondition("walls", { type: "symmetry" });
```

A node outside the mesh, an element with the wrong number of nodes, a side that is not on an element, or a set
of nodes or elements that do not exist throws `INVALID_INPUT`, with every problem found. A 3D mesh or more than
one element block throws `UNSUPPORTED_MESH`.

```javascript
// Save a mesh, and load it again
const saved = JSON.stringify(model.getMesh());
otherModel.setMesh(JSON.parse(saved));
```

### Mesh objects of FEAScript 0.4

The mesh objects of FEAScript 0.4 had other properties: `nodesXCoordinates` and `nodesYCoordinates`,
`nodalNumbering` (the nodes of each element, numbered from 1), `boundaryElements` (the element sides on each
boundary, keyed by name), `meshDimension` (`"1D"` or `"2D"`), `elementOrder` and `elementShape` (`"line"`,
`"quad"` or `"triangle"`). Every mesh still has them, and `setMesh` still takes a mesh object of 0.4. They are
deprecated and will be removed in 0.7.0 at the earliest:

| FEAScript 0.4                  | Mesh format                                                      |
| ------------------------------ | ---------------------------------------------------------------- |
| `mesh.nodesXCoordinates`       | `mesh.nodes.x`                                                   |
| `mesh.nodesYCoordinates`       | `mesh.nodes.y`                                                   |
| `mesh.nodalNumbering` (from 1) | `mesh.elementBlocks[0].connectivity` (from 0)                    |
| `mesh.boundaryElements[name]`  | `mesh.boundaries[name].sides`                                    |
| `mesh.meshDimension`           | `mesh.dimension` (`1` or `2`)                                    |
| `mesh.elementOrder`            | `mesh.elementBlocks[0].order`                                    |
| `mesh.elementShape`            | `mesh.elementBlocks[0].type` (`"quad"` is now `"quadrilateral"`) |

`importGmshMesh` of 0.4 returned the mesh as read from the file, which `setMesh` converted. Its properties
(`nodalNumbering.quadElements` and `.triangleElements` in the Gmsh node order, `boundaryNodePairs`,
`physicalPropMap`, `boundaryConditions`, `elementTypes`, `gmshV`, `ascii`, `fltBytes`) can still be read on the
imported mesh, with a deprecation warning, until 0.7.0 at the earliest. They are not copied with the mesh, e.g. to
JSON or to a web worker.

## Mesh settings of FEAScript 0.3

`setMeshConfig({ meshDimension, elementOrder, numElementsX, maxX, numElementsY, maxY, angleLeft, angleRight })`
of FEAScript 0.3 keeps working with a deprecation warning: it is translated into a line, a rectangle or a
four-point shape (the trapezoid of `angleLeft` and `angleRight`) with `divisions`, and its numeric boundary names
stay as aliases. `setMeshConfig({ parsedMesh })` is translated into `setMesh(parsedMesh)`. Both forms are
removed in 0.7.0 at the earliest.
