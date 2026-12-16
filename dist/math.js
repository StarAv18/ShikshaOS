function value(a, h, k, x) {
  return a * (x - h) ** 2 + k;
}
function equation(a, h, k) {
  return (
    "y = " +
    (a === 1 ? "" : a === -1 ? "−" : a) +
    (h ? "(x " + (h > 0 ? "−" : "+") + " " + Math.abs(h) + ")" : "x") +
    "²" +
    (k ? (k > 0 ? " + " : " − ") + Math.abs(k) : "")
  );
}
if (typeof module !== "undefined") module.exports = { value, equation };

// Accept one declarative lab action. Never interpret a model string as code.
function quadraticAction(candidate) {
  if (
    !candidate ||
    typeof candidate !== "object" ||
    Array.isArray(candidate) ||
    Object.keys(candidate).sort().join(",") !== "a,action,h,k" ||
    candidate.action !== "setQuadratic"
  )
    return null;
  const { a, h, k } = candidate;
  if (
    ![a, h, k].every(Number.isInteger) ||
    a === 0 ||
    Math.abs(a) > 3 ||
    Math.abs(h) > 4 ||
    Math.abs(k) > 3
  )
    return null;
  return { action: "setQuadratic", a, h, k };
}
function parseParabola(raw) {
  if (typeof raw !== "string" || raw.length > 250) return null;
  const text = raw
    .toLowerCase()
    .replace(/−/g, "-")
    .replace(/²/g, "^2")
    .replace(/[०-९]/g, (d) => String(d.charCodeAt(0) - 2406));
  const m =
    /^\s*(?:graph\s+)?y\s*=\s*([+-]?)\s*(\d?)\s*(?:\(\s*x\s*([+-])\s*(\d)\s*\)|x)\s*\^2(?:\s*([+-])\s*(\d))?\s*$/.exec(
      text,
    );
  if (!m) return null;
  return quadraticAction({
    action: "setQuadratic",
    a: (m[1] === "-" ? -1 : 1) * Number(m[2] || 1),
    h: (m[3] === "+" ? -1 : 1) * Number(m[4] || 0),
    k: (m[5] === "-" ? -1 : 1) * Number(m[6] || 0),
  });
}
function graphLink(input) {
  const q = quadraticAction(input);
  return q ? "algebra.html#plot/" + [q.a, q.h, q.k].join("/") : null;
}
function graphFromHash(hash) {
  const match = /^#plot\/(-?\d)\/(-?\d)\/(-?\d)$/.exec(hash);
  return match
    ? quadraticAction({
        action: "setQuadratic",
        a: +match[1],
        h: +match[2],
        k: +match[3],
      })
    : null;
}
if (typeof module !== "undefined")
  Object.assign(module.exports, {
    quadraticAction,
    parseParabola,
    graphLink,
    graphFromHash,
  });
