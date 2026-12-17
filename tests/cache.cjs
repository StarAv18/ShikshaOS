const { readFileSync, readdirSync } = require("node:fs"),
  vm = require("node:vm"),
  assert = require("node:assert/strict"),
  test = require("node:test");
const root = "http://127.0.0.1:8080/";
function harness(header) {
  let online = true;
  const callbacks = {},
    data = new Map(),
    self = {
      addEventListener: (e, fn) => (callbacks[e] = fn),
      location: { href: root + "sw.js" },
      clients: { claim: async () => {} },
    };
  const cache = {
    match: async (r) => data.get(typeof r === "string" ? r : r.url),
    put: async (url, r) => data.set(url, r),
  };
  const deleted = [];
  let current;
  const caches = {
    open: async (key) => {
      current = key;
      return cache;
    },
    keys: async () => ["other", "shiksha-pack-v1", current],
    delete: async (key) => deleted.push(key),
  };
  const fetch = async (url, opts) => {
    assert(online);
    assert.equal(opts.credentials, "omit");
    const file = new URL(url).pathname.slice(1) || "index.html";
    return new Response(readFileSync("dist/" + file), {
      headers: { "cache-control": header },
    });
  };
  vm.runInNewContext(readFileSync("dist/sw.js", "utf8"), {
    URL,
    self,
    caches,
    fetch,
  });
  function event(name, url, method = "GET") {
    let result;
    const put = (p) => {
      result = p;
    };
    callbacks[name]({
      waitUntil: put,
      respondWith: put,
      request: { url, method },
    });
    return result;
  }
  return { event, deleted, disconnect: () => (online = false) };
}
test("offline simulation covers every static asset and excludes dynamic requests", async () => {
  const { event, deleted, disconnect } = harness("public");
  await event("install");
  await event("activate");
  assert.deepEqual(deleted, ["shiksha-pack-v1"]);
  disconnect();
  for (const p of readdirSync("dist").filter((x) => x !== "sw.js")) {
    const r = await event("fetch", root + p);
    assert.equal(await r.text(), readFileSync("dist/" + p, "utf8"));
  }
  assert.equal(await (await event("fetch", root + "#settings")).text(),
    readFileSync("dist/index.html", "utf8"));
  assert.equal(event("fetch", root + "?other=1#settings"), undefined);
  assert.equal(event("fetch", root + "ask", "POST"), undefined);
  assert.equal(event("fetch", "https://example.org/"), undefined);
});
test("private and no-store responses are excluded", async () => {
  for (const value of ["private", "no-store"])
    await assert.rejects(harness(value).event("install"));
});
