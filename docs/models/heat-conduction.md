---
sidebar_position: 1
---

# Heat conduction

<img className="physics-logo" src="/assets/physics/heat-transfer.svg" alt="" />

`heatConduction` solves steady-state heat conduction in 1D and 2D, with spatially varying thermal
conductivity and heat source.

## Governing equation

$$
-\nabla \cdot \left( k \, \nabla T \right) = Q \quad \text{in} \quad D,
$$

where $T$ is the temperature, $k$ the thermal conductivity and $Q$ the volumetric heat source. In 1D the
equation reduces to $-\frac{d}{dx}\left(k \frac{dT}{dx}\right) = Q$.

The boundary $\partial D$ is split into parts with prescribed temperature (Dirichlet), convective heat exchange
(Robin), and zero heat flux (Neumann):

$$
\begin{aligned}
T &= T_b && \text{constant temperature}, \\
-k \, \frac{\partial T}{\partial n} &= h \, (T - T_\infty) && \text{convection}, \\
-k \, \frac{\partial T}{\partial n} &= 0 && \text{symmetry or insulation},
\end{aligned}
$$

where $h$ is the convective heat transfer coefficient, $T_\infty$ the temperature of the surrounding fluid and
$\partial / \partial n$ the derivative along the outward normal.

## Weak form

After integration by parts, the Galerkin residuals are

$$
R_i = \int_{D} k \, \nabla \phi^i \cdot \nabla T \, dS
- \int_{D} Q \, \phi^i \, dS
+ \int_{\partial D_{conv}} h \, (T - T_\infty) \, \phi^i \, dt,
\qquad i = 1, 2, \dots, N,
$$

where $\partial D_{conv}$ is the part of the boundary with convection. On the rest of the boundary, the boundary
integral vanishes (zero heat flux) or the residual is replaced by the Dirichlet condition. In 1D the boundary
integral reduces to the value $h \, (T - T_\infty) \, \phi^i$ at the boundary node.

The model is linear, so the system is solved once.

## Usage

```javascript
import { FEAScriptModel } from "feascript";

// 1. Create the model and select the physics
const model = new FEAScriptModel();
model.setModelConfig("heatConduction", {
  solver: { method: "lusolve" },
  coefficientFunctions: {
    thermalConductivity: 1, // k
    heatSource: 0, // Q
  },
});

// 2. Define the mesh
model.setGeometry({ rectangle: [4, 2] });
model.setMeshConfig({ elements: "quadrilaterals", elementOrder: "quadratic", divisions: [8, 4] });

// 3. Apply the boundary conditions
model.addBoundaryCondition("bottom", { type: "constantTemperature", temperature: 200 });
model.addBoundaryCondition("left", { type: "symmetry" });
model.addBoundaryCondition("top", { type: "convection", h: 1, ambientTemperature: 20 });
model.addBoundaryCondition("right", { type: "constantTemperature", temperature: 200 });

// 4. Solve
const { fields, mesh } = model.solve();
```

### Coefficient functions

| Property              | Symbol | Default | Type                             |
| --------------------- | ------ | ------- | -------------------------------- |
| `thermalConductivity` | $k$    | `1`     | `number` or function of position |
| `heatSource`          | $Q$    | `0`     | `number` or function of position |

Each coefficient can be a constant or a function of the physical coordinates: `(x) => ...` in 1D and
`(x, y) => ...` in 2D. Functions are evaluated at every integration point, so piecewise (for example
multi-material) and smooth variations are both supported. `coefficientFunctions` can be omitted entirely to use
the defaults. With [`setUnits`](../api/feascript-model.md#setunitsunits), the default conductivity is 1 in the unit set
for it.

The conductivity must be positive. A constant of zero or less throws a `FEAScriptError` with the code
`INVALID_INPUT` before the solve, and a function or formula that gives zero or less at some point throws it there,
naming the point. The heat source may be negative (a heat sink).

```javascript
model.setModelConfig("heatConduction", {
  coefficientFunctions: {
    // High-conductivity metal on the left half, low-conductivity ceramic on the right half
    thermalConductivity: (x, y) => (x < 2 ? 10 : 1),
    // Heat source in the upper strip only
    heatSource: (x, y) => (y > 1.5 ? 500 : 0),
  },
});
```

FEAScript does not enforce a unit system: use any consistent set of units, for example SI units (W/(m·K) for
$k$, W/m³ for $Q$, W/(m²·K) for $h$, and °C or K for temperatures).

### Boundary conditions

| Condition                                       | Parameters                                                                             | Kind                |
| ----------------------------------------------- | -------------------------------------------------------------------------------------- | ------------------- |
| `{ type: "constantTemperature", temperature }`  | `temperature`: $T_b$                                                                   | Dirichlet           |
| `{ type: "convection", h, ambientTemperature }` | `h`: heat transfer coefficient $h$; `ambientTemperature`: fluid temperature $T_\infty$ | Robin               |
| `{ type: "symmetry" }`                          | –                                                                                      | Neumann (zero flux) |

`h` and `ambientTemperature` are constants. `h` must be 0 or more; a negative `h` throws `INVALID_INPUT`. A
boundary without a condition is insulated (zero heat flux), exactly like `"symmetry"` or a convection with `h: 0`.

:::caution
Give at least one boundary a `"constantTemperature"` or `"convection"` condition. With zero heat flux on every
boundary, the temperature is determined only up to a constant, and with a heat source there is no steady
solution at all. Since 0.4.1 the solve throws a `FEAScriptError` with the code `SINGULAR_MATRIX` in this case
(0.4.0 returned meaningless values instead).
::: The type `"constantTemp"`, renamed `"constantTemperature"` in 0.3.0, was removed in
0.4.0.

### Solvers

All solver methods are supported: `"pcg"` (default, with the `"ic0"` preconditioner), `"lusolve"`, `"jacobi"`,
`"frontal"`, `"gmres"`, and `"jacobi-gpu"` with `solveAsync()`. Coefficient functions are supported by all of them. See [Solvers](../fundamentals/solvers.mdx).

## Results

`fields.temperature` holds the nodal temperatures, a `Float64Array` in the order of the mesh nodes, `mesh.nodes`
(see [Node numbering](../fundamentals/mesh.md#node-numbering)). `solutionVector` holds the same values. Plot them
with [`plotSolution`](../api/visualization.md) or post-process them directly:

```javascript
const { x, y } = mesh.nodes;
const maxTemperature = Math.max(...fields.temperature);
```

## Examples

- [Heat conduction in a 1D wall](https://feascript.com/tutorials/heat-conduction-1d-wall.html)
- [Heat conduction in a 2D fin](https://feascript.com/tutorials/heat-conduction-2d-fin.html) (structured mesh)
- [Heat conduction in a 2D fin with a Gmsh mesh](https://feascript.com/tutorials/heat-conduction-2d-fin-gmsh.html)
- [Heat conduction in a 2D rhomboid fin with a Gmsh mesh](https://feascript.com/tutorials/heat-conduction-2d-rhom-fin-gmsh.html)
- Node.js scripts in
  [`examples/heatConduction`](https://github.com/FEAScript/FEAScript-core/tree/main/examples/heatConduction),
  including spatially varying $k(x)$ and $k(x, y)$, $Q(x, y)$
