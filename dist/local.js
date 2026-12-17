// The static hosted build never offers or contacts a local inference endpoint.
function localTutor(form, query) {
  const session = document.querySelector('meta[name="local-session"]')?.content;
  if (!session || location.hostname !== "127.0.0.1") return;
  const controls = document.createElement("div");
  controls.innerHTML =
    '<p class="muted">Local mode · Questions stay on this computer. Check model drafts against your source notes.</p><div class="row"><button id="follow">Ask local model</button><button id="cancel-ask" disabled>Cancel</button></div><p role="status" id="local-response"></p>';
  form.after(controls);
  const follow = controls.querySelector("#follow"),
    cancel = controls.querySelector("#cancel-ask"),
    status = controls.querySelector("#local-response");
  let job,
    revision = 0;
  query.addEventListener("input", () => {
    revision++;
    job?.abort();
    status.textContent = "";
  });
  cancel.onclick = () => job?.abort();
  follow.onclick = async () => {
    const question = query.value.trim();
    if (!question) {
      query.focus();
      return;
    }
    const turn = revision;
    job = new AbortController();
    const timer = setTimeout(() => job.abort(), 48000);
    const leave = () => job.abort();
    window.addEventListener("hashchange", leave, { once: true });
    cancel.disabled = false;
    follow.disabled = true;
    status.textContent = "Checking locally…";
    const start = performance.now();
    try {
      const response = await fetch("/ask", {
        method: "POST",
        mode: "same-origin",
        redirect: "error",
        credentials: "omit",
        headers: {
          "Content-Type": "application/json",
          "X-Studio-Session": session,
        },
        signal: job.signal,
        body: JSON.stringify({ question }),
      });
      if (!response.ok) throw Error();
      const data = await response.json();
      if (turn !== revision || job.signal.aborted) return;
      status.textContent =
        data.answer +
        " · " +
        ((performance.now() - start) / 1000).toFixed(1) +
        " s";
    } catch {
      if (turn !== revision) return;
      status.textContent = job.signal.aborted
        ? "Display cancelled. Local computation may finish in the background."
        : "Local model unavailable. Try lesson search instead.";
    } finally {
      clearTimeout(timer);
      window.removeEventListener("hashchange", leave);
      follow.disabled = false;
      cancel.disabled = true;
    }
  };
}
