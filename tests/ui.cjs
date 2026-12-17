// DOM-level component tests. Browser and OS integration are separate.
const { JSDOM } = require("jsdom"),
  fs = require("node:fs"),
  assert = require("node:assert/strict");
function mount(page, deny = false) {
  const doc = new JSDOM(fs.readFileSync("dist/" + page, "utf8"), {
    url: "https://example.org/",
    runScripts: "outside-only",
    pretendToBeVisual: true,
  });
  const w = doc.window;
  w.scrollTo = () => {};
  if (deny)
    Object.defineProperty(w, "localStorage", {
      get() {
        throw Error("denied");
      },
    });
  const scripts = [...w.document.querySelectorAll("script[src]")].map((n) =>
    fs.readFileSync("dist/" + n.getAttribute("src"), "utf8"),
  );
  w.eval(scripts.join("\n;\n"));
  return w;
}
for (const denied of [false, true]) {
  const w = mount("index.html", denied),
    d = w.document,
    $ = (id) => d.getElementById(id);
  const go = (hash) => {
    w.location.hash = hash;
    w.onhashchange();
  };
  $("query").value = "jhula";
  $("ask").requestSubmit();
  assert.match($("results").textContent, /Pendulum/);
  $("query").value = "<img src=x onerror=alert(1)>";
  $("ask").requestSubmit();
  assert(!$("results").querySelector("img"));
  $("language").selectedIndex = 2;
  $("language").onchange();
  go("lesson/3");
  assert.match(d.body.textContent, /शीर्ष/);
  go("practice/3");
  $("answer").value = 1;
  $("solve").requestSubmit();
  assert.equal($("tally").textContent, "1 / 1 correct");
  $("next").click();
  $("answer").value = 999;
  $("solve").requestSubmit();
  go("progress");
  assert.match(d.body.textContent, /1 correct in 2/);
  go("class");
  $("swap").click();
  assert.match(d.body.textContent, /Class B/);
  assert(!d.body.textContent.includes("1 correct in 2"));
  for (const kind of ["flight", "swing"]) {
    go(kind);
    const before = $("metrics").textContent;
    $("moon").click();
    assert.notEqual(before, $("metrics").textContent);
    $("run").click();
    $("reset").click();
    assert.equal(before, $("metrics").textContent);
  }
  go("settings");
  w.confirm = () => true;
  $("clear").click();
  go("progress");
  assert.match(d.body.textContent, /0 correct in 0/);
  w.close();
  const a = mount("algebra.html", denied);
  a.document.querySelector("input[type=number]").value = -1;
  a.document.querySelector("form").requestSubmit();
  assert.equal(a.document.querySelector("#score").textContent, "1 / 1");
  a.close();
}
console.log("DOM integration passed with storage enabled and denied");
{
  const w = mount("index.html"),
    d = w.document;
  d.querySelector(".examples button").click();
  assert.match(d.querySelector("#results").textContent, /12 m\/s/);
  w.location.hash = "test";
  w.onhashchange();
  for (let i = 0; i < 5; i++) {
    d.querySelector("#test-value").value = 0;
    d.querySelector("#test-entry").requestSubmit();
  }
  assert.match(d.body.textContent, /Review your work/);
  assert.equal(JSON.parse(w.localStorage.getItem("records-v1")).length, 5);
  w.close();
}
{
  const w = mount("index.html"),
    d = w.document;
  w.location.hash = "labs";
  w.onhashchange();
  assert.equal(d.querySelectorAll("article").length, 8);
  for (let i = 0; i < 5; i++) {
    w.location.hash = "experiment/" + i;
    w.onhashchange();
    const param = d.querySelector("#var0");
    param.value = param.min;
    param.oninput();
    d.querySelector("#default-values").click();
    assert.equal(param.value, param.defaultValue);
  }
  w.close();
}
{
  const w = mount("index.html"),
    d = w.document;
  w.location.hash = "insights";
  w.onhashchange();
  assert.equal(d.querySelectorAll("tbody tr").length, 4);
  const before = parseInt(d.querySelector("#chance").textContent);
  const gap = d.querySelector("#gap");
  gap.value = 12;
  gap.oninput();
  assert(parseInt(d.querySelector("#chance").textContent) > before);
  assert(!w.localStorage.getItem("records-v1"));
  w.close();
}
{
  const w = mount("index.html");
  const run = w.eval(
    "(function(){" +
      fs.readFileSync("dist/core.js", "utf8") +
      "\n" +
      fs.readFileSync("dist/notes.js", "utf8") +
      "\nreturn {noteIndex,noteMatches}})()",
  );
  const repeated = run.noteIndex("speed\rspeed\u2028speed\r\nspeed formula");
  assert.equal(run.noteMatches(repeated, "speed").length, 2);
  assert.equal(repeated[0].line, 1);
  assert.equal(repeated[1].line, 4);
  assert.throws(() => run.noteIndex("bad\0data"));
  const index = run.noteIndex("first\nTest speed formula\nगति और त्वरण");
  assert.equal(run.noteMatches(index, "speed")[0].line, 2);
  assert.equal(run.noteMatches(index, "त्वरण")[0].line, 3);
  assert.throws(() => run.noteIndex("x".repeat(250001)));
  assert.equal(run.noteMatches(index, "voltage").length, 0);
  assert.equal(w.document.querySelector("#follow"), null);
  w.close();
}

async function recovery() {
  const w = mount("index.html"),
    d = w.document,
    get = (id) => d.getElementById(id);
  const go = (path) => {
    w.location.hash = path;
    w.onhashchange();
  };
  go("practice/3");
  const question = get("question").textContent;
  get("answer").value = 999;
  get("solve").requestSubmit();
  go("learn");
  assert.match(get("revisit").textContent, /Squares/);
  go("retry");
  assert.equal(get("question").textContent, question);
  get("answer").value = 1;
  get("solve").requestSubmit();
  go("progress");
  assert(!get("revisit"));
  assert.match(d.body.textContent, /1 correct in 2/);
  go("settings");
  w.confirm = () => true;
  const input = get("restore");
  let body = "[[5,false,1]]";
  Object.defineProperty(input, "files", {
    value: [{ size: 32, text: async () => body }],
  });
  await input.onchange();
  assert.match(get("notice").textContent, /restored/);
  body = '[[5,"<img>",1]]';
  await input.onchange();
  assert.match(get("notice").textContent, /kept/);
  go("progress");
  assert.match(get("revisit").textContent, /Average speed/);
  go("class");
  assert(!get("revisit"));
  w.close();
  console.log("Retry, restore and rejected import passed");
}
recovery().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});

{
  const w = mount("index.html"),
    d = w.document;
  const ask = (q) => {
    d.getElementById("query").value = q;
    d.getElementById("ask").requestSubmit();
    return d.getElementById("results");
  };
  const found = ask("turning point");
  assert.match(found.textContent, /Edition 1 · Card 04/);
  assert.deepEqual(
    [...found.querySelectorAll("a")].map((a) => a.hash),
    ["#lesson/3", "#lesson/2", "#lesson/1"],
  );
  d.getElementById("language").selectedIndex = 2;
  d.getElementById("language").onchange();
  assert.match(d.getElementById("results").textContent, /शीर्ष/);
  assert.match(ask("७ का वर्ग क्या है?").textContent, /49/);
  assert.match(ask("speed of light").textContent, /do not cover/);
  w.close();
}

{
  const w = mount("index.html"),
    d = w.document,
    get = (id) => d.getElementById(id);
  get("query").value = "y = (x − 3)² − 1";
  get("ask").requestSubmit();
  const link = get("results").querySelector("a");
  assert.equal(link.getAttribute("href"), "algebra.html#plot/1/3/-1");
  assert.match(get("results").textContent, / = 0/);
  get("query").value = "y=0x²";
  get("ask").requestSubmit();
  assert(!get("results").querySelector("a"));
  w.location.hash = "practice/3";
  w.onhashchange();
  get("answer").value = "999";
  get("solve").requestSubmit();
  w.location.hash = "progress";
  w.onhashchange();
  assert.equal(get("review-plan").querySelectorAll("a").length, 2);
  const before = w.localStorage.getItem("records-v1");
  w.location.hash = "class";
  w.onhashchange();
  const first = d.querySelector(".intervention");
  first.querySelector("summary").click();
  assert(first.open);
  assert.match(first.textContent, /A-\d+/);
  get("swap").click();
  assert.match(get("class-total").textContent, /120 attempts · 7 active/);
  assert(!d.querySelector(".intervention[open]"));
  assert(!d.body.textContent.includes("A-"));
  assert.equal(before, w.localStorage.getItem("records-v1"));
  w.close();
  const a = mount("algebra.html"),
    doc = a.document;
  a.location.hash = "plot/1/3/-1";
  a.dispatchEvent(new a.HashChangeEvent("hashchange"));
  assert.equal(doc.getElementById("eq").textContent, "y = (x − 3)² − 1");
  doc.getElementById("answer").value = "-1";
  doc.querySelector("form").requestSubmit();
  doc.getElementById("lang").selectedIndex = 2;
  doc.getElementById("lang").onchange();
  assert.match(doc.getElementById("explain").textContent, /शीर्ष/);
  assert(doc.querySelector("form button").disabled);
  assert.equal(doc.getElementById("score").textContent, "1 / 1");
  a.close();
}
{
  const w = mount("index.html", true),
    get = (id) => w.document.getElementById(id);
  const patterns = JSON.parse(
    require("node:child_process").execFileSync(
      "python",
      [
        "-c",
        "import json,sys;sys.path.insert(0,'companion');from formulas import EXAMPLES,HINDI_EXAMPLES;print(json.dumps(EXAMPLES+HINDI_EXAMPLES))",
      ],
      { encoding: "utf8" },
    ),
  );
  const select = get("formula-examples");
  assert.deepEqual(
    [...select.options].slice(1).map((o) => o.value),
    patterns,
  );
  const expected = [
    "7",
    "-5",
    "16",
    "(3, 5)",
    "(x+3) × (x+2)",
    "12 m/s",
    "-4 m/s²",
    "20 m",
    "10 m",
    "2.00709 s",
  ];
  for (const [j, value] of patterns.entries()) {
    const i = j % 10;
    select.value = value;
    select.onchange();
    assert.equal(get("query").value, value);
    assert.equal(get("results").textContent, "");
    get("ask").requestSubmit();
    const r = get("results");
    assert.ok(
      r.querySelector("li:last-child").textContent.endsWith(expected[i]),
      value,
    );
    assert.ok(r.querySelector('a[href="#lesson/' + i + '"]'), value);
    if (i === 3) assert(!r.querySelector('a[href*="#plot/"]'));
  }
  get("query").value = "शीर्ष y = २(x - ३)^2 + २";
  get("ask").requestSubmit();
  assert(get("results").querySelector('a[href="algebra.html#plot/2/3/2"]'));
  w.close();
  console.log(
    "All 20 desktop templates passed in the browser with storage blocked",
  );
}
