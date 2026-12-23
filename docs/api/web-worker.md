---
sidebar_position: 5
---

# FEAScriptWorker

<img className="topic-logo" src="/assets/topics/web-worker.svg" alt="" />

`FEAScriptWorker` runs a `FEAScriptModel` in a [web worker](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API),
so a long simulation does not block the page. It has the same configuration methods as `FEAScriptModel`, but every
method is asynchronous and returns a `Promise`.

:::tip
To solve one model for many values, such as a parameter sweep, use
[`solveBatch`](./feascript-model.md#solvebatchruns-options) (0.5.0 and later). It spreads the runs over several
workers itself, in the browser and in Node.js.
:::

:::note
`FEAScriptWorker` is available in the browser only. It loads `feascript-worker.esm.js` from the same folder as
`feascript.esm.js`, so keep the two files together when you host the library yourself.
:::

```javascript
import { FEAScriptWorker, plotSolution } from "https://core.feascript.com/dist/feascript.esm.js";

// 1. Create the model in a web worker and select the physics
const model = new FEAScriptWorker();
await model.ping(); // Wait until the worker is ready
await model.setModelConfig("frontPropagation", { solver: { method: "lusolve" } });

// 2. Define the mesh
await model.setGeometry({ rectangle: [4, 2] });
await model.setMeshConfig({ elements: "quadrilaterals", elementOrder: "quadratic", divisions: [12, 8] });

// 3. Apply the boundary conditions
await model.addBoundaryCondition("bottom", { type: "constantValue", value: 0 }); // Initial front
await model.addBoundaryCondition("left", { type: "constantValue", value: 0 }); // Initial front
await model.addBoundaryCondition("top", { type: "zeroGradient" });
await model.addBoundaryCondition("right", { type: "constantValue", value: 0 }); // Initial front

// 4. Solve
const result = await model.solve();

// 5. Plot the results in the main thread
const modelInfo = await model.getModelInfo();
plotSolution(modelInfo, result, "contour", "resultsCanvas");

// 6. Terminate the worker
model.terminate();
```

## Methods

| Method                                         | Returns            | Description                                                                                                        |
| ---------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------ |
| `setConfig(config)`                            | `Promise<boolean>` | Sets the whole model from one [config object](./feascript-model.md#setconfigconfig), as `FEAScriptModel.setConfig` |
| `setModelConfig(modelConfig, options)`         | `Promise<boolean>` | Selects the model and its options, as `FEAScriptModel`                                                             |
| `setUnits(units)`                              | `Promise<boolean>` | Sets the units of the inputs and results, as [`FEAScriptModel.setUnits`](./feascript-model.md#setunitsunits)       |
| `setGeometry(geometry)`                        | `Promise<boolean>` | Sets the geometry, as `FEAScriptModel.setGeometry`                                                                 |
| `setMeshConfig(meshConfig)`                    | `Promise<boolean>` | Sets how the geometry is meshed, as `FEAScriptModel.setMeshConfig` (a `size` function is sent as its source)       |
| `setMesh(mesh)`                                | `Promise<boolean>` | Sets a mesh object directly, as `FEAScriptModel.setMesh`                                                           |
| `addBoundaryCondition(boundaryKey, condition)` | `Promise<boolean>` | Adds a boundary condition                                                                                          |
| `setSolverMethod(solverMethod)`                | `Promise<boolean>` | Deprecated: use the `solver` option of `setModelConfig`                                                            |
| `solve(options)`                               | `Promise<object>`  | Solves the model in the worker (`maxIterations`, `tolerance`)                                                      |
| `getModelInfo()`                               | `Promise<object>`  | `{ solverConfig, geometry, meshConfig, mesh, meshDimension, boundaryConditions, solverMethod }`                    |
| `ping()`                                       | `Promise<boolean>` | Resolves to `true` when the worker is ready                                                                        |
| `terminate()`                                  | –                  | Stops the worker                                                                                                   |

`solve()` resolves to the [result of `solve()`](./feascript-model.md#solveoptions) (`model`, `mesh`, `fields`,
`fieldInfo`, `info`, `solutionVector` and the deprecated `nodesCoordinates`), plus `solverConfig` and
`meshDimension`. The object returned by
`getModelInfo()` can be passed as the `model` argument of the [plotting functions](./visualization.md).

## Model options

`setModelConfig` and `solve` take the same options as in `FEAScriptModel`, including `coefficientFunctions`,
`nonlinear`, `maxIterations` and `tolerance`:

```javascript
await model.setModelConfig("generalFormPDE", {
  coefficientFunctions: {
    A: (x) => 1, // Diffusion coefficient
    B: (x) => -10, // Advection coefficient
    C: (x) => 0, // Reaction coefficient
    D: (x) => 10 * Math.exp(-200 * Math.pow(x - 0.5, 2)), // Source term
  },
});
```

Functions cannot be sent to a web worker, so `FEAScriptWorker` sends each coefficient function as its source code
and rebuilds it in the worker. A rebuilt function does not have access to the variables around it, so write the
values into the function:

```javascript
const Da = 0.5;

// Does not work in the worker: Da is not defined there
D: (x, u) => Da * u ** 2,

// Works in the worker
D: (x, u) => 0.5 * u ** 2,
```

Use functions defined in your own code: built-in functions such as `Math.sin` must be wrapped, for example
`(x) => Math.sin(x)`. Rebuilding the functions requires `eval`, so a page with a
[Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP) must allow `'unsafe-eval'`.

[Formulas](./feascript-model.md#formulas) as text do not have these limits. With `setConfig`, give the
coefficients and the mesh size as formulas: they are sent as text, and the worker reads them without `eval`.

```javascript
await model.setConfig({
  model: "generalFormPDE",
  coefficients: { A: 1, B: -10, C: 0, D: "10 * exp(-200 * (x - 0.5)^2)" },
  geometry: { line: 1 },
  meshConfig: { divisions: 50 },
  boundaryConditions: {
    left: { type: "constantValue", value: 1 },
    right: { type: "constantValue", value: 0 },
  },
});
```

## Logging

A worker logs at the level that [`logSystem`](./utilities.md#logsystem) set in the page when the worker started, so at
`"none"` it prints nothing (0.5.0 and later). Call `logSystem` before you create the worker. An error in the worker
reaches the page as the rejection of the method's `Promise`, and the worker's console shows it only at `"debug"`.

## Limitations

- `solveAsync` and the `"jacobi-gpu"` method are not available through the worker.

## Examples

- [Solidification front in 2D with a web worker](https://feascript.com/tutorials/solidification-front-2d-worker.html)
- [Lid-driven cavity creeping flow in 2D with a web worker](https://feascript.com/tutorials/lid-driven-cavity-2d-creeping-flow-worker.html)
- [Heat conduction in a 2D fin with a web worker](https://feascript.com/tutorials/heat-conduction-2d-fin-worker.html)
