const { JSDOM, ResourceLoader, VirtualConsole } = require("jsdom");
const { pathToFileURL, fileURLToPath } = require("node:url");
const { resolve, sep } = require("node:path");
const assert = require("node:assert/strict");
const root = resolve(process.argv[2] || "dist");
let external = 0;
class DiskOnly extends ResourceLoader {
  fetch(url, opts) {
    if (
      !url.startsWith("file:") ||
      !fileURLToPath(url).startsWith(root + sep)
    ) {
      external++;
      throw Error("Unexpected network resource");
    }
    return super.fetch(url, opts);
  }
}
async function check() {
  for (const page of ["index.html", "algebra.html"]) {
    const errors = [];
    const v = new VirtualConsole();
    v.on("jsdomError", (e) => errors.push(e.message));
    const dom = await JSDOM.fromFile(resolve(root, page), {
      runScripts: "dangerously",
      resources: new DiskOnly(),
      virtualConsole: v,
      beforeParse: (w) => (w.scrollTo = () => {}),
      pretendToBeVisual: true,
    });
    const w = dom.window,
      d = w.document;
    if (d.readyState !== "complete")
      await new Promise((resolve) =>
        w.addEventListener("load", resolve, { once: true }),
      );
    assert.deepEqual(errors, []);
    if (page === "index.html") {
      d.querySelector(".examples button").click();
      assert.match(d.querySelector("#results").textContent, /12 m\/s/);
      w.location.hash = "labs";
      w.onhashchange();
      assert.equal(d.querySelectorAll(".lab-cards article").length, 8);
      w.location.hash = "practice/1";
      w.onhashchange();
      d.querySelector("#answer").value = "-3";
      d.querySelector("#solve").requestSubmit();
      assert.match(d.querySelector("#feedback").textContent, /Correct/);
    } else {
      assert.equal(
        d.querySelector("header a").href,
        pathToFileURL(resolve(root, "index.html")).href,
      );
      assert.match(d.querySelector("#eq").textContent, /²/);
    }
    assert.deepEqual(errors, []);
    w.close();
  }
  assert.equal(external, 0);
  console.log(
    "Local-file lessons, practice, lab gallery and algebra loaded without external resources",
  );
}
check().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
