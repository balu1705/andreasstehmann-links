document.addEventListener("DOMContentLoaded", () => {
  const input = document.querySelector("[data-ux-filter]");
  if (!input) return;
  const items = [...document.querySelectorAll(".ux-topic")];
  const status = document.querySelector("[data-ux-status]");
  const normalize = value => value.toLocaleLowerCase("de").normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  function filter() {
    const query = normalize(input.value.trim());
    let count = 0;
    for (const item of items) {
      const match = normalize(item.textContent).includes(query);
      item.hidden = !match;
      if (match) count++;
    }
    status.textContent = query ? (count ? count + " passende Themen" : "Keine Treffer. Versuche einen anderen Suchbegriff.") : "";
  }
  input.addEventListener("input", filter);
});
