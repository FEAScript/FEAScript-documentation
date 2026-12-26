---
sidebar_position: 1
---

# Verification overview

<img className="topic-logo" src="/assets/topics/verification.svg" alt="" />

Verification checks that FEAScript solves its equations correctly: that the computed solution matches a known
answer for the same problem. Each case on these pages is an automated test in
[FEAScript-core](https://github.com/FEAScript/FEAScript-core/tree/main/tests), runs on every pull request, and
is linked from its section so you can read the exact setup and rerun it.

The two tables below list every case that is an automated test, and every comparison with other software.

:::info Checked against

The results on these pages were produced with **FEAScript-core 0.4.0**, except the cases added with **0.5.0**; each page
says which. The docs of earlier releases are in the version dropdown.

:::

## Kinds of reference

| Kind       | Reference                                                                                                | Folder                          |
| ---------- | -------------------------------------------------------------------------------------------------------- | ------------------------------- |
| Analytical | A closed-form solution of the same problem, often reproduced exactly by the elements                     | `tests/verification/analytical` |
| Benchmark  | Published values of a standard problem (NAFEMS, Code_Aster validation manual), or values from scikit-fem | `tests/verification/benchmark`  |

FEAScript-core also has regression tests (`tests/regression`). They compare against values that FEAScript itself
produced, so they guard against unintended changes, but they are not verification and are not listed here.

## Automated tests

| Model                | Case                                                                                   | Reference            | Elements                                     | Result                                                                         |
| -------------------- | -------------------------------------------------------------------------------------- | -------------------- | -------------------------------------------- | ------------------------------------------------------------------------------ |
| Heat conduction      | [NAFEMS T4](heat-conduction#nafems-t4)                                                 | NAFEMS, 18.3 °C      | Linear, quadratic quads; quadratic triangles | 18.26 °C on 12 × 20 quadratic quads, 18.27 °C on triangles                     |
| Heat conduction      | [Code_Aster TPLP302](heat-conduction#code_aster-tplp302)                               | Fourier series       | Linear, quadratic quads                      | Largest error 1.6e-4 °C on a 16 × 160 quadratic mesh                           |
| Heat conduction      | [Code_Aster TPLP01](heat-conduction#code_aster-tplp01)                                 | SFM/AFNOR VPCS guide | Quadratic triangles, quads                   | Within 0.24 % at 12 of 13 points                                               |
| Heat conduction      | [Heat source in an L-shaped domain](heat-conduction#heat-source-in-an-l-shaped-domain) | scikit-fem           | Quadratic triangles, quads                   | Within 0.033 %                                                                 |
| Heat conduction      | [Spatially varying coefficients](heat-conduction#spatially-varying-coefficients)       | Closed form          | Linear, quadratic                            | Exact to round-off                                                             |
| Heat conduction      | [Manufactured solution](heat-conduction#manufactured-solution)                         | Closed form          | Linear, quadratic quads, triangles           | Orders 1.99 to 2.00 (linear) and 2.99 to 3.00 (quadratic)                      |
| General-form PDE     | [Advection–diffusion](general-form-pde#advectiondiffusion)                             | Closed form          | Linear, quadratic                            | Largest error 6.1e-8 (Pe = 1) and 1.4e-6 (Pe = 5) with quadratic elements      |
| General-form PDE     | [Manufactured solution](general-form-pde#manufactured-solution)                        | Closed form          | Linear, quadratic                            | Orders 2.00 (linear) and 3.99 (quadratic) at the nodes                         |
| Creeping flow        | [Couette flow](creeping-flow#couette-flow)                                             | Closed form          | Q2-Q1 quads, P2-P1 triangles                 | Exact to round-off                                                             |
| Creeping flow        | [Poiseuille flow](creeping-flow#poiseuille-flow)                                       | Closed form          | Q2-Q1 quads, P2-P1 triangles                 | Within 1e-12 away from the inlet                                               |
| Creeping flow        | [Varying viscosity](creeping-flow#varying-viscosity)                                   | Closed form          | Q2-Q1 quads, P2-P1 triangles                 | Exact to round-off                                                             |
| Creeping flow        | [Cylinder in a channel](creeping-flow#cylinder-in-a-channel)                           | scikit-fem           | P2-P1 triangles                              | Drag equal to 12 digits on the same mesh, within 0.44 % of the converged value |
| Front propagation    | [Planar front, 1D and 2D](front-propagation#planar-front)                              | Distance function    | Linear, quadratic                            | 1.0e-2 to 7.1e-2 in a boundary layer, 2.4e-10 to 2.1e-6 inside                 |
| Euler–Bernoulli beam | [Cantilever](euler-bernoulli-beam#cantilever-beam)                                     | Closed form          | Cubic Hermite                                | Exact to round-off                                                             |
| Euler–Bernoulli beam | [Uniform load](euler-bernoulli-beam#uniform-load), simply supported and cantilever     | Closed form          | Cubic Hermite                                | Exact to round-off at the nodes                                                |
| Euler–Bernoulli beam | [Two bending stiffnesses](euler-bernoulli-beam#two-bending-stiffnesses)                | Closed form          | Cubic Hermite                                | Exact to round-off                                                             |
| Euler–Bernoulli beam | [Element stiffness matrix](euler-bernoulli-beam#element-stiffness-matrix)              | Textbook matrix      | Cubic Hermite                                | Exact to round-off                                                             |
| Euler–Bernoulli beam | [Elastic foundation](euler-bernoulli-beam#elastic-foundation)                          | Closed form          | Cubic Hermite                                | Error of 1.0e-6 on 16 elements                                                 |
| Euler–Bernoulli beam | [Spring support](euler-bernoulli-beam#spring-support)                                  | Closed form          | Cubic Hermite                                | Exact to round-off                                                             |

## Comparisons with other software

Two examples are also solved with two other open-source finite element programs, on the same meshes, and the results are
compared node by node: [Elmer](https://www.elmerfem.org/), the finite element software of CSC – IT Center for Science, and
[scikit-fem](https://github.com/kinnala/scikit-fem), a finite element library for Python. These comparisons are not part of
the test suite, because they need the other programs. They are run with
[FEAScript-benchmark](https://github.com/FEAScript/FEAScript-benchmark), which also times the programs (see
[Solvers](../fundamentals/solvers#performance)).

| Model           | Case                                                                                            | Compared with | Elements                                               | Largest difference                                       |
| --------------- | ----------------------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------ | -------------------------------------------------------- |
| Heat conduction | [Fin in 2D](../examples/heat-conduction#comparison-with-elmer)                                  | Elmer         | Linear, quadratic quads, up to 51,681 nodes            | 2.0e-10 °C                                               |
| Heat conduction | [Fin in 2D](../examples/heat-conduction#comparison-with-scikit-fem)                             | scikit-fem    | Linear, quadratic quads, up to 51,681 nodes            | 1.9e-10 °C                                               |
| Heat conduction | [Fin in 2D, unstructured meshes](../examples/heat-conduction#comparison-on-unstructured-meshes) | Elmer         | Linear, quadratic triangles, quads, up to 89,209 nodes | 2.8e-11 °C                                               |
| Heat conduction | [Fin in 2D, unstructured meshes](../examples/heat-conduction#comparison-on-unstructured-meshes) | scikit-fem    | Linear, quadratic triangles, quads, up to 89,209 nodes | 1.1e-10 °C                                               |
| Creeping flow   | [Lid-driven cavity](../examples/creeping-flow#comparison-with-elmer)                            | Elmer         | Q2-Q1 quads, 8 × 8 to 64 × 64                          | 4.9e-5 in velocity away from the lid corners, on 64 × 64 |
| Creeping flow   | [Lid-driven cavity](../examples/creeping-flow#comparison-with-scikit-fem)                       | scikit-fem    | Q2-Q1 quads, 8 × 8 to 64 × 64                          | 4.0e-13 in velocity, 1.1e-10 in pressure                 |

The fin also has an exact solution, given on its page. In the cavity, Elmer applies the lid velocity next to the corners
in another way than FEAScript and scikit-fem, so its results approach those of FEAScript as the mesh is refined, instead
of matching them to round-off.

## How results are reported

- Computed values are given to the decimals of the reference they are compared with, for example 3 decimals for the
  Code_Aster benchmarks. Otherwise they are given to 6 significant digits, without trailing zeros; where the result
  is exact to round-off, the error column shows it.
- Exact values are written exactly, for example $-16/75$, $-0.08$ or 0, never padded with zeros such as
  −0.0800.
- Errors, deviations and differences are given in scientific notation with 2 significant digits, for example
  1.6e-4. An exact zero is written as 0. Relative errors are not given for quantities whose exact value is 0.
- Tolerances are written as in the test code, for example `5e-2`.
- Convergence orders are given to 2 decimals.

FEAScript computes in double precision, the number format of JavaScript, which carries about 16 significant
digits. Differences of order 1e-15 relative to the values compared are round-off: the result is exact for
that format.

## Running the tests

Every case runs with the rest of the test suite:

```bash
git clone https://github.com/FEAScript/FEAScript-core.git
cd FEAScript-core
npm install
npm test
```

Each test can also be run on its own, for example
`node tests/verification/benchmark/heatConduction2DNafemsT4/benchmark.test.js`. Each test folder has a README
with the problem setup, the expected values and the tolerances.
