const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
document.querySelector("#search")?.addEventListener("input", e => {
  const q = e.target.value.toLowerCase();
  document.querySelectorAll("tbody tr").forEach(r => r.hidden = !r.textContent.toLowerCase().includes(q));
});
document.querySelectorAll("[data-count]").forEach(el => {
  const end = +el.dataset.count; if (still || !end) return;
  let start;
  requestAnimationFrame(function step(t) {
    start ??= t; const p = Math.min((t - start) / 700, 1);
    el.textContent = Math.round(end * p); if (p < 1) requestAnimationFrame(step);
  });
});
setTimeout(() => document.querySelectorAll(".toast:not(.error)").forEach(t => t.remove()), 4000);
document.addEventListener("submit", e => {
  const f = e.target;
  if (f.dataset.confirm && !confirm(f.dataset.confirm)) return e.preventDefault();
  if (f.method === "post") setTimeout(() => f.querySelectorAll("button").forEach(b => b.disabled = true));
});
