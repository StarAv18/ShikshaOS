// Parameter tuples specify label, minimum, maximum, initial value and increment.
const experiments = [
  [
    "Force and motion",
    "Change force or mass to see how a cart accelerates.",
    [
      ["Force (N)", 1, 20, 6, 1],
      ["Mass (kg)", 1, 10, 3, 1],
      ["Elapsed time (s)", 0, 5, 2, 0.1],
    ],
    "a = F / m    ·    x = ½at²",
    "A cart starts at rest on a frictionless track. Double the mass with the same force. What happens to the acceleration?",
  ],
  [
    "Ohm’s law",
    "Adjust a voltage source and resistor in a closed circuit.",
    [
      ["Voltage (V)", 0, 12, 6, 0.5],
      ["Resistance (Ω)", 2, 100, 12, 1],
    ],
    "I = V / R    ·    P = VI",
    "An ideal resistor has constant resistance. Double the voltage and watch the power change.",
  ],
  [
    "Probability",
    "Compare expected and observed heads in a coin experiment.",
    [
      ["Chance of heads (%)", 0, 100, 50, 1],
      ["Trials", 10, 1000, 100, 10],
    ],
    "Observed fraction = heads / trials",
    "Each trial compares a pseudorandom value with your chosen probability. Repeat the experiment to see sampling variation.",
  ],
  [
    "Wave motion",
    "Explore frequency and wavelength on a moving wave.",
    [
      ["Amplitude (cm)", 1, 8, 4, 0.5],
      ["Wavelength (m)", 1, 6, 3, 0.1],
      ["Frequency (Hz)", 0.2, 2, 1, 0.1],
    ],
    "v = fλ    ·    T = 1 / f",
    "The diagram covers 6 metres. Double the frequency with fixed wavelength and compare the wave speed.",
  ],
  [
    "Light refraction",
    "Follow a ray across a boundary between two media.",
    [
      ["Incident angle (°)", 0, 85, 40, 1],
      ["First index", 1, 2, 1, 0.01],
      ["Second index", 1, 2, 1.5, 0.01],
    ],
    "n₁ sin θ₁ = n₂ sin θ₂",
    "Angles are measured from the normal. Set the first index higher than the second and increase the angle to find total internal reflection.",
  ],
];
function measures(index, values, seed = 42) {
  const config = experiments[index]?.[2];
  if (
    !config ||
    values.length !== config.length ||
    values.some(
      (v, j) => !Number.isFinite(v) || v < config[j][1] || v > config[j][2],
    )
  )
    throw RangeError("Invalid lab parameters");
  const [a, b, c] = values;
  if (index === 0) return [a / b, ((0.5 * a) / b) * c * c];
  if (index === 1) return [a / b, (a * a) / b];
  if (index === 2) {
    let h = 0;
    for (let j = 0; j < b; j++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      h += Number(seed / 4294967296 < a / 100);
    }
    return [h, b - h, (100 * h) / b];
  }
  if (index === 3) return [b * c, 1 / c];
  const ratio = (b * Math.sin((a * Math.PI) / 180)) / c;
  return [
    ratio > 1 ? null : (Math.asin(ratio) * 180) / Math.PI,
    b > c ? (Math.asin(c / b) * 180) / Math.PI : null,
  ];
}
function diagram(i, v, m, t) {
  const [a, b, c] = v,
    [u, w] = m;
  const path = (d, col = "#0c7763", width = 4) =>
    '<path d="' +
    d +
    '" fill="none" stroke="' +
    col +
    '" stroke-width="' +
    width +
    '" stroke-linejoin="round" stroke-linecap="round"/>';
  const dot = (x, y, r = 8, color = "#17483a") =>
    '<circle cx="' +
    x +
    '" cy="' +
    y +
    '" r="' +
    r +
    '" fill="' +
    color +
    '"/>';
  const label = (x, y, txt) =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" fill="#153e34" font-size="17" text-anchor="middle">' +
    txt +
    "</text>";
  if (i === 0) {
    const x = 42 + (300 * w) / 250;
    return (
      path("M12 185H488") +
      '<rect x="' +
      (x - 30) +
      '" y="125" width="60" height="42" rx="6" fill="#bade86"/>' +
      dot(x - 17, 175, 10) +
      dot(x + 17, 175, 10) +
      label(x, 152, b + " kg") +
      path(
        "M" + (x + 30) + " 145h" + (a * 4 + 10) + "l-8 -7m8 7l-8 7",
        "#bb621c",
      ) +
      label(250, 219, "Track position · 0 to 250 m") +
      label(250, 58, "Force  " + a + " N →")
    );
  }
  if (i === 1)
    return (
      path(
        "M80 112V62H180l10 -12l20 24l20 -24l20 24l20 -24l20 24l10 -12H420V196H80V143",
      ) +
      path("M55 112H105 M65 142H95", "#a15e26") +
      label(245, 32, b + " Ω") +
      label(38, 134, a + " V") +
      label(248, 145, u.toFixed(3) + " A") +
      dot(420, 130, 8 + Math.min(22, w), "#e4913e")
    );
  if (i === 2)
    return (
      [u, w]
        .map(
          (k, j) =>
            '<rect x="' +
            (110 + 170 * j) +
            '" y="' +
            (205 - (145 * k) / b) +
            '" width="105" height="' +
            (145 * k) / b +
            '" rx="5" fill="' +
            (j ? "#ecac70" : "#24836c") +
            '"/>' +
            label(163 + 170 * j, 190 - (145 * k) / b, k) +
            label(163 + 170 * j, 233, j ? "Tails" : "Heads"),
        )
        .join("") + path("M65 205H435")
    );
  if (i === 3)
    return (
      path("M10 130H490", "#a3bbae", 1) +
      path(
        "M" +
          Array.from(
            { length: 481 },
            (_, x) =>
              10 +
              x +
              " " +
              (130 - a * 12 * Math.sin(2 * Math.PI * (x / (80 * b) - c * t))),
          ).join(" L"),
      ) +
      label(250, 245, "0 m                                  6 m")
    );
  const rad = (d) => (Math.PI * d) / 180,
    ray = (angle, dir) =>
      "M250 130l" +
      112 * Math.sin(rad(angle)) +
      " " +
      dir * 112 * Math.cos(rad(angle));
  return (
    '<rect y="130" width="500" height="130" fill="#d4e9ed"/>' +
    path("M0 130H500 M250 8V252", "#94b5ae", 2) +
    path(ray(-a, -1), "#bf5c1c") +
    path(ray(u === null ? a : u, u === null ? -1 : 1)) +
    dot(250, 130, 5) +
    label(60, 35, "n₁ = " + b) +
    label(60, 232, "n₂ = " + c)
  );
}
function experiment(i) {
  const [title, desc, params, formula, prompt] = experiments[i];
  view.innerHTML =
    '<small><a href="#labs">← Labs</a> / Experiment ' +
    (i + 4) +
    "</small><h1>" +
    title +
    '</h1><div class="grid"><article><h3 id="result"></h3><svg role="img" aria-label="' +
    title +
    '" class="plot" viewBox="0 0 500 260"></svg><div class="row"><button id="default-values">Reset</button>' +
    (i === 2
      ? '<button id="again">Repeat trials</button>'
      : i === 3
        ? '<button id="wave">Play</button>'
        : "") +
    '</div><p class="example">' +
    formula +
    "</p></article><article><h2>Parameters</h2>" +
    params
      .map(
        ([title, min, max, v, step], j) =>
          "<label>" +
          title +
          ' · <output id="readout' +
          j +
          '"></output><input id="var' +
          j +
          '" type="range" min="' +
          min +
          '" max="' +
          max +
          '" value="' +
          v +
          '" step="' +
          step +
          '"></label>',
      )
      .join("") +
    "<p>" +
    prompt +
    "</p></article></div>";
  let seed = 42,
    time = 0,
    running = false,
    prev = 0;
  function update() {
    const vals = params.map((_, j) => {
      const val = el("var" + j).valueAsNumber;
      el("readout" + j).value = val;
      return val;
    });
    const m = measures(i, vals, seed);
    const [u, w, z] = m.map((n) => (n === null ? null : n.toFixed(2)));
    el("result").textContent = [
      "Acceleration " + u + " m/s² · Distance " + w + " m",
      "Current " + u + " A · Power " + w + " W",
      "Heads " + z + "% · Expected " + vals[0] + "%",
      "Speed " + u + " m/s · Period " + w + " s",
      (u === null ? "Total internal reflection" : "Refraction " + u + "°") +
        (w ? " · Critical angle " + w + "°" : ""),
    ][i];
    view.querySelector("svg").innerHTML = diagram(i, vals, m, time);
  }
  function tick(now) {
    time += (now - prev) / 1000;
    prev = now;
    update();
    frame = requestAnimationFrame(tick);
  }
  if (i === 2)
    el("again").onclick = () => {
      seed = (Math.random() * 4294967296) >>> 0;
      update();
    };
  if (i === 3)
    el("wave").onclick = () => {
      running = !running;
      el("wave").textContent = running ? "Pause" : "Play";
      if (running) {
        prev = performance.now();
        frame = requestAnimationFrame(tick);
      } else cancelAnimationFrame(frame);
    };
  params.forEach((_, j) => (el("var" + j).oninput = update));
  el("default-values").onclick = () => {
    if (running) el("wave").click();
    params.forEach((p, j) => (el("var" + j).value = p[3]));
    seed = 42;
    time = 0;
    update();
  };
  update();
}
if (typeof module !== "undefined")
  module.exports = { experiments, measures, diagram };
function thumbnail(i) {
  const drawings = [
    '<path d="M50 145H450M250 20V240" stroke="#a1b7a8" stroke-width="3"/><path d="M120 20Q250 410 380 20" fill="none" stroke="#13745f" stroke-width="7"/><circle cx="250" cy="215" r="12" fill="#e6974c"/>',
    '<path d="M32 210H465" stroke="#7aaba1" stroke-width="4"/><path d="M50 210Q240 -130 430 210" stroke="#147762" fill="none" stroke-width="6" stroke-dasharray="11 6"/><circle cx="240" cy="40" r="14" fill="#e88743"/>',
    '<path d="M175 32H320M250 32L335 196" stroke="#154736" stroke-width="7"/><path d="M165 196Q250 242 335 196" stroke="#549984" stroke-width="5" fill="none" stroke-dasharray="7 6"/><circle cx="335" cy="196" r="25" fill="#ef9853"/>',
  ];
  if (i >= 3) {
    const values = experiments[i - 3][2].map((p) => p[3]);
    drawings[i] = diagram(i - 3, values, measures(i - 3, values), 0);
  }
  return (
    '<svg viewBox="0 0 500 260" aria-hidden="true">' + drawings[i] + "</svg>"
  );
}
