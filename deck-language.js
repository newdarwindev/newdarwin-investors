(() => {
  const selector = document.getElementById("deck-language-select");
  const control = document.getElementById("deck-language");
  const fallback = document.getElementById("deck-language-links");
  if (!selector || !control || !fallback) return;
  const pages = new Set(["deck.html", "deck-ru.html", "deck-zh-hans.html", "deck-es.html", "deck-ja.html"]);
  const current = new URL(window.location.href).pathname.split("/").pop();
  if (pages.has(current)) selector.value = current;
  control.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!pages.has(selector.value) || selector.value === current) return;
    const destination = new URL(selector.value, window.location.href);
    destination.hash = window.location.hash;
    window.location.assign(destination.href);
  });
  control.hidden = false;
  fallback.hidden = true;
})();
