---
sidebar_position: 6
---

# Utilities

<img className="topic-logo" src="/assets/topics/utilities.svg" alt="" />

## `logSystem`

```javascript
import { logSystem } from "feascript";

logSystem("debug");
```

Sets how much FEAScript prints to the console.

| Level     | Output                                                                                                                |
| --------- | --------------------------------------------------------------------------------------------------------------------- |
| `"none"`  | Errors and warnings only                                                                                              |
| `"basic"` | Default. Adds progress messages (`[INFO]`), including the error norm of every Newton–Raphson iteration                |
| `"debug"` | Adds detailed messages (`[DEBUG]`), such as the nodes of every boundary condition and the number of Jacobi iterations |

Errors (`[ERROR]`) and warnings (`[WARN]`) are always printed. Any other value falls back to `"basic"` with a
warning. The time of the whole solve is in the last progress message, "Solving process completed in ... ms", at
`"basic"`; the times of the linear solve and of a plot are printed at `"debug"`. In every case, the time is also
in `info.solveTime` of the result (see [`solve`](./feascript-model.md#solveoptions)).

## `compileFormula`

```javascript
import { compileFormula } from "feascript";

const conductivity = compileFormula("if(x < 2, 10, 1)", ["x", "y"], "thermal conductivity");
conductivity(1, 0); // 10
conductivity(3, 0); // 1
```

Reads a formula as text and returns a JavaScript function of its variables. This is the function that
[`setConfig`](./feascript-model.md#formulas) uses to read coefficients and mesh sizes given as formulas. Use it
to check a formula before you save it, or to evaluate it in your own code the same way that FEAScript does.

| Parameter   | Type       | Description                                                                                                  |
| ----------- | ---------- | ------------------------------------------------------------------------------------------------------------ |
| `text`      | `string`   | The formula, for example `"1 + 0.1 * x"`                                                                     |
| `variables` | `string[]` | The names of the variables, in the order of the arguments of the returned function, for example `["x", "y"]` |
| `label`     | `string`   | Optional. What the formula is for, used in the error message (default `"formula"`)                           |

The returned function takes one number for each variable, in the order of `variables`, and returns a number. A
formula does not have to use all its variables.

FEAScript reads the formula with its own recursive descent parser and builds the function from the parsed
formula. It does not generate JavaScript code from the text and it does not use `eval` or `new Function`. For
this reason, a formula cannot run other code, and `compileFormula` works on a page whose
[Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP) forbids `eval`. For recursive
descent parsing, see A. V. Aho, M. S. Lam, R. Sethi and J. D. Ullman, _Compilers: Principles, Techniques, and
Tools_, 2nd ed., Addison-Wesley, 2006, Section 4.4. The formula fields of FEAScript Studio use the same syntax.

### Formula syntax

| Element          | Syntax                                                                                                                      |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Numbers          | `2`, `0.5`, `.5`, `3.`, `1e-3`, `2.5E2`                                                                                     |
| Variables        | The names in `variables`, for example `x`, `y` or `u`                                                                       |
| Constants        | `pi`, `e`                                                                                                                   |
| Arithmetic       | `+`, `-`, `*`, `/`, `^` (power), and a sign: `-x`, `+x`                                                                     |
| Parentheses      | `(x + y) * 2`                                                                                                               |
| Comparisons      | `<`, `>`, `<=`, `>=`; the value is `1` when true and `0` when false                                                         |
| Condition        | `if(condition, a, b)`: `a` when `condition` is not `0`, else `b`                                                            |
| Functions of one | `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `exp`, `log` (natural), `sqrt`, `abs`, `floor`, `ceil` |
| Functions of two | `pow(a, b)`, `min(a, b)`, `max(a, b)`                                                                                       |

The operators bind in this order, from the strongest:

1. `^`, from right to left: `2^3^2` is `2^9` = `512`.
2. The sign: `-2^2` is `-(2^2)` = `-4`, and `2^-1` is `0.5`.
3. `*` and `/`, from left to right: `8 / 4 / 2` is `1`.
4. `+` and `-`, from left to right.
5. One comparison. A chain such as `1 < x < 2` is not valid.

There is no `and` or `or`. Multiply comparisons for "and", for example `if((x > 1) * (x < 2), 10, 1)`. The
functions are those of the JavaScript `Math` object, and the values are 64-bit floats, as in JavaScript.

A formula that is not valid, for example with an unknown name or a missing parenthesis, throws a
`FEAScriptError` with the code `INVALID_INPUT`. The message gives the label, the formula and the position of
the mistake, counted from 1:

```text
The thermal conductivity "1 + z" is not valid: "z" is not a variable, function or constant of this formula (its variables are x, y) at position 5.
```

## `version`

```javascript
import { version } from "feascript";

console.log("FEAScript version:", version); // "0.4.2"
```

A string constant with the version of the library, as in its npm package (`"0.4.2"`; a release candidate reads
`"0.4.0-rc.1"`).

`printVersion`, the name used up to FEAScript 0.3, is still exported but deprecated; use `version`. It will be
removed in a future version.

## `parseUnit`

```javascript
import { parseUnit, quantityUnits } from "feascript";

const { factor, offset } = parseUnit("mm", { quantity: "length" });
const lengthInMeters = factor * 50 + offset; // 0.05

parseUnit("degC", { quantity: "temperature" }); // { factor: 1, offset: 273.15, dimension: [0, 0, 0, 1, 0] }
parseUnit("mm", { quantity: "temperature" }); // throws INVALID_INPUT: the dimension is wrong
quantityUnits.thermalConductivity; // "W/(m*K)"
```

Reads a unit as text and returns how to convert a value in that unit to SI. This is the parser that
[`setUnits`](./feascript-model.md#setunitsunits) uses. Use it to check a unit that a user types, for example in a
form field, before you set it, or to convert one value the same way that FEAScript does. Added in FEAScript 0.5.0.

| Parameter          | Type     | Description                                                                                                                                 |
| ------------------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `text`             | `string` | The unit, in the [unit syntax](./feascript-model.md#unit-syntax), for example `"mm"`, `"kN*m"` or `"W/(m*K)"`                               |
| `options.quantity` | `string` | Optional. The quantity of the unit, one of the keys of `quantityUnits`, for example `"temperature"`. A unit of another dimension is refused |

It returns an object:

| Property    | Type       | Description                                                                                               |
| ----------- | ---------- | --------------------------------------------------------------------------------------------------------- |
| `factor`    | `number`   | The value in SI is `factor * value + offset`                                                              |
| `offset`    | `number`   | `0`, except for a Celsius or Fahrenheit temperature alone (273.15 for °C)                                 |
| `dimension` | `number[]` | The powers of length, mass, time, temperature and plane angle, for example `[1, 0, 0, 0, 0]` for a length |

A unit that is not valid, an unknown quantity, or a unit with another dimension than the quantity throws a
`FEAScriptError` with the code `INVALID_INPUT`. The messages are the messages of `setUnits`, for example:

```text
The unit of temperature "mm" has the wrong dimension: it is m, expected K (K).
```

`quantityUnits` gives the SI unit of each quantity that `setUnits` takes, for example `quantityUnits.length` is
`"m"`. It cannot be changed. `parseUnit` and `quantityUnits` are also in the lite build.
