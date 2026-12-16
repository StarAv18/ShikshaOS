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
