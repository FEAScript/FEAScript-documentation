---
sidebar_position: 4
---

# Creeping flow

<img className="physics-logo" src="/assets/physics/creeping-flow.svg" alt="" />

Verification of [`creepingFlow`](../models/creeping-flow) against closed-form solutions and against another finite
element library. The results are from FEAScript-core 0.4.0 for Couette flow and 0.5.0 for the other cases, solved with
`lusolve`.

## Couette flow

A 4 m × 2 m channel, $\mu = 1$: the bottom wall is fixed, the top wall moves with velocity 1, and both ends are
stress-free.

![Couette flow channel with a moving top wall, a fixed bottom wall and stress-free ends](/assets/verification/couette-geometry.svg)

The exact solution is

$$
u = \frac{y}{2}, \qquad v = 0, \qquad p = 0.
$$

The linear velocity profile lies in the Taylor-Hood element spaces, so the elements reproduce it exactly, and the
remaining deviations are round-off. The table gives the largest deviation from the exact solution over all nodes.

![Meshes of the Couette flow test: structured Q2-Q1, Gmsh Q2-Q1 and Gmsh P2-P1](/assets/verification/couette-meshes.svg)

| Elements        | Mesh                        | $\max \lvert u - y/2 \rvert$ | $\max \lvert v \rvert$ | $\max \lvert p \rvert$ |
| --------------- | --------------------------- | ---------------------------- | ---------------------- | ---------------------- |
| Q2-Q1 quads     | 4 × 2 structured            | 3.3e-16                      | 0                      | 0                      |
| Q2-Q1 quads     | Gmsh, 9-node quadrilaterals | 1.1e-15                      | 2.1e-15                | 1.9e-14                |
| P2-P1 triangles | Gmsh, 6-node triangles      | 1.7e-15                      | 1.0e-15                | 1.5e-14                |

The test requires every nodal value to match within `1e-10`:
[`creepingFlow2DCouette`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/creepingFlow2DCouette).

## Poiseuille flow

A channel of length $L = 3$ and height $H = 0.5$, $\mu = 2$, with a uniform velocity of 1 at the inlet, fixed walls and a
stress-free outlet.

![Poiseuille flow channel with a uniform inlet, fixed walls and a stress-free outlet](/assets/verification/poiseuille-geometry.svg)

Away from the inlet the exact solution is

$$
u = \frac{6 Q \, y (H - y)}{H^3}, \qquad v = 0, \qquad p = \frac{12 \mu Q (L - x)}{H^3},
$$

where $Q$ is the flow rate per unit depth, computed from the velocities prescribed at the inlet nodes. The disturbance of
the uniform inlet falls as $e^{-7.5 x / H}$, so the nodes from $x = 4H$ on are compared. The table gives the largest
deviation there, relative to the mean velocity and to the pressure at the inlet.

| Elements        | Mesh          | $u$     | $v$     | $p$     |
| --------------- | ------------- | ------- | ------- | ------- |
| Q2-Q1 quads     | 48 × 8        | 1.6e-13 | 1.8e-13 | 1.7e-14 |
| P2-P1 triangles | 384 triangles | 1.6e-13 | 2.5e-13 | 1.8e-14 |

The elements reproduce Poiseuille flow exactly; the deviations are what is left of the inlet disturbance. The test
requires every value to match within `1e-10`:
[`creepingFlow2DPoiseuille`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/creepingFlow2DPoiseuille).

## Varying viscosity

The unit square with $\mu = 1 + x$ and the exact velocity on the whole boundary.

![Unit square with the viscosity 1 + x and the exact velocity on every side](/assets/verification/varying-viscosity-geometry.svg)

The stagnation flow

$$
u = x, \qquad v = -y, \qquad p = 2x
$$

is an exact solution, in which the part of $\nabla \bar{u}^T$ in the viscous term gives half of the pressure gradient. The
elements reproduce it exactly. The table gives the largest deviation over all nodes.

| Elements        | Mesh         | $\max \lvert u - x \rvert$ | $\max \lvert v + y \rvert$ | $\max \lvert p - 2x \rvert$ |
| --------------- | ------------ | -------------------------- | -------------------------- | --------------------------- |
| Q2-Q1 quads     | 4 × 4        | 1.0e-15                    | 9.3e-16                    | 1.9e-13                     |
| P2-P1 triangles | 64 triangles | 1.6e-15                    | 8.9e-16                    | 8.0e-14                     |

The test requires every nodal value to match within `1e-10`:
[`creepingFlow2DVaryingViscosity`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/creepingFlow2DVaryingViscosity).

## Cylinder in a channel

A channel 2 m long and 0.4 m high, with a cylinder of radius 0.05 m at (0.6, 0.2) and $\mu = 1$ Pa·s. The velocity is
1 m/s at the inlet and zero on the walls and the cylinder, and the outlet is stress-free. At the inlet corners, where
the velocity jumps, the nodes take the zero velocity of the walls. The mesh, made with Gmsh, has 2331 P2-P1 triangles
with curved edges on the cylinder.

![Channel with a cylinder, a uniform inlet, no-slip walls and a stress-free outlet](/assets/verification/channel-cylinder-geometry.svg)

![Mesh of P2-P1 triangles around the cylinder](/assets/verification/channel-cylinder-mesh.svg)

The quantity compared is the drag, the force of the fluid on the cylinder per unit depth. There is no closed-form
solution, so the reference comes from [scikit-fem](https://github.com/kinnala/scikit-fem) 10.0.2, on the same mesh and
extrapolated from this mesh and two finer ones (Richardson extrapolation).

| Reference                | Reference drag (N/m) | FEAScript (N/m) | Relative tolerance |
| ------------------------ | -------------------- | --------------- | ------------------ |
| scikit-fem, same mesh    | 31.8023516309        | 31.8023516309   | `1e-8`             |
| scikit-fem, extrapolated | 31.942               | 31.802          | `5e-3`             |

On the same mesh the two programs agree to all the digits given. The deviation of 0.44 % from the extrapolated value
is the error of the mesh; it falls slowly, with order about 1, because of the velocity jump at the inlet corners.

With a viscosity of $1 + x$ Pa·s the drag on the same mesh is 50.8790987936 N/m in both programs.

The test: [`creepingFlow2DCylinder`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/benchmark/creepingFlow2DCylinder).
