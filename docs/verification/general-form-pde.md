---
sidebar_position: 3
---

# General-form PDE

<img className="physics-logo" src="/assets/physics/general-form-pde.svg" alt="" />

Verification of [`generalFormPDE`](../models/general-form-pde) against closed-form solutions. All results are from
FEAScript-core 0.5.0.

## Advection–diffusion

With $A = 1$, $B = -\mathrm{Pe}$, $C = 0$ and $D = 0$ on $0 \le x \le 1$, the general-form PDE becomes the steady
advection–diffusion equation, where $\mathrm{Pe}$ is the Péclet number:

$$
\frac{d^2 u}{dx^2} - \mathrm{Pe} \, \frac{du}{dx} = 0, \qquad u(0) = 0, \quad u(1) = 1.
$$

![Advection-diffusion on a line of length 1, with u = 0 at the left end and u = 1 at the right end](/assets/verification/advection-diffusion-geometry.svg)

The exact solution is

$$
u(x) = \frac{1 - e^{\mathrm{Pe} \, x}}{1 - e^{\mathrm{Pe}}}.
$$

At $\mathrm{Pe} = 1$ diffusion and advection are of the same order. At $\mathrm{Pe} = 5$ advection dominates, and
the solution rises in a layer about $1 / \mathrm{Pe}$ wide next to $x = 1$.

Both ends have the `constantValue` condition. The Galerkin solution of this equation is not exact at the nodes, so the
table gives the largest deviation from the exact solution over all nodes, and the tolerance of each case fits its
elements and mesh. The linear systems are solved with `lusolve`.

| $\mathrm{Pe}$ | Elements  | Number of elements | Largest deviation | At $x$   | Tolerance |
| ------------- | --------- | ------------------ | ----------------- | -------- | --------- |
| 1             | Quadratic | 16                 | 6.1e-8            | 0.96875  | `1e-6`    |
| 5             | Quadratic | 32                 | 1.4e-6            | 0.984375 | `1e-5`    |
| 5             | Linear    | 64                 | 1.8e-4            | 0.8125   | `1e-3`    |

The deviation comes from the mesh and falls as the mesh is refined. At $\mathrm{Pe} = 5$ with quadratic elements, it
falls from 2.5e-4 on 8 elements to 1.4e-6 on 32, and the test requires it to fall.

The `frontal` solver assembles the equations with its own code, so the test also compares it with `lusolve`, at
$\mathrm{Pe} = 5$ on 32 linear elements. The largest difference is 2.2e-16 (tolerance `1e-12`).

Test:
[`advectionDiffusion1DGeneralForm`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/advectionDiffusion1DGeneralForm).

## Manufactured solution

All four coefficients vary with $x$ on $0 \le x \le 1$:

$$
\frac{d}{dx}\left( A \frac{du}{dx} \right) + B \frac{du}{dx} + C u = D, \qquad
A = 1 + x, \quad B = x, \quad C = -(1 + x^2).
$$

The source $D$ is chosen so that $u(x) = \sin(2x) + x^3$ is the exact solution, and both ends have the `constantValue`
condition with its values.

![General-form PDE on a line of length 1, with u = 0 at the left end and u = 1 + sin 2 at the right end](/assets/verification/general-form-manufactured-geometry.svg)

The table gives the largest deviation from the exact solution over all nodes, and the order of convergence between the
last two meshes. In 1D the nodal values of quadratic elements converge at fourth order, faster than the solution
between the nodes. The linear systems are solved with `lusolve`.

| Elements  | 8 elements | 16 elements | 32 elements | 64 elements | Order | Expected |
| --------- | ---------- | ----------- | ----------- | ----------- | ----- | -------- |
| Linear    | 7.0e-5     | 1.7e-5      | 4.3e-6      | 1.1e-6      | 2.00  | 2        |
| Quadratic | 4.0e-6     | 2.6e-7      | 1.6e-8      | 1.0e-9      | 3.99  | 4        |

The test requires every order to be within 0.2 of the expected one:
[`generalFormPDE1DManufactured`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/generalFormPDE1DManufactured).
