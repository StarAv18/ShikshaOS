function simulate(kind, v, angle, g, t) {
  if (
    ![v, angle, g, t].every(Number.isFinite) ||
    g < 1 ||
    g > 25 ||
    t < 0 ||
    angle < 1 ||
    angle > 85
  )
    throw RangeError();
  const theta = (angle * Math.PI) / 180;
  if (kind === "flight" && v >= 1 && v <= 40) {
    const duration = (2 * v * Math.sin(theta)) / g,
      range = v * Math.cos(theta) * duration,
      peak = (g * duration ** 2) / 8;
    const time = t % duration;
    return {
      duration,
      range,
      peak,
      x: v * Math.cos(theta) * time,
      y: (g * time * (duration - time)) / 2,
    };
  }
  if (kind === "swing" && angle <= 12 && v >= 0.25 && v <= 3) {
    const duration = 2 * Math.PI * Math.sqrt(v / g);
    return { duration, phi: theta * Math.cos(t * Math.sqrt(g / v)) };
  }
  throw RangeError();
}
if (typeof module !== "undefined") module.exports = simulate;
