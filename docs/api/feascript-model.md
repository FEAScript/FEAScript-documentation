---
sidebar_position: 1
---

# FEAScriptModel

<img className="topic-logo" src="/assets/topics/model.svg" alt="" />

`FEAScriptModel` is the main class of FEAScript. It holds the configuration of a simulation (model, mesh,
boundary conditions and solver) and solves it.

```javascript
import { FEAScriptModel } from "feascript";

const model = new FEAScriptModel();
model.setModelConfig("heatConduction", { solver: { method: "lusolve" } });
model.setGeometry({ line: 0.15 });
model.setMeshConfig({ elementOrder: "linear", divisions: 10 });
model.addBoundaryCondition("left", { type: "convection", h: 1, ambientTemperature: 25 });
model.addBoundaryCondition("right", { type: "constantTemperature", temperature: 5 });
const { fields, mesh } = model.solve();
```

## Constructor

### `new FEAScriptModel()`

Creates an empty model. The solver method defaults to `"lusolve"` (`"frontal"` in the
[lite build](../getting-started/installation.md#lite-build)).

## Methods

### `setModelConfig(modelConfig, options)`

Selects the physical model and sets its options.

| Parameter     | Type     | Description                        |
| ------------- | -------- | ---------------------------------- |
| `modelConfig` | `string` | Name of the model (see below)      |
| `options`     | `object` | Optional model options (see below) |

| `modelConfig`          | Model                                                     | Dimensions |
| ---------------------- | --------------------------------------------------------- | ---------- |
| `"heatConduction"`     | [Heat conduction](../models/heat-conduction.md)           | 1D, 2D     |
| `"generalFormPDE"`     | [General-form PDE](../models/general-form-pde.md)         | 1D         |
| `"frontPropagation"`   | [Front propagation](../models/front-propagation.md)       | 1D, 2D     |
| `"creepingFlow"`       | [Creeping flow](../models/creeping-flow.md)               | 2D         |
| `"eulerBernoulliBeam"` | [Euler–Bernoulli beam](../models/euler-bernoulli-beam.md) | 1D         |

| Option                 | Type      | Used by                                                                | Description                                                           |
| ---------------------- | --------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `coefficientFunctions` | `object`  | Heat conduction, general-form PDE, creeping flow, Euler–Bernoulli beam | Coefficients of the equation; see each model page                     |
| `nonlinear`            | `boolean` | General-form PDE                                                       | Solve with the Newton–Raphson method (default `false`)                |
| `solver`               | `object`  | All                                                                    | The linear solver, `{ method, maxIterations, tolerance }` (see below) |
| `maxIterations`        | `number`  | All                                                                    | Maximum iterations of the iterative method in use                     |
| `tolerance`            | `number`  | All                                                                    | Convergence tolerance of the iterative method in use                  |

The `solver` option selects the linear system solver and sets its iterations:

| `solver` property | Type     | Description                                                                            |
| ----------------- | -------- | -------------------------------------------------------------------------------------- |
| `method`          | `string` | `"lusolve"` (default), `"jacobi"`, `"frontal"` or `"jacobi-gpu"` (with `solveAsync()`) |
| `maxIterations`   | `number` | Maximum iterations of the Jacobi solvers, also inside Newton–Raphson                   |
| `tolerance`       | `number` | Tolerance of the Jacobi solvers, on the residual relative to the right-hand side       |

An unknown method or property, or an iteration limit or tolerance that is not positive, throws a
`FEAScriptError` with the code `INVALID_INPUT`. See [Solvers](../fundamentals/solvers.mdx) for the methods
supported by each model.

The top-level `maxIterations` and `tolerance` apply to the Newton–Raphson method in nonlinear models, and to the
Jacobi solvers when `solver` does not set them; see [Solvers](../fundamentals/solvers.mdx) for their defaults.

The model names of FEAScript 0.3 have a `Script` suffix, for example `"heatConductionScript"`. They still work,
with a warning. They will be removed in a future version, in 0.7.0 at the earliest.

```javascript
model.setModelConfig("heatConduction", {
  solver: { method: "frontal" },
  coefficientFunctions: {
    thermalConductivity: (x, y) => (x < 2 ? 10 : 1),
    heatSource: 0,
  },
});
```

### `setGeometry(geometry)`

Sets the domain and names its boundaries. The geometry has one of these forms:

- `{ line: length }`;
- `{ rectangle: [width, height] }`;
- `{ shape, holes, points }`: a polygon with holes and named boundaries, written as a path
  `{ start, boundaries: [{ name, to }] }`.

For the forms and the boundary names, see [Mesh](../fundamentals/mesh.md#geometry).

FEAScript checks the geometry immediately. A polygon that is not simple, a hole outside the shape or inside
another hole, or a point outside the domain throws a `FEAScriptError` with the code `INVALID_INPUT`. The error
lists every problem.

### `setMeshConfig(meshConfig)`

Sets how to mesh the geometry. FEAScript generates the mesh at the first solve, or at the first call to
`getMesh()`.

| Property       | Type                   | Description                                                                                                    |
| -------------- | ---------------------- | -------------------------------------------------------------------------------------------------------------- |
| `elements`     | `string`               | `"quadrilaterals"` (default; a rectangle or a convex four-point shape) or `"triangles"` (any shape with holes) |
| `elementOrder` | `string`               | `"linear"` (default) or `"quadratic"`                                                                          |
| `size`         | `number` or `function` | The length of an element side; for triangles also a function `(x, y)` of position                              |
| `divisions`    | `number` or `number[]` | Instead of `size`: the number of elements of a line, or `[nx, ny]` of a quadrilateral                          |
| `minAngle`     | `number`               | Triangles: the smallest angle of the elements, in degrees (default `20`)                                       |
| `maxNodes`     | `number`               | Triangles: the limit on the number of vertices (default `100000`)                                              |

The mesh settings of FEAScript 0.3 (`meshDimension`, `numElementsX`, `maxX`, `numElementsY`, `maxY`,
`angleLeft`, `angleRight`, and `parsedMesh`) keep working with a deprecation warning; see
[Mesh](../fundamentals/mesh.md#mesh-settings-of-feascript-03).

### `setMesh(mesh)`

Sets the mesh directly: a mesh imported with [`importGmshMesh`](./gmsh-import.md), generated with
[`generateTriangleMesh` or `generateQuadrilateralMesh`](./mesh-generators.md), or built by hand or loaded from
JSON in the [mesh format](../fundamentals/mesh.md#mesh-format), which is checked first. The model then does not
use the geometry and the mesh configuration. The boundary names of the mesh are the keys for the boundary
conditions.

### `getMesh()`

Returns the mesh of the model, in the [mesh format](../fundamentals/mesh.md#mesh-format). At the first call, it
generates the mesh from the geometry and the mesh configuration. `getMeshDimension()` returns `"1D"` or `"2D"`.

### `addBoundaryCondition(boundaryKey, condition)`

Adds a boundary condition, or replaces the condition of a boundary that already has one.

| Parameter     | Type     | Description                                                                                                                                                                             |
| ------------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `boundaryKey` | `string` | The name of a boundary of the geometry or the mesh (for example `"top"`, see [Boundary names](../fundamentals/mesh.md#boundary-names)), or the node number for the Euler–Bernoulli beam |
| `condition`   | `object` | The condition type and its named parameters, for example `{ type: "convection", h: 1, ambientTemperature: 20 }`; for the Euler–Bernoulli beam, one such object or a list of them        |

For the condition types of each model, see [Boundary conditions](../fundamentals/boundary-conditions.md).
FEAScript checks a condition at two times (see [Checks](../fundamentals/boundary-conditions.md#checks)):

- When the condition is added: a condition object with no type or an unknown type, or with a missing or unknown
  parameter, throws a `FEAScriptError` with the code `INVALID_INPUT`.
- When `solve()` runs: the other problems are reported, such as a type that the selected model does not have, a
  value that is not a number, or a boundary that is not in the mesh.

The array form of FEAScript 0.3, for example `["convection", 1, 20]`, still works, with a warning.

### `setSolverMethod(solverMethod)`

Deprecated. Use the `solver` option of `setModelConfig` instead, for example
`setModelConfig("heatConduction", { solver: { method: "jacobi" } })`. `setSolverMethod` still selects the
linear system solver, with a warning. It will be removed in a future version.

### `solve(options)`

Prepares the mesh, assembles the system, applies the boundary conditions and solves it. This method is
synchronous.

| Parameter | Type     | Description                                                                                                    |
| --------- | -------- | -------------------------------------------------------------------------------------------------------------- |
| `options` | `object` | Optional `{ maxIterations, tolerance }`; they take precedence over the `setModelConfig` options for this solve |

Returns an object with the same properties for every model and solver method:

| Property           | Type           | Description                                                                                                  |
| ------------------ | -------------- | ------------------------------------------------------------------------------------------------------------ |
| `model`            | `string`       | The model that was solved, for example `"heatConduction"`                                                    |
| `mesh`             | `object`       | The mesh that was solved on, in the [common mesh format](../fundamentals/mesh.md), as `getMesh()` returns it |
| `fields`           | `object`       | The named fields of the model, each a `Float64Array` with one value per mesh node                            |
| `fieldInfo`        | `object`       | For each field: `location` (`"nodes"`), `unit` (`null` in this version) and a `description`                  |
| `info`             | `object`       | The run report (see below)                                                                                   |
| `solutionVector`   | `Float64Array` | The raw unknowns of the linear system, in solver order (see the model pages)                                 |
| `nodesCoordinates` | `object`       | Deprecated: use `mesh.nodes`. `{ nodesXCoordinates, nodesYCoordinates }`, the coordinates of the nodes       |

Each model has fixed field names. The values of a field are in the order of the mesh nodes, so
`fields.temperature[i]` is the temperature at `mesh.nodes.x[i]`, `mesh.nodes.y[i]`:

| Model                                                             | Fields                             |
| ----------------------------------------------------------------- | ---------------------------------- |
| [Heat conduction](../models/heat-conduction.md#results)           | `temperature`                      |
| [General-form PDE](../models/general-form-pde.md#results)         | `u`                                |
| [Front propagation](../models/front-propagation.md#results)       | `u`                                |
| [Creeping flow](../models/creeping-flow.md#results)               | `velocityMagnitude`, `u`, `v`, `p` |
| [Euler–Bernoulli beam](../models/euler-bernoulli-beam.md#results) | `w`, `theta`                       |

```javascript
const { fields, mesh } = model.solve();
const maxTemperature = Math.max(...fields.temperature);
const hottestNode = fields.temperature.indexOf(maxTemperature);
console.log(`${maxTemperature} at x = ${mesh.nodes.x[hottestNode]}`);
```

For the scalar models (heat conduction, general-form PDE, front propagation), `solutionVector` holds the same
values as the field, one per node. For creeping flow and the beam it holds the unknowns of the linear system in
their own order and length, so use `fields` for values per node.

`nodesCoordinates` is deprecated and will be removed in a future version, in 0.7.0 at the earliest. It stays in
every result without a warning, so that results sent from a [web worker](./web-worker.md) keep it.

`info` reports the result of the solve. It has the same properties for every model and solver method:

| Property     | Type             | Description                                                                                                                                                          |
| ------------ | ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `method`     | `string`         | The linear solver method used, for example `"lusolve"`                                                                                                               |
| `converged`  | `boolean`        | Always `true`: a solve that does not converge throws a `FEAScriptError` with the code `NOT_CONVERGED`                                                                |
| `iterations` | `number \| null` | Iterations of the linear solver (`"jacobi"`, `"jacobi-gpu"`), summed over the Newton–Raphson iterations of a nonlinear model; `null` for `"lusolve"` and `"frontal"` |
| `residual`   | `number \| null` | $\lVert R - \mathcal{J} u \rVert_2 / \lVert R \rVert_2$ of the linear system, in 64-bit floats for every method; `null` for `"frontal"` and for nonlinear models     |
| `newton`     | `object \| null` | For nonlinear models, `{ iterations, increment }`: the Newton–Raphson iterations and the last $\lVert \Delta \bar{u} \rVert_2$; `null` otherwise                     |
| `solveTime`  | `number`         | Time of the whole solve in milliseconds, from the mesh to the solution                                                                                               |

```javascript
const { info } = model.solve();
console.log(`${info.method}: ${info.iterations ?? "direct"} iterations, residual ${info.residual}`);
```

The frontal solver eliminates the equations element by element and does not assemble the system matrix. For
this reason, it has no residual to report.

For a nonlinear model, the last linear system solves for the increment after convergence, which is nearly zero.
Its relative residual gives no information about the solution. For these models, use `newton.increment`.

### `solveAsync(computeEngine, options)`

Asynchronous version of `solve`, used with the `"jacobi-gpu"` solver method. It returns a `Promise` that resolves
to the same object as `solve()`, `info` included.

```javascript
model.setModelConfig("heatConduction", { solver: { method: "jacobi-gpu" } });
// ...mesh and boundary conditions...
const { fields, mesh } = await model.solveAsync();
```

| Parameter       | Type     | Description                                                                                                                                                                                                              |
| --------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `computeEngine` | `object` | Optional. An initialized WebGPU compute engine to reuse across solves. If it is omitted or `null`, FEAScript creates an engine for the solve and terminates it after the solve. An engine that you provide stays running |
| `options`       | `object` | Optional `{ maxIterations, tolerance }`                                                                                                                                                                                  |

:::caution
`solveAsync` currently supports only `heatConduction` with the `"jacobi-gpu"` solver method, in browsers
with WebGPU support. For other models or solver methods, it throws a `FEAScriptError` with the code
`UNSUPPORTED_SOLVER`.
:::

## Error handling

FEAScript throws a `FEAScriptError` for an input that it cannot use, or for a solve that would return an empty or
a wrong result. The library exports `FEAScriptError`. `error.code` holds one of these codes:

| Code                 | Meaning                                                                                                                                                                                                                                                            |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `INVALID_INPUT`      | A setting, a boundary condition or a coefficient that is missing, misspelled or out of range, for example a condition on a boundary that is not in the mesh or a coefficient the model does not use. Every problem found by one check is listed in `error.details` |
| `UNSUPPORTED_MESH`   | A mesh the model or the Gmsh reader cannot use yet, for example creeping flow on linear elements or a Gmsh mesh that mixes element shapes                                                                                                                          |
| `UNSUPPORTED_SOLVER` | The model does not support the solver method, or `solveAsync()` cannot run the model                                                                                                                                                                               |
| `NOT_CONVERGED`      | A Jacobi solve, a front propagation or a nonlinear general-form PDE did not converge                                                                                                                                                                               |
| `SINGULAR_MATRIX`    | The system has no unique solution, for example with a zero conductivity or zero heat flux on every boundary                                                                                                                                                        |
| `NON_FINITE_VALUES`  | A NaN or infinite value in the assembled system or in the solution, for example from a coefficient function that returns NaN somewhere                                                                                                                             |
| `MESH_TOO_FINE`      | The triangle mesh generator passed its `maxNodes` limit ([mesh generators](./mesh-generators.md))                                                                                                                                                                  |
| `INTERNAL_ERROR`     | A step of the frontal solver failed                                                                                                                                                                                                                                |

The checks run before the solve. Because of this, FEAScript reports all the input mistakes at once, in
`error.details`. An error from `FEAScriptWorker` keeps its `code` and `details`.

Problems that do not stop the solve show as `[WARN]` messages in the console. An example is a mesh setting that
conflicts with an imported mesh; FEAScript then uses the value of the mesh. To control the amount of output, see
[Logging](./utilities.md#logsystem).
