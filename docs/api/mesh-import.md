---
sidebar_position: 2
---

# importMesh

<img className="topic-logo" src="/assets/topics/mesh-import.svg" alt="" />

```javascript
const mesh = await importMesh(file, { format: "inp" });
model.setMesh(mesh);
```

Reads a 2D mesh made with another tool and returns it in the [mesh format](../fundamentals/mesh.md#mesh-format), for
`model.setMesh(mesh)`. Added in FEAScript 0.5.0.

| Parameter        | Type               | Description                                                                                                                                                          |
| ---------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `file`           | `string \| object` | The file: a `File` or `Blob`, its text, its bytes (an `ArrayBuffer`, or a typed array such as a Node.js `Buffer`), or an object with an asynchronous `text()` method |
| `options.format` | `string`           | `"msh"`, `"inp"` or `"vtu"`. It can be left out when `file` has a `name` that ends in one of these extensions, as a `File` has                                       |

| Format  | Files                                               | Boundaries                                                     |
| ------- | --------------------------------------------------- | -------------------------------------------------------------- |
| `"msh"` | Gmsh, version 4.1 or 2.2, ASCII                     | The 1D physical groups. See [importGmshMesh](./gmsh-import.md) |
| `"inp"` | Abaqus and CalculiX input files                     | The surfaces, and the sets of line elements                    |
| `"vtu"` | VTK XML unstructured grids, for example of ParaView | The line cells that an integer cell array marks                |

All elements must have the same shape (triangles or quadrilaterals) and the same order, and must be in the xy plane.
A mesh that FEAScript cannot solve throws a `FEAScriptError` with the code `UNSUPPORTED_MESH`. A damaged or
incomplete file throws `INVALID_INPUT`; for `.inp` files, the message gives the line.

In Node.js, read the file and give its bytes:

```javascript
import fs from "fs";
import { FEAScriptModel, importMesh } from "feascript";

const mesh = await importMesh(fs.readFileSync("plate.inp"), { format: "inp" });

const model = new FEAScriptModel();
model.setModelConfig("heatConduction");
model.setMesh(mesh);
model.addBoundaryCondition("hot", { type: "constantTemperature", temperature: 200 });
model.addBoundaryCondition("cold", { type: "constantTemperature", temperature: 20 });
const { fields } = model.solve();
```

## Abaqus and CalculiX files (.inp)

The reader uses these keywords:

| Keyword    | What it gives                                                                                                     |
| ---------- | ----------------------------------------------------------------------------------------------------------------- |
| `*NODE`    | The nodes, also in cylindrical coordinates (`SYSTEM=C`), and a node set with `NSET=`                              |
| `*ELEMENT` | The elements, and an element set with `ELSET=`                                                                    |
| `*NSET`    | `mesh.nodeSets`, also with `GENERATE`, `ELSET=` and names of other sets                                           |
| `*ELSET`   | `mesh.elementSets`, also with `GENERATE` and names of other sets. A set of line elements becomes a boundary       |
| `*SURFACE` | A boundary, from element faces (`TYPE=ELEMENT`, the default) or from nodes (`TYPE=NODE`)                          |
| `*PART`    | A file can have one part with a mesh, and one `*INSTANCE` of it. The nodes are moved to the place of the instance |

The element types, by their number of nodes:

| Nodes | Element types, for example        | FEAScript element                                  |
| ----- | --------------------------------- | -------------------------------------------------- |
| 3     | `CPS3`, `CPE3`, `DC2D3`, `S3`     | Triangle, linear                                   |
| 6     | `CPS6`, `CPE6`, `DC2D6`, `STRI65` | Triangle, quadratic                                |
| 4     | `CPS4R`, `CPE4`, `DC2D4`, `S4R`   | Quadrilateral, linear                              |
| 8     | `CPS8`, `CPE8`, `DC2D8`, `S8R`    | Quadrilateral, quadratic, with a center node added |
| 9     | `M3D9`, `S9R5`                    | Quadrilateral, quadratic                           |
| 2, 3  | `T3D2`, `T3D3`, `B21`, `DC1D2`    | None: line elements only mark boundaries           |

Only the geometry of an element is used, not its formulation: a reduced integration element (`CPS4R`) is read as a
4-node quadrilateral. Axisymmetric elements (`CAX4`, `DCAX4`) are read as plane elements, with a warning.

The faces of a surface are the sides of the elements: `S1`, `S2`, ... for plane elements, and `E1`, `E2`, ... for
shells (`S3`, `S4`, ... in CalculiX). A surface without face names has the outer sides of its elements. A surface of
nodes has the outer sides whose nodes are all in it.

A node set is not a boundary. To use one in a boundary condition, define a surface from it in the file:

```
*SURFACE, NAME=hot, TYPE=NODE
hotNodes,
```

These files are refused, because the mesh would have missing or misplaced parts: files with keywords that generate
nodes or elements (`*NGEN`, `*NFILL`, `*ELGEN`), with nodes or elements in another file, with several parts or
instances, or with a rotated instance. `*INCLUDE` is not read and is listed in the import report.

## VTK files (.vtu)

The data can be ASCII, base64 or raw, inside the arrays or appended, and uncompressed or compressed with zlib. Give
raw data as a `File` or as bytes, because reading it as text damages it. Files compressed with LZ4 or LZMA, and files
with several pieces, throw `UNSUPPORTED_MESH`.

### Boundaries

A VTU file has no named boundaries. The reader takes them from the line cells of the grid and from its integer cell
arrays of one component:

- An array of only 0 and 1 gives one boundary with the name of the array: the lines with 1.
- Any other array gives one boundary for each value, named `"<array> <value>"`, for example `"tag 7"`.

The same arrays give the element sets, and the integer point arrays of only 0 and 1 give the node sets. An array with
a different value in every cell only numbers the cells, and gives no sets.

### Fields

`mesh.pointFields` and `mesh.cellFields` hold the arrays of the file by name, each with its number of `components` and
its `values`. The values of a point field are in the order of the nodes of the mesh, and those of a cell field in the
order of its elements. So a result of another solver can be compared with that of FEAScript on the same mesh:

```javascript
const mesh = await importMesh(file, { format: "vtu" });
model.setMesh(mesh);
// ...boundary conditions
const { temperature } = model.solve().fields;

const reference = mesh.pointFields.Temperature.values;
const largestDifference = Math.max(...reference.map((value, node) => Math.abs(value - temperature[node])));
```

## Import report

`mesh.importReport` lists everything of the file that is not in the mesh, and everything the reader changed. It is
plain data, and every format gives it:

| Property          | Content                                                                                                                                                                    |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `format`          | The format of the file                                                                                                                                                     |
| `skippedKeywords` | The keywords, sections or arrays that are not read: `{ name, count, line }`                                                                                                |
| `skippedElements` | The elements of other types: `{ name, dimension, count, line }`                                                                                                            |
| `skippedSets`     | The sets, surfaces and groups left out, whole or in part: `{ name, kind, reason, count, line }`                                                                            |
| `changes`         | What was changed: `{ type, count, message }`, with the type `renumberedNodes`, `removedNodes`, `movedNodes`, `reversedElements`, `addedCenterNodes` or `linesAsBoundaries` |
| `warnings`        | What to check before a solve: `{ type, count, message }`, with the type `incompleteBoundary`, `coincidentNodes` or `axisymmetricElements`                                  |

`line` is the line of the first one, or `null` when it is not known. For example, an `.inp` file with a material and a
solid element gives:

```javascript
mesh.importReport.skippedKeywords; // [{ name: "*MATERIAL", count: 1, line: 40 }]
mesh.importReport.skippedElements; // [{ name: "C3D4", dimension: 3, count: 12, line: 25 }]
```

## How the elements are converted

- **Clockwise elements** are turned, because the elements of FEAScript are counter-clockwise. A clockwise element
  would enter the system of equations with the wrong sign.
- **8-node quadrilaterals** become 9-node ones. The new node is where the shape functions of the 8-node element put
  its center, $\mathbf{x}_c = -\tfrac{1}{4}\sum \mathbf{x}_{corner} + \tfrac{1}{2}\sum \mathbf{x}_{middle}$, so the
  shape of the element does not change. The point fields get their value there in the same way. The solution can
  differ slightly from that of a solver with 8-node elements. The `"msh"` reader leaves 8-node quadrilaterals out;
  in Gmsh, set `Mesh.SecondOrderIncomplete = 0` to get 9-node ones.
- **Nodes** that no element uses are removed, and the others are numbered from 0 in the order of the file.

## Software

The readers are part of FEAScript and use no other library. The tests read files written by
[Gmsh](https://gmsh.info/) (GPL) and [VTK](https://vtk.org/) (BSD 3-Clause). Abaqus is a product of Dassault
Systèmes, which is not affiliated with FEAScript.

The `.inp` and `.vtu` formats are not in the lite build, where `importMesh` reads Gmsh files only.
