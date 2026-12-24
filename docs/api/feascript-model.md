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

Without a solver method, heat conduction, the Euler–Bernoulli beam and the linear general-form PDE use `"pcg"`
with the `"ic0"` preconditioner, which falls back to `"lusolve"` for a system it cannot solve, and the other models
`"lusolve"` (every model uses `"frontal"` in the [lite build](../getting-started/installation.md#lite-build)). See
[Solvers](../fundamentals/solvers.mdx).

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
| `units`              | `object`  | The units of the inputs and results, as in [`setUnits`](#setunitsunits). Without it, or with `null`, every number is used as given                                                                                 |

The config must have a `geometry` (with its `meshConfig`) or a `mesh`, but not both.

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

### `setUnits(units)`

Sets the units of the inputs and the results. Each physical quantity of the model takes its own unit, for example
millimeters for the geometry and W/(m·K) for the thermal conductivity. A quantity that is not named stays in SI.

```javascript
model.setUnits({ length: "mm", temperature: "C" });
model.setGeometry({ rectangle: [400, 200] }); // 400 mm × 200 mm
model.addBoundaryCondition("left", { type: "constantTemperature", temperature: 80 }); // 80 °C
const { fields, fieldInfo } = model.solve();
console.log(fields.temperature[0], fieldInfo.temperature.unit); // A temperature in °C, "C"
```

| Parameter | Type             | Description                                                                            |
| --------- | ---------------- | -------------------------------------------------------------------------------------- |
| `units`   | `object \| null` | The unit of each quantity, by quantity name (see below), or `null` to remove the units |

The quantities, their SI units and the inputs and results that each one applies to:

| Quantity                  | SI unit     | Model                | Applies to                                                                                                  |
| ------------------------- | ----------- | -------------------- | ----------------------------------------------------------------------------------------------------------- |
| `length`                  | `m`         | All with units       | The geometry, the mesh coordinates, the mesh `size`, `deflection`, `referenceDeflection`, and the field `w` |
| `temperature`             | `K`         | Heat conduction      | `temperature` and `ambientTemperature` of the boundary conditions, and the field `temperature`              |
| `thermalConductivity`     | `W/(m*K)`   | Heat conduction      | The coefficient `thermalConductivity`                                                                       |
| `heatTransferCoefficient` | `W/(m^2*K)` | Heat conduction      | `h` of the `convection` condition                                                                           |
| `heatSource`              | `W/m^3`     | Heat conduction      | The coefficient `heatSource`                                                                                |
| `velocity`                | `m/s`       | Creeping flow        | `u` and `v` of the `constantVelocity` condition, and the fields `u`, `v` and `velocityMagnitude`            |
| `viscosity`               | `Pa*s`      | Creeping flow        | The coefficient `viscosity`                                                                                 |
| `pressure`                | `Pa`        | Creeping flow        | The field `p`                                                                                               |
| `bendingStiffness`        | `N*m^2`     | Euler–Bernoulli beam | The coefficient `EI`                                                                                        |
| `distributedLoad`         | `N/m`       | Euler–Bernoulli beam | The coefficient `q`                                                                                         |
| `foundationStiffness`     | `N/m^2`     | Euler–Bernoulli beam | The coefficient `c0`                                                                                        |
| `force`                   | `N`         | Euler–Bernoulli beam | `force` of the `force` condition                                                                            |
| `moment`                  | `N*m`       | Euler–Bernoulli beam | `moment` of the `moment` condition                                                                          |
| `springStiffness`         | `N/m`       | Euler–Bernoulli beam | `stiffness` of the `spring` condition                                                                       |
| `angle`                   | `rad`       | Euler–Bernoulli beam | `rotation` of the `rotation` condition, and the field `theta`                                               |

The general-form PDE and front propagation have no units. Their coefficients have no fixed physical meaning, so
FEAScript cannot convert them. Give their inputs in any consistent set of units.

FEAScript reads every input in the units that you set and gives the results back in them:

- The fields of the result, the mesh of the result and `getMesh()` are in your units. `fieldInfo[field].unit`
  gives the unit of each field, and `result.units` gives the unit of every quantity of the model.
- A coefficient function or [formula](#formulas) gets `x` and `y` in your length unit and must return a value
  in the unit of its quantity.
- The coordinates of an imported mesh, for example from a Gmsh file, are read in your length unit.
- The plots and the CSV export show the units in their titles and headers, for example `x [mm]` and
  `temperature [C]`.
- `solutionVector` holds the unknowns of the linear system in SI, as they were solved. Use `fields` for values
  in your units.

Without `setUnits`, FEAScript uses every number as given, as in earlier versions. It then reports no units:
`fieldInfo[field].unit` and `result.units` are `null`. `setUnits(null)` removes the units of a model.

`setUnits` checks the units immediately. An unknown quantity, a unit that is not valid or a unit with the wrong
dimension throws a `FEAScriptError` with the code `INVALID_INPUT`, which lists every problem, for example:

```text
The unit of thermalConductivity "W/m2" has the wrong dimension: it is kg*s^-3, expected W/(m*K) (kg*m*s^-3*K^-1).
```

The model is checked when it is solved. A quantity that the model does not have, for example `force` in a heat
conduction model, or any units in a general-form PDE or front propagation model, throws `INVALID_INPUT`.

#### Unit syntax

A unit is text, for example `"mm"`, `"kN*m"` or `"W/(m*K)"`. These units are available:

| Kind         | Units                                                                                                |
| ------------ | ---------------------------------------------------------------------------------------------------- |
| SI           | `m`, `g`, `s`, `K`, `rad`, `N`, `Pa`, `J`, `W`                                                       |
| Other metric | `L` (liter), `bar`, `P` (poise), `t` (metric ton), `min`, `h` (hour), `deg` (degree of angle), `atm` |
| Temperature  | `C`, `degC` or `°C` (Celsius); `F`, `degF` or `°F` (Fahrenheit)                                      |
| US customary | `in`, `ft`, `lb` (pound mass), `lbf` (pound force), `kip`, `psi`, `ksi`                              |

- The SI prefixes, from `a` (atto) to `Y` (yotta), apply to `m`, `g`, `s`, `K`, `rad`, `N`, `Pa`, `J`, `W`,
  `L`, `bar` and `P`, for example `mm`, `kg`, `kN`, `MPa`, `mbar` and `cP`. Write micro as `u` or `µ`, for example
  `um` or `µm`.
- Multiply with `*`, `·`, `.` or a space: `N*m`, `N·m`, `N.m` and `N m` are the same unit.
- Divide with `/`. After a `/`, put the rest of the unit in parentheses: write `W/(m*K)`, not `W/m*K` or `W/m K`.
  These forms are ambiguous, because they can mean W/(m·K) or (W/m)·K [1]. FEAScript refuses them.
- Write a power as `^2`, `²` or `2` after the unit: `m^2`, `m²` and `m2` are the same unit. Negative powers are
  `m^-1` or `m⁻¹`.
- The number `1` can stand alone, for example `1/s`. No other number is part of a unit.

FEAScript has no electrical quantities, so `C` is always Celsius and `F` always Fahrenheit, not coulomb and farad.

A temperature unit alone converts with its offset: 80 °C is 353.15 K, and 32 °F is 273.15 K. Inside another
unit, a temperature unit is a temperature difference, without offset: 1 W/(m·°C) equals 1 W/(m·K), and
1 W/(m·°F) equals 1.8 W/(m·K).

#### How units work

FEAScript converts each unit to a factor to SI and the powers of the base dimensions: length, mass, time,
temperature and plane angle. The dimension check compares the powers with those of the quantity. SI counts the
plane angle as dimensionless [1]; FEAScript keeps it as a dimension of its own, so that a length given for an
angle is refused. The factors of the units that are not SI are from NIST Special Publication 811 [2].

Before each solve, FEAScript converts copies of the inputs to SI: the node coordinates, the boundary values and
the coefficients. A coefficient function is wrapped, so it still gets the position in your length unit. The
solve runs in SI, and FEAScript converts the fields back to your units. The model itself does not change, so
`toConfig()` gives back the values as you set them. A model in your units gives the same result as the same
model in SI, up to round-off.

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

| `solver` property | Type     | Description                                                                                                                                                                 |
| ----------------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `method`          | `string` | `"lusolve"`, `"jacobi"`, `"frontal"`, `"pcg"`, `"gmres"` or `"jacobi-gpu"` (with `solveAsync()`); default `"pcg"` or `"lusolve"`, by model (see above)                      |
| `maxIterations`   | `number` | Maximum iterations of the iterative solvers (Jacobi, PCG and GMRES), also inside Newton–Raphson                                                                             |
| `tolerance`       | `number` | Tolerance of the iterative solvers, on the residual relative to the right-hand side (see [Solvers](../fundamentals/solvers.mdx#jacobi-method-jacobi))                       |
| `preconditioner`  | `string` | The preconditioner of `"pcg"`: `"ic0"` (default), `"jacobi"` (runs on several threads) or `"ssor"`; of `"gmres"`: `"ilu0"` (default) or `"jacobi"`; only with those methods |

An unknown method or property, or an iteration limit or tolerance that is not positive, throws a
`FEAScriptError` with the code `INVALID_INPUT`. See [Solvers](../fundamentals/solvers.mdx) for the methods
supported by each model.

The top-level `maxIterations` and `tolerance` apply to the Newton–Raphson method in nonlinear models, and to the
iterative solvers when `solver` does not set them; see [Solvers](../fundamentals/solvers.mdx) for their defaults.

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

| Property       | Type                   | Description                                                                                                                                                                                     |
| -------------- | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `elements`     | `string`               | `"quadrilaterals"` (default; a rectangle or a convex four-point shape) or `"triangles"` (any shape with holes)                                                                                  |
| `elementOrder` | `string`               | `"linear"` (default) or `"quadratic"`                                                                                                                                                           |
| `size`         | `number` or `function` | The length of an element side; for triangles also a function `(x, y)` of position                                                                                                               |
| `divisions`    | `number` or `array`    | Instead of `size`: the number of elements of a line, or `[nx, ny]` of a quadrilateral, each also `{ count, ratio, symmetric }` for [graded divisions](../fundamentals/mesh.md#graded-divisions) |
| `minAngle`     | `number`               | Triangles: the smallest angle of the elements, in degrees (default `20`)                                                                                                                        |
| `maxNodes`     | `number`               | Triangles: the limit on the number of vertices (default `100000`)                                                                                                                               |

The mesh settings of FEAScript 0.3 (`meshDimension`, `numElementsX`, `maxX`, `numElementsY`, `maxY`,
`angleLeft`, `angleRight`, and `parsedMesh`) keep working with a deprecation warning; see
[Mesh](../fundamentals/mesh.md#mesh-settings-of-feascript-03).

### `setMesh(mesh)`

Sets the mesh directly: a mesh imported with [`importMesh`](./mesh-import.md), generated with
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
synchronous and runs on one thread; for the iterative solvers on several threads, use
[`solveAsync({ threads })`](#solveasyncoptions), which gives the same result.

| Parameter | Type     | Description                                                                                                    |
| --------- | -------- | -------------------------------------------------------------------------------------------------------------- |
| `options` | `object` | Optional `{ maxIterations, tolerance }`; they take precedence over the `setModelConfig` options for this solve |

Returns an object with the same properties for every model and solver method:

| Property           | Type           | Description                                                                                                                 |
| ------------------ | -------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `model`            | `string`       | The model that was solved, for example `"heatConduction"`                                                                   |
| `mesh`             | `object`       | The mesh that was solved on, in the [common mesh format](../fundamentals/mesh.md), as `getMesh()` returns it                |
| `fields`           | `object`       | The named fields of the model, each a `Float64Array` with one value per mesh node                                           |
| `fieldInfo`        | `object`       | For each field: `location` (`"nodes"`), `unit` (see [`setUnits`](#setunitsunits); `null` without units) and a `description` |
| `units`            | `object`       | The unit of every quantity of the model, as set with [`setUnits`](#setunitsunits) or SI; `null` without units               |
| `info`             | `object`       | The run report (see below)                                                                                                  |
| `solutionVector`   | `Float64Array` | The raw unknowns of the linear system, in solver order (see the model pages); in SI when units are set                      |
| `nodesCoordinates` | `object`       | Deprecated: use `mesh.nodes`. `{ nodesXCoordinates, nodesYCoordinates }`, the coordinates of the nodes                      |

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

| Property         | Type             | Description                                                                                                                                                                              |
| ---------------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `method`         | `string`         | The linear solver method used, for example `"lusolve"`                                                                                                                                   |
| `converged`      | `boolean`        | Always `true`: a solve that does not converge throws a `FEAScriptError` with the code `NOT_CONVERGED`                                                                                    |
| `iterations`     | `number \| null` | Iterations of the linear solver (`"jacobi"`, `"pcg"`, `"gmres"`, `"jacobi-gpu"`), summed over the Newton–Raphson iterations of a nonlinear model; `null` for `"lusolve"` and `"frontal"` |
| `residual`       | `number \| null` | $\lVert R - \mathcal{J} u \rVert_2 / \lVert R \rVert_2$ of the linear system, in 64-bit floats for every method; `null` for `"frontal"` and for nonlinear models                         |
| `newton`         | `object \| null` | For nonlinear models, `{ iterations, increment }`: the Newton–Raphson iterations and the last $\lVert \Delta \bar{u} \rVert_2$; `null` otherwise                                         |
| `preconditioner` | `string \| null` | The preconditioner in use: `"ic0"` (default), `"jacobi"` or `"ssor"` for `"pcg"`, `"ilu0"` (default) or `"jacobi"` for `"gmres"`; `null` for the other methods                           |
| `threads`        | `number`         | Threads of the linear solver: `1` for `solve()`, and the number used by [`solveAsync({ threads })`](#solveasyncoptions)                                                                  |
| `solveTime`      | `number`         | Time of the whole solve in milliseconds, from the mesh to the solution                                                                                                                   |

```javascript
const { info } = model.solve();
console.log(`${info.method}: ${info.iterations ?? "direct"} iterations, residual ${info.residual}`);
```

The frontal solver eliminates the equations element by element and does not assemble the system matrix. For
this reason, it has no residual to report.

For a nonlinear model, the last linear system solves for the increment after convergence, which is nearly zero.
Its relative residual gives no information about the solution. For these models, use `newton.increment`.

### `solveBatch(runs, options)`

Solves the model many times, once for each change in `runs`, spread over several threads: a parameter sweep, for
example one solve for each value of a coefficient or of a boundary condition. It returns a `Promise` that
resolves to the results, in the order of the runs. Each result is the same, bit for bit, as `solve()` gives for
the model with that run's changes. The model itself is not changed.

```javascript
const h = [1, 5, 25, 100];
const results = await model.solveBatch(
  h.map((value) => ({
    boundaryConditions: { top: { type: "convection", h: value, ambientTemperature: 20 } },
  })),
);
results.forEach((result, i) => console.log(`h = ${h[i]}: ${Math.max(...result.fields.temperature)}`));
```

| Parameter | Type       | Description                                                                             |
| --------- | ---------- | --------------------------------------------------------------------------------------- |
| `runs`    | `object[]` | The changes of each run, in the form of a [config object](#setconfigconfig) (see below) |
| `options` | `object`   | Optional `{ threads, signal, onResult, workerUrl }` (see below)                         |

Each run is applied on top of the model's own config, as [`toConfig`](#toconfigoptions) returns it:

- `coefficients`, `meshConfig`, `boundaryConditions`, `solver`, `newton` and `units` change entry by entry. A run
  with `coefficients: { thermalConductivity: 50 }` keeps the model's other coefficients, and a run that gives the
  condition of the `top` boundary keeps the conditions of the other boundaries. Each entry is replaced whole, so
  give every property of a boundary condition you change. A run with `units: null` has no units: its numbers are
  used as given
- Every other key, such as `model`, `geometry`, `mesh` or `nonlinear`, is replaced whole. A run with a `geometry`
  drops the model's `mesh`, and a run with a `mesh` drops its `geometry` and `meshConfig`

| Option      | Type                 | Description                                                                                                                                                                                                                  |
| ----------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `threads`   | `"auto"` or `number` | The number of threads. `"auto"` (the default) uses one per logical processor, at most one per run, when the batch is large enough to gain from them (see below); `1` solves the runs one after another in the calling thread |
| `signal`    | `AbortSignal`        | Stops the batch and its threads; the `Promise` then rejects with the reason of the signal                                                                                                                                    |
| `onResult`  | `function`           | Called as each run finishes, with the index of the run and its result (or its error), for example to show progress                                                                                                           |
| `workerUrl` | `string` or `URL`    | In the browser, the URL of `feascript-worker.esm.js`, for an app built with a bundler ([Bundlers](./web-worker.md#bundlers)). Node.js does not use it                                                                        |

The threads are [web workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API) in the browser and
[worker threads](https://nodejs.org/api/worker_threads.html) in Node.js. Each loads FEAScript and solves one run at
a time; a free thread takes the next run, so runs of different lengths are shared out evenly. The runs are
independent, so the batch needs no shared memory and works on any page, CodePen included.

Starting the threads takes time, as each loads the library. With `threads: "auto"`, FEAScript solves the first run
in the calling thread and times it. It starts threads for the other runs only when solving them one after another
would take longer than starting the threads; a batch of small models stays in the calling thread.

**Checks and errors:**

- Every run is checked before anything is solved. A run that is not valid, for example one with a misspelled key or
  a formula that cannot be read, throws a `FEAScriptError` with the code `INVALID_INPUT`, and `error.details`
  names each run, as in `"Run 2: ..."`
- A run that fails while solving, for example one that throws `NOT_CONVERGED`, does not stop the others. Its
  error takes its place among the results, with `"Run i: "` before its message and its code kept, so check each
  result:

  ```javascript
  for (const [i, result] of results.entries()) {
    if (result instanceof Error) console.warn(result.code, result.message);
    else console.log(i, result.info.solveTime);
  }
  ```

- A coefficient or a mesh `size` given as a JavaScript function cannot be sent to a thread. With `threads` set to
  more than 1, the batch throws `INVALID_INPUT` and asks for a [formula](#formulas), such as `"1 + 0.1 * x"`; with
  `"auto"`, it solves the runs in the calling thread
- A thread that fails itself, for example one that cannot load the library, rejects the batch with
  `INTERNAL_ERROR`

:::note
In Node.js, the threads load `dist/feascript.esm.js` and `src/workers/nodeBatchWorker.js`, which the npm package
has. If you copy the library files yourself, keep the two folders `dist/` and `src/` side by side. In the browser,
the threads load `feascript-worker.esm.js`, so keep it beside `feascript.esm.js`, as for
[`FEAScriptWorker`](./web-worker.md). The [lite build](../getting-started/installation.md) has no threads: it
solves every batch in the calling thread, with the same results.
:::

### `solveAsync(options)`

Asynchronous version of `solve`. It returns a `Promise` that resolves to the same object as `solve()`, `info`
included, and is used for two things: the iterative solvers on several threads, and the `"jacobi-gpu"` solver
method.

```javascript
model.setModelConfig("heatConduction", { solver: { method: "pcg" } });
// ...mesh and boundary conditions...
const result = await model.solveAsync({ threads: "auto" });
console.log(result.info.threads); // The threads used
```

| Option          | Type                 | Description                                                                                                                                                                                                                                                                                                                                                                                                   |
| --------------- | -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `threads`       | `"auto"` or `number` | The threads of the linear solver (default `"auto"`). `"auto"` uses one thread below 10,000 unknowns, where starting the threads costs more than they save, and otherwise up to 4 (one per logical processor). Only `"pcg"` and `"gmres"` with the `"jacobi"` preconditioner, and `"jacobi"`, run on several threads. See [Solving on several threads](../fundamentals/solvers.mdx#solving-on-several-threads) |
| `computeEngine` | `object`             | For `"jacobi-gpu"`: an initialized WebGPU compute engine to reuse across solves. If it is omitted or `null`, FEAScript creates an engine for the solve and terminates it after the solve. An engine that you provide stays running                                                                                                                                                                            |
| `maxIterations` | `number`             | As for `solve()`                                                                                                                                                                                                                                                                                                                                                                                              |
| `tolerance`     | `number`             | As for `solve()`                                                                                                                                                                                                                                                                                                                                                                                              |

The threads are used by `"pcg"` and `"gmres"` with the `"jacobi"` preconditioner and by `"jacobi"`, for every
model, the nonlinear ones included (each Newton–Raphson iteration solves its linear system on the threads). The
result is the same as that of `solve()`, bit for bit, on any number of threads. The other solver methods and
preconditioners, and the assembly, run on one thread, as do pages without `SharedArrayBuffer` (a page that is not
[cross-origin isolated](https://developer.mozilla.org/en-US/docs/Web/API/Window/crossOriginIsolated)), pages
whose Content-Security-Policy does not allow `blob:` workers, and the [lite build](../getting-started/installation.md).
In each of these cases `solveAsync` gives the same result, and `info.threads` is `1`.

:::note
The form of FEAScript 0.4, `solveAsync(computeEngine, options)`, still works and shows a deprecation warning
once. Use `solveAsync({ computeEngine, ...options })`.
:::

:::caution
`"jacobi-gpu"` supports only `heatConduction`, in browsers with WebGPU support. For other models it throws a
`FEAScriptError` with the code `UNSUPPORTED_SOLVER`.
:::

## Error handling

FEAScript throws a `FEAScriptError` for an input that it cannot use, or for a solve that would return an empty or
a wrong result. The library exports `FEAScriptError`. `error.code` holds one of these codes:

| Code                 | Meaning                                                                                                                                                                                                                                                            |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `INVALID_INPUT`      | A setting, a boundary condition or a coefficient that is missing, misspelled or out of range, for example a condition on a boundary that is not in the mesh or a coefficient the model does not use. Every problem found by one check is listed in `error.details` |
| `UNSUPPORTED_MESH`   | A mesh the model or the Gmsh reader cannot use yet, for example creeping flow on linear elements or a Gmsh mesh that mixes element shapes                                                                                                                          |
| `UNSUPPORTED_SOLVER` | The model does not support the solver method, `"pcg"` was given a non-symmetric or indefinite system, a preconditioner met a zero diagonal entry or pivot, or `"jacobi-gpu"` was used with a model other than `heatConduction`                                     |
| `NOT_CONVERGED`      | A Jacobi, PCG or GMRES solve, a front propagation or a nonlinear general-form PDE did not converge                                                                                                                                                                 |
| `SINGULAR_MATRIX`    | The system has no unique solution, for example with zero heat flux on every boundary or a beam that can move as a rigid body                                                                                                                                       |
| `NON_FINITE_VALUES`  | A NaN or infinite value in the assembled system or in the solution, for example from a coefficient function that returns NaN somewhere                                                                                                                             |
| `MESH_TOO_FINE`      | The triangle mesh generator passed its `maxNodes` limit ([mesh generators](./mesh-generators.md))                                                                                                                                                                  |
| `INTERNAL_ERROR`     | A step of the frontal solver failed, or a thread of [`solveBatch`](#solvebatchruns-options) failed                                                                                                                                                                 |
| `WORKER_UNAVAILABLE` | A web worker could not start because its file could not be loaded, for example in an app built with a bundler ([Bundlers](./web-worker.md#bundlers))                                                                                                               |

The checks run before the solve. Because of this, FEAScript reports all the input mistakes at once, in
`error.details`. An error from `FEAScriptWorker` keeps its `code` and `details`.

Problems that do not stop the solve show as `[WARN]` messages in the console. An example is a mesh setting that
conflicts with an imported mesh; FEAScript then uses the value of the mesh. To control the amount of output, see
[Logging](./utilities.md#logsystem).

## References

1. Bureau International des Poids et Mesures, _The International System of Units (SI)_, 9th edition, 2019,
   chapter 2 (the radian) and chapter 5 (writing unit symbols).
2. A. Thompson and B. N. Taylor, _Guide for the Use of the International System of Units (SI)_, NIST Special
   Publication 811, National Institute of Standards and Technology, 2008, appendix B.
