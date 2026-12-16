function tracker(store) {
  let data = [],
    saved = true;
  try {
    data = JSON.parse(store.load() || "[]");
    if (
      !Array.isArray(data) ||
      !data.every(
        ([i, ok, t]) =>
          Number.isInteger(i) &&
          i >= 0 &&
          i < 10 &&
          typeof ok === "boolean" &&
          Number.isFinite(t) &&
          t >= 0 &&
          t <= Date.now(),
      )
    )
      data = [];
  } catch {
    saved = false;
    data = [];
  }
  function write() {
    try {
      store.save(JSON.stringify(data));
    } catch {
      saved = false;
    }
  }
  function summary(i) {
    const rows = data.filter((r) => i === undefined || r[0] === i);
    let p = 0.5,
      right = 0,
      streak = 0;
    for (const [, ok] of rows) {
      const known = p * (ok ? 0.9 : 0.1),
        guess = (1 - p) * (ok ? 0.2 : 0.8);
      p = 0.1 + (0.9 * known) / (known + guess);
      if (ok) right++;
      streak = ok ? streak + 1 : 0;
    }
    return {
      total: rows.length,
      right,
      p: rows.length && i !== undefined ? p : null,
      due: rows.length
        ? rows.at(-1)[2] + [1, 3, 7][Math.min(2, streak)] * 86400000
        : 0,
    };
  }
  return {
    summary,
    record(i, ok) {
      data.push([i, ok, Date.now()]);
      write();
    },
    clear() {
      data = [];
      write();
    },
    persistent: () => saved,
    export: () => JSON.stringify(data),
  };
}
// Pure, synthetic classroom. No read access to the learner store.
function cohort(group) {
  if (!["A", "B"].includes(group)) throw RangeError();
  return Array.from({ length: 12 }, (_, j) => {
    const k = (j * 7 + (group === "B" ? 4 : 0)) % 13;
    return {
      label: group + "-" + String(j + 1).padStart(2, "0"),
      right: 3 + (k % 8),
      gap: k,
      topic: (k + 3) % 10,
    };
  });
}
if (typeof module !== "undefined") module.exports = { tracker, cohort };
