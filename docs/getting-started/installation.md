---
sidebar_position: 1
---

# Installation

<img className="topic-logo" src="/assets/topics/installation.svg" alt="" />

## In the browser

Import the ES module build from the jsDelivr CDN or from the hosted build:

```html
<script type="module">
  import { FEAScriptModel } from "https://cdn.jsdelivr.net/gh/FEAScript/FEAScript-core/dist/feascript.esm.js";
</script>
```

```html
<script type="module">
  import { FEAScriptModel } from "https://core.feascript.com/dist/feascript.esm.js";
</script>
```

:::note
Both URLs above always serve the latest FEAScript release. Your page changes to each new version when it is
published, and a new version can include breaking changes. To keep your page on one version, add a version tag
to the jsDelivr URL:

```html
<script type="module">
  import { FEAScriptModel } from "https://cdn.jsdelivr.net/gh/FEAScript/FEAScript-core@0.4.2/dist/feascript.esm.js";
</script>
```

:::

You can also download a release from [GitHub Releases](https://github.com/FEAScript/FEAScript-core/releases) and import it locally.

### With a script tag

Pages that do not use ES modules can load the UMD build with a classic `<script>` tag. It defines a global
`FEAScript` object that holds every export:

```html
<script src="https://core.feascript.com/dist/feascript.umd.js"></script>
<script>
  const { FEAScriptModel, plotSolution } = FEAScript;
</script>
```

`FEAScriptWorker` also works with this build. It loads `feascript-worker.esm.js` from the same folder as
`feascript.umd.js`. If you host the library yourself, keep all the files of `dist/` in one folder.

### Lite build

Added in FEAScript 0.4.2.

The lite build is a smaller file for pages that embed one model, such as course pages, interactive explainers,
games and offline tools. It has the same API as the full build. It does not include math.js, the WebGPU solver,
the web worker or the vtk.js plots.

| Property   | Full build         | Lite build                                                                     |
| ---------- | ------------------ | ------------------------------------------------------------------------------ |
| Size       | About 410 KB       | About 195 KB (61 KB gzipped)                                                   |
| Models     | All                | `heatConduction`, `generalFormPDE`, `frontPropagation`                         |
| Solvers    | All                | `"frontal"` (the default in the lite build), `"jacobi"`, `"pcg"` and `"gmres"` |
| Plots      | Plotly and vtk.js  | Plotly                                                                         |
| Web worker | `FEAScriptWorker`  | Not included                                                                   |
| Batch runs | On several threads | `solveBatch` solves the runs one after another in the calling thread           |

The lite build includes the models that run on the frontal solver. Creeping flow and the Euler–Bernoulli beam
need `"lusolve"`, so the lite build does not include them. A model, solver or function that is not in the lite
build throws a `FEAScriptError` with the code `UNSUPPORTED_SOLVER`, and the message tells you to use the full
build.

The lite build makes no network requests and starts no workers, so it runs on pages with a strict Content
Security Policy. Its files contain no `http://` or `https://` links, for sites that check files for links.

Load it with a script tag (global `FEAScript`):

```html
<script src="https://cdn.jsdelivr.net/npm/feascript@0.4.2/dist/feascript-lite.umd.min.js"></script>
<script>
  const { FEAScriptModel } = FEAScript;
</script>
```

Or import it as an ES module from npm:

```javascript
import { FEAScriptModel } from "feascript/lite";
```

Both files, `feascript-lite.umd.min.js` and `feascript-lite.esm.min.js`, are in the `dist/` folder of each
release. To build them from the source, run `npm run build:lite` in FEAScript-core.

## With Node.js

```bash
npm install feascript
```

```javascript
import { FEAScriptModel } from "feascript";
```

FEAScript is built as an ES module. In a new project, set `"type": "module"` in your `package.json`.

### TypeScript and editors

The npm package includes TypeScript declarations. TypeScript projects are type-checked against the FEAScript
API. Editors such as VS Code show the options of each method and complete them as you type, also in JavaScript.
The editor marks a misspelled model name, solver method or boundary condition parameter before the code runs:

```typescript
import { FEAScriptModel } from "feascript";
import type { SolveResult } from "feascript";

const model = new FEAScriptModel();
model.setModelConfig("heatConduction", { solver: { method: "frontal" } });
model.setGeometry({ rectangle: [4, 2] });
model.setMeshConfig({ divisions: [8, 4] });
model.addBoundaryCondition("bottom", { type: "constantTemperature", temperature: 200 });
model.addBoundaryCondition("top", { type: "convection", h: 1, ambientTemperature: 20 });
const result: SolveResult = model.solve();
console.log(result.info.solveTime);
```

The types of the inputs and the results (`Geometry`, `MeshConfig`, `BoundaryCondition`, `SolveResult`,
`RunReport` and the others) can be imported with `import type`.

## Optional dependencies

FEAScript itself needs no extra setup to solve a model. The plotting functions use two optional libraries:

| Library                                     | Used by                                                      | Browser                                                      | npm                           |
| ------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------ | ----------------------------- |
| [Plotly](https://plotly.com/javascript/)    | `plotSolution`, `plotInterpolatedSolution`                   | Load `plotly.min.js` with a `<script>` tag (global `Plotly`) | `npm install plotly.js`       |
| [vtk.js](https://kitware.github.io/vtk-js/) | `plotSolutionVtk`, `plotInterpolatedSolutionVtk`, VTK export | Map `@kitware/vtk.js/` with an import map                    | `npm install @kitware/vtk.js` |

See [Visualization](../api/visualization.md) for the details.

## Environments

| Feature                                             | Browser             | Node.js                                   |
| --------------------------------------------------- | ------------------- | ----------------------------------------- |
| Models, meshes, `solve()`                           | ✓                   | ✓                                         |
| `generateTriangleMesh`, `generateQuadrilateralMesh` | ✓                   | ✓                                         |
| `importGmshMesh`                                    | ✓                   | ✓ (pass an object with a `text()` method) |
| Plotting with Plotly or vtk.js                      | ✓                   |                                           |
| `FEAScriptWorker`                                   | ✓                   |                                           |
| `solveBatch` on several threads (0.5.0 and later)   | ✓ (web workers)     | ✓ (worker threads)                        |
| `"jacobi-gpu"` with `solveAsync()`                  | ✓ (WebGPU required) |                                           |
