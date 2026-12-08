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

You can also give the whole model as one [config object](#setconfigconfig), which can be saved as JSON:

```javascript
const model = new FEAScriptModel({
  model: "heatConduction",
  coefficients: { thermalConductivity: "if(x < 2, 10, 1)", heatSource: 0 },
  geometry: { rectangle: [4, 2] },
  meshConfig: { elements: "quadrilaterals", elementOrder: "linear", divisions: [8, 4] },
  boundaryConditions: {
    bottom: { type: "constantTemperature", temperature: 200 },
    top: { type: "convection", h: 1, ambientTemperature: 20 },
  },
});
const { fields, mesh } = model.solve();
const saved = JSON.stringify(model.toConfig({ json: true }));
```

## Constructor

### `new FEAScriptModel(config)`

Creates a model. Without `config`, the model is empty and you set it with the methods below. With `config`, the
constructor calls [`setConfig(config)`](#setconfigconfig).

The solver method defaults to `"lusolve"` (`"frontal"` in the
[lite build](../getting-started/installation.md#lite-build)).

## Methods

### `setConfig(config)`

Sets the whole model from one config object: the model and its coefficients, the domain, the boundary
conditions and the solver. It replaces everything that was set before. After `setConfig`, the other methods
work as usual, for example to change one boundary condition.

| Key                  | Type      | Description                                                                                                                                                                                                        |
| -------------------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `model`              | `string`  | Required. The name of the model, as in [`setModelConfig`](#setmodelconfigmodelconfig-options), for example `"heatConduction"`                                                                                      |
| `coefficients`       | `object`  | The coefficients of the model by name (see below), each a number, a [formula](#formulas) or a function                                                                                                             |
| `nonlinear`          | `boolean` | General-form PDE: solve with the Newton–Raphson method (default `false`)                                                                                                                                           |
| `geometry`           | `object`  | The domain, as in [`setGeometry`](#setgeometrygeometry)                                                                                                                                                            |
| `meshConfig`         | `object`  | How to mesh the geometry, as in [`setMeshConfig`](#setmeshconfigmeshconfig); required with `geometry`, as the mesh needs a `size` or `divisions`; the triangle `size` can be a [formula](#formulas) of `x` and `y` |
| `mesh`               | `object`  | Instead of `geometry` and `meshConfig`: a mesh, as in [`setMesh`](#setmeshmesh)                                                                                                                                    |
| `boundaryConditions` | `object`  | The condition objects by boundary name, as in [`addBoundaryCondition`](#addboundaryconditionboundarykey-condition); for the Euler–Bernoulli beam, by node number                                                   |
| `solver`             | `object`  | The linear solver, `{ method, maxIterations, tolerance }`, as the `solver` option of `setModelConfig`                                                                                                              |
| `newton`             | `object`  | Nonlinear models: `{ maxIterations, tolerance }` of the Newton–Raphson method                                                                                                                                      |
| `formatVersion`      | `number`  | The version of the config format. Optional; this version of FEAScript reads `1`                                                                                                                                    |
| `coreVersion`        | `string`  | The FEAScript version that wrote the config, set by [`toConfig`](#toconfigoptions). It is for information; `setConfig` does not check it                                                                           |

The config must have a `geometry` (with its `meshConfig`) or a `mesh`, but not both. The key `units` is reserved
for physical units, which come in a later version.

The coefficients of each model:

| Model                                                     | Coefficients                                           |
| --------------------------------------------------------- | ------------------------------------------------------ |
| [Heat conduction](../models/heat-conduction.md)           | `thermalConductivity`, `heatSource`                    |
| [General-form PDE](../models/general-form-pde.md)         | `A`, `B`, `C`, `D`, and `dDdu` when `nonlinear` is set |
| [Front propagation](../models/front-propagation.md)       | None                                                   |
| [Creeping flow](../models/creeping-flow.md)               | `viscosity`                                            |
| [Euler–Bernoulli beam](../models/euler-bernoulli-beam.md) | `EI`, `c0`, `q`                                        |

A number is a constant value, also for coefficients that `coefficientFunctions` takes only as functions. A
function is used as in `coefficientFunctions`, but a config that holds functions cannot be saved as JSON.

The config takes only the forms of FEAScript 0.4 and later: the model names without the `Script` suffix and the
boundary conditions as objects. `setConfig` checks the config before it changes the model. An unknown key, a
missing or unknown model, a missing domain, an unknown coefficient or a condition that is not an object throws a
`FEAScriptError` with the code `INVALID_INPUT`, which lists every problem. The geometry, the mesh, the formulas
and the boundary conditions are then checked as by the methods that set them.

```javascript
model.setConfig({
  model: "generalFormPDE",
  nonlinear: true,
  coefficients: { A: 1, B: 0, C: 0, D: "u * u", dDdu: "2 * u" },
  geometry: { line: 1 },
  meshConfig: { elementOrder: "linear", divisions: 20 },
  boundaryConditions: { left: { type: "constantValue", value: 1 }, right: { type: "zeroGradient" } },
  newton: { maxIterations: 50, tolerance: 1e-8 },
});
```

### Formulas

A coefficient or a triangle mesh size can be a formula as text, for example `"1 + 0.1 * x"` or
`"if(x < 2, 10, 1)"`. The variables of a formula are:

| Formula                                                     | Variables |
| ----------------------------------------------------------- | --------- |
| A coefficient of a 1D model                                 | `x`       |
| A coefficient of a 2D model                                 | `x`, `y`  |
| `D` and `dDdu` of the general-form PDE with `nonlinear` set | `x`, `u`  |
| The triangle mesh `size`                                    | `x`, `y`  |

For the syntax (operators, `if`, functions and constants), see
[`compileFormula`](./utilities.md#compileformula), which `setConfig` uses to read the formulas. FEAScript reads
a formula with its own parser and does not run it as JavaScript. For this reason, a formula from a saved file
or a shared link cannot run other code, and formulas work on a page whose
[Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP) forbids `eval`. They also work
in the [lite build](../getting-started/installation.md#lite-build).

A formula that is not valid throws a `FEAScriptError` with the code `INVALID_INPUT`. The message names the
coefficient and the position of the mistake in the text, for example:

```text
The coefficient thermalConductivity "1 + * x" is not valid: "*" is not expected here at position 5.
```

A formula that gives a value that is not a number, for example `sqrt(x - 2)` at `x < 2`, is found when the
model is solved (`NON_FINITE_VALUES`).

### `toConfig(options)`

Returns the whole model as one config object, in the form that `setConfig` takes. Use it to save a model and
load it again, for example as JSON.

| Parameter | Type     | Description                                                                               |
| --------- | -------- | ----------------------------------------------------------------------------------------- |
| `options` | `object` | Optional `{ json }`. With `json: true`, `toConfig` throws instead of returning a function |

The config has `formatVersion` (`1`), `coreVersion` (the [`version`](./utilities.md#version) of FEAScript),
`model`, and the other keys that are set. The values come back in the form they were given:

- Coefficients as numbers, formulas or functions. Coefficients set with `setModelConfig` come back as the
  `coefficientFunctions`.
- The `geometry` and its `meshConfig`, or the `mesh` when the model has a mesh from `setMesh`. A mesh that was
  generated from the geometry is not included.
- The boundary conditions as objects, also when they were added in the array form of FEAScript 0.3.
- `solver`, and `newton` with the `maxIterations` and `tolerance` of `setModelConfig`.

`JSON.stringify` drops functions. With `json: true`, a coefficient or a mesh size that is a function throws a
`FEAScriptError` with the code `INVALID_INPUT`, which names each one, so that a saved model is not incomplete.
Give these values as formulas. A model with no model name set also throws `INVALID_INPUT`.

```javascript
const text = JSON.stringify(model.toConfig({ json: true }));
const copy = new FEAScriptModel(JSON.parse(text));
```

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
