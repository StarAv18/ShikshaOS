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

const {
  quadraticAction,
  parseParabola,
  graphLink,
  graphFromHash,
} = require("./dist/math.js");
for (const a of [-3, -2, -1, 1, 2, 3])
  for (let h = -4; h <= 4; h++)
    for (let k = -3; k <= 3; k++) {
      const action = { action: "setQuadratic", a, h, k };
      const parsed = parseParabola(equation(a, h, k));
      assert.deepEqual(parsed, action);
      assert.deepEqual(
        graphFromHash(graphLink(parsed).slice("algebra.html".length)),
        action,
      );
    }
const action = { action: "setQuadratic", a: 1, h: 3, k: -1 };
assert.deepEqual(parseParabola("y = (x − ३)² − १"), action);
for (const bad of [
  null,
  [],
  { ...action, a: 0 },
  { ...action, h: 5 },
  { ...action, k: -4 },
  { ...action, a: "1" },
  { ...action, action: "other" },
  { ...action, code: "bad" },
  { ...action, k: 0.5 },
])
  assert.equal(quadraticAction(bad), null);
for (const input of [
  "y = x² + 4",
  "y=0x²",
  "y = x² + 1;",
  "y=(x-6)^2",
  "y=x^2+1.1",
  "y=x²<script>",
])
  assert.equal(parseParabola(input), null);
for (const hash of ["#plot/0/1/1", "#plot/1/1/1/script", "#plot/1/1/-4"])
  assert.equal(graphFromHash(hash), null);
console.log("378 graph round trips and invalid actions passed");
