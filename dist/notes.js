// User-supplied plain text stays in this tab and never enters the model prompt.
function noteIndex(data) {
  if (typeof data !== "string" || data.length > 250000 || data.includes("\0"))
    throw RangeError();
  const lines = data.split(/\r\n|[\n\r\u2028\u2029]/),
    seen = new Set(),
    index = [];
  lines.forEach((line, n) => {
    const pieces = line.match(/.{1,420}/gu) || [];
    for (const part of pieces) {
      if (seen.has(part)) continue;
      seen.add(part);
      const terms = new Set(tokens(part));
      if (terms.size) index.push({ line: n + 1, quote: part, terms });
    }
  });
  return index;
}
function noteMatches(index, q) {
  const stop = new Set([
    "a",
    "an",
    "or",
    "of",
    "is",
    "the",
    "what",
    "for",
    "in",
    "how",
    "and",
    "do",
    "to",
    "i",
    "किस",
    "है",
    "क्या",
    "ka",
    "kya",
    "hai",
  ]);
  const words = [...new Set(tokens(q))].filter((w) => !stop.has(w));
  if (!words.length) return [];
  return index
    .map((row) => ({
      line: row.line,
      quote: row.quote,
      score: words.filter((w) => row.terms.has(w)).length,
    }))
    .filter((r) => r.score >= Math.ceil(words.length / 2))
    .sort((a, b) => b.score - a.score || a.line - b.line)
    .slice(0, 3);
}
let loadedNotes = [],
  nameOfNotes = "",
  reading = 0;
function notesPanel() {
  const content = document.createElement("details");
  content.innerHTML =
    '<summary>Search your own notes</summary><p class="muted">Choose a licensed .txt or .md file up to 250 KB. Keep personal details out. This tab searches exact words and shows original excerpts. Nothing is sent to a model.</p><input type="file" id="file-in" accept=".txt,.md" aria-label="Study notes"><p id="name-notes" role="status"></p><button id="forget">Remove notes</button><div id="excerpts"></div>';
  el("results").before(content);
  const input = el("file-in"),
    name = el("name-notes"),
    target = el("excerpts");
  name.textContent = nameOfNotes;
  content.open = !!loadedNotes.length;
  const clear = () => {
    reading++;
    loadedNotes = [];
    nameOfNotes = "";
    name.textContent = "";
    target.replaceChildren();
  };
  input.onchange = async () => {
    const file = input.files[0];
    if (!file) return;
    clear();
    const turn = reading;
    try {
      if (file.size > 250000 || !/\.(txt|md)$/i.test(file.name)) throw Error();
      const data = await file.text();
      if (turn !== reading || !input.isConnected) return;
      loadedNotes = noteIndex(data);
      if (!loadedNotes.length) throw Error();
      nameOfNotes = file.name;
      name.textContent = nameOfNotes;
      showNotes(el("query").value);
    } catch {
      if (turn !== reading || !input.isConnected) return;
      name.textContent = "Select a nonempty plain-text file up to 250 KB.";
    }
  };
  el("forget").onclick = () => {
    clear();
    input.value = "";
    name.textContent = "Notes removed from this tab.";
  };
}
function showNotes(query) {
  if (!loadedNotes.length) return;
  const target = el("excerpts");
  target.replaceChildren();
  const results = noteMatches(loadedNotes, query);
  if (!results.length) {
    target.textContent = "No matching passage in your file.";
    return;
  }
  for (const hit of results) {
    const p = document.createElement("p");
    p.className = "excerpt";
    p.textContent = "Line " + hit.line + " · " + hit.quote;
    target.append(p);
  }
}
if (typeof module !== "undefined") module.exports = { noteIndex, noteMatches };
