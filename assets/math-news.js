(function () {
  "use strict";
  function prettyDate(iso) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || "")) return "";
    const d = new Date(iso + "T12:00:00Z");
    return Number.isNaN(d.getTime()) ? "" : d.toLocaleDateString("en-US", {year:"numeric",month:"short",day:"numeric",timeZone:"UTC"});
  }
  function createArticle(item, index) {
    if (!item || typeof item.url !== "string" || !/^https:\/\//i.test(item.url)) return null;
    const card = document.createElement("a");
    card.href = item.url;
    card.target = "_blank";
    card.rel = "noopener noreferrer";
    card.className = "math-news-card";
    const num = document.createElement("span");
    num.className = "math-news-number";
    num.textContent = String(index + 1).padStart(2, "0") + " / MATH NEWS";
    const title = document.createElement("h3");
    title.className = "math-news-title";
    title.textContent = item.title || "Read mathematics news";
    const meta = document.createElement("span");
    meta.className = "math-news-meta";
    meta.textContent = [item.source || "", prettyDate(item.published)].filter(Boolean).join(" · ");
    const arrow = document.createElement("span");
    arrow.className = "math-news-arrow";
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "↗";
    card.append(num, title, meta, arrow);
    return card;
  }
  document.addEventListener("DOMContentLoaded", async function () {
    const containers = Array.from(document.querySelectorAll("[data-math-news-list]"));
    if (!containers.length) return;
    try {
      const res = await fetch("assets/math-news.json", {cache:"no-cache"});
      if (!res.ok) throw new Error("News file unavailable");
      const data = await res.json();
      if (!Array.isArray(data.articles) || !data.articles.length) return;
      containers.forEach(function (parent) {
        const limit = Number(parent.dataset.mathNewsLimit) || 5;
        const fragment = document.createDocumentFragment();
        let count = 0;
        for (const item of data.articles) {
          const card = createArticle(item, count);
          if (card) {fragment.appendChild(card);count++;}
          if (count >= limit) break;
        }
        if (count) parent.replaceChildren(fragment);
      });
      if (data.updated) document.querySelectorAll("[data-math-news-updated]").forEach(function (node) {
        node.textContent = "Updated " + prettyDate(data.updated) + " · Monthly";
      });
    } catch (error) {console.warn("Monthly math news could not load; last site content remains available.");}
  });
}());
