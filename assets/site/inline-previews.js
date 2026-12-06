(function () {
const byId = id => document.getElementById(id);
const scene = byId("scene"), picture = byId("scene-picture"), base = byId("base"), layer = byId("layer");
const seam = byId("seam"), compare = byId("compare"), stone = byId("stone"), tour = byId("tour");
const copy = JSON.parse(scene.dataset.copy);
const groups = {salle:"room-controls", partie:"play-controls", lecture:"read-controls", visite:"visit-controls"};
const sequence = [
  {at:"F3", colour:"black"}, {at:"L5", colour:"white", x:.640, y:.638},
  {at:"E7", colour:"black", x:.396, y:.526}, {at:"L11", colour:"white", x:.616, y:.333}
];
const split = {salle:50, lecture:50};
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
let view = "", move = 0, influence = true, sceneAnimation;

function caption(kicker, title) {
  byId("kicker").textContent = kicker;
  byId("scene-name").textContent = title;
}
const images = {
  jour: "/assets/goban/scenes/jour.webp",
  nuit: "/assets/goban/scenes/nuit.webp",
  m15: "/assets/goban/scenes/m15.webp",
  m16: "/assets/goban/scenes/m16.webp",
  m17: "/assets/goban/scenes/m17.webp",
  m18: "/assets/goban/scenes/m18.webp",
  influence: "/assets/goban/scenes/influence.webp",
  advice: "/assets/goban/scenes/advice.webp",
};
function plate(name, alt, left) {
  base.src = images[name];
  base.alt = alt;
  layer.hidden = seam.hidden = byId("image-labels").hidden = !left;
  if (left) layer.src = images[left];
}
function divide() {
  const value = Number(compare.value);
  split[view] = value;
  layer.style.clipPath = "inset(0 " + (100 - value) + "% 0 0)";
  seam.style.setProperty("--split", value + "%");
  compare.setAttribute("aria-valuetext", value + "% · " + byId("image-labels").firstElementChild.textContent);
}
function comparison(left, right) {
  const labels = byId("image-labels");
  labels.firstElementChild.textContent = left;
  labels.lastElementChild.textContent = right;
  compare.setAttribute("aria-label", left + " / " + right);
  compare.value = split[view];
  divide();
}
function positionStone() {
  const next = sequence[move + 1];
  if (view !== "partie" || !next) return;
  const w = picture.clientWidth, h = picture.clientHeight;
  const scale = Math.max(w / 2392, h / 1460);
  const imageWidth = 2392 * scale, imageHeight = 1460 * scale;
  // Keep the board centred until the next intersection would fall outside the crop.
  const x = next.x * imageWidth, y = next.y * imageHeight;
  const inset = 30;
  const offsetX = Math.max(0, Math.min(imageWidth - w, Math.max(x-w+inset, Math.min(x-inset, (imageWidth-w)/2))));
  const offsetY = Math.max(0, Math.min(imageHeight - h, Math.max(y-h+inset, Math.min(y-inset, (imageHeight-h)/2))));
  base.style.objectPosition = -offsetX + "px " + -offsetY + "px";
  stone.style.left = x - offsetX + "px";
  stone.style.top = y - offsetY + "px";
}
new ResizeObserver(positionStone).observe(picture);
function review() {
  const current = sequence[move], next = sequence[move + 1];
  const title = copy.move + " " + (15 + move) + " · " + copy[current.colour] + " " + current.at;
  caption(copy.record, title);
  plate("m" + (15 + move), title);
  byId("previous").disabled = move === 0;
  const label = next ? copy.next + " · " + copy[next.colour] + " " + next.at : copy.open;
  byId("next").textContent = label + " →";
  stone.hidden = !next;
  stone.setAttribute("aria-label", label);
  positionStone();
  byId("announcement").textContent = title;
}
function read() {
  const name = influence ? copy.influence : copy.moves;
  caption(copy.analysis, name);
  plate(influence ? "influence" : "advice", name, "m18");
  byId("variant").textContent = influence ? copy.showMoves : copy.showInfluence;
  comparison(copy.board, name);
}
const tabs = document.querySelector(".preview-tabs");
const tabLine = tabs.querySelector(".tab-line");
const fairPlay = document.querySelector(".preview-note");
function positionTabLine() {
  const active = tabs.querySelector('[aria-selected="true"]');
  if (!active) {
    tabLine.style.opacity = "0";
    return;
  }
  tabLine.style.transform = "translateX(" + active.offsetLeft + "px)";
  tabLine.style.width = active.offsetWidth + "px";
  tabLine.style.opacity = "1";
}
new ResizeObserver(positionTabLine).observe(tabs);
document.fonts.ready.then(positionTabLine);
function render(next) {
  view = next;
  for (const [tab, id] of Object.entries(groups)) byId(id).hidden = next !== tab;
  const active = next === "visite" ? "salle" : next;
  scene.setAttribute("aria-labelledby", "preview-" + active);
  for (const item of tabs.querySelectorAll("button")) {
    const selected = item.dataset.preview === active;
    item.setAttribute("aria-selected", selected);
    item.tabIndex = selected ? 0 : -1;
  }
  if (fairPlay) fairPlay.hidden = next !== "lecture";
  positionTabLine();
  stone.hidden = byId("image-labels").hidden = true;
  tour.pause();
  tour.hidden = next !== "visite";
  picture.hidden = !tour.hidden;
  base.style.objectPosition = "";
  picture.style.cursor = next in split ? "ew-resize" : "";
  if (next === "salle") {
    caption(copy.room, copy.light);
    plate("nuit", copy.room + " · " + copy.light, "jour");
    comparison(copy.day, copy.night);
  } else if (next === "partie") review();
  else if (next === "lecture") read();
  else if (next === "visite") {
    caption(copy.visit, copy.garden);
    if (!reduced.matches) tour.play().catch(() => {});
  }
}
function advance() {
  if (move === sequence.length - 1) switchScene("lecture", byId("preview-lecture"));
  else { move += 1; review(); }
}
byId("next").onclick = stone.onclick = advance;
byId("previous").onclick = () => { if (move > 0) { move -= 1; review(); } };
byId("variant").onclick = () => { influence = !influence; read(); };
compare.oninput = divide;
function scrub(event) {
  const rect = picture.getBoundingClientRect();
  compare.value = Math.max(0,Math.min(100,(event.clientX-rect.left)*100/rect.width));
  divide();
}
picture.onpointerdown = event => {
  if (!(view in split) || event.button !== 0) return;
  picture.setPointerCapture(event.pointerId);
  compare.focus({preventScroll:true});
  scrub(event);
};
picture.onpointermove = event => { if (picture.hasPointerCapture(event.pointerId)) scrub(event); };
picture.ondragstart = () => false;

function switchScene(next, focus) {
  if (next === view) return;
  sceneAnimation?.cancel();
  render(next);
  focus?.focus({preventScroll:true});
  if (!reduced.matches) {
    sceneAnimation = scene.animate([{opacity:.74},{opacity:1}], {duration:185,easing:"ease-out"});
  }
}
const tabButtons = [...tabs.querySelectorAll("button")];
tabs.addEventListener("click", event => {
  const button = event.target.closest("[data-preview]");
  if (button) switchScene(button.dataset.preview);
});
tabs.addEventListener("keydown", event => {
  const index = tabButtons.indexOf(event.target);
  if (index < 0) return;
  const target = {ArrowLeft:(index+2)%3,ArrowRight:(index+1)%3,Home:0,End:2}[event.key];
  if (target === undefined) return;
  event.preventDefault();
  switchScene(tabButtons[target].dataset.preview, tabButtons[target]);
});
scene.addEventListener("click", event => {
  const link = event.target.closest("[data-scene]");
  if (!link) return;
  event.preventDefault();
  switchScene(link.dataset.scene);
  byId(link.dataset.scene === "visite" ? "visit-controls" : "room-controls").querySelector("a").focus({preventScroll:true});
});
tabs.hidden = false;
render("salle");
})();
