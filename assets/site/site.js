// itamago.com : the visitor's choice of language, kept in this browser only, and the choice made on the root page ;
// the banner of shots of Goban, and the video of the visit.
(function () {
  "use strict";
  var KEY = "itamago.lang";
  var SUPPORTED = ["fr", "en", "ja"];

  function read() {
    try { return window.localStorage.getItem(KEY); } catch (error) { return null; }
  }
  function save(code) {
    try { window.localStorage.setItem(KEY, code); } catch (error) { /* storage blocked : the choice is not kept */ }
  }
  function prefersStill() {
    try { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (error) { return false; }
  }

  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest("a[data-lang]") : null;
    if (link) save(link.getAttribute("data-lang"));
  });

  if (document.documentElement.hasAttribute("data-lang-chooser")) {
    var pick = read();
    if (SUPPORTED.indexOf(pick) < 0) {
      pick = null;
      var wanted = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
      for (var index = 0; index < wanted.length && !pick; index++) {
        var code = String(wanted[index]).toLowerCase().slice(0, 2);
        if (SUPPORTED.indexOf(code) >= 0) pick = code;
      }
    }
    window.location.replace("/" + (pick || "en") + "/");
    return;
  }

  // The toggle of a reel or of the video : its label and its icon follow the state
  function showPaused(button, paused) {
    if (!button) return;
    button.setAttribute("aria-label", button.getAttribute(paused ? "data-label-play" : "data-label-pause"));
    button.classList.toggle("is-paused", paused);
  }

  // The banner : the shots one after the other, every data-seconds ; a shot is loaded one step before it shows.
  // With moments (banner B), a moment picked by the visitor holds : only its shots then follow one another.
  function setupReel(reel) {
    var slides = Array.prototype.slice.call(reel.querySelectorAll(".reel-img"));
    var count = slides.length;
    if (count < 2) return;
    var seconds = parseFloat(reel.getAttribute("data-seconds")) || 6;
    var caption = reel.querySelector("[data-reel-caption]");
    var counter = reel.querySelector("[data-reel-count]");
    var bars = reel.querySelectorAll("[data-reel-progress] span");
    var toggle = reel.querySelector("[data-reel-toggle]");
    var moments = Array.prototype.slice.call(reel.querySelectorAll("[data-reel-moment]"));
    var current = 0;
    var paused = prefersStill();
    var held = null;            // the moment the visitor picked
    var timer = null;

    function load(i) {
      var img = slides[i];
      if (!img.hasAttribute("data-src")) return;
      img.setAttribute("srcset", img.getAttribute("data-srcset"));
      img.setAttribute("src", img.getAttribute("data-src"));
      img.removeAttribute("data-srcset");
      img.removeAttribute("data-src");
    }
    function members() {
      if (held === null) return null;
      return slides.map(function (img, i) { return img.getAttribute("data-moment") === held ? i : -1; }).filter(function (i) { return i >= 0; });
    }
    function following(step) {
      var list = members();
      if (!list) return (current + step + count) % count;
      var at = list.indexOf(current);
      return list[(at + step + list.length) % list.length];
    }
    function show(i) {
      current = i;
      load(current);
      load(following(1));
      slides.forEach(function (img, k) {
        img.classList.toggle("is-current", k === current);
        img.setAttribute("aria-hidden", k === current ? "false" : "true");
      });
      if (caption) caption.textContent = slides[current].getAttribute("data-caption");
      if (counter) counter.textContent = (current + 1) + " / " + count;
      Array.prototype.forEach.call(bars, function (bar, k) { bar.classList.toggle("is-current", k === current); });
      var moment = slides[current].getAttribute("data-moment");
      moments.forEach(function (button) { button.setAttribute("aria-pressed", button.getAttribute("data-reel-moment") === moment ? "true" : "false"); });
    }
    function schedule() {
      window.clearInterval(timer);
      timer = paused ? null : window.setInterval(function () { if (!document.hidden) show(following(1)); }, seconds * 1000);
      if (caption) caption.setAttribute("aria-live", paused ? "polite" : "off");
      showPaused(toggle, paused);
    }

    reel.addEventListener("click", function (event) {
      var target = event.target.closest ? event.target.closest("button") : null;
      if (!target || !reel.contains(target)) return;
      if (target.hasAttribute("data-reel-toggle")) {
        paused = !paused;
      } else if (target.hasAttribute("data-reel-prev")) {
        show(following(-1));
      } else if (target.hasAttribute("data-reel-next")) {
        show(following(1));
      } else if (target.hasAttribute("data-reel-moment")) {
        held = target.getAttribute("data-reel-moment");
        show(members()[0]);
      } else {
        return;
      }
      schedule();
    });

    Array.prototype.forEach.call(reel.querySelectorAll("[data-reel-controls], [data-reel-moments]"), function (node) { node.hidden = false; });
    load(1);
    show(0);
    schedule();
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-reel]"), setupReel);

  // The video of the visit : without sound, in a loop, played only while half of it is in view ; never on its own when the
  // visitor asks for less motion. The native controls stay when this script does not run.
  var video = document.querySelector("[data-visit-video]");
  if (video) {
    var button = document.querySelector("[data-video-toggle]");
    var stopped = prefersStill();
    var visible = false;
    video.removeAttribute("controls");
    video.muted = true;
    function update() {
      if (!stopped && visible) {
        var playing = video.play();
        if (playing && playing.catch) playing.catch(function () { stopped = true; showPaused(button, true); });
      } else {
        video.pause();
      }
      showPaused(button, stopped);
    }
    if (button) {
      button.hidden = false;
      button.addEventListener("click", function () { stopped = !stopped; update(); });
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        update();
      }, { threshold: 0.5 }).observe(video);
    } else {
      visible = true;
      update();
    }
  }
})();
