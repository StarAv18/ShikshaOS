function insights() {
  const data = benchmark;
  const m = data.model;
  const percent = (n) => Math.round(100 * n) + "%";
  const bars = data.returns
    .map(
      (n, j) =>
        "<label>By day " +
        [7, 30, 90][j] +
        " · " +
        n +
        " / " +
        data.test +
        ' returned<progress value="' +
        n +
        '" max="' +
        data.test +
        '"></progress></label>',
    )
    .join("");
  const rows = m.calibration
    .map(
      ([estimate, actual]) =>
        "<tr><td>" +
        percent(estimate) +
        "</td><td>" +
        percent(actual) +
        "</td></tr>",
    )
    .join("");
  view.innerHTML =
    '<small>Teacher demo / Synthetic experiment</small><h1>Who returns to practice?</h1><div class="grid"><div class="stack"><article><h2>Time to first return</h2><p>Simulated follow-up of 300 fictional learners. These cumulative counts are separate from the sample classes.</p>' +
    bars +
    "</article><article><h2>Check the estimates</h2><p>Each group contains similar predicted chances of no return within seven days.</p><table><thead><tr><th>Predicted share</th><th>Observed in simulation</th></tr></thead><tbody>" +
    rows +
    '</tbody></table></article></div><div class="stack"><article><small>Logistic regression</small><h2>' +
    m.auc +
    " AUROC</h2><p>Gap alone scored " +
    data.gapOnly.auc +
    ". Mean squared probability error was " +
    m.brier +
    " with both features, compared with " +
    data.gapOnly.brier +
    " for gap alone.</p><p>Trained on " +
    data.train +
    " synthetic records, tested on " +
    data.test +
    ' different learners in later simulated cohorts. No real-world validation.</p></article><article><h2>Try a scenario</h2><label>Days away <output id="away"></output><input id="gap" type="range" min="0" max="12" value="4"></label><label>Score out of 10 <output id="score-val"></output><input id="mark" type="range" min="3" max="10" value="7"></label><p id="chance" role="status" class="example"></p><p class="muted">For teaching model behaviour only. No learner records are read or updated.</p>' +
    button("#class", "Back to sample class") +
    "</article></div></div>";
  function update() {
    const x = el("gap").valueAsNumber,
      y = el("mark").valueAsNumber;
    el("away").value = x;
    el("score-val").value = y;
    const z = m.bias + x * m.weights[0] + y * m.weights[1];
    el("chance").textContent =
      percent(1 / (1 + Math.exp(-z))) +
      " estimated chance of no return within 7 days";
  }
  el("gap").oninput = el("mark").oninput = update;
  update();
}
