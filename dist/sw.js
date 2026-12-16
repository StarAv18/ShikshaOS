const name = "shiksha-pack-v5";
const paths = [
  "./",
  "index.html",
  "algebra.html",
  "app.js",
  "math.js",
  "studio.js",
  "coach.js",
  "experiments.js",
  "benchmark.js",
  "insights.js",
  "local.js",
  "notes.js",
  "core.js",
  "progress.js",
  "voice.js",
  "physics.js",
  "style.css",
  "icon.svg",
  "app.webmanifest",
].map((p) => new URL(p, self.location.href).href);
self.addEventListener("install", (event) =>
  event.waitUntil(
    (async () => {
      const cache = await caches.open(name);
      for (const path of paths) {
        const response = await fetch(path, {
          redirect: "error",
          credentials: "omit",
        });
        if (
          !response.ok ||
          response.headers.has("www-authenticate") ||
          /private|no-store/.test(response.headers.get("cache-control") || "")
        )
          throw Error("Requires online access");
        await cache.put(path, response);
      }
    })(),
  ),
);
self.addEventListener("activate", (event) =>
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys())
        if (key.startsWith("shiksha-pack-") && key !== name)
          await caches.delete(key);
      await self.clients.claim();
    })(),
  ),
);
self.addEventListener("fetch", (event) => {
  if (event.request.method === "GET" && paths.includes(event.request.url))
    event.respondWith(
      caches
        .open(name)
        .then(
          async (cache) =>
            (await cache.match(event.request)) || fetch(event.request),
        ),
    );
});
