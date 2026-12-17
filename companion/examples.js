// Only served inside the loopback studio.
(() => {
  const session = document.querySelector('meta[name="local-session"]').content;
  function attach() {
    if (!window.document) return;
    const follow = document.getElementById("follow");
    if (!follow || document.getElementById("worked")) return;
    const field = document.getElementById("query");
    const bar = document.createElement("div");
    bar.className = "row";
    const solve = document.createElement("button");
    solve.type = "button";
    solve.textContent = "Solve offline · हल करें";
    const result = document.createElement("p");
    result.setAttribute("role", "status");
    result.id = "worked";
    let sequence = 0;
    field.addEventListener("input", () => {
      sequence++;
      result.textContent = "";
    });
    solve.onclick = async () => {
      const question = field.value.trim();
      if (!question) return field.focus();
      const id = ++sequence;
      result.textContent = "…";
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 4000);
      try {
        const res = await fetch("/solve", {
          method: "POST", mode: "same-origin", credentials: "omit",
          redirect: "error", signal: controller.signal,
          headers: {"Content-Type":"application/json","X-Studio-Session":session},
          body: JSON.stringify({question}),
        });
        if (!res.ok) throw Error(String(res.status));
        const data = await res.json();
        if (id === sequence && question === field.value.trim())
          result.textContent = data.answer || "Choose a pattern and change only the numbers. उदाहरण चुनें और सिर्फ़ संख्याएँ बदलें।";
      } catch {
        if (id === sequence) result.textContent = "Check the local studio and retry. फिर प्रयास करें।";
      } finally {
        clearTimeout(timer);
      }
    };
    solve.id = "offline-solve";
    bar.append(solve);
    follow.parentElement.parentElement.before(bar, result);
  }
  attach();
  window.addEventListener("hashchange", attach);
  new MutationObserver(attach).observe(document.body, {childList:true,subtree:true});
})();
