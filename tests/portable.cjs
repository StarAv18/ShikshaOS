// Exercise the running Python server or its packaged executable with a real HTTP client.
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { createInterface } = require("node:readline");
const { JSDOM } = require("jsdom");
const assert = require("node:assert/strict");
const { setTimeout: delay } = require("node:timers/promises");

async function check() {
  const binary = process.argv[2];
  const server = spawn(binary || "python", [
    ...(binary ? [] : ["companion/local_studio.py"]), "--port", "0", "--no-browser"
  ], { stdio: ["ignore","pipe","inherit"] });
  const lines = createInterface({input:server.stdout});
  let dom;
  const watchdog = setTimeout(() => server.kill(), 20000);
  try {
    const [url] = await Promise.race([
      once(lines, "line"),
      once(server, "exit").then(() => { throw Error("Launch failed"); })
    ]);
    assert.match(url, /^http:\/\/127\.0\.0\.1:\d+$/);
    dom = await JSDOM.fromURL(url, {
      resources:"usable", runScripts:"dangerously", pretendToBeVisual:true,
      beforeParse(w) {
        w.AbortController = AbortController;
        w.scrollTo = () => {};
        w.fetch = (path, opts) => {
          assert.equal(path,"/solve");
          return fetch(url+path,{...opts,headers:{...opts.headers,Origin:url}});
        };
      }
    });
    const w = dom.window, d = w.document;
    if (d.readyState !== "complete")
      await new Promise(resolve => w.addEventListener("load",resolve,{once:true}));
    const picker = d.getElementById("patterns"), query = d.getElementById("query");
    assert.equal(picker.options.length,11);
    const result = d.getElementById("worked");
    for (let n=1;n<=10;n++) {
      picker.selectedIndex=n;
      picker.dispatchEvent(new w.Event("change"));
      assert.equal(query.value, picker.options[n].value);
      picker.nextElementSibling.click();
      for (let i=0;i<100 && result.textContent==="…";i++) await delay(15);
      assert.ok(result.textContent.includes("Field note "+String(n).padStart(2,"0")),result.textContent);
    }
    console.log("All ten offline patterns passed via loopback UI");
  } finally {
    clearTimeout(watchdog);
    dom?.window.close();
    lines.close();
    server.kill();
  }
}
check().catch(error => { console.error(error); process.exitCode=1; });
