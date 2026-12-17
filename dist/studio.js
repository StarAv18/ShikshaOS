const el = (id) => document.getElementById(id),
  view = el("view"),
  lang = el("language");
const db = tracker({
  load: () => localStorage.getItem("records-v1"),
  save: (s) => localStorage.setItem("records-v1", s),
});
const voice = speech(window, (msg) => {
  if (el("notice")) el("notice").textContent = msg;
});
let active = db.lastTopic() ?? 3,
  frame,
  lastQuery = "",
  group = "A";
try {
  lang.selectedIndex = Math.max(
    0,
    ["English", "Hinglish", "हिन्दी"].indexOf(
      localStorage.getItem("explanation"),
    ),
  );
} catch {}
const locale = () => (lang.selectedIndex ? "hi-IN" : "en-IN");
const num = (i) => String(i + 1).padStart(2, "0");
const lessonLink = (i) =>
  '<a class="tile" href="#lesson/' +
  i +
  '"><i>' +
  num(i) +
  "</i>" +
  lessons[i][0] +
  "<span>↗</span></a>";
const catalog = () =>
  "<article><small>Field notes · 10 lessons</small>" +
  lessons.map((_, i) => lessonLink(i)).join("") +
  "</article>";
const button = (href, label) =>
  '<a class="btn primary" href="' + href + '">' + label + "</a>";
const art =
  '<svg class="art" viewBox="0 0 300 250" aria-hidden="true"><defs><pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" fill="none" stroke="#729486" stroke-width=".8"/></pattern></defs><rect width="300" height="250" fill="url(#grid)"/><path d="M15 162H285 M150 10V240" stroke="#c9e3d4" stroke-dasharray="5 5"/><path d="M39 10 Q150 404 261 10" stroke="#dcfa98" stroke-width="5" fill="none"/><path d="M60 220 Q167 10 271 205" stroke="#87d5bf" stroke-width="3" stroke-dasharray="5 6" fill="none"/><circle cx="150" cy="207" r="10" fill="#ffb57b"/><circle cx="205" cy="159" r="6" fill="#fff"/></svg>';
function duePanel() {
  const now = Date.now(),
    plan = db.reviews(prerequisites);
  if (!plan.length) return "";
  return (
    '<article id="review-plan"><small>Based on missed questions</small><h2>Prerequisite practice</h2><p class="muted">One correct answer in each topic on or after its review date completes the review. Earlier retries still count toward accuracy.</p>' +
    plan
      .map(
        (r) =>
          '<a class="tile" href="#practice/' +
          r.i +
          '"><div><b>' +
          lessons[r.i][0] +
          "</b><br>For " +
          r.topics.map((i) => lessons[i][0]).join(", ") +
          "</div><span>" +
          (r.due <= now
            ? "Due now →"
            : new Date(r.due).toLocaleString(undefined, {
                day: "numeric",
                month: "short",
                hour: "numeric",
                minute: "2-digit",
              })) +
          "</span></a>",
      )
      .join("") +
    "</article>"
  );
}
function reviewPanel() {
  const items = db.missed();
  if (!items.length) return "";
  const { i, n } = items[0];
  const prior = lessons[i][6];
  return (
    '<article id="revisit"><small>Retry queue · ' +
    items.length +
    "</small><h2>" +
    lessons[i][0] +
    "</h2><p>" +
    languageQuiz(i, n, lang.selectedIndex, quiz(i, n))[0] +
    '</p><div class="row">' +
    button(
      "#retry",
      ["Retry question", "Dobara karo", "फिर कोशिश करें"][lang.selectedIndex],
    ) +
    (prior < 0
      ? ""
      : '<a class="btn" href="#lesson/' +
        prior +
        '">First review ' +
        lessons[prior][0] +
        "</a>") +
    '</div><p class="muted">A correct retry removes the question. Both attempts count.</p></article>'
  );
}
const formulaExamples = [
  [
    "4 - (-3)",
    "3x + 1, x = -2",
    "(-4)²",
    "vertex y = 2(x - 3)^2 + 5",
    "factor x^2 + 5x + 6",
    "speed 60 m in 5 s",
    "acceleration 14 m/s to 2 m/s in 3 s",
    "free fall 2 s g=10 m/s²",
    "range 10 m/s 45° g=10 m/s²",
    "pendulum 1 m g=9.8 m/s²",
  ],
  [
    "४ - (-३)",
    "३x + १, x = -२",
    "-४ का वर्ग",
    "शीर्ष y = २(x - ३)^2 + ५",
    "गुणनखंड x^2 + ५x + ६",
    "चाल ६० मीटर ५ सेकंड में",
    "त्वरण १४ m/s से २ m/s ३ सेकंड में",
    "मुक्त पतन २ सेकंड g=१० m/s²",
    "परास १० m/s ४५ डिग्री g=१० m/s²",
    "लोलक १ मीटर g=९.८ m/s²",
  ],
];
function learn() {
  const s = db.summary();
  view.innerHTML =
    '<small>Learning studio &nbsp; / &nbsp; Maths &amp; physics</small><h1>What will you explore?</h1><div class="grid"><div class="stack"><div class="hero">' +
    art +
    "<small>Interactive lab &nbsp; / &nbsp; Algebra</small><h2>Shape a parabola</h2><p>Move the turning point and predict where the curve will go.</p>" +
    button("algebra.html", "Open lab →") +
    '</div><article><h2>Ask a question</h2><p class="muted">Search notes or solve a supported example, entirely on this device.</p><form class="row" id="ask"><input id="query" type="search" required maxlength="250" aria-label="Lesson question" placeholder="What is a turning point?"><button class="primary">Search</button><button type="button" id="talk">Speak</button><button type="button" id="stop">Stop</button></form><div class="row examples"><button>60 m in 5 s</button><button>x² + 5x + 6 = 0</button><button>pendulum 2 s × 4</button><button>y = (x − 3)² − 1</button></div><div id="notice" role="status" class="notice"></div><div id="results" aria-live="polite"></div></article><article><div class="between"><h3>Lesson practice</h3><span class="badge">' +
    s.right +
    " / " +
    s.total +
    " correct</span></div>" +
    button("#practice/" + active, "Practise " + lessons[active][0]) +
    ' <a class="btn" href="#test">Take a 5-question check</a>' +
    "</article>" +
    reviewPanel() +
    duePanel() +
    "</div>" +
    catalog() +
    "</div>";
  const q = el("query");
  const examples = document.createElement("select");
  examples.id = "formula-examples";
  examples.setAttribute("aria-label", "Editable examples • उदाहरण चुनें");
  examples.add(new Option("Edit a worked example • उदाहरण चुनें", ""));
  for (const [index, items] of formulaExamples.entries()) {
    const group = document.createElement("optgroup");
    group.label = index ? "हिन्दी" : "English";
    items.forEach((item, i) =>
      group.append(new Option(num(i) + " · " + item, item)),
    );
    examples.append(group);
  }
  el("ask").after(examples);
  examples.onchange = () => {
    if (!examples.value) return;
    voice.stop();
    q.value = examples.value;
    q.dispatchEvent(new Event("input"));
    examples.selectedIndex = 0;
    el("notice").textContent =
      lang.selectedIndex === 2
        ? "अंक बदलें और Search दबाएँ।"
        : "Edit the numbers, then press Search.";
    q.focus();
  };
  q.value = lastQuery;
  localTutor(el("ask"), q);
  notesPanel();
  q.addEventListener("input", () => {
    el("results").replaceChildren();
    el("excerpts")?.replaceChildren();
    lastQuery = "";
  });
  document.querySelectorAll(".examples button").forEach(
    (b) =>
      (b.onclick = () => {
        q.value = b.textContent;
        q.dispatchEvent(new Event("input"));
        el("ask").requestSubmit();
      }),
  );
  const startSpeech = () =>
    voice.listen(locale(), (text) => {
      q.value = text;
      q.dispatchEvent(new Event("input"));
      q.focus();
    });
  const talk = el("talk");
  let pressedAt = 0;
  talk.onpointerdown = (e) => {
    if (e.isPrimary && e.button === 0) {
      pressedAt = performance.now();
      talk.setPointerCapture?.(e.pointerId);
      startSpeech();
    }
  };
  talk.onpointerup = () => {
    if (pressedAt && performance.now() - pressedAt > 350) voice.finish();
    pressedAt = 0;
  };
  talk.onpointercancel = () => {
    voice.stop();
    pressedAt = 0;
  };
  talk.onclick = (e) => {
    if (!e || e.detail === 0) startSpeech();
  };
  talk.title = "Tap to speak, or hold and release to finish";
  el("stop").onclick = () => {
    voice.stop();
    el("notice").textContent = "Stopped.";
  };
  el("ask").onsubmit = (e) => {
    e.preventDefault();
    voice.stop();
    el("notice").textContent = "";
    lastQuery = q.value.trim();
    showNotes(lastQuery);
    if (/^(?:graph\s+)?y\s*=/i.test(lastQuery)) {
      const plot = parseParabola(lastQuery);
      if (!plot) {
        el("results").textContent =
          "Use y = a(x − h)² + k with whole numbers. Choose a from −3 to 3 except zero, h from −4 to 4 and k from −3 to 3.";
        return;
      }
      const { a, h, k } = plot;
      el("results").innerHTML =
        '<div class="example"><b>' +
        equation(a, h, k) +
        "</b><p>Vertex (" +
        h +
        ", " +
        k +
        ") · " +
        (a > 0 ? "Minimum" : "Maximum") +
        "</p><p>At x = 4, y = " +
        a +
        " × (" +
        (4 - h) +
        ")² + (" +
        k +
        ") = " +
        value(a, h, k, 4) +
        "</p>" +
        button(graphLink(plot), "Open this graph →") +
        "</div>" +
        lessonLink(3);
      return;
    }
    const calc = calculate(lastQuery);
    if (calc) {
      el("results").innerHTML =
        '<div class="example"><small>Formula calculation · rounded to five decimals</small><ol>' +
        calc.steps.map((x) => "<li>" + x + "</li>").join("") +
        "</ol>" +
        (calc.vertex && graphLink(calc.vertex)
          ? button(graphLink(calc.vertex), "Open this graph →")
          : "") +
        "</div>" +
        lessonLink(calc.i);
      return;
    }
    const matches = search(lastQuery),
      i = matches[0];
    if (!matches.length) {
      el("results").textContent =
        "These notes do not cover that question. Choose a lesson or try another topic.";
      return;
    }
    const source = passage(i, lang.selectedIndex);
    const other = matches.slice(1).filter((j) => !prerequisites[i].includes(j));
    el("results").innerHTML =
      '<div class="example"><small>Closest lesson · ' +
      source.language +
      "</small><p>" +
      source.idea +
      "</p><b>" +
      source.example +
      "</b></div><small>Source · Original field note</small>" +
      lessonLink(i) +
      "<details><summary>Check the source</summary><p>" +
      source.document +
      " · Edition " +
      source.edition +
      " · Card " +
      num(i) +
      " · " +
      source.language +
      "</p><p>Exact excerpts from Key idea and its worked example. " +
      source.rights +
      ".</p></details>" +
      (prerequisites[i].length
        ? "<details><summary>Review the prerequisite</summary>" +
          prerequisites[i].map(lessonLink).join("") +
          "</details>"
        : "") +
      (other.length
        ? "<small>Other matches</small>" + other.map(lessonLink).join("")
        : "");
  };
  if (lastQuery) el("ask").requestSubmit();
}
function lesson(i) {
  const l = lessons[i],
    text = l[2 + lang.selectedIndex],
    pre = l[6];
  const lab = { 3: "algebra.html", 8: "#flight", 9: "#swing" }[i];
  view.innerHTML =
    "<small>Field note " +
    num(i) +
    " / 10</small><h1>" +
    l[0] +
    '</h1><div class="grid"><div class="stack"><article><small>01 &nbsp; Key idea</small><h2>' +
    text +
    '</h2><div class="example">' +
    l[5] +
    '</div><div class="row"><button id="read">Read aloud</button><button id="stop">Stop</button></div><div class="notice" id="notice" role="status"></div></article><article><small>02 &nbsp; Apply it</small><div class="row">' +
    button("#practice/" + i, "Try a question") +
    (lab ? button(lab, "Open lab") : "") +
    "</div></article></div><article><small>Learning path · study in order</small>" +
    studyPath(i).map(lessonLink).join("") +
    '<p class="muted">' +
    (pre < 0
      ? "This is a foundation lesson."
      : "Review " + lessons[pre][0] + " first if you get stuck.") +
    "</p></article></div>";
  el("read").onclick = () => voice.read(text, locale());
  el("stop").onclick = () => {
    voice.stop();
    el("notice").textContent = "Stopped.";
  };
}
function practice(i, retrySeed) {
  const s = db.summary(i),
    seed = retrySeed ?? s.total,
    [q, y, hint] = languageQuiz(i, seed, lang.selectedIndex, quiz(i, seed));
  view.innerHTML =
    "<small>Practice &nbsp; / &nbsp; " +
    lessons[i][0] +
    '</small><h1>Try it yourself</h1><div class="grid"><div class="stack"><article><div class="between"><small>Question ' +
    (retrySeed === undefined ? s.total + 1 : "retry") +
    '</small><span class="badge" id="tally">' +
    s.right +
    " / " +
    s.total +
    ' correct</span></div><p id="question">' +
    q +
    '</p><form class="row" id="solve"><input type="number" step="any" aria-label="Numeric answer" placeholder="Your answer" required id="answer"><button id="check" class="primary">Check answer</button></form><details><summary>Show one hint</summary>' +
    hint +
    '</details><div id="feedback" role="status"></div></article><div>' +
    button("#lesson/" + i, "Review lesson") +
    "</div></div>" +
    catalog() +
    "</div>";
  el("solve").onsubmit = (e) => {
    e.preventDefault();
    if (!e.currentTarget.isConnected || el("check").disabled) return;
    const ok = el("answer").valueAsNumber === y;
    if (!Number.isFinite(el("answer").valueAsNumber)) return;
    if (!db.record(i, ok, seed)) {
      el("feedback").textContent =
        "History full. Export it in Settings before clearing.";
      return;
    }
    el("check").disabled = true;
    el("answer").disabled = true;
    el("tally").textContent =
      s.right + Number(ok) + " / " + (s.total + 1) + " correct";
    el("feedback").innerHTML =
      '<div class="example">' +
      (ok ? "Correct! " : "Try this approach. " + hint + " ") +
      practiceSteps(i, seed) +
      " = " +
      y +
      '</div><button id="next" class="primary">Next question →</button>';
    if (!db.persistent())
      el("feedback").append(
        " Session only. Export your progress before closing.",
      );
    if (retrySeed !== undefined && !db.missed().length)
      el("next").textContent = "View progress →";
    el("next").onclick = () => {
      if (retrySeed !== undefined) {
        if (db.missed().length) retry();
        else location.hash = "progress";
      } else practice(i);
      el("answer")?.focus();
    };
  };
}
function retry() {
  const item = db.missed()[0];
  if (!item) return progress();
  active = item.i;
  practice(item.i, item.n);
}
function labs() {
  view.innerHTML =
    '<small>Experiment library</small><h1>Interactive labs</h1><div class="lab-cards">' +
    [
      ["Quadratic curves", "Change the vertex and curvature.", "algebra.html"],
      [
        "Projectile motion",
        "Compare launch angles on Earth and the Moon.",
        "#flight",
      ],
      ["Pendulum", "How does length change the time per swing?", "#swing"],
      ...experiments.map(([name, desc], i) => [name, desc, "#experiment/" + i]),
    ]
      .map(
        ([title, desc, url], j) =>
          "<article>" +
          thumbnail(j) +
          "<small>Experiment 0" +
          (j + 1) +
          "</small><h2>" +
          title +
          "</h2><p>" +
          desc +
          "</p>" +
          button(url, "Open lab →") +
          "</article>",
      )
      .join("") +
    "</div>";
}
function lab(kind) {
  const fly = kind === "flight",
    index = fly ? 8 : 9;
  const inputs = fly
    ? [
        ["Speed (m/s)", 1, 40, 15, 1],
        ["Angle (°)", 1, 85, 45, 1],
      ]
    : [
        ["Length (m)", 0.25, 3, 1, 0.05],
        ["Amplitude (°)", 1, 12, 8, 1],
      ];
  inputs.push(["Gravity (m/s²)", 1, 25, 9.81, 0.01]);
  view.innerHTML =
    '<small><a href="#labs">← Labs</a> / Mechanics</small><h1>' +
    lessons[index][0] +
    '</h1><div class="grid"><article><div id="metrics" class="between"></div><svg class="plot" viewBox="0 0 500 260" role="img" aria-label="' +
    lessons[index][0] +
    ' simulation"><path d="M20 230H480" stroke="#719988"/><path id="trail" fill="none" stroke="#16826a" stroke-width="3" stroke-dasharray="6 5"/><path id="rod" stroke="#174f42" stroke-width="3"/><circle id="dot" r="10" fill="#ffad6a" stroke="#183b34"/></svg><div class="row"><button id="run">Play</button><button id="reset">Reset</button><button id="moon">Moon gravity</button></div></article><article><h2>Parameters</h2><div class="controls">' +
    inputs
      .map(
        ([name, min, max, val, step], j) =>
          "<label>" +
          name +
          ' · <output id="out' +
          j +
          '"></output><input id="in' +
          j +
          '" type="range" min="' +
          min +
          '" max="' +
          max +
          '" value="' +
          val +
          '" step="' +
          step +
          '"></label>',
      )
      .join("") +
    '</div><p class="muted">' +
    (fly
      ? "Level ground, no drag. Axes auto-scale independently."
      : "Small-angle approximation. The bob follows an ideal arc.") +
    "</p>" +
    button("#lesson/" + index, "See the formula") +
    "</article></div>";
  const controls = inputs.map((_, j) => el("in" + j));
  let running = false,
    time = 0,
    prev = 0;
  function draw() {
    const [v, a, g] = controls.map((c, j) => {
      el("out" + j).value = c.value;
      return +c.value;
    });
    const s = simulate(kind, v, a, g, time);
    let x, y;
    if (fly) {
      const w = (440 * s.range) / Math.max(20, s.range),
        h = (190 * s.peak) / Math.max(10, s.peak);
      x = 25 + (w * s.x) / s.range;
      y = 230 - (h * s.y) / s.peak;
      el("trail").setAttribute(
        "d",
        "M25 230 q" + w / 2 + " " + -2 * h + " " + w + " 0",
      );
    } else {
      const L = 65 * v;
      x = 250 + L * Math.sin(s.phi);
      y = 20 + L * Math.cos(s.phi);
      el("rod").setAttribute("d", "M250 20L" + x + " " + y);
    }
    el("dot").setAttribute("cx", x);
    el("dot").setAttribute("cy", y);
    el("metrics").innerHTML =
      "<b>" +
      (fly ? "Flight " : "Period ") +
      s.duration.toFixed(2) +
      " s</b>" +
      (fly
        ? "Range " +
          s.range.toFixed(2) +
          " m · Peak " +
          s.peak.toFixed(2) +
          " m"
        : "Angle " + ((s.phi * 180) / Math.PI).toFixed(1) + "°");
  }
  function tick(now) {
    time += (now - prev) / 1000;
    prev = now;
    draw();
    frame = requestAnimationFrame(tick);
  }
  function toggle() {
    running = !running;
    el("run").textContent = running ? "Pause" : "Play";
    if (running) {
      prev = performance.now();
      frame = requestAnimationFrame(tick);
    } else cancelAnimationFrame(frame);
  }
  el("run").onclick = toggle;
  el("reset").onclick = () => {
    if (running) toggle();
    controls.forEach((c) => (c.value = c.defaultValue));
    time = 0;
    draw();
  };
  el("moon").onclick = () => {
    controls[2].value = "1.62";
    draw();
  };
  controls.forEach(
    (c) =>
      (c.oninput = () => {
        time = 0;
        draw();
      }),
  );
  draw();
}
function progress() {
  const s = db.summary();
  const topics = lessons
    .map((l, i) => ({ ...db.summary(i), i }))
    .sort((a, b) => (a.due || Infinity) - (b.due || Infinity));
  const first = { i: studyOrder(db.summary)[0] };
  const graph = lessons
    .map(
      (l, i) =>
        '<a class="tile" href="#lesson/' +
        i +
        '">' +
        (prerequisites[i].length
          ? prerequisites[i].map((j) => lessons[j][0]).join(" + ")
          : "Start") +
        " → " +
        l[0] +
        "</a>",
    )
    .join("");
  view.innerHTML =
    '<small>On this device</small><h1>Your progress</h1><div class="grid"><article><h2>Revision calendar</h2><p class="muted">Next review after 1, 3 or 7 days. A miss resets the interval.</p>' +
    topics
      .map(
        ({ i, p, due, total, right }) =>
          '<a class="tile" href="#practice/' +
          i +
          '">' +
          lessons[i][0] +
          "<span>" +
          (total
            ? right +
              "/" +
              total +
              " · " +
              Math.round(100 * p) +
              "% est. · " +
              new Date(due).toLocaleDateString()
            : "Start →") +
          "</span></a>",
      )
      .join("") +
    '</article><div class="stack"><article><small>Lesson practice accuracy</small><div class="big">' +
    (s.total ? Math.round((100 * s.right) / s.total) + "%" : "—") +
    "</div><p>" +
    s.right +
    " correct in " +
    s.total +
    ' answers</p><progress value="' +
    s.right / (s.total || 1) +
    '" max="1"></progress><p class="muted">Algebra Lab scores stay in the lab. Topic estimates use an illustrative Bayesian model and are uncalibrated.</p></article><article><small>Suggested review</small>' +
    button("#lesson/" + first.i, lessons[first.i][0]) +
    "</article>" +
    reviewPanel() +
    duePanel() +
    "<article><small>Prerequisite map</small>" +
    graph +
    "</article></div></div>";
}
function teacher() {
  const { rows, counts, weekly, total } = classroom(group, quiz);
  const right = rows.reduce((n, r) => n + r.right, 0);
  const flag = rows.filter((r) => r.gap >= 7 || r.right <= 5);
  view.innerHTML =
    "<small>Synthetic classroom · no student records</small><h1>Teacher demo</h1>" +
    '<div class="between"><h2>Class ' +
    group +
    '</h2><button id="swap">Switch class</button></div>' +
    '<p id="class-total">' +
    rows.length +
    " sample learners · " +
    right +
    " correct out of " +
    total +
    " attempts · " +
    weekly +
    " active this week</p>" +
    '<div class="grid"><div class="stack"><article><small>Sample answers · Class ' +
    group +
    "</small><h2>What to revisit</h2><p>Open a topic for a teaching suggestion and the answers behind it. Check the reasoning with learners before drawing conclusions.</p>" +
    counts
      .map(
        (c) =>
          '<details class="intervention"><summary>' +
          lessons[c.i][0] +
          " · " +
          c.evidence.length +
          " of " +
          rows.length +
          ' missed</summary><div class="example"><b>Possible pattern · ' +
          c.title +
          "</b><p>" +
          c.move +
          "</p></div>" +
          c.evidence
            .map(
              (a) =>
                "<p><b>" +
                a.label +
                "</b> · " +
                a.question +
                "<br>Answered " +
                a.entered +
                " · Expected " +
                a.expected +
                "<br>" +
                practiceSteps(a.i, a.n) +
                " = " +
                a.expected +
                "</p>",
            )
            .join("") +
          '<p class="muted">Synthetic examples · Lesson ' +
          num(c.i) +
          "</p></details>",
      )
      .join("") +
    "</article><article><h2>" +
    flag.length +
    " suggested check-ins</h2><p>Offer help after a week away or a score of 5/10 or less.</p>" +
    flag
      .map(
        (r) =>
          "<p><b>" +
          r.label +
          "</b> · " +
          [
            r.gap >= 7 ? r.gap + " days away" : "",
            r.right <= 5 ? r.right + "/10 correct" : "",
          ]
            .filter(Boolean)
            .join(" · ") +
          "</p>",
      )
      .join("") +
    "</article></div><article><small>Fictional roster</small><h2>Activity</h2><label>Active in the last week · " +
    weekly +
    " / " +
    rows.length +
    '<progress max="' +
    rows.length +
    '" value="' +
    weekly +
    '"></progress></label>' +
    '<div class="table"><b>ID</b><b>Score</b><b>Days away</b><b>First miss</b></div>' +
    rows
      .map((r) => {
        const first = r.attempts.find((a) => !a.ok);
        return (
          '<div class="table"><span>' +
          r.label +
          "</span><span>" +
          r.right +
          "/10</span><span>" +
          r.gap +
          "</span><span>" +
          (first ? lessons[first.i][0] : "None") +
          "</span></div>"
        );
      })
      .join("") +
    '<p><a class="btn primary" href="#insights">Explore return rates and predictions →</a></p></article></div>';
  el("swap").onclick = () => {
    group = group === "A" ? "B" : "A";
    teacher();
    el("swap").focus();
  };
}
function settings() {
  view.innerHTML =
    '<small>Settings</small><h1>Device &amp; privacy</h1><div class="stack"><article><h2>Local lessons</h2><p>Lesson search, practice and simulations run here. Cloud AI is off. Speech requires local device support. You can always type.</p><p>Never enter API keys here. Provider experiments are isolated in the desktop source.</p></article><article><h2>Practice history</h2><p>' +
    (db.persistent()
      ? "Saved on this device."
      : "Storage is unavailable. Progress lasts for this session.") +
    ' Export includes lesson number (0–9), correctness, time, question seed and attempt number. Keep this file private. The lab has separate controls.</p><div class="row"><button id="save">Export JSON</button><button id="clear">Clear lesson history</button></div><div class="stack"><label for="restore">Restore a lesson backup · JSON up to 2 MB</label><input id="restore" type="file" accept=".json,application/json"><span class="muted">Replaces lesson history after confirmation. Export your current progress first.</span></div><p id="notice" role="status"></p></article></div>';
  el("save").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([db.export()], { type: "application/json" }),
    );
    a.download = "lesson-history.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  const input = el("restore"),
    status = el("notice");
  input.onchange = async () => {
    const file = input.files[0];
    if (!file) return;
    input.disabled = true;
    const before = db.export();
    try {
      if (file.size > 2000000) throw Error();
      const text = await file.text();
      if (!input.isConnected || before !== db.export()) return;
      const restored = db.restore(text, (count, existing) =>
        confirm(
          "Replace " +
            existing +
            " attempts with " +
            count +
            " from this backup?",
        ),
      );
      status.textContent = restored
        ? "Progress restored. Open Progress to review."
        : "Restore cancelled.";
      if (restored) active = db.lastTopic();
    } catch {
      status.textContent =
        "Could not restore. Check the backup and device storage, or reload if another tab changed your history. Existing progress was kept.";
    } finally {
      input.value = "";
      input.disabled = false;
    }
  };
  el("clear").onclick = () => {
    if (confirm("Clear all lesson practice on this device?")) {
      db.clear();
      el("notice").textContent = db.persistent()
        ? "Lesson history cleared."
        : "Cleared in memory. Check browser storage separately.";
    }
  };
}
function render() {
  voice.stop();
  cancelAnimationFrame(frame);
  let [page, i] = location.hash.slice(1).split("/");
  if (
    ![
      "experiment",
      "test",
      "learn",
      "lesson",
      "labs",
      "practice",
      "retry",
      "progress",
      "insights",
      "class",
      "settings",
      "flight",
      "swing",
    ].includes(page)
  )
    page = "learn";
  if (page !== "experiment" && /^\d$/.test(i)) active = Number(i);
  const section = ["flight", "swing", "experiment"].includes(page)
    ? "labs"
    : page === "insights"
      ? "class"
      : page === "test" || page === "retry"
        ? "practice"
        : page === "lesson"
          ? "learn"
          : page;
  document
    .querySelectorAll("nav a")
    .forEach((a) =>
      a.hash === "#" + section
        ? a.setAttribute("aria-current", "page")
        : a.removeAttribute("aria-current"),
    );
  const screens = {
    experiment: () => experiment(/^[0-4]$/.test(i) ? Number(i) : 0),
    test: assessment,
    retry,
    learn,
    lesson,
    labs,
    practice,
    progress,
    insights,
    class: teacher,
    settings,
    flight: () => lab("flight"),
    swing: () => lab("swing"),
  };
  screens[page](active);
  window.scrollTo(0, 0);
}
window.onhashchange = render;
lang.onchange = () => {
  try {
    localStorage.setItem("explanation", lang.value);
  } catch {}
  render();
};
render();
if (
  !document.querySelector('meta[name="local-session"]') &&
  "serviceWorker" in navigator &&
  ["localhost", "127.0.0.1"].includes(location.hostname)
)
  navigator.serviceWorker
    .register("./sw.js")
    .then(() => navigator.serviceWorker.ready)
    .then(() => (el("mode").textContent = "Device mode · Offline pack ready"))
    .catch(() => (el("mode").textContent = "Device mode · Cache unavailable"));
