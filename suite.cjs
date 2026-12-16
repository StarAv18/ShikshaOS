const assert = require("node:assert/strict"),
  core = require("./dist/core.js");
const queries = [
  "subtract a negative",
  "plug in",
  "वर्ग",
  "turning point",
  "factorisation",
  "how fast",
  "change in velocity",
  "dropped from rest",
  "प्रक्षेप्य",
  "jhula",
];
for (const mode of [false, true]) {
  let score = queries.filter((q, i) => core.search(q, mode)[0] === i).length;
  console.log(mode ? "Hybrid" : "Keyword", score, "/10");
  if (mode) assert.equal(score, 10);
}
for (const q of ["weather", "who invented gravity", "xyz", ""])
  assert.deepEqual(core.search(q), []);
core.lessons.forEach((l, i) => {
  assert(l[6] < i);
  for (let n = 0; n < 40; n++) assert(Number.isFinite(core.quiz(i, n)[1]));
});
const simulate = require("./dist/physics.js");
const near = (x, y) => assert(Math.abs(x - y) < 1e-8);
near(simulate("flight", 10, 45, 10, 0).range, 10);
near(simulate("flight", 10, 45, 10, 0).peak, 2.5);
near(
  simulate("swing", 1, 5, 9.81, 0).duration,
  2 * simulate("swing", 0.25, 5, 9.81, 0).duration,
);
for (const v of [NaN, 0, 41])
  assert.throws(() => simulate("flight", v, 30, 10, 0));
assert.throws(() => simulate("swing", 1, 25, 10, 0));
const { cohort, tracker } = require("./dist/progress.js");
let buffer;
const disk = { load: () => buffer, save: (s) => (buffer = s) },
  db = tracker(disk);
assert.equal(db.summary(1).p, null);
db.record(1, true);
near(db.summary(1).p, 0.1 + (0.9 * 9) / 11);
db.record(2, false);
assert(db.summary(2).p < 0.5);
assert.equal(tracker(disk).summary().total, 2);
db.clear();
assert.equal(tracker(disk).summary().total, 0);
const blocked = tracker({});
blocked.record(0, true);
assert(!blocked.persistent());
assert.equal(blocked.summary().right, 1);
assert.throws(() => cohort("C"));
assert(cohort("B").every((x) => x.label.startsWith("B-")));
assert.notEqual(core.quiz(3, 0)[1], core.quiz(3, 1)[1]);
