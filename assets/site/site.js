// itamago.com : the visitor's choice of language, kept in this browser only, and the choice made on the root page.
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

  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest("a[data-lang]") : null;
    if (link) save(link.getAttribute("data-lang"));
  });

  if (!document.documentElement.hasAttribute("data-lang-chooser")) return;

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
})();
