// itamago.com : the sections rise as they enter the window, the captures settle, the seals are stamped (motion.css).
// Only what is below the window when the page opens is hidden first : nothing visible ever flashes. Nothing when the
// visitor asks for less motion, or without IntersectionObserver.
(function () {
  "use strict";
  try { if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return; } catch (error) { /* motion then */ }
  if (!("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("motion");

  var GROUPS = [
    ["main section h2, .places-head p, .split-text > p, .card, .plain-list li, .faq details, .download-card, .facts-list li, .place-text > p, .features > div, .film-caption, .note-box", "will-reveal"],
    ["main .shot, .day-frame, .film-stage", "will-reveal-image"],
    ["main .seal-medium", "will-stamp"]
  ];
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-revealed");
      observer.unobserve(entry.target);
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.1 });

  var bottom = window.innerHeight;
  GROUPS.forEach(function (group) {
    Array.prototype.forEach.call(document.querySelectorAll(group[0]), function (node) {
      if (node.closest(".scene-hero, .gallery-panel, [hidden]") || node.getBoundingClientRect().top < bottom) return;
      node.classList.add(group[1]);
      // Its rank among its siblings : the cards of a row, the points of a list come one after another
      var order = Array.prototype.indexOf.call(node.parentNode.children, node);
      node.style.setProperty("--reveal-order", String(Math.min(order, 6)));
      observer.observe(node);
    });
  });
})();
