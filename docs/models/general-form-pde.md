---
sidebar_position: 2
---

# General-form PDE

<img className="physics-logo" src="/assets/physics/general-form-pde.svg" alt="" />

`generalFormPDE` solves a general second-order, one-dimensional PDE, defined by four coefficient functions.
It covers diffusion, advection–diffusion and reaction–diffusion problems, in linear or nonlinear form.

:::caution
The general-form PDE model currently supports **1D meshes only**.
:::

## Governing equation

### Linear form

$$
\frac{d}{dx}\left( A(x) \, \frac{du}{dx} \right) + B(x) \, \frac{du}{dx} + C(x) \, u = D(x),
\qquad 0 \le x \le L,
$$

where $A$ is the diffusion coefficient, $B$ the advection coefficient, $C$ the reaction coefficient and $D$ the
source term.

### Nonlinear form

With `nonlinear: true`, the source term may depend on the solution:

$$
\frac{d}{dx}\left( A(x) \, \frac{du}{dx} \right) + B(x) \, \frac{du}{dx} + C(x) \, u = D(x, u),
$$

and the system is solved with the Newton–Raphson method. The derivative $\partial D / \partial u$ must be given
as well, since it enters the Jacobian matrix.

### Boundary conditions

$$
\begin{aligned}
u &= u_b && \text{constant value}, \\
A \, \frac{du}{dx} &= 0 && \text{zero gradient}.
\end{aligned}
$$

## Weak form

After integration by parts of the diffusion term, the Galerkin residuals are

$$
R_i = \int_{D} \left( A \, \frac{d\phi^i}{dx} \frac{du}{dx}
- B \, \phi^i \frac{du}{dx}
- C \, \phi^i u
+ D \, \phi^i \right) dx,
\qquad i = 1, 2, \dots, N.
$$

The boundary term $\left[ A \, \frac{du}{dx} \, \phi^i \right]$ vanishes on zero-gradient boundaries, and the
residuals of the nodes with a constant value are replaced by the Dirichlet condition. In the nonlinear form the
Jacobian matrix is

$$
\mathcal{J}_{ij} = -\frac{\partial R_i}{\partial u_j}
= -\int_{D} \left( A \, \frac{d\phi^i}{dx} \frac{d\phi^j}{dx}
- B \, \phi^i \frac{d\phi^j}{dx}
- C \, \phi^i \phi^j
+ \frac{\partial D}{\partial u} \, \phi^i \phi^j \right) dx.
$$

## Usage

### Linear: advection–diffusion

The equation $\frac{d^2u}{dx^2} - 10 \frac{du}{dx} = 10 \, e^{-200 (x - 0.5)^2}$ on $0 \le x \le 1$:

```javascript
import { FEAScriptModel } from "feascript";

// 1. Create the model and select the physics
const model = new FEAScriptModel();
model.setModelConfig("generalFormPDE", {
  solver: { method: "lusolve" },
  coefficientFunctions: {
    A: (x) => 1, // Diffusion coefficient
    B: (x) => -10, // Advection coefficient
    C: (x) => 0, // Reaction coefficient
    D: (x) => 10 * Math.exp(-200 * Math.pow(x - 0.5, 2)), // Source term
  },
});

// 2. Define the mesh
model.setGeometry({ line: 1.0 });
model.setMeshConfig({ elementOrder: "quadratic", divisions: 20 });

// 3. Apply the boundary conditions
model.addBoundaryCondition("left", { type: "constantValue", value: 1 }); // x = 0
model.addBoundaryCondition("right", { type: "zeroGradient" }); // x = 1

// 4. Solve
const { fields, mesh } = model.solve();
```

### Nonlinear: reaction–diffusion

The equation $\frac{d^2u}{dx^2} - Da \, u^2 = 0$ on $0 \le x \le 10$, written as
$\frac{d^2u}{dx^2} = D(x, u)$ with $D = Da \, u^2$:

```javascript
const Da = 1;

model.setModelConfig("generalFormPDE", {
  solver: { method: "lusolve" },
  nonlinear: true, // Solve with the Newton-Raphson method
  coefficientFunctions: {
    A: (x) => 1,
    B: (x) => 0,
    C: (x) => 0,
    D: (x, u) => Da * u ** 2, // Nonlinear source term
    dDdu: (x, u) => 2 * Da * u, // ∂D/∂u, required for the Jacobian matrix
  },
});

model.setGeometry({ line: 10.0 });
model.setMeshConfig({ elementOrder: "linear", divisions: 20 });

model.addBoundaryCondition("left", { type: "constantValue", value: 1 });
model.addBoundaryCondition("right", { type: "zeroGradient" });

const { fields, mesh } = model.solve({ maxIterations: 100, tolerance: 1e-5 });
```

### Model options

| Option                 | Type      | Default | Description                                                                   |
| ---------------------- | --------- | ------- | ----------------------------------------------------------------------------- |
| `coefficientFunctions` | `object`  | –       | The coefficient functions below (required)                                    |
| `nonlinear`            | `boolean` | `false` | Solve the nonlinear form with the Newton–Raphson method                       |
| `maxIterations`        | `number`  | `100`   | Maximum Newton–Raphson iterations (nonlinear form)                            |
| `tolerance`            | `number`  | `1e-4`  | Newton–Raphson tolerance on $\lVert \Delta \bar{u} \rVert_2$ (nonlinear form) |

`maxIterations` and `tolerance` can also be passed to `solve()`, which takes precedence. When the norm of the
solution is below 1, the Newton–Raphson tolerance is relative to it (see
[Solvers](../fundamentals/solvers.mdx#newtonraphson-method)). In the linear form,
they apply to the `"jacobi"`, `"pcg"` and `"gmres"` solvers instead.

### Coefficient functions

| Property | Symbol                    | Signature                             | Required       |
| -------- | ------------------------- | ------------------------------------- | -------------- |
| `A`      | $A(x)$                    | `(x) => number`                       | Yes            |
| `B`      | $B(x)$                    | `(x) => number`                       | Yes            |
| `C`      | $C(x)$                    | `(x) => number`                       | Yes            |
| `D`      | $D(x)$ or $D(x, u)$       | `(x) => number` or `(x, u) => number` | Yes            |
| `dDdu`   | $\partial D / \partial u$ | `(x, u) => number`                    | Nonlinear form |

Each coefficient is a function, or a number for a constant (`A: 1` is the same as `A: (x) => 1`; numbers are
accepted since FEAScript 0.5.0). The functions are evaluated at every integration point; in the nonlinear form,
`u` is the value of the current Newton–Raphson iterate at that point.

### Boundary conditions

| Condition                          | Parameters     | Kind              |
| ---------------------------------- | -------------- | ----------------- |
| `{ type: "constantValue", value }` | `value`: $u_b$ | Dirichlet         |
| `{ type: "zeroGradient" }`         | –              | Neumann (natural) |

The boundaries of a line are `"left"` ($x = 0$) and `"right"` ($x = length$). A boundary without a condition
behaves as `"zeroGradient"`.

### Solvers

| Form      | Supported methods                                                                |
| --------- | -------------------------------------------------------------------------------- |
| Linear    | `"lusolve"`, `"jacobi"`, `"frontal"`, `"pcg"`, `"gmres"`                         |
| Nonlinear | `"lusolve"`, `"jacobi"`, `"frontal"`, `"pcg"`, `"gmres"` (inside Newton–Raphson) |

`"pcg"` needs a symmetric matrix, so it works only without advection ($B = 0$); with an advection term it throws
`UNSUPPORTED_SOLVER`. `"gmres"` solves the system with or without advection. Without a method, the linear form uses
`"pcg"` and falls back to `"lusolve"` when the system has advection; the nonlinear form uses `"lusolve"`.

## Results

`fields.u` holds the nodal values of $u$, a `Float64Array` in the order of the mesh nodes `mesh.nodes.x` (left to
right). `solutionVector` holds the same values.

## Examples

- [Advection–diffusion in 1D](https://feascript.com/tutorials/advection-diffusion-1d.html)
- Node.js scripts in
  [`examples/generalFormPDE`](https://github.com/FEAScript/FEAScript-core/tree/main/examples/generalFormPDE)
  (advection–diffusion and nonlinear reaction–diffusion)
