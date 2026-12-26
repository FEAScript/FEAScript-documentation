---
sidebar_position: 6
---

# Euler–Bernoulli beam

<img className="physics-logo" src="/assets/physics/structural-mechanics.svg" alt="" />

Verification of [`eulerBernoulliBeam`](../models/euler-bernoulli-beam) against closed-form solutions. The
results of the cantilever with a tip load and of the element stiffness matrix are from FEAScript-core 0.4.0, the others
from 0.5.0.

## Cantilever beam

A cantilever of length $L = 4$, $EI = 10^5$, with a tip load $P = -1000$, on a single element.

![Cantilever beam of length 4 on one element, clamped at node 1, with a tip load at node 2](/assets/verification/cantilever-geometry.svg)

The exact tip deflection and rotation are

$$
w(L) = \frac{P L^3}{3 EI}, \qquad \theta(L) = \frac{P L^2}{2 EI},
$$

which the cubic Hermite element reproduces.

| Quantity            | Exact                      | FEAScript | Relative error |
| ------------------- | -------------------------- | --------- | -------------- |
| Tip deflection w(L) | $-16/75 \approx -0.213333$ | −0.213333 | 3.2e-16        |
| Tip rotation θ(L)   | $-2/25 = -0.08$            | −0.08     | 5.4e-16        |
| Clamped end w(0)    | 0                          | 0         | –              |
| Clamped end θ(0)    | 0                          | 0         | –              |

Values are shown to six significant digits. The relative errors are computed from the full double precision results
and are 3 and 5 times the unit round-off of double precision, the number format of JavaScript,
$u = 2^{-53} \approx 1.1 \times 10^{-16}$: the element is exact, and only the arithmetic rounds. The clamped values
are exactly 0 because they are prescribed.

The test requires each value to match within `1e-9`.

## Uniform load

Two beams of length $L = 4$, $EI = 10^5$, under a uniform load $q = -250$, on four elements: one simply supported
(`pinned` at both ends) and one clamped at $x = 0$ and free at $x = L$. A positive $q$ acts in the direction of a
positive deflection $w$, so this load acts downwards.

![Two beams of length 4 on four elements under a uniform load: one pinned at nodes 1 and 5, and one clamped at node 1](/assets/verification/uniform-load-geometry.svg)

The exact deflection and rotation of the simply supported beam are

$$
w(x) = \frac{q x \left( L^3 - 2 L x^2 + x^3 \right)}{24 EI}, \qquad
\theta(x) = \frac{q \left( L^3 - 6 L x^2 + 4 x^3 \right)}{24 EI},
$$

and those of the cantilever are

$$
w(x) = \frac{q x^2 \left( 6 L^2 - 4 L x + x^2 \right)}{24 EI}, \qquad
\theta(x) = \frac{q x \left( 3 L^2 - 3 L x + x^2 \right)}{6 EI}.
$$

These deflections are polynomials of degree 4, so a cubic element cannot reproduce them between its nodes. The
nodal values are still exact, because the load vector is integrated exactly and $EI$ is constant.

Simply supported beam:

| $x$ | Exact $w$                    | FEAScript $w$ | Relative error | Exact $\theta$                 | FEAScript $\theta$ | Relative error |
| --- | ---------------------------- | ------------- | -------------- | ------------------------------ | ------------------ | -------------- |
| 0   | 0                            | 0             | –              | $-1/150 \approx -0.00666667$   | −0.00666667        | 0              |
| 1   | −0.0059375                   | −0.0059375    | 4.4e-16        | $-11/2400 \approx -0.00458333$ | −0.00458333        | 9.5e-16        |
| 2   | $-1/120 \approx -0.00833333$ | −0.00833333   | 8.3e-16        | 0                              | −2.0e-18           | –              |
| 3   | −0.0059375                   | −0.0059375    | 1.5e-15        | $11/2400 \approx 0.00458333$   | 0.00458333         | 7.6e-16        |
| 4   | 0                            | 0             | –              | $1/150 \approx 0.00666667$     | 0.00666667         | 2.6e-15        |

Cantilever:

| $x$ | Exact $w$                    | FEAScript $w$ | Relative error | Exact $\theta$                | FEAScript $\theta$ | Relative error |
| --- | ---------------------------- | ------------- | -------------- | ----------------------------- | ------------------ | -------------- |
| 0   | 0                            | 0             | –              | 0                             | 0                  | –              |
| 1   | −0.0084375                   | −0.0084375    | 1.0e-15        | $-37/2400 \approx -0.0154167$ | −0.0154167         | 1.0e-15        |
| 2   | $-17/600 \approx -0.0283333$ | −0.0283333    | 9.8e-16        | $-7/300 \approx -0.0233333$   | −0.0233333         | 5.9e-16        |
| 3   | −0.0534375                   | −0.0534375    | 6.5e-16        | −0.02625                      | −0.02625           | 5.3e-16        |
| 4   | −0.08                        | −0.08         | 5.2e-16        | $-2/75 \approx -0.0266667$    | −0.0266667         | 9.1e-16        |

Every nodal value is exact to round-off. The rotation at midspan of the simply supported beam is 0 by symmetry, and
the computed −2.0e-18 is round-off.

The test requires the deflection and the rotation at every node to match within `1e-9`.

## Two bending stiffnesses

A cantilever of length $L = 4$ with $EI_1 = 2 \times 10^5$ on its first half, $EI_2 = 5 \times 10^4$ on the second, and a
tip load $P = -1000$.

![Cantilever beam of length 4 with a larger bending stiffness on its first half and a tip load](/assets/verification/two-stiffnesses-geometry.svg)

With $a = 2$ the position where $EI$ changes, the exact tip deflection and rotation are

$$
w(L) = \frac{P}{3} \left( \frac{L^3 - (L - a)^3}{EI_1} + \frac{(L - a)^3}{EI_2} \right), \qquad
\theta(L) = \frac{P}{2} \left( \frac{L^2 - (L - a)^2}{EI_1} + \frac{(L - a)^2}{EI_2} \right).
$$

Every mesh has a node at $x = a$, so the elements reproduce the solution exactly. The exact values are
$w(L) = -11/75 \approx -0.146667$ and $\theta(L) = -0.07$.

| Elements | FEAScript $w(L)$ | Relative error | FEAScript $\theta(L)$ | Relative error |
| -------- | ---------------- | -------------- | --------------------- | -------------- |
| 2        | −0.146667        | 9.5e-16        | −0.07                 | 1.2e-15        |
| 4        | −0.146667        | 5.7e-16        | −0.07                 | 7.9e-16        |
| 8        | −0.146667        | 2.5e-15        | −0.07                 | 2.4e-15        |

The test requires each value to match within `1e-9`.

## Element stiffness matrix

The same test also compares the assembled stiffness matrix of a single element, entry by entry, with the textbook
Hermite beam matrix, whose entries scale with $EI / L$, $EI / L^2$ and $EI / L^3$. It does this for two combinations of $EI$ and $L$, so
that both scalings are checked.

| $EI$              | $L$ | Largest entry ($4EI/L$) | Largest difference | Relative to largest entry |
| ----------------- | --- | ----------------------- | ------------------ | ------------------------- |
| $2 \times 10^6$   | 5   | $1.6 \times 10^6$       | 2.3e-10            | 1.5e-16                   |
| $7.5 \times 10^4$ | 2.5 | $1.2 \times 10^5$       | 2.9e-11            | 2.4e-16                   |

The test requires every entry to match within `1e-6`:
[`eulerBernoulliBeam1DCantilever`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/eulerBernoulliBeam1DCantilever).

## Elastic foundation

A simply supported beam of length $L = 10$, $EI = 10^5$, on an elastic (Winkler) foundation of stiffness $k = 1000$ per
unit length, under the load $q(x) = q_0 \sin(\pi x / L)$ with $q_0 = -100$.

![Simply supported beam of length 10 on an elastic foundation under a sine load](/assets/verification/elastic-foundation-geometry.svg)

The exact deflection is

$$
w(x) = \frac{q_0 \sin(\pi x / L)}{EI \, (\pi / L)^4 + k}.
$$

The table gives the largest deviation at the nodes, relative to the exact deflection at midspan. With the foundation
the elements converge at fourth order. Without it, $k = 0$, the nodal deflections are exact, and the deviations are
round-off.

| $k$  | 4 elements | 8 elements | 16 elements |
| ---- | ---------- | ---------- | ----------- |
| 1000 | 2.6e-4     | 1.7e-5     | 1.0e-6      |
| 0    | 3.4e-15    | 3.4e-14    | 1.7e-13     |

With the foundation, the test requires the deviation to fall by a factor of at least 12 at each refinement, and to be
below `2e-6` on 16 elements. Without it, the tolerance is `1e-10`:
[`eulerBernoulliBeam1DElasticFoundation`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/eulerBernoulliBeam1DElasticFoundation).

## Spring support

A beam of length $L = 4$, $EI = 10^5$, pinned at $x = 0$ and supported by a spring of stiffness $k = 2000$ at $x = L$,
with a force $P = -1000$ at midspan.

![Beam of length 4 on a pin at the left end and a spring at the right end, with a force at midspan](/assets/verification/spring-support-geometry.svg)

The spring carries half of the force, so the exact deflections are

$$
w(L) = \frac{P}{2k}, \qquad w(L/2) = \frac{P}{4k} + \frac{P L^3}{48 EI}.
$$

The elements reproduce the solution on meshes with a node under the force.

| Quantity                      | Exact                       | FEAScript | Relative error, 2 elements | Relative error, 4 elements |
| ----------------------------- | --------------------------- | --------- | -------------------------- | -------------------------- |
| Midspan deflection w(L/2)     | $-83/600 \approx -0.138333$ | −0.138333 | 3.6e-15                    | 2.0e-14                    |
| Deflection at the spring w(L) | −0.25                       | −0.25     | 3.6e-15                    | 2.0e-14                    |

The test requires each value, and the force of the spring, to match within `1e-9`:
[`eulerBernoulliBeam1DSpringSupport`](https://github.com/FEAScript/FEAScript-core/tree/main/tests/verification/analytical/eulerBernoulliBeam1DSpringSupport).
