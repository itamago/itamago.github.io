/* itamago · Goban — the previews of the Analysis section (build.py, analysis) : two views of one frame, in the place chosen.
     review  the moves of a recorded game one after the other ; the next one, a stone ringed in vermilion, played by a click
     advice  KataGo's advice on the last of them, its candidate moves or its areas of influence, compared with the board alone
   The scenes are captured in Goban by tools/capture_places.py, the camera the same in the three places ; build.py names their
   files on the figure. The place follows the one chosen elsewhere on the page (places.js). Without JavaScript the frame shows
   the advice and its caption. */
(function () {
  "use strict";

  var figure = document.querySelector("[data-preview]");
  if (!figure) return;

  var RATIO  = 2000 / 1130;          // Of the scenes of the board
  var STONE  = 0.033;                // The diameter of a stone, of the width of a scene
  // The moves shown, and where each lies on its scene (fractions of it) : measured on the captures, again when they change
  var MOVES  = [
    { n: 13, colour: "black", at: "G10" },
    { n: 14, colour: "white", at: "K4", x: 0.612, y: 0.651 },
    { n: 15, colour: "black", at: "L3", x: 0.654, y: 0.712 },
    { n: 16, colour: "white", at: "K6", x: 0.606, y: 0.540 }
  ];

  var hint = document.querySelector(".demo-hint");
  var copy     = JSON.parse(figure.getAttribute("data-copy"));
  var tabs     = Array.prototype.slice.call(figure.querySelectorAll("[role=tab]"));
  var panel    = figure.querySelector(".preview-stage");
  var picture  = figure.querySelector(".preview-picture");
  var images   = picture.querySelectorAll("img");
  var base     = images[0], layer = images[1];
  var seam     = figure.querySelector(".preview-seam");
  var range    = seam.querySelector("input");
  var labels   = figure.querySelector(".preview-labels").children;
  var stone    = figure.querySelector(".preview-stone");
  var title    = figure.querySelector(".preview-title");
  var detail   = figure.querySelector(".preview-detail");
  var controls = figure.querySelector(".preview-controls");
  var previous = figure.querySelector("[data-preview-previous]");
  var next     = figure.querySelector("[data-preview-next]");
  var variant  = figure.querySelector("[data-preview-variant]");

  var view = "review", place = "tea", move = 0, influence = false, split = { advice: null }, token = 0;
  var loaded = {};

  function fill(text, values) {
    return text.replace(/\{(\w+)\}/g, function (all, key) { return values[key]; });
  }
  // The files of a scene : named by the page (build.py), so that tools/publish.py takes them
  function sources(name) {
    return figure.getAttribute("data-scene-" + name + "-srcset");         // <place>-<scene>
  }
  // A scene decoded before it shows : the caption and the image change together
  function load(name) {
    if (loaded[name]) return loaded[name];
    var image = new Image();
    image.sizes = base.sizes;
    image.srcset = sources(name);
    loaded[name] = (image.decode ? image.decode() : Promise.resolve()).catch(function () {});
    return loaded[name];
  }
  function show(image, name) {
    if (image.getAttribute("data-scene") === name) return;
    image.srcset = sources(name);
    image.src = sources(name).split(", ").pop().split(" ")[0];
    image.setAttribute("data-scene", name);
  }

  // What each view shows
  function describe() {
    if (view === "review") {
      var current = MOVES[move], following = MOVES[move + 1];
      return {
        scenes: ["m" + current.n], title: fill(copy.move, { n: current.n, colour: copy[current.colour], at: current.at }), detail: copy.game,
        following: following
      };
    }
    var shown = influence ? copy.influence : copy.moves;
    return { scenes: [influence ? "influence" : "advice", "board"], title: shown, detail: influence ? copy.influenceDetail : copy.movesDetail,
             left: copy.board, right: shown };
  }

  function render(immediate) {
    var state = describe(), mine = ++token;
    state.scenes = state.scenes.map(function (name) { return place + "-" + name; });
    var ready = immediate ? Promise.resolve() : Promise.all(state.scenes.map(load));
    ready.then(function () {
      if (mine !== token) return;            // A later choice already
      show(base, state.scenes[0]);
      base.alt = state.title;
      var comparing = state.scenes.length > 1;
      layer.hidden = seam.hidden = !comparing;
      labels[0].parentNode.hidden = !comparing;
      picture.classList.toggle("is-comparing", comparing);
      if (comparing) {
        show(layer, state.scenes[1]);
        labels[0].textContent = state.left;
        labels[1].textContent = state.right;
        range.setAttribute("aria-label", copy.compare + " : " + state.left + " / " + state.right);
        if (split[view] === null) split[view] = opening();
        range.value = split[view];
        divide();
      }
      hint.textContent = view === "review" && !state.following ? copy.endHint : copy[view + "Hint"];
      title.textContent = state.title;
      detail.textContent = state.detail;

      previous.hidden = view !== "review";
      next.hidden = view !== "review";
      variant.hidden = view !== "advice";
      if (view === "review") {
        previous.disabled = move === 0;
        next.firstChild.textContent = state.following ? copy.next : copy.toAdvice;
      }
      if (view === "advice") variant.textContent = influence ? copy.showMoves : copy.showInfluence;
      stone.hidden = !state.following;
      if (state.following) {
        stone.setAttribute("data-colour", state.following.colour);
        stone.setAttribute("aria-label", fill(copy.stone, { colour: copy[state.following.colour], at: state.following.at }));
        placeStone();
      }
      if (!immediate) {
        load(state.scenes[0]);
        if (view === "review" && MOVES[move + 1]) load(place + "-m" + MOVES[move + 1].n);   // One move ahead
      }
    });
  }

  // The stone on its intersection : the scene covers the frame, centred (object-fit), as wide as the frame or wider on a phone
  function placeStone() {
    var following = MOVES[move + 1];
    if (view !== "review" || !following) return;
    var width = picture.clientWidth, height = picture.clientHeight;
    var sceneWidth = Math.max(width, height * RATIO), sceneHeight = sceneWidth / RATIO;
    var size = Math.max(26, STONE * sceneWidth);
    stone.style.left = (following.x * sceneWidth - (sceneWidth - width) / 2) + "px";
    stone.style.top = (following.y * sceneHeight - (sceneHeight - height) / 2) + "px";
    stone.style.width = stone.style.height = size + "px";
  }
  if (window.ResizeObserver) new ResizeObserver(placeStone).observe(picture);

  // The advice opens with its seam left of the candidate moves : at 30 % of the scene, wherever the frame crops it
  function opening() {
    var width = picture.clientWidth, sceneWidth = Math.max(width, picture.clientHeight * RATIO);
    return Math.round(Math.max(5, Math.min(50, (0.30 * sceneWidth - (sceneWidth - width) / 2) * 100 / width)));
  }

  // The seam between the two scenes compared
  function divide() {
    var value = Number(range.value);
    split[view] = value;
    layer.style.clipPath = "inset(0 " + (100 - value) + "% 0 0)";
    seam.style.setProperty("--split", value + "%");
    range.setAttribute("aria-valuetext", labels[0].textContent + " " + Math.round(value) + " %");
  }
  range.addEventListener("input", divide);
  function scrub(event) {
    var rect = picture.getBoundingClientRect();
    range.value = Math.max(0, Math.min(100, (event.clientX - rect.left) * 100 / rect.width));
    divide();
  }
  // A mouse moves the seam at once ; a finger only once it goes sideways, so that the page still scrolls under it
  var touch = null;
  picture.addEventListener("pointerdown", function (event) {
    if (!picture.classList.contains("is-comparing") || event.button !== 0 || event.target === stone) return;
    if (event.pointerType === "mouse") {
      picture.setPointerCapture(event.pointerId);
      scrub(event);
    } else {
      touch = { id: event.pointerId, x: event.clientX, y: event.clientY };
    }
  });
  picture.addEventListener("pointermove", function (event) {
    if (picture.hasPointerCapture(event.pointerId)) { scrub(event); return; }
    if (touch && touch.id === event.pointerId) {
      var dx = Math.abs(event.clientX - touch.x), dy = Math.abs(event.clientY - touch.y);
      if (dx > 8 && dx > dy) {
        picture.setPointerCapture(event.pointerId);
        touch = null;
        scrub(event);
      } else if (dy > 8) {
        touch = null;
      }
    }
  });
  function release() { touch = null; }
  picture.addEventListener("pointerup", release);
  picture.addEventListener("pointercancel", release);

  // The review
  function forward() {
    if (MOVES[move + 1]) { move += 1; render(); }
    else select("advice", false);
  }
  next.addEventListener("click", forward);
  stone.addEventListener("click", forward);
  previous.addEventListener("click", function () { if (move > 0) { move -= 1; render(); } });
  variant.addEventListener("click", function () { influence = !influence; render(); });

  // The tabs : a click, or the arrows, Home and End once one has the focus
  function select(name, focus) {
    if (name === view) return;
    view = name;
    tabs.forEach(function (tab) {
      var selected = tab.getAttribute("data-view") === name;
      tab.setAttribute("aria-selected", selected ? "true" : "false");
      tab.tabIndex = selected ? 0 : -1;
      if (selected) {
        panel.setAttribute("aria-labelledby", tab.id);
        if (focus) tab.focus();
      }
    });
    render();
  }
  tabs.forEach(function (tab, index) {
    tab.addEventListener("click", function () { select(tab.getAttribute("data-view"), false); });
    tab.addEventListener("keydown", function (event) {
      var count = tabs.length;
      var target = { ArrowLeft: (index + count - 1) % count, ArrowRight: (index + 1) % count, Home: 0, End: count - 1 }[event.key];
      if (target === undefined) return;
      event.preventDefault();
      select(tabs[target].getAttribute("data-view"), true);
    });
  });

  // The place : its buttons here, or the choice made elsewhere on the page
  var picker  = figure.querySelector(".place-picker");
  var choices = Array.prototype.slice.call(picker.querySelectorAll("button[data-place]"));
  function settle(name) {
    if (name === place) return;
    place = name;
    choices.forEach(function (button) { button.setAttribute("aria-pressed", String(button.getAttribute("data-place") === name)); });
    render();
  }
  choices.forEach(function (button) {
    button.addEventListener("click", function () {
      var name = button.getAttribute("data-place");
      settle(name);
      document.dispatchEvent(new CustomEvent("goban:place", { detail: { place: name, from: "analysis" } }));
    });
  });
  document.addEventListener("goban:place", function (event) { if (event.detail.from !== "analysis") settle(event.detail.place); });

  picker.hidden = false;
  figure.querySelector(".preview-tabs").hidden = false;
  document.querySelector(".demo-link").hidden = false;
  hint.hidden = controls.hidden = false;
  render(true);
})();
