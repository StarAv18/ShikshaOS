const { value, equation } = require("./dist/math.js"),
  assert = require("node:assert/strict");
let count = 0;
for (let a of [-3, -2, -1, 1, 2, 3])
  for (let h = -4; h <= 4; h++)
    for (let k = -3; k <= 3; k++) {
      assert.equal(value(a, h, k, h), k);
      for (let i = -3; i <= 3; i++) {
        let x = h + i;
        assert.equal(
          value(a, h, k, x),
          a * x * x - 2 * a * h * x + a * h * h + k,
        );
        count++;
      }
    }
assert.equal(equation(1, 2, -1), "y = (x − 2)² − 1");
assert.equal(equation(-1, -2, 0), "y = −(x + 2)²");
console.log(count, "evaluations passed plus vertex and equation checks");
