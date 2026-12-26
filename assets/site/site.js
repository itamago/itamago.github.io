// itamago.com : the visitor's choice of language, kept in this browser only, and the choice made on the root page ; the count
// of the visits ; the tabs of the galleries and the captures enlarged. The places of Goban : places.js.
(function () {
  "use strict";
  var KEY = "itamago.lang";
  var COUNT = document.currentScript && document.currentScript.getAttribute("data-count");   // Null : no visit is counted

  function read() {
    try { return window.localStorage.getItem(KEY); } catch (error) { return null; }
  }
  function save(code) {
    try { window.localStorage.setItem(KEY, code); } catch (error) { /* storage blocked : the choice is not kept */ }
  }

  // The count of the visits (GoatCounter, its documented /count address) : the page, and the site the visitor comes from. No
  // cookie, nothing kept here, nothing else sent. Only on the site online ; not a browser that asks not to be tracked.
  function count(path, referrer, isEvent) {
    if (!COUNT || !navigator.sendBeacon || navigator.webdriver || !/(^|\.)itamago\.com$/.test(window.location.hostname)) return;
    if (navigator.globalPrivacyControl || navigator.doNotTrack === "1") return;
    try {
      navigator.sendBeacon(COUNT + "?p=" + encodeURIComponent(path) + (referrer ? "&r=" + encodeURIComponent(referrer) : "")
                           + (isEvent ? "&e=true" : "") + "&rnd=" + Math.random().toString(36).slice(2, 7));
    } catch (error) { /* refused : the visit is not counted */ }
  }
  function countPage() {
    var from = document.referrer;
    count(window.location.pathname, from.indexOf(window.location.origin) === 0 ? "" : from, false);
  }
  if (document.prerendering) document.addEventListener("prerenderingchange", countPage, { once: true });
  else countPage();

  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest("a[data-lang], a.store") : null;
    if (!link) return;
    if (link.hasAttribute("data-lang")) save(link.getAttribute("data-lang"));
    else count("microsoft-store", window.location.pathname, true);
  });

  // The code of the site for a language of the browser (null when it has none) : Chinese by its script, else by its region
  function codeOf(tag, codes) {
    var lower = String(tag || "").toLowerCase();
    var code = lower.split("-")[0];
    if (code === "zh") {
      var traditional = /hant/.test(lower) || (/-(tw|hk|mo)\b/.test(lower) && !/hans/.test(lower));
      code = traditional ? "zh-Hant" : "zh-Hans";
    }
    return codes.indexOf(code) >= 0 ? code : null;
  }
  // The visitor's language : the last one chosen here, else the first one of the browser that the site has, else English
  function wantedLanguage(codes) {
    var pick = read();
    if (codes.indexOf(pick) >= 0) return pick;
    var wanted = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
    for (var index = 0; index < wanted.length; index++) {
      var code = codeOf(wanted[index], codes);
      if (code) return code;
    }
    return "en";
  }

  // The root page : to the page of that language
  if (document.documentElement.hasAttribute("data-lang-chooser")) {
    var choices = Array.prototype.slice.call(document.querySelectorAll(".chooser-link"));
    var codes = choices.map(function (link) { return link.getAttribute("data-lang"); });
    window.location.replace(choices[codes.indexOf(wantedLanguage(codes))].getAttribute("href"));
    return;
  }

  // The page of an address that names nothing : its text in the language of the address (/de/...), else the visitor's
  var lost = Array.prototype.slice.call(document.querySelectorAll("[data-nf]"));
  if (lost.length) {
    var known = lost.map(function (block) { return block.getAttribute("data-nf"); });
    var parts = window.location.pathname.toLowerCase().split("/");
    var asked = known.filter(function (code) { return parts.indexOf(code.toLowerCase()) >= 0; })[0] || wantedLanguage(known);
    lost.forEach(function (block) { block.hidden = block.getAttribute("data-nf") !== asked; });
  }

  // The menu of the languages : a list of links that opens without this script ; here the arrows, Escape, and a click elsewhere
  var menu = document.querySelector("[data-lang-menu]");
  if (menu) {
    var opener = menu.querySelector("summary");
    var items = Array.prototype.slice.call(menu.querySelectorAll(".lang-list a"));
    var currentItem = menu.querySelector(".lang-list a[aria-current]");
    var focusItem = function (index) { items[(index + items.length) % items.length].focus(); };
    menu.addEventListener("toggle", function () {
      if (menu.open && currentItem) currentItem.scrollIntoView({ block: "nearest" });
    });
    menu.addEventListener("keydown", function (event) {
      var index = items.indexOf(document.activeElement);
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        if (!menu.open) menu.open = true;
        if (index < 0) focusItem(Math.max(items.indexOf(currentItem), 0));
        else focusItem(index + (event.key === "ArrowDown" ? 1 : -1));
      } else if (menu.open && index >= 0 && (event.key === "Home" || event.key === "End")) {
        focusItem(event.key === "Home" ? 0 : -1);
      } else {
        return;
      }
      event.preventDefault();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key !== "Escape" || !menu.open) return;
      menu.open = false;
      opener.focus();
    });
    document.addEventListener("click", function (event) { if (menu.open && !menu.contains(event.target)) menu.open = false; });
    menu.addEventListener("focusout", function (event) {
      if (menu.open && event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false;
    });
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
})();
