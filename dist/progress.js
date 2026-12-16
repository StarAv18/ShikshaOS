// Ordered attempts. Old three-column exports used a per-topic counter as the item seed.
function parseHistory(text) {
  if (typeof text !== "string" || text.length > 2000000) throw Error();
  const rows = JSON.parse(text);
  if (!Array.isArray(rows) || rows.length > 40000) throw Error();
  const counts = Array(10).fill(0),
    now = Date.now();
  return rows.map((row, index) => {
    if (!Array.isArray(row) || ![3, 5].includes(row.length)) throw Error();
    const [i, ok, t, n = counts[i], id = index + 1] = row;
    if (
      !Number.isInteger(i) ||
      i < 0 ||
      i >= 10 ||
      typeof ok !== "boolean" ||
      !Number.isSafeInteger(t) ||
      t < 0 ||
      t > now ||
      !Number.isInteger(n) ||
      n < 0 ||
      n > counts[i] ||
      id !== index + 1
    )
      throw Error();
    counts[i]++;
    return [i, ok, t, n, id];
  });
}
function tracker(store) {
  let data = [],
    saved = true,
    snapshot = null,
    damaged = false;
  try {
    snapshot = store.load() ?? null;
    if (snapshot !== null) data = parseHistory(snapshot);
  } catch {
    saved = false;
    damaged = snapshot !== null;
  }
  function write(rows, replace = false) {
    if (damaged && !replace) throw Error();
    if ((store.load() ?? null) !== snapshot) throw Error();
    const value = JSON.stringify(rows);
    store.save(value);
    snapshot = value;
    damaged = false;
    saved = true;
  }
  function persist() {
    try {
      write(data);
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
    reviews(graph) {
      const pending = new Map();
      for (const [i, ok, time] of data) {
        if (ok) {
          if (pending.has(i) && pending.get(i).due <= time) pending.delete(i);
          continue;
        }
        for (const prior of graph[i]) {
          if (!pending.has(prior))
            pending.set(prior, {
              i: prior,
              due: time + 86400000,
              topics: new Set(),
            });
          pending.get(prior).topics.add(i);
        }
      }
      return [...pending.values()]
        .map((r) => ({ ...r, topics: [...r.topics] }))
        .sort((a, b) => a.due - b.due || a.i - b.i);
    },
    lastTopic: () => data.at(-1)?.[0],
    missed() {
      const open = new Map();
      for (const [i, ok, , n] of data) {
        const key = i + "-" + n;
        if (ok) open.delete(key);
        else open.set(key, { i, n });
      }
      return [...open.values()].sort((a, b) => a.i - b.i);
    },
    record(i, ok, n = summary(i).total) {
      if (
        !Number.isInteger(i) ||
        i < 0 ||
        i >= 10 ||
        typeof ok !== "boolean" ||
        !Number.isInteger(n) ||
        n < 0 ||
        n > summary(i).total
      )
        throw Error();
      if (data.length >= 40000) return false;
      data.push([i, ok, Date.now(), n, data.length + 1]);
      persist();
      return true;
    },
    restore(text, approve) {
      const rows = parseHistory(text);
      if (!rows.length) throw Error();
      if (!approve(rows.length, data.length)) return false;
      write(rows, true);
      data = rows;
      return true;
    },
    clear() {
      data = [];
      try {
        write(data, true);
      } catch {
        saved = false;
      }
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
// Generate the actual answers underlying this synthetic classroom's scores.
const teachingMoves = [
  [
    "Sign reversed",
    "Draw a number line. Subtracting a negative moves to the right.",
  ],
  [
    "Negative input became positive",
    "Substitute in brackets, then multiply before adding.",
  ],
  [
    "Negative square",
    "Write both negative factors and check the product sign.",
  ],
  [
    "Forgot the vertical shift",
    "Circle the constant left after the bracket becomes zero.",
  ],
  [
    "Added the constants",
    "Multiply the two constant terms before expanding the rest.",
  ],
  [
    "Reported distance as speed",
    "Draw equal one-second intervals and split the total distance.",
  ],
  [
    "Reported the velocity change",
    "Divide the velocity change by the two-second interval.",
  ],
  [
    "Used time instead of time squared",
    "Compare the distance after one second and two seconds.",
  ],
  [
    "Forgot to divide by gravity",
    "Write the range formula with units and cancel one factor of acceleration.",
  ],
  [
    "Multiplied the period by four",
    "Sketch the square-root relationship. The period doubles.",
  ],
];
function classroom(group, makeQuiz) {
  const rows = cohort(group).map((row, j) => {
    const attempts = Array.from({ length: 10 }, (_, offset) => {
      const i = (row.topic + offset) % 10,
        n = 1 + ((j + offset) % 4);
      const [question, expected] = makeQuiz(i, n);
      const a = 2 + (n % 8),
        b = 1 + ((n + Math.floor(n / 8)) % 5);
      const wrong = [
        a - b,
        2 * a + b,
        -a * a,
        0,
        a + b,
        a * b,
        2 * a,
        5 * a,
        100 * a * a,
        4 * a,
      ][i];
      const missed = offset < 10 - row.right;
      const entered = missed ? wrong : expected;
      return { i, n, question, expected, entered, ok: entered === expected };
    });
    return { ...row, attempts, right: attempts.filter((t) => t.ok).length };
  });
  const counts = teachingMoves
    .map(([title, move], i) => {
      const evidence = rows.flatMap((r) =>
        r.attempts
          .filter((a) => a.i === i && !a.ok)
          .map((a) => ({ ...a, label: r.label })),
      );
      return { i, title, move, evidence };
    })
    .filter((c) => c.evidence.length)
    .sort((a, b) => b.evidence.length - a.evidence.length || a.i - b.i);
  return {
    rows,
    counts,
    weekly: rows.filter((r) => r.gap < 7).length,
    total: rows.reduce((n, r) => n + r.attempts.length, 0),
  };
}

if (typeof module !== "undefined") module.exports.classroom = classroom;
