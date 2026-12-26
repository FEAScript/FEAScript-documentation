---
sidebar_position: 4
---

# Creeping flow

<img className="physics-logo" src="/assets/physics/creeping-flow.svg" alt="" />

`creepingFlow` solves steady, incompressible creeping (Stokes) flow in 2D, for velocity and pressure,
with Taylor–Hood mixed elements.

## Governing equations

$$
\begin{aligned}
-\nabla \cdot \left( \mu \left( \nabla \bar{u} + \nabla \bar{u}^T \right) \right) + \nabla p &= 0 && \text{(momentum)}, \\
\nabla \cdot \bar{u} &= 0 && \text{(continuity)},
\end{aligned}
\qquad \text{in} \quad D,
$$

where $\bar{u} = (u, v)$ is the velocity, $p$ the pressure and $\mu$ the dynamic viscosity. Inertia and body
forces are neglected, which is valid when the Reynolds number is much smaller than one. For a constant viscosity the
viscous term simplifies to $-\mu \, \nabla^2 \bar{u}$, since $\nabla \cdot \bar{u} = 0$.

:::note
With velocity boundary conditions only, a constant viscosity does not change the velocity field: the pressure
scales linearly with $\mu$.
:::

## Taylor–Hood elements

Velocity and pressure are approximated with different basis functions: quadratic for the velocity components
and linear for the pressure. This pairing satisfies the inf–sup (LBB) stability condition, so no stabilization
is needed.

![Taylor–Hood Q2–Q1 and P2–P1 elements: velocity at every node, pressure at the corner nodes](/assets/fundamentals/taylor-hood-elements.svg)

| Element shape | Velocity                  | Pressure                      |
| ------------- | ------------------------- | ----------------------------- |
| Quadrilateral | Q2 (9 nodes, biquadratic) | Q1 (4 corner nodes, bilinear) |
| Triangle      | P2 (6 nodes, quadratic)   | P1 (3 corner nodes, linear)   |

The mesh must therefore be **2D with quadratic elements**: a structured mesh with `elementOrder: "quadratic"`,
or a quadratic Gmsh mesh with quadrilaterals or triangles.

## Weak form

For a constant viscosity, with $\phi^i$ the quadratic (velocity) and $\psi^k$ the linear (pressure) basis functions, the Galerkin residuals
are

$$
\begin{aligned}
R^u_i &= \int_{D} \left( \mu \, \nabla \phi^i \cdot \nabla u - p \, \frac{\partial \phi^i}{\partial x} \right) dS, \\
R^v_i &= \int_{D} \left( \mu \, \nabla \phi^i \cdot \nabla v - p \, \frac{\partial \phi^i}{\partial y} \right) dS, \\
R^p_k &= \int_{D} \psi^k \left( \frac{\partial u}{\partial x} + \frac{\partial v}{\partial y} \right) dS.
\end{aligned}
$$

Integration by parts leaves the boundary term
$\oint_{\partial D} \phi^i \left( \mu \, \partial \bar{u} / \partial n - p \, \bar{n} \right) dt$, which is zero on
stress-free boundaries. The model is linear, so the system is solved once.

When the viscosity varies over the mesh, the viscous terms become

$$
\int_{D} \mu \, \nabla \phi^i \cdot \left( \nabla u + \frac{\partial \bar{u}}{\partial x} \right) dS, \qquad
\int_{D} \mu \, \nabla \phi^i \cdot \left( \nabla v + \frac{\partial \bar{u}}{\partial y} \right) dS,
$$

and the boundary term is the traction,
$\oint_{\partial D} \phi^i \left( \mu \left( \nabla \bar{u} + \nabla \bar{u}^T \right) \cdot \bar{n} - p \, \bar{n} \right) dt$.

:::note
A stress-free boundary therefore means $\mu \, \partial \bar{u} / \partial n - p \, \bar{n} = 0$ for a constant viscosity and
zero traction for a varying one. The first lets a developed channel flow leave undisturbed; with the second the flow
spreads a little at the outlet. Place the outlet away from the region of interest.
:::

### Pressure level

If every boundary has a velocity condition, the pressure is defined only up to a constant. In that case
FEAScript sets $p = 0$ at the first pressure node (for a structured mesh, the bottom-left corner of the domain).
When a part of the boundary is open, `"stressFree"` or without a condition, it sets the pressure level and no node is
fixed.

With velocity conditions on every boundary, the net flow through the boundary must be zero. At a node shared by
two boundaries, a zero velocity (no slip) therefore takes precedence over a nonzero one, whatever the boundary
keys: the corners of a moving lid get the velocity of the fixed walls, so that no fluid is pushed through them.

## Usage

The lid-driven cavity: a $4 \times 2$ cavity whose top wall moves with unit velocity.

```javascript
import { FEAScriptModel } from "feascript";

// 1. Create the model and select the physics
const model = new FEAScriptModel();
model.setModelConfig("creepingFlow", {
  solver: { method: "lusolve" },
  coefficientFunctions: {
    viscosity: 1, // μ
  },
});

// 2. Define the mesh
model.setGeometry({ rectangle: [4, 2] });
model.setMeshConfig({
  elements: "quadrilaterals",
  elementOrder: "quadratic", // Required (Taylor–Hood elements)
  divisions: [12, 6],
});

// 3. Apply the boundary conditions
model.addBoundaryCondition("bottom", { type: "constantVelocity", u: 0, v: 0 }); // Wall
model.addBoundaryCondition("left", { type: "constantVelocity", u: 0, v: 0 }); // Wall
model.addBoundaryCondition("top", { type: "constantVelocity", u: 1, v: 0 }); // Moving lid
model.addBoundaryCondition("right", { type: "constantVelocity", u: 0, v: 0 }); // Wall

// 4. Solve
const result = model.solve();
```

### Coefficient functions

| Property    | Symbol | Default | Type                             |
| ----------- | ------ | ------- | -------------------------------- |
| `viscosity` | $\mu$  | `1`     | `number` or function of position |

The dynamic viscosity can be a positive constant or a function of the physical coordinates `(x, y) => ...`,
evaluated at every integration point, so regions of different viscosity are supported. `coefficientFunctions`
can be omitted entirely to use $\mu = 1$ (with [`setUnits`](../api/feascript-model.md#setunitsunits), 1 in the unit set
for the viscosity). A constant of zero or less throws a `FEAScriptError` with the code
`INVALID_INPUT` before the solve, and a function or formula that gives zero or less at some point throws it there,
naming the point.

```javascript
model.setModelConfig("creepingFlow", {
  coefficientFunctions: {
    // A ten times more viscous fluid in the right half of the cavity
    viscosity: (x, y) => (x < 2 ? 1 : 10),
  },
});
```

### Boundary conditions

| Condition                            | Parameters                               | Kind              |
| ------------------------------------ | ---------------------------------------- | ----------------- |
| `{ type: "constantVelocity", u, v }` | `u`, `v`: velocity components $u_b, v_b$ | Dirichlet         |
| `{ type: "stressFree" }`             | –                                        | Neumann (natural) |

Use `{ type: "constantVelocity", u: 0, v: 0 }` for no-slip walls, a non-zero velocity for moving walls and inflows, and
`{ type: "stressFree" }` for outflows. A boundary without a condition behaves as `"stressFree"`.

### Solvers

Only `"lusolve"` is supported. The pressure rows of the system have zero diagonal entries, which the Jacobi method
cannot handle, and the frontal solver is not implemented for this model.

## Results

`result.fields` holds the solution as named fields, each a `Float64Array` with one value per mesh node, in the
order of the mesh nodes `result.mesh.nodes`:

| Field               | Description                         |
| ------------------- | ----------------------------------- |
| `velocityMagnitude` | Velocity magnitude $\sqrt{u^2+v^2}$ |
| `u`                 | Velocity component $u$ (along $x$)  |
| `v`                 | Velocity component $v$ (along $y$)  |
| `p`                 | Pressure $p$                        |

The plotting functions draw `velocityMagnitude` by default; select another field with the `field` option (see
[Visualization](../api/visualization.md)):

```javascript
plotSolution(model, result, "contour", "velocityMagnitudeCanvas");
plotSolution(model, result, "contour", "uVelocityCanvas", { field: "u" });
plotSolution(model, result, "contour", "vVelocityCanvas", { field: "v" });
```

The fields can also be post-processed directly, for example `Math.max(...result.fields.velocityMagnitude)`.

The pressure is solved at the corner nodes of the elements (Q1/P1) and interpolated linearly to the mid-side
(and, on quadrilaterals, center) nodes, so that `p` has a value at every mesh node. `result.fieldInfo.p` says so
in its description.

`result.solutionVector` holds the raw unknowns of the mixed formulation, in three consecutive blocks:

$$
[\, u_1, \dots, u_{N}, \; v_1, \dots, v_{N}, \; p_1, \dots, p_{N_p} \,],
$$

where $N$ is the number of mesh nodes and $N_p$ the number of pressure (corner) nodes. Use `result.fields`
rather than slicing this vector.

## Examples

- [Lid-driven cavity creeping flow in 2D](https://feascript.com/tutorials/lid-driven-cavity-2d-creeping-flow.html)
- [Lid-driven cavity creeping flow in 2D with a web worker](https://feascript.com/tutorials/lid-driven-cavity-2d-creeping-flow-worker.html)
- Node.js script in
  [`examples/creepingFlow`](https://github.com/FEAScript/FEAScript-core/tree/main/examples/creepingFlow)
