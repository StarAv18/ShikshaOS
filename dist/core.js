// Original bilingual lesson cards. The last fields specify practice and the prerequisite.
const lessons = [
  [
    "Signed numbers",
    "negative minus signed integers ऋणात्मक घटाना",
    "Subtracting a negative adds its positive value.",
    "Negative ko minus karo toh plus hota hai.",
    "ऋणात्मक संख्या घटाने पर उसका धनात्मक मान जुड़ता है।",
    "4 − (−3) = 4 + 3 = 7",
    -1,
  ],
  [
    "Substitution",
    "substitute substitution evaluate put मान रखना",
    "Replace each variable with its value, using parentheses for negative inputs.",
    "Variable ki jagah number rakho. Negative ho toh bracket lagao.",
    "चर की जगह उसका मान रखो। ऋणात्मक मान को कोष्ठक में लिखो।",
    "If x = −2, then 3x + 1 = 3(−2) + 1 = −5",
    0,
  ],
  [
    "Squares",
    "square squares squared exponent वर्ग",
    "A square multiplies a number by itself. Square the whole bracket.",
    "Bracket ka poora number khud se multiply karo.",
    "पूरे कोष्ठक के मान को उसी से गुणा करो।",
    "(−4)² = (−4) × (−4) = 16",
    0,
  ],
  [
    "Vertex form",
    "vertex parabola quadratic graph turning shift parabolic शीर्ष परवलय द्विघात",
    "In y = a(x − h)² + k, the square vanishes at x = h. The vertex is (h, k). Increasing h shifts it right. Positive a gives a minimum, negative a a maximum.",
    "x = h par square zero hai. Vertex (h,k) hai. h badhao toh graph right jaata hai.",
    "x = h पर वर्ग शून्य है। शीर्ष (h,k) है। h बढ़ाने पर ग्राफ दाईं ओर जाता है।",
    "y = (x − 2)² + 3 → (2, 3)",
    2,
  ],
  [
    "Factorisation",
    "factor factors factoring roots factorisation factorization गुणनखंड",
    "For a monic quadratic, look for two numbers whose sum is the middle coefficient and whose product is the constant.",
    "Do numbers ka sum middle coefficient aur product constant hona chahiye.",
    "दो संख्याओं का योग मध्य गुणांक और गुणनफल स्थिर पद होना चाहिए।",
    "x² + 5x + 6 = (x + 2)(x + 3)",
    1,
  ],
  [
    "Average speed",
    "speed distance time चाल दूरी समय",
    "Divide total distance by elapsed time. Use metres and seconds to get metres per second.",
    "Total distance ko total time se divide karo.",
    "कुल दूरी को कुल समय से भाग दो।",
    "60 m ÷ 5 s = 12 m/s",
    1,
  ],
  [
    "Acceleration",
    "acceleration accelerate velocity त्वरण वेग",
    "Average acceleration is change in velocity divided by elapsed time. Keep the sign.",
    "Final velocity se initial velocity ghatao, phir time se divide karo.",
    "अंतिम वेग से आरंभिक वेग घटाकर समय से भाग दो।",
    "(14 − 2) m/s ÷ 3 s = 4 m/s²",
    5,
  ],
  [
    "Free fall",
    "gravity fall falling g गुरुत्वाकर्षण",
    "Ignoring drag, an object dropped from rest falls a distance gt²/2. This assumes constant gravity.",
    "Rest se chhodo. Air resistance ignore karne par distance gt²/2 hai.",
    "विराम से गिरने पर, वायु प्रतिरोध के बिना दूरी gt²/2 होती है।",
    "g = 10 m/s², t = 2 s → 20 m",
    6,
  ],
  [
    "Projectile motion",
    "projectile trajectory range launch प्रक्षेप्य परास",
    "With level landing and no drag, horizontal range is v² sin(2θ)/g. At a fixed speed the longest range occurs at 45°.",
    "Same height par landing ho aur drag na ho toh 45° pe range maximum hai.",
    "बराबर ऊँचाई और बिना वायु प्रतिरोध के 45° पर परास सबसे अधिक है।",
    "v = 10 m/s, θ = 45°, g = 10 m/s² → R = 10 m",
    7,
  ],
  [
    "Pendulum period",
    "pendulum period swing oscillation pendulam लोलक आवर्तकाल",
    "For small swings the period T = 2π√(L/g). Quadrupling length doubles the period.",
    "Chhote swing mein length chaar guna karo toh time period double hota hai.",
    "छोटे दोलन में लंबाई चार गुना करने पर आवर्तकाल दुगुना होता है।",
    "L = 1 m, g = 9.81 m/s² → T ≈ 2.01 s",
    7,
  ],
];
const aliases = [
  "minus ka minus|subtract a negative",
  "plug in|value of x",
  "power of two|khud se",
  "turning point|u shaped|h badhao|h ko|highest point",
  "split the middle|sum and product",
  "how fast|kitni tez|औसत गति",
  "change in velocity|braking",
  "dropped from rest|girne|मुक्त पतन",
  "longest throw|ball in air|45 degrees",
  "jhula|time for one swing",
];
const tokens = (s) => s.toLowerCase().match(/[\p{L}\p{M}\d]+/gu) || [];
// Sparse TF-IDF vectors over original notes. The topic graph supplies study steps.
const docs = lessons.map((l) => tokens(l.slice(0, 5).join(" ")));
const idf = new Map(
  [...new Set(docs.flat())].map((w) => [
    w,
    Math.log(11 / (1 + docs.filter((d) => d.includes(w)).length)) + 1,
  ]),
);
function vector(tokens) {
  const counts = new Map();
  for (const w of tokens)
    if (idf.has(w) && w.length > 1)
      counts.set(w, (counts.get(w) || 0) + idf.get(w));
  const length = Math.hypot(...counts.values()) || 1;
  return new Map([...counts].map(([w, n]) => [w, n / length]));
}
const vectors = docs.map(vector);
function graphFor(cards) {
  const graph = cards.map((l, i) => {
    const prior = l[6];
    if (!Number.isInteger(prior) || prior < -1 || prior >= cards.length)
      throw RangeError("Missing prerequisite");
    const edges = prior === -1 ? [] : [prior];
    // To evaluate a vertex, students also need to substitute x = h.
    if (i === 3 && !edges.includes(1)) edges.push(1);
    return edges;
  });
  const seen = new Set(),
    visiting = new Set();
  function visit(i) {
    if (visiting.has(i)) throw RangeError("Cyclic prerequisite");
    if (seen.has(i)) return;
    visiting.add(i);
    graph[i].forEach(visit);
    visiting.delete(i);
    seen.add(i);
  }
  graph.forEach((_, i) => visit(i));
  return graph;
}
const prerequisites = graphFor(lessons);
function studyPath(i) {
  const result = new Set();
  function add(k) {
    if (result.has(k)) return;
    prerequisites[k].forEach(add);
    result.add(k);
  }
  add(i);
  return [...result];
}
function fuse(lists) {
  const scores = new Map();
  for (const list of lists) {
    [...new Set(list)].forEach((id, j) =>
      scores.set(id, (scores.get(id) || 0) + 1 / (61 + j)),
    );
  }
  return [...scores.keys()].sort((a, b) => scores.get(b) - scores.get(a));
}
function search(q, hybrid = true) {
  const parts = tokens(q),
    words = new Set(parts),
    normalized = parts.join(" ");
  if (
    /\b(recipe|cricket score|weather|movie|stock price|capital of|who invented|history of|speed of light|speed of sound)\b/.test(
      normalized,
    )
  )
    return [];
  const query = vector(parts);
  const rows = lessons.map((l, i) => {
    const literal = tokens(l[1]).filter(
      (w) => words.has(w) && w.length > 1,
    ).length;
    const phrase =
      hybrid &&
      aliases[i]
        .split("|")
        .some((p) => (" " + normalized + " ").includes(" " + p + " "));
    const cosine = [...query].reduce(
      (total, [word, w]) => total + w * (vectors[i].get(word) || 0),
      0,
    );
    return {
      i,
      keyword: literal + (phrase ? 3 : 0),
      sparse:
        literal || phrase || (query.size >= 2 && cosine > 0.25) ? cosine : 0,
    };
  });
  const rank = (key) =>
    rows
      .filter((r) => r[key] > 0)
      .sort((a, b) => b[key] - a[key])
      .map((r) => r.i);
  if (!hybrid) return rank("keyword").slice(0, 4);
  const direct = fuse([rank("keyword"), rank("sparse")]);
  if (!direct.length) return [];
  return [
    ...new Set([direct[0], ...prerequisites[direct[0]], ...direct.slice(1)]),
  ].slice(0, 4);
}
function passage(i, language) {
  if (
    !Number.isInteger(i) ||
    i < 0 ||
    i >= lessons.length ||
    ![0, 1, 2].includes(language)
  )
    throw RangeError();
  const l = lessons[i],
    lang = ["English", "Hinglish", "Hindi"][language];
  const idea = l[2 + language],
    example = l[5];
  return {
    document: "ShikshaOS field notes",
    edition: 1,
    card: i + 1,
    topic: l[0],
    language: lang,
    rights: "Original project material",
    idea,
    example,
  };
}
function quiz(i, n) {
  const a = 2 + (n % 8),
    b = 1 + ((n + Math.floor(n / 8)) % 5);
  return [
    [a + " − (−" + b + ")", a + b, "Add both positive numbers."],
    [
      "x = −" + a + ". Find 2x + " + b,
      b - 2 * a,
      "Double the negative input first.",
    ],
    ["(−" + a + ")²", a * a, "Multiply two identical negatives."],
    [
      "y = (x − " + a + ")² + " + b + ". Find y at x = " + a,
      b,
      "The bracket becomes zero.",
    ],
    [
      "(x + " + a + ")(x + " + b + "). Find the constant term.",
      a * b,
      "Multiply the two constants.",
    ],
    [
      a * b + " m in " + b + " s. Average speed in m/s?",
      a,
      "Divide distance by time.",
    ],
    [
      "Velocity rises from " +
        b +
        " to " +
        (b + 2 * a) +
        " m/s in 2 seconds. Acceleration in m/s²?",
      a,
      "Divide the velocity change by 2.",
    ],
    [
      "Drop from rest for " + a + " s at g = 10 m/s². Distance in m?",
      5 * a * a,
      "Use 5 times the square of time.",
    ],
    [
      "At 45°, speed " + a * 10 + " m/s and g = 10 m/s², range in m?",
      10 * a * a,
      "Square the speed and divide by 10.",
    ],
    [
      "A small swing takes " +
        a +
        " s per cycle. Period in seconds after length increases fourfold?",
      2 * a,
      "Take the square root of the length ratio.",
    ],
  ][i];
}
const api = {
  lessons,
  search,
  quiz,
  graphFor,
  studyPath,
  fuse,
  prerequisites,
  passage,
};
if (typeof module !== "undefined") module.exports = api;
