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
const coach = require("./dist/coach.js");
assert.equal(coach.calculate("pendulum 2 s × 4").steps.at(-1), "4 s");
assert.equal(coach.calculate("60 m in 5 s").steps.at(-1), "12 m/s");
assert.equal(coach.calculate("square of -3").steps.at(-1), "9");
assert.match(coach.calculate("x² + 5x + 6 = 0").steps.at(-1), /-2, -3/);
assert.match(coach.calculate("x² + 1x + 6 = 0").steps.at(-1), /No real/);
for (const q of [
  "2+2",
  "speed 60 km in 1 s",
  "<img>",
  "-3²",
  "pendulum 2 s × 4 high gravity",
])
  assert.equal(coach.calculate(q), null);
for (let i = 0; i < 10; i++)
  for (let n = 0; n < 40; n++)
    for (let k = 0; k < 3; k++) {
      const english = core.quiz(i, n),
        result = coach.languageQuiz(i, n, k, english);
      assert.equal(result[1], english[1]);
      assert(result[0] && result[2] && coach.practiceSteps(i, n));
    }
const { measures, experiments, diagram } = require("./dist/experiments");
assert.deepEqual(measures(0, [6, 3, 2]), [2, 4]);
assert.deepEqual(measures(1, [6, 12]), [0.5, 3]);
assert.deepEqual(measures(2, [0, 100]), [0, 100, 0]);
assert.deepEqual(measures(2, [100, 100]), [100, 0, 100]);
assert.deepEqual(measures(3, [4, 3, 1]), [3, 1]);
assert.equal(measures(4, [60, 1.5, 1])[0], null);
near(measures(4, [30, 1, 1])[0], 30);
experiments.forEach(([, , params], i) => {
  for (const k of [1, 2, 3]) {
    const values = params.map((p) => p[k]);
    assert(
      !/undefined|NaN|Infinity/.test(
        diagram(i, values, measures(i, values), 0.7),
      ),
    );
  }
  assert.throws(() =>
    measures(
      i,
      params.map(() => -1),
    ),
  );
});

// Legacy exports, failed restores and exactly one pending entry per missed item.
{
  let persisted = JSON.stringify([
    [3, false, 1],
    [0, false, 2],
    [3, false, 3],
  ]);
  const store = { load: () => persisted, save: (v) => (persisted = v) };
  const d = tracker(store);
  assert.deepEqual(d.missed(), [
    { i: 0, n: 0 },
    { i: 3, n: 0 },
    { i: 3, n: 1 },
  ]);
  d.record(0, false, 0);
  assert.equal(d.missed().length, 3);
  d.record(0, true, 0);
  assert.deepEqual(tracker(store).missed(), [
    { i: 3, n: 0 },
    { i: 3, n: 1 },
  ]);
  const backup = d.export();
  assert.equal(
    d.restore("[[1,true,1]]", () => false),
    false,
  );
  for (const bad of [
    "[]",
    "null",
    "[[0,0,2]]",
    "[[0,true,1,0,2]]",
    "[[0,true,1,1,1]]",
    "[[0,true,2,0,1,4]]",
    "[[10,true,0]]",
    "[[0,false,9999999999999]]",
    "[{}]",
    "[" + " ".repeat(2000000) + "]",
  ]) {
    assert.throws(() => d.restore(bad, () => true));
    assert.equal(persisted, backup);
    assert.equal(d.export(), backup);
  }
  d.clear();
  assert(d.restore(backup, (count, old) => count === 5 && old === 0));
  assert.equal(d.export(), backup);
  persisted = "[]";
  assert.throws(() => d.restore(backup, () => true));
  assert.equal(persisted, "[]");
  const failed = tracker({
    load: () => backup,
    save() {
      throw Error();
    },
  });
  assert.throws(() => failed.restore("[[2,true,1]]", () => true));
  assert.equal(failed.export(), backup);
}

{
  const { classroom } = require("./dist/progress");
  for (const group of ["A", "B"]) {
    const { rows, total, counts, weekly } = classroom(group, core.quiz);
    assert.equal(total, 120);
    assert.equal(weekly, group === "A" ? 6 : 7);
    assert.equal(
      counts.reduce((sum, r) => sum + r.evidence.length, 0),
      total - rows.reduce((sum, r) => sum + r.right, 0),
    );
    for (const [j, row] of rows.entries()) {
      assert.equal(row.right, cohort(group)[j].right);
      assert.equal(new Set(row.attempts.map((a) => a.i)).size, 10);
      for (const a of row.attempts) {
        assert.equal(a.expected, core.quiz(a.i, a.n)[1]);
        assert.equal(a.ok, a.entered === a.expected);
      }
    }
    for (const c of counts)
      for (const a of c.evidence) {
        assert(a.label.startsWith(group + "-"));
        assert.equal(a.i, c.i);
        assert.notEqual(a.entered, a.expected);
      }
  }
  assert.throws(() => classroom("C", core.quiz));
  const t = Date.now() - 4 * 86400000;
  const from = (rows) =>
    tracker({ load: () => JSON.stringify(rows) }).reviews(core.prerequisites);
  const one = [
    [3, false, t],
    [3, false, t + 5],
    [2, true, t + 100],
  ];
  const first = from(one);
  assert.equal(first.length, 2);
  assert.equal(first[0].due, t + 86400000);
  assert.deepEqual(first[0].topics, [3]);
  const next = from([...one, [2, true, t + 86400000]]);
  assert.deepEqual(
    next.map((r) => r.i),
    [1],
  );
  assert.deepEqual(
    from([...one, [2, true, t + 86400000], [1, true, t + 86400001]]),
    [],
  );
  assert.deepEqual(from([[0, false, t]]), []);
  assert.deepEqual(
    from([
      [3, false, t],
      [4, false, t + 1],
    ]).find((r) => r.i === 1).topics,
    [3, 4],
  );
  console.log(
    "240 synthetic answers and prerequisite review scheduling passed",
  );
}
for (const [input, answer] of [
  ["range 10 m/s 90° g=9.8 m/s²", "0 m"],
  ["range 10 m/s 91° g=10 m/s²", "0° ≤ θ ≤ 90°, g > 0"],
  ["pendulum 1 m g=0 m/s²", "L > 0, g > 0"],
  ["pendulum 0 m g=9.8 m/s²", "L > 0, g > 0"],
  ["factor x² - 4x + 4", "(x-2) × (x-2)"],
  ["factor x² + 1x + 1", "No integer linear factors"],
  ["vertex y=0(x+3)^2-1", "A constant has no unique vertex"],
  ["-5x - 3, x=-4", "17"],
  ["-5 - (-3)", "-2"],
])
  assert.equal(coach.calculate(input).steps.at(-1), answer);
for (const input of [
  "1 2 - (-3)",
  "factor x² + 2 3x - 2",
  "pendulum 10 km g=10 m/s²",
  "range 10 m/s 60 g=10 m/s²",
  "range 10 m/s 30° g=10 m/s²<script>",
])
  assert.equal(coach.calculate(input), null);
