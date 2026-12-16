const { createHash } = require("node:crypto");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {
  lessons,
  passage,
  studyPath,
  graphFor,
  fuse,
  search,
} = require("../dist/core");
const evidence = lessons.flatMap((card, i) =>
  [0, 1, 2].map((lang) => {
    const p = passage(i, lang);
    assert.equal(p.idea, card[2 + lang]);
    assert.equal(p.example, card[5]);
    const sha256 = createHash("sha256").update(JSON.stringify(p)).digest("hex");
    return { card: i + 1, language: p.language, sha256 };
  }),
);
const filename = "docs/lesson-hashes.json";
if (process.argv[2] === "--write")
  fs.writeFileSync(filename, JSON.stringify(evidence, null, 2) + "\n");
assert.deepEqual(JSON.parse(fs.readFileSync(filename)), evidence);
assert.equal(new Set(evidence.map((r) => r.sha256)).size, 30);
assert.throws(() => passage(0, 3));
assert.throws(() => graphFor([[, , , , , , 1]]));
assert.throws(() =>
  graphFor([
    [, , , , , , 1],
    [, , , , , , 0],
  ]),
);
assert.deepEqual(studyPath(3), [0, 2, 1, 3]);
assert.deepEqual(
  fuse([
    [1, 2, 2],
    [3, 2],
  ]),
  [2, 1, 3],
);
const questions = [
  "minus ka minus",
  "ऋणात्मक संख्या घटाना",
  "x का मान रखना",
  "plug in a negative number",
  "power of two",
  "वर्ग निकालना",
  "परवलय का शीर्ष",
  "turning point of y",
  "sum and product",
  "गुणनखंड कैसे",
  "कुल दूरी और समय",
  "kitni tez",
  "त्वरण की गणना",
  "change in velocity",
  "गुरुत्वाकर्षण",
  "dropped from rest",
  "ball in air",
  "प्रक्षेप्य की परास",
  "लोलक का आवर्तकाल",
  "time for one swing",
];
for (const hybrid of [false, true]) {
  let first = 0,
    hit = 0;
  questions.forEach((q, j) => {
    const ids = search(q, hybrid),
      expected = Math.floor(j / 2);
    assert.equal(ids.length, new Set(ids).size);
    assert(ids.length <= 4);
    first += Number(ids[0] === expected);
    hit += Number(ids.includes(expected));
  });
  console.log(
    hybrid ? "Hybrid" : "Keywords",
    "top 1",
    first,
    "recall@4",
    hit,
    "of",
    questions.length,
  );
  if (hybrid) assert.equal(hit, questions.length);
}
for (const q of [
  "speed of light",
  "who invented the pendulum",
  "capital of India",
  "weather",
  "cricket score",
])
  assert.deepEqual(search(q), []);
const { calculate } = require("../dist/coach");
for (const input of ["5", "-3", "1 2", "x² + 1 2x + 6 = 0"])
  assert.equal(calculate(input), null);
for (const [input, expected] of [
  ["७ का वर्ग क्या है?", "49"],
  ["चाल ६० मीटर ५ सेकंड में", "12 m/s"],
  ["त्वरण १४ m/s से २ m/s ३ s में", "-4 m/s²"],
  ["free fall 2 s g=10 m/s²", "20 m"],
  ["acceleration 1 m/s to 3 m/s in 0 s", "t > 0"],
])
  assert.equal(calculate(input).steps.at(-1), expected);
console.log(
  "30 evidence hashes, graph, abstention and numerical checks passed",
);
