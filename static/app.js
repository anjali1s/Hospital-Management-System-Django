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

document.documentElement.classList.add("js");
const menu = document.querySelector(".menu");
menu?.addEventListener("click", () => menu.setAttribute("aria-expanded", document.querySelector("header nav").classList.toggle("open")));
if (!still && "IntersectionObserver" in window) {
  const watch = new IntersectionObserver(items => items.forEach(i => {
    if (i.isIntersecting) { i.target.classList.add("in"); watch.unobserve(i.target); }
  }));
  document.querySelectorAll(".grid > .card").forEach(c => { c.classList.add("reveal"); watch.observe(c); });
};


const menuu = document.querySelector('.menu');
const nav = document.querySelector('header nav');

if (menuu && nav) {
    menu.addEventListener('click', () => {
        nav.classList.toggle('open');

        menu.setAttribute(
            'aria-expanded',
            nav.classList.contains('open')
        );
    });
}