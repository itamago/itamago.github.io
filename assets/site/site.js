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

  // Each section of captures behind tabs : the footprint of all its panels kept, so switching views never shifts the page.
  document.querySelectorAll(".gallery").forEach(function (gallery) {
    var tabs = gallery.querySelectorAll('[role="tab"]');
    function show(index, focus) {
      tabs.forEach(function (tab, i) {
        tab.tabIndex = i === index ? 0 : -1;
        tab.setAttribute("aria-selected", String(i === index));
        var panel = document.getElementById(tab.getAttribute("aria-controls"));
        panel.setAttribute("aria-hidden", String(i !== index));
      });
      if (focus) tabs[index].focus({ preventScroll: true });
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { show(i, false); });
      tab.addEventListener("keydown", function (event) {
        var count = tabs.length;
        var target = { ArrowLeft: (i + count - 1) % count, ArrowRight: (i + 1) % count, Home: 0, End: count - 1 }[event.key];
        if (target === undefined) return;
        event.preventDefault();
        show(target, true);
      });
    });
    gallery.classList.add("is-tabbed");
    gallery.querySelector(".preview-tabs").hidden = false;
    show(0, false);
  });

  // The dialog keeps focus inside and returns it to the capture on close.
  var zoom = document.querySelector(".lightbox");
  if (zoom && zoom.showModal) {
    var view = zoom.querySelector(".zoom-view");
    var full = view.querySelector("img");
    var scale = zoom.querySelector(".zoom-scale");
    function resizeImage(actual) {
      view.classList.toggle("is-actual", actual);
      scale.textContent = scale.getAttribute(actual ? "data-fit" : "data-actual");
      view.scrollTop = view.scrollLeft = 0;
    }
    function toggleSize() { resizeImage(!view.classList.contains("is-actual")); }
    scale.addEventListener("click", toggleSize);
    full.addEventListener("click", toggleSize);
    zoom.querySelector(".zoom-close").addEventListener("click", function () { zoom.close(); });
    zoom.addEventListener("click", function (event) { if (event.target === zoom) zoom.close(); });
    document.querySelectorAll(".enlarge").forEach(function (link) {
      link.setAttribute("aria-haspopup", "dialog");
      link.addEventListener("click", function (event) {
        if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
        event.preventDefault();
        full.src = link.href;
        full.alt = link.querySelector("img").alt;
        zoom.querySelector("#zoom-title").textContent = link.closest("figure").querySelector("figcaption").textContent;
        zoom.showModal();
        resizeImage(false);
      });
    });
  }

  // The toggle of a reel or of the video : its label and its icon follow the state
  function showPaused(button, paused) {
    if (!button) return;
    button.setAttribute("aria-label", button.getAttribute(paused ? "data-label-play" : "data-label-pause"));
    button.classList.toggle("is-paused", paused);
  }

  // The banner : the shots one after the other, every data-seconds ; a shot is loaded one step before it shows.
  function setupReel(reel) {
    var slides = Array.prototype.slice.call(reel.querySelectorAll(".reel-img"));
    var count = slides.length;
    if (count < 2) return;
    var seconds = parseFloat(reel.getAttribute("data-seconds")) || 6;
    var caption = reel.querySelector("[data-reel-caption]");
    var counter = reel.querySelector("[data-reel-count]");
    var bars = reel.querySelectorAll("[data-reel-progress] span");
    var toggle = reel.querySelector("[data-reel-toggle]");
    var seasons = reel.querySelector(".seasons");
    var visible = !("IntersectionObserver" in window);
    var current = 0;
    var paused = prefersStill();
    var timer = null;

    function load(i) {
      var img = slides[i];
      if (!img.hasAttribute("data-src")) return;
      img.setAttribute("srcset", img.getAttribute("data-srcset"));
      img.setAttribute("src", img.getAttribute("data-src"));
      img.removeAttribute("data-srcset");
      img.removeAttribute("data-src");
    }
    function following(step) {
      return (current + step + count) % count;
    }
    function show(i) {
      current = i;
      load(current);
      if (visible && !paused) load(following(1));
      seasons.querySelectorAll("button").forEach(function (button) {
        button.setAttribute("aria-pressed", String(button.dataset.season === slides[current].dataset.season));
      });
      slides.forEach(function (img, k) {
        img.classList.toggle("is-current", k === current);
        img.setAttribute("aria-hidden", k === current ? "false" : "true");
      });
      if (caption) caption.textContent = slides[current].getAttribute("data-caption");
      if (counter) counter.textContent = (current + 1) + " / " + count;
      Array.prototype.forEach.call(bars, function (bar, k) { bar.classList.toggle("is-current", k === current); });
    }
    function schedule() {
      window.clearInterval(timer);
      if (!paused && visible && !document.hidden) {
        load(following(1));
        timer = window.setInterval(function () { show(following(1)); }, seconds * 1000);
      }
      if (caption) caption.setAttribute("aria-live", paused ? "polite" : "off");
      showPaused(toggle, paused);
    }

    reel.addEventListener("click", function (event) {
      var target = event.target.closest ? event.target.closest("button") : null;
      if (!target || !reel.contains(target)) return;
      if (target.hasAttribute("data-reel-toggle")) {
        paused = !paused;
      } else {
        paused = true;
        reel.classList.add("is-manual");
        if (target.hasAttribute("data-index")) show(Number(target.dataset.index));
        else show(following(target.hasAttribute("data-reel-prev") ? -1 : 1));
      }
      if (!paused) reel.classList.remove("is-manual");
      schedule();
    });

    Array.prototype.forEach.call(reel.querySelectorAll("[data-reel-controls]"), function (node) { node.hidden = false; });
    seasons.hidden = false;
    document.addEventListener("visibilitychange", schedule);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].intersectionRatio >= 0.25;
        schedule();
      }, { threshold: 0.25 }).observe(reel.querySelector(".reel-frame"));
    }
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
