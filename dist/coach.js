// A narrow grammar keeps user input out of code and markup.
function calculate(raw) {
  const text = raw
    .toLowerCase()
    .replace(/[०-९]/g, (n) => String(n.charCodeAt(0) - 2406))
    .replaceAll("डिग्री", "°")
    .replaceAll("मीटर", "m")
    .replaceAll("सेकंड", "s")
    .replaceAll("सेकण्ड", "s")
    .replace(/।$/, "")
    .replace(/[−–]/g, "-")
    .replace(/²/g, "^2")
    .replace(/\s+/g, " ")
    .replace(/^[ ]*(?:calculate |solve |find |what is |compute )/, "")
    .replace(/[ ?.]+$/, "")
    .trim();
  const numeric = "(\\d{1,6}(?:\\.\\d{1,3})?)";
  const signed = "(-?\\d{1,6}(?:\\.\\d{1,3})?)";
  const read = (pattern) => {
    const match = new RegExp("^" + pattern + "$").exec(text);
    return match ? match.slice(1).map(Number) : null;
  };
  const round = (n) => Number(n.toFixed(5));
  const hi = /[\u0900-\u097f]/.test(raw);
  const explain = (en, hindi) => (hi ? hindi : en);
  const result = (i, ...steps) => ({ i, steps });
  const gravity = " g ?= ?" + numeric + " m/s\\^2";
  let example = read(
    "(?:range|परास) " + numeric + " m/s " + numeric + " ?°" + gravity,
  );
  if (example) {
    const [v, angle, g] = example;
    if (!g || angle > 90) return result(8, "0° ≤ θ ≤ 90°, g > 0");
    const distance =
      angle === 90 ? 0 : (v * v * Math.sin((angle * Math.PI) / 90)) / g;
    return result(
      8,
      explain(
        "Same launch and landing height, no air resistance",
        "समान ऊँचाई, बिना वायु प्रतिरोध",
      ),
      "R = v² sin(2θ) / g",
      v + "² × sin(2 × " + angle + "°) ÷ " + g,
      round(distance) + " m",
    );
  }
  example = read("(?:pendulum|लोलक) " + numeric + " m" + gravity);
  if (example) {
    const [length, g] = example;
    return length && g
      ? result(
          9,
          explain(
            "Small swings, constant gravity",
            "छोटे दोलन, स्थिर गुरुत्वीय त्वरण",
          ),
          "T = 2π√(L/g)",
          "2π√(" + length + " ÷ " + g + ")",
          round(2 * Math.PI * Math.sqrt(length / g)) + " s",
        )
      : result(9, "L > 0, g > 0");
  }
  const compact = /\d \d/.test(text) ? "" : text.replaceAll(" ", "");
  const parts = (regex) => compact.match(regex)?.slice(1).map(Number);
  example = parts(/^(-?\d{1,5})-\(-([0-9]{1,5})\)$/);
  if (example) {
    const [a, b] = example;
    return result(
      0,
      explain(
        "Subtracting a negative is addition",
        "ऋणात्मक संख्या घटाना जोड़ने के बराबर है",
      ),
      a + " − (−" + b + ") = " + a + " + " + b,
      String(a + b),
    );
  }
  example = parts(/^(-?\d{1,5})x([+-]\d{1,5}),x=(-?\d{1,5})$/);
  if (example) {
    const [a, b, x] = example;
    return result(
      1,
      "x = " + x,
      a + " × (" + x + ") + (" + b + ")",
      String(a * x + b),
    );
  }
  example = parts(
    /^(?:vertex|शीर्ष)y=(-?\d{1,5})\(x([+-]\d{1,5})\)\^2([+-]\d{1,5})$/,
  );
  if (example) {
    const [a, b, k] = example;
    if (!a)
      return result(
        3,
        explain(
          "A constant has no unique vertex",
          "स्थिर फलन का एक अद्वितीय शीर्ष नहीं है",
        ),
      );
    return {
      ...result(
        3,
        "x + (" + b + ") = 0",
        "x = " + -b,
        (a > 0 ? explain("Minimum", "न्यूनतम") : explain("Maximum", "अधिकतम")) +
          " (" +
          -b +
          ", " +
          k +
          ")",
      ),
      vertex: { action: "setQuadratic", a, h: -b, k },
    };
  }
  example = parts(/^(?:factor|गुणनखंड)x\^2([+-]\d{1,5})x([+-]\d{1,5})$/);
  if (example) {
    const [b, c] = example;
    const D = b * b - 4 * c;
    if (!Number.isInteger(Math.sqrt(D)))
      return result(
        4,
        "D = " + D,
        explain("No integer linear factors", "पूर्णांक रैखिक गुणनखंड नहीं हैं"),
      );
    const u = (b + Math.sqrt(D)) / 2,
      v = b - u;
    const factor = (n) => (n === 0 ? "x" : "(x" + (n > 0 ? "+" : "") + n + ")");
    return result(
      4,
      "(" + u + ") + (" + v + ") = " + b,
      "(" + u + ") × (" + v + ") = " + c,
      factor(u) + " × " + factor(v),
    );
  }
  let pair = read(
    "(?:(?:speed|चाल|chaal) )?" +
      numeric +
      " ?(?:m|metres|meters) (?:in|/) ?" +
      numeric +
      " ?(?:s|sec|seconds)",
  );
  pair ??= read("(?:(?:चाल|chaal) )?" + numeric + " ?m " + numeric + " ?s में");
  if (pair) {
    const [d, t] = pair;
    return t
      ? { i: 5, steps: ["v = d / t", d + " ÷ " + t, round(d / t) + " m/s"] }
      : { i: 5, steps: ["t > 0"] };
  }
  pair = read(
    "(?:pendulum |pendulum period )" +
      numeric +
      " ?(?:s|seconds)[.,]? (?:length )?(?:x|×) ?" +
      numeric,
  );
  if (pair) {
    const [t, k] = pair;
    return k && t
      ? {
          i: 9,
          steps: [
            "T₂ = T₁ × √(L₂/L₁)",
            t + " × √" + k,
            round(t * Math.sqrt(k)) + " s",
          ],
        }
      : { i: 9, steps: ["T > 0, L > 0"] };
  }
  pair = read(
    "(?:acceleration|त्वरण) " +
      signed +
      " m/s (?:to|से) " +
      signed +
      " m/s (?:in )?" +
      numeric +
      " s(?: में)?",
  );
  if (pair) {
    const [u, v, t] = pair;
    return {
      i: 6,
      steps: t
        ? [
            "a = (v − u) / t",
            "(" + v + " − (" + u + ")) ÷ " + t,
            round((v - u) / t) + " m/s²",
          ]
        : ["t > 0"],
    };
  }
  pair = read(
    "(?:free fall|मुक्त पतन) " + numeric + " s g ?= ?" + numeric + " m/s\\^2",
  );
  if (pair) {
    const [t, g] = pair;
    return {
      i: 7,
      steps: g
        ? [
            explain(
              "From rest, constant gravity, no drag",
              "विराम से, बिना वायु प्रतिरोध",
            ),
            "d = gt² / 2",
            g + " × " + t + "² ÷ 2",
            round((g * t * t) / 2) + " m",
          ]
        : ["g > 0"],
    };
  }
  pair =
    read("square of " + signed) ||
    read(signed + " (?:का वर्ग(?: क्या है)?|ka square)") ||
    read(signed + " squared") ||
    read("\\(" + signed + "\\)\\^2") ||
    read(numeric + "\\^2");
  if (pair) {
    const [x] = pair;
    return {
      i: 2,
      steps: ["x² = x × x", "(" + x + ") × (" + x + ")", String(round(x * x))],
    };
  }
  if (/\d \d/.test(text)) return null;
  const poly = /^x\^2([+-]\d{1,3})x([+-]\d{1,3})(?:=0)?$/.exec(
    text.replaceAll(" ", ""),
  );
  pair = poly ? poly.slice(1).map(Number) : null;
  if (pair) {
    const [b, c] = pair,
      d = b * b - 4 * c;
    return {
      i: 4,
      steps: [
        "x² + bx + c = 0",
        "D = b² − 4c = " + d,
        d < 0
          ? "D < 0  ·  No real roots"
          : "x = (−b ± √D)/2 → " +
            [
              round((-b + Math.sqrt(d)) / 2),
              round((-b - Math.sqrt(d)) / 2),
            ].join(", "),
      ],
    };
  }
  return null;
}
function studyOrder(summary, now = Date.now()) {
  const rows = Array.from({ length: 10 }, (_, i) => ({ ...summary(i), i }));
  const priority = (r) => (!r.total ? 1 : r.due <= now ? 0 : 2);
  return rows
    .sort(
      (a, b) =>
        priority(a) - priority(b) ||
        (a.p ?? 0.5) - (b.p ?? 0.5) ||
        a.due - b.due,
    )
    .map((r) => r.i);
}
function practiceSteps(i, n) {
  const a = 2 + (n % 8),
    b = 1 + ((n + Math.floor(n / 8)) % 5);
  return [
    a + " + " + b,
    "2 × (−" + a + ") + " + b,
    "(−" + a + ") × (−" + a + ")",
    "(" + a + " − " + a + ")² + " + b,
    a + " × " + b,
    a * b + " ÷ " + b,
    "(" + (b + 2 * a) + " − " + b + ") ÷ 2",
    "½ × 10 × " + a + "²",
    "(" + 10 * a + ")² × sin(90°) ÷ 10",
    a + " × √4",
  ][i];
}
function languageQuiz(i, n, langIndex, english) {
  if (!langIndex) return english;
  const a = 2 + (n % 8),
    b = 1 + ((n + Math.floor(n / 8)) % 5),
    hi = langIndex === 2;
  return [
    [
      english[0],
      "x = −" + a + " → 2x + " + b + " = ?",
      english[0],
      "y = (x − " + a + ")² + " + b + ", x = " + a + " → y = ?",
      "(x + " +
        a +
        ")(x + " +
        b +
        ") · " +
        (hi ? "अचर पद क्या है?" : "Constant term kya hai?"),
      a * b +
        " m / " +
        b +
        " s · " +
        (hi ? "औसत चाल (m/s)?" : "Average chaal (m/s)?"),
      b +
        " → " +
        (b + 2 * a) +
        " m/s, Δt = 2 s · " +
        (hi ? "त्वरण (m/s²)?" : "Acceleration kitna hai (m/s²)?"),
      "g = 10 m/s², t = " +
        a +
        " s · " +
        (hi ? "विराम से गिरने की दूरी (m)?" : "Rest se girne ki distance (m)?"),
      "θ = 45°, v = " +
        a * 10 +
        " m/s, g = 10 m/s² · " +
        (hi ? "समान ऊँचाई पर परास (m)?" : "Same height par range (m)?"),
      "T = " +
        a +
        " s · " +
        (hi
          ? "लंबाई चार गुना होने पर नया आवर्तकाल (s)?"
          : "Length chaar guna ho toh naya period (s)?"),
    ][i],
    english[1],
    hi
      ? [
          "ऋण चिह्नों को देखो।",
          "पहले 2x निकालो।",
          "दो ऋणात्मक संख्याओं का गुणनफल धनात्मक है।",
          "कोष्ठक शून्य हो जाएगा।",
          "केवल अचर पदों को गुणा करो।",
          "दूरी को समय से भाग दो।",
          "वेग में बदलाव को समय से भाग दो।",
          "दूरी = gt²/2",
          "sin(90°) = 1",
          "लंबाई के अनुपात का वर्गमूल लो।",
        ][i]
      : [
          "Dono minus signs dekho.",
          "Pehle 2x nikaalo.",
          "Do negatives ka product positive hai.",
          "Bracket zero hoga.",
          "Constants ko multiply karo.",
          "Distance ko time se divide karo.",
          "Velocity change ko time se divide karo.",
          "Distance = gt²/2",
          "sin(90°) = 1",
          "Length ratio ka square root lo.",
        ][i],
  ];
}
if (typeof module !== "undefined")
  module.exports = { calculate, practiceSteps, studyOrder, languageQuiz };
function assessment() {
  const order = studyOrder(db.summary).slice(0, 5);
  const results = [];
  function present() {
    if (results.length === order.length) {
      const right = results.filter((r) => r.ok).length;
      view.innerHTML =
        "<small>Five-question check</small><h1>" +
        right +
        " / 5 correct</h1><article><h2>Review your work</h2>" +
        results
          .map(
            (r) =>
              "<p><b>" +
              (r.ok ? "Correct" : "Review") +
              " · " +
              lessons[r.i][0] +
              "</b><br>" +
              r.q +
              "<br>" +
              practiceSteps(r.i, r.n) +
              " = " +
              r.y +
              " · Your answer " +
              r.entered +
              "</p>" +
              lessonLink(r.i),
          )
          .join("") +
        "</article><p>" +
        button("#progress", "View revision dates") +
        "</p>";
      return;
    }
    const i = order[results.length],
      n = db.summary(i).total;
    const [q, y] = languageQuiz(i, n, lang.selectedIndex, quiz(i, n));
    view.innerHTML =
      "<small>Topic check · " +
      (results.length + 1) +
      " of 5</small><h1>" +
      lessons[i][0] +
      '</h1><article><progress aria-label="Questions answered" max="5" value="' +
      results.length +
      '"></progress><h2>' +
      q +
      '</h2><form id="test-entry" class="row"><input type="number" aria-label="Test answer" id="test-value" required step="any"><button class="primary">Submit →</button></form><p class="muted">Each answer counts toward your lesson history. Review all solutions at the end. Leaving restarts the check.</p></article>';
    el("test-value").focus();
    el("test-entry").onsubmit = (e) => {
      e.preventDefault();
      const entered = el("test-value").valueAsNumber,
        ok = entered === y;
      if (!Number.isFinite(entered)) return;
      if (!e.currentTarget.isConnected) return;
      if (!db.record(i, ok, n)) {
        el("test-entry").textContent =
          "History full. Export it in Settings before clearing.";
        return;
      }
      results.push({ i, n, q, y, ok, entered });
      present();
    };
  }
  present();
}
