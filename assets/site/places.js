/* itamago · Goban — the three places of the game (build.py, places.css) : the tea room, the classroom, the night bar.
     scene   the opening of the page : the same board, the same game, the same camera ; the place around them changes
     day     a place through its hours and its seasons, the camera still : a cursor of 24 hours, or the clock let go
     strip   the photos of a place, one row to scroll
     film    a film of each place
   A place chosen in one of them is chosen in all, the analysis included (inline-previews.js) : the event "goban:place" on the
   document. The opening that turns by itself chooses nothing. Without JavaScript : the first scene, the photos of the three
   places, the films with the controls of the browser. */
(function () {
  "use strict";

  var still = false;
  try { still = window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (error) { /* motion then */ }

  function all(root, selector) { return Array.prototype.slice.call(root.querySelectorAll(selector)); }

  function choose(place, from) {
    document.dispatchEvent(new CustomEvent("goban:place", { detail: { place: place, from: from } }));
  }
  function whenChosen(name, action) {
    document.addEventListener("goban:place", function (event) { if (event.detail.from !== name) action(event.detail.place); });
  }

  // The buttons of the places : the one shown is pressed
  function setupPicker(picker, action) {
    var buttons = all(picker, "button[data-place]");
    buttons.forEach(function (button) {
      button.addEventListener("click", function () { action(button.getAttribute("data-place")); });
    });
    picker.hidden = false;
    return function (place) {
      buttons.forEach(function (button) { button.setAttribute("aria-pressed", String(button.getAttribute("data-place") === place)); });
    };
  }

  // The files of an image, named by the page (data-srcset) and asked for only when it is about to show
  function loadImage(image) {
    if (image.hasAttribute("data-srcset")) {
      image.srcset = image.getAttribute("data-srcset");
      image.src = image.getAttribute("data-srcset").split(", ").pop().split(" ")[0];
      image.removeAttribute("data-srcset");
    }
    return (image.decode ? image.decode() : Promise.resolve()).catch(function () {});
  }
  // A film : the small file on a small screen
  function loadVideo(video) {
    if (!video.hasAttribute("data-src")) return;
    var isSmall = Math.max(window.innerWidth * Math.min(window.devicePixelRatio || 1, 2), 0) < 1100;
    video.src = (isSmall && video.getAttribute("data-src-small")) || video.getAttribute("data-src");
    video.removeAttribute("data-src");
  }
  function showPaused(button, paused) {
    button.setAttribute("aria-label", button.getAttribute(paused ? "data-label-play" : "data-label-pause"));
    button.classList.toggle("is-paused", paused);
  }
  // Told when a part of the page comes into view, and when it leaves it
  function whenVisible(node, share, action) {
    if (!("IntersectionObserver" in window)) { action(true); return; }
    new IntersectionObserver(function (entries) { action(entries[entries.length - 1].intersectionRatio >= share); },
                             { threshold: [0, share] }).observe(node);
  }

  // ---- The opening -------------------------------------------------------------------------------------------------
  function setupScene(hero) {
    var scenes  = all(hero, ".scene");
    var names   = scenes.map(function (scene) { return scene.getAttribute("data-place"); });
    var picker  = hero.querySelector(".place-picker");
    var toggle  = hero.querySelector("[data-scene-toggle]");
    var seconds = parseFloat(hero.getAttribute("data-seconds")) || 9;
    var current = 0, order = 1, paused = still, turning = !still, visible = true, timer = null;

    function play() {
      scenes.forEach(function (scene, i) {
        var video = scene.querySelector("video");
        if (!video) return;
        if (i !== current || paused || !visible || document.hidden) { video.pause(); return; }
        loadVideo(video);
        var playing = video.play();
        if (playing && playing.catch) playing.catch(function () { /* refused by the browser : the image stays */ });
      });
    }
    function schedule() {
      window.clearTimeout(timer);
      var goes = turning && !paused && visible && !document.hidden;
      hero.classList.toggle("is-turning", goes);
      if (goes) timer = window.setTimeout(function () { show((current + 1) % scenes.length); }, seconds * 1000);
      if (goes) loadImage(scenes[(current + 1) % scenes.length].querySelector("img"));
    }
    // The next place is drawn over the one shown, from one side to the other : the board does not move, its wood changes
    function show(index) {
      if (index === current) { schedule(); return; }
      var scene = scenes[index];
      window.clearTimeout(timer);
      loadImage(scene.querySelector("img")).then(function () {
        current = index;
        mark(names[index]);
        scene.style.zIndex = String(++order);
        scene.classList.remove("is-shown");
        void scene.offsetWidth;                       // From the start of the wipe, even when it was shown before
        scene.classList.add("is-shown");
        hero.setAttribute("data-shown", names[index]);
        play();
        schedule();
      });
    }
    var mark = setupPicker(picker, function (place) {
      turning = false;
      show(names.indexOf(place));
      choose(place, "scene");
    });
    whenChosen("scene", function (place) { turning = false; show(names.indexOf(place)); });

    scenes.forEach(function (scene) {
      var video = scene.querySelector("video");
      if (video) video.addEventListener("playing", function () { scene.classList.add("is-playing"); });
    });
    toggle.hidden = false;
    toggle.addEventListener("click", function () {
      paused = !paused;
      if (!paused && still) turning = false;
      showPaused(toggle, paused);
      play();
      schedule();
    });
    showPaused(toggle, paused);
    document.addEventListener("visibilitychange", function () { play(); schedule(); });
    whenVisible(hero, 0.2, function (isIn) { visible = isIn; play(); schedule(); });
    mark(names[0]);
  }

  // ---- The day of a place --------------------------------------------------------------------------------------------
  function setupDay(day) {
    var HOURS   = JSON.parse(day.getAttribute("data-hours"));
    var picker  = day.querySelector(".place-picker");
    var sets    = all(day, ".day-set");
    var range   = day.querySelector(".day-range input");
    var clock   = day.querySelector("[data-day-clock]");
    var label   = day.querySelector("[data-day-season]");
    var toggle  = day.querySelector("[data-day-toggle]");
    var seasons = all(day, "button[data-season]");
    var texts   = all(document, "[data-place-text]");
    var strips  = all(document, "[data-place-strip]");
    var place   = "tea", hour = parseFloat(range.value), touched = false, running = false, visible = false, last = 0, order = 1;
    var season  = {};                                  // Of each place : the one asked there, kept when it comes back
    sets.forEach(function (set) {
      var name = set.getAttribute("data-place");
      if (!season[name] || set.hasAttribute("data-first")) season[name] = set.getAttribute("data-season");
    });
    var time = null;
    try { time = new Intl.DateTimeFormat(document.documentElement.lang, { hour: "numeric", minute: "2-digit", timeZone: "UTC" }); } catch (error) { /* the plain hour then */ }

    function setOf(name) {
      return sets.filter(function (set) { return set.getAttribute("data-place") === name && set.getAttribute("data-season") === season[name]; })[0];
    }
    // The two moments captured on each side of the hour, and how far it is from the first to the second
    function around(value) {
      var count = HOURS.length, next = 0;
      while (next < count && HOURS[next] <= value) next += 1;
      var before = (next + count - 1) % count, after = next % count;
      var from = HOURS[before] - (HOURS[before] > value ? 24 : 0), to = HOURS[after] + (HOURS[after] <= value ? 24 : 0);
      return { before: before, after: after, share: (value - from) / (to - from) };
    }
    function paint() {
      var images = setOf(place).children, at = around(hour);
      for (var i = 0; i < images.length; i++) {
        var isUnder = i === at.before, isOver = i === at.after;
        images[i].style.opacity = isUnder ? "1" : (isOver ? String(at.share) : "0");
        images[i].style.zIndex = isOver ? "2" : (isUnder ? "1" : "0");
        if (isUnder || isOver) loadImage(images[i]);
      }
      var minutes = Math.round(hour * 12) * 5 % 1440;
      clock.textContent = time ? time.format(new Date(minutes * 60000)) : Math.floor(minutes / 60) + ":" + ("0" + minutes % 60).slice(-2);
      range.value = String(hour);
      range.setAttribute("aria-valuetext", clock.textContent);
      range.parentNode.style.setProperty("--hour", String(hour / 24));
    }
    function showSet() {
      var set = setOf(place), at = around(hour);
      var name = season[place];
      seasons.forEach(function (button) { button.setAttribute("aria-pressed", String(button.getAttribute("data-season") === name)); });
      day.querySelector(".day-seasons").classList.toggle("is-empty", name === "none");
      var pressed = seasons.filter(function (button) { return button.getAttribute("data-season") === name; })[0];
      label.textContent = pressed ? pressed.textContent : "";
      paint();
      Promise.all([loadImage(set.children[at.before]), loadImage(set.children[at.after])]).then(function () {
        if (set !== setOf(place)) return;              // A later choice already
        set.style.zIndex = String(++order);
        sets.forEach(function (other) { if (other !== set) other.classList.remove("is-shown"); });
        void set.offsetWidth;
        set.classList.add("is-shown");
      });
      if (visible) all(set, "img").forEach(loadImage);
    }
    function turn(now) {
      if (!running) return;
      if (last) hour = (hour + (now - last) / 1000 * 0.9) % 24;      // A day in 27 seconds
      last = now;
      paint();
      window.requestAnimationFrame(turn);
    }
    function update() {
      var goes = visible && !touched && !document.hidden;
      if (goes && !running) { running = true; last = 0; window.requestAnimationFrame(turn); }
      if (!goes) running = false;
      showPaused(toggle, touched);
    }
    function stop() { touched = true; update(); }

    function show(name) {
      place = name;
      mark(name);
      texts.forEach(function (node) { node.hidden = node.getAttribute("data-place-text") !== name; });
      strips.forEach(function (node) { node.hidden = node.getAttribute("data-place-strip") !== name; });
      showSet();
    }
    var mark = setupPicker(picker, function (name) { show(name); choose(name, "day"); });
    whenChosen("day", show);
    seasons.forEach(function (button) {
      button.addEventListener("click", function () { season[place] = button.getAttribute("data-season"); showSet(); });
    });
    range.addEventListener("input", function () { hour = parseFloat(range.value) % 24; stop(); paint(); });
    // The scene itself : a mouse or a finger that goes sideways turns the hours
    var stage = day.querySelector(".day-stage"), drag = null;
    stage.addEventListener("pointerdown", function (event) {
      if (event.button !== 0) return;
      drag = { id: event.pointerId, x: event.clientX, y: event.clientY, hour: hour, isOn: event.pointerType === "mouse" };
      if (drag.isOn) stage.setPointerCapture(event.pointerId);
    });
    stage.addEventListener("pointermove", function (event) {
      if (!drag || drag.id !== event.pointerId) return;
      var dx = event.clientX - drag.x, dy = event.clientY - drag.y;
      if (!drag.isOn) {
        if (Math.abs(dy) > 8 && Math.abs(dy) > Math.abs(dx)) { drag = null; return; }
        if (Math.abs(dx) < 8) return;
        drag.isOn = true;
        stage.setPointerCapture(event.pointerId);
      }
      if (Math.abs(dx) < 3) return;
      stop();
      hour = (((drag.hour + dx * 18 / stage.clientWidth) % 24) + 24) % 24;
      paint();
    });
    function release() { drag = null; }
    stage.addEventListener("pointerup", release);
    stage.addEventListener("pointercancel", release);

    toggle.addEventListener("click", function () { touched = !touched; update(); });
    all(day, "[data-day-control]").forEach(function (node) { node.hidden = false; });
    day.classList.add("is-live");
    touched = still;
    document.addEventListener("visibilitychange", update);
    whenVisible(stage, 0.35, function (isIn) {
      visible = isIn;
      if (isIn) all(setOf(place), "img").forEach(loadImage);
      update();
    });
    show(place);
  }

  // ---- The photos of a place : a row to scroll, two buttons ----------------------------------------------------------
  function setupStrip(strip) {
    var row = strip.querySelector(".strip-row"), buttons = all(strip, "button[data-step]");
    function update() {
      buttons[0].disabled = row.scrollLeft < 8;
      buttons[1].disabled = row.scrollLeft > row.scrollWidth - row.clientWidth - 8;
    }
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var width = row.firstElementChild.getBoundingClientRect().width + 20;
        row.scrollBy({ left: Number(button.getAttribute("data-step")) * width, behavior: still ? "auto" : "smooth" });
      });
    });
    row.addEventListener("scroll", update, { passive: true });
    if (window.ResizeObserver) new ResizeObserver(update).observe(row);
    strip.querySelector(".strip-buttons").hidden = false;
    update();
  }

  // ---- The films -----------------------------------------------------------------------------------------------------
  function setupFilms(films) {
    var frames = all(films, "[data-film]"), stopped = still, visible = false, shown = "tea";
    var toggle = films.querySelector("[data-film-toggle]");
    var texts  = all(films, "[data-film-text]");
    function update() {
      frames.forEach(function (frame) {
        var video = frame.querySelector("video");
        if (frame.getAttribute("data-film") !== shown || stopped || !visible) { video.pause(); return; }
        loadVideo(video);
        var playing = video.play();
        if (playing && playing.catch) playing.catch(function () { /* paused at once by another choice, or refused */ });
      });
      showPaused(toggle, stopped);
    }
    function show(place) {
      shown = place;
      mark(place);
      frames.forEach(function (frame) { frame.hidden = frame.getAttribute("data-film") !== place; });
      texts.forEach(function (text) { text.hidden = text.getAttribute("data-film-text") !== place; });
      update();
    }
    var mark = setupPicker(films.querySelector(".place-picker"), function (place) { show(place); choose(place, "films"); });
    whenChosen("films", show);
    frames.forEach(function (frame) {
      var video = frame.querySelector("video");
      video.removeAttribute("controls");
      video.muted = true;
    });
    toggle.hidden = false;
    toggle.addEventListener("click", function () { stopped = !stopped; update(); });
    whenVisible(films.querySelector(".film-stage"), 0.4, function (isIn) { visible = isIn; update(); });
    show(shown);
  }

  all(document, "[data-hero]").forEach(setupScene);
  all(document, "[data-day]").forEach(setupDay);
  all(document, "[data-strip]").forEach(setupStrip);
  all(document, "[data-films]").forEach(setupFilms);
})();
