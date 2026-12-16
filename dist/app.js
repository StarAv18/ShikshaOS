const $ = (s) => document.querySelector(s),
  id = (s) => $("#" + s),
  fields = ["a", "h", "k"].map(id);
let a,
  h,
  k,
  x,
  n = 0,
  done = false,
  stats = [0, 0];
try {
  const v = JSON.parse(localStorage.getItem("practice"));
  if (
    Array.isArray(v) &&
    v.length === 2 &&
    v.every(Number.isSafeInteger) &&
    v[0] >= 0 &&
    v[0] <= v[1]
  )
    stats = v;
} catch {}
function score() {
  const [right, total] = stats;
  id("score").textContent = right + " / " + total;
  $("progress").value = total ? right / total : 0;
  id("tip").textContent = total
    ? right / total < 0.7
      ? "Review subtraction before squaring."
      : "Try a negative value of a next."
    : "Your first answer counts toward accuracy.";
  try {
    localStorage.setItem("practice", JSON.stringify(stats));
  } catch {}
}
function draw() {
  if (+fields[0].value === 0) fields[0].value = a > 0 ? -1 : 1;
  [a, h, k] = fields.map((f) => +f.value);
  fields.forEach(
    (f, i) =>
      (f.parentNode.firstChild.nodeValue =
        ["a", "h", "k"][i] + " = " + f.value),
  );
  id("eq").textContent = equation(a, h, k);
  let g = "";
  for (let i = -11; i <= 11; i++)
    g +=
      '<path stroke="' +
      (i ? "#dde8df" : "#79928c") +
      '" d="M' +
      (280 + i * 25) +
      " 0v300 M0 " +
      (150 + i * 25) +
      'h560"/>';
  const Y = (t) => 150 - 25 * value(a, h, k, t);
  $("svg").innerHTML =
    g +
    '<path d="M0 ' +
    Y(-11.2) +
    " Q280 " +
    (2 * Y(0) - (Y(-11.2) + Y(11.2)) / 2) +
    " 560 " +
    Y(11.2) +
    '" stroke="#16846b" stroke-width="4" fill="none"/><circle cx="' +
    (280 + h * 25) +
    '" cy="' +
    Y(h) +
    '" r="7" fill="#ff9e50" stroke="#153f36"/><text x="' +
    (292 + h * 25) +
    '" y="' +
    (Y(h) - 8) +
    '" font-size="19">(' +
    h +
    ", " +
    k +
    ')</text><text x="540" y="142">x</text><text x="290" y="18">y</text>';
  explain();
  x = h + [0, 1, -2, 3, -1, 2, -3][n % 7];
  updateQuestion();
  done = false;
  id("answer").value = "";
  id("response").textContent = "";
  id("next").hidden = true;
  $("form button").disabled = false;
}
function explain() {
  id("explain").textContent =
    (id("lang").value === "English"
      ? "At x = " + h + ", the squared term is zero. The vertex is "
      : id("lang").selectedIndex === 2
        ? "x = " + h + " पर वर्ग वाला पद शून्य है। शीर्ष है "
        : "Jab x = " + h + ", square wala term zero hai. Turning point hai ") +
    "(" +
    h +
    ", " +
    k +
    "). " +
    (id("lang").selectedIndex === 2
      ? a > 0
        ? "∪ न्यूनतम"
        : "∩ अधिकतम"
      : a > 0
        ? "∪ Minimum"
        : "∩ Maximum");
}
function updateQuestion() {
  id("q").textContent = [
    "When x = " + x + ", what is y?",
    "x = " + x + " par y kya hai?",
    "x = " + x + " पर y का मान क्या है?",
  ][id("lang").selectedIndex];
}
$("form").onsubmit = (e) => {
  e.preventDefault();
  if (done || !Number.isFinite(id("answer").valueAsNumber)) return;
  done = true;
  const y = value(a, h, k, x),
    ok = id("answer").valueAsNumber === y;
  stats[1]++;
  if (ok) stats[0]++;
  score();
  id("response").textContent =
    (ok ? "Correct! " : "Review this step. ") +
    a +
    " × (" +
    (x - h) +
    ")² + (" +
    k +
    ") = " +
    y;
  id("next").hidden = false;
  $("form button").disabled = true;
};
fields.forEach((f) => (f.oninput = draw));
id("lang").onchange = () => {
  explain();
  updateQuestion();
};
id("next").onclick = () => {
  n++;
  draw();
  id("answer").focus();
};
id("clear").onclick = () => {
  stats = [0, 0];
  score();
  draw();
};
id("reset").onclick = () => {
  if (location.hash) {
    try {
      history.replaceState(null, "", location.href.split("#")[0]);
    } catch {
      location.hash = "";
    }
  }
  fields.forEach((f) => (f.value = f.defaultValue));
  n = 0;
  draw();
};
function startGraph() {
  const plot = graphFromHash(location.hash);
  if (plot) fields.forEach((f) => (f.value = String(plot[f.id])));
  n = 0;
  draw();
  if (!plot && location.hash)
    id("response").textContent = "Invalid graph settings. Use the sliders.";
}
window.addEventListener("hashchange", startGraph);
startGraph();
score();
