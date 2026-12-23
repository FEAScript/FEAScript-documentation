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
`feascript.esm.js`, so keep the two files together when you host the library yourself. With a bundler such as Vite
or webpack, give the worker file's URL as `workerUrl` (see [Bundlers](#bundlers)).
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
| `solve(options)`                               | `Promise<object>`  | Solves the model in the worker (`maxIterations`, `tolerance`, `threads`)                                           |
| `getModelInfo()`                               | `Promise<object>`  | `{ solverConfig, geometry, meshConfig, mesh, meshDimension, boundaryConditions, solverMethod }`                    |
| `ping()`                                       | `Promise<boolean>` | Resolves to `true` when the worker is ready                                                                        |
| `terminate()`                                  | –                  | Stops the worker                                                                                                   |

`solve()` resolves to the [result of `solve()`](./feascript-model.md#solveoptions) (`model`, `mesh`, `fields`,
`fieldInfo`, `info`, `solutionVector` and the deprecated `nodesCoordinates`), plus `solverConfig` and
`meshDimension`. With `threads`, as in [`solveAsync({ threads })`](./feascript-model.md#solveasyncoptions), the
worker runs the iterative solvers on threads of its own, with the same result. The object returned by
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

## Constructor options

`new FEAScriptWorker(options)` takes an optional object (0.5.0 and later):

| Option      | Type              | Description                                                                                                                                                 |
| ----------- | ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `workerUrl` | `string` or `URL` | The URL of `feascript-worker.esm.js`. By default it is next to `feascript.esm.js`; give it when a bundler has moved the library (see [Bundlers](#bundlers)) |

A worker that cannot load its file, such as one whose `workerUrl` is wrong, rejects its first method call with a
`FEAScriptError` of code `WORKER_UNAVAILABLE` (0.5.0 and later). Before 0.5.0 it waited 50 s and then threw
"Timeout waiting for worker to be ready".

## Bundlers

A bundler such as [Vite](https://vite.dev/) or [webpack](https://webpack.js.org/) puts the library into its own
files and leaves `feascript-worker.esm.js` behind, so `FEAScriptWorker` and the threads of
[`solveBatch`](./feascript-model.md#solvebatchruns-options) cannot find their worker. The package exports the worker
file as `feascript/worker` (0.5.0 and later): import its URL and give it as `workerUrl`. The bundler then copies the
file into the build.

With Vite:

```javascript
import { FEAScriptModel, FEAScriptWorker } from "feascript";
import workerUrl from "feascript/worker?url";

const worker = new FEAScriptWorker({ workerUrl });
const results = await new FEAScriptModel(config).solveBatch(runs, { workerUrl });
```

With webpack 5:

```javascript
import { FEAScriptModel, FEAScriptWorker } from "feascript";

const workerUrl = new URL("feascript/worker", import.meta.url);
const worker = new FEAScriptWorker({ workerUrl });
```

The plotting functions load [vtk.js](https://kitware.github.io/vtk-js/) only when they are called, and webpack stops
the build when it cannot find it. If you do not use the vtk.js plots, add
`resolve: { alias: { "@kitware/vtk.js": false } }` to `webpack.config.js`; otherwise install `@kitware/vtk.js`.

The `"jacobi-gpu"` solver loads its own worker from the `src/` folder of the package, which a bundler does not copy.
To use it in a bundled app, load FEAScript from a CDN, such as `https://core.feascript.com/dist/feascript.esm.js`.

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
