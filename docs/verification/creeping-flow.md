---
sidebar_position: 4
---

# Creeping flow

<img className="physics-logo" src="/assets/physics/creeping-flow.svg" alt="" />

Verification of [`creepingFlow`](../models/creeping-flow) against a closed-form solution and against another finite
element library. The results are from FEAScript-core 0.4.0 for Couette flow and 0.5.0 for the cylinder, solved with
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

## Cylinder in a channel

A channel 2 m long and 0.4 m high, with a cylinder of radius 0.05 m at (0.6, 0.2) and $\mu = 1$ Pa·s. The velocity is
1 m/s at the inlet and zero on the walls and the cylinder, and the outlet is stress-free. At the inlet corners, where
the velocity jumps, the nodes take the zero velocity of the walls. The mesh, made with Gmsh, has 2331 P2-P1 triangles
with curved edges on the cylinder.

The quantity compared is the drag, the force of the fluid on the cylinder per unit depth. There is no closed-form
solution, so the reference comes from [scikit-fem](https://github.com/kinnala/scikit-fem) 10.0.2, on the same mesh and
extrapolated from this mesh and two finer ones (Richardson extrapolation).

| Reference                | Reference drag (N/m) | FEAScript (N/m) | Relative tolerance |
| ------------------------ | -------------------- | --------------- | ------------------ |
| scikit-fem, same mesh    | 31.8023516309        | 31.8023516309   | `1e-8`             |
| scikit-fem, extrapolated | 31.942               | 31.802          | `5e-3`             |

On the same mesh the two programs agree to all the digits given. The deviation of 0.44 % from the extrapolated value
is the error of the mesh; it falls slowly, with order about 1, because of the velocity jump at the inlet corners.

The test: [`creepingFlow2DCylinder`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/benchmark/creepingFlow2DCylinder).
