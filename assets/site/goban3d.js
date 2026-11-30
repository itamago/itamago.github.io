// itamago.com : a goban in 3D, drawn by the page in WebGL 2 without any library. The board, its legs and its stones are
// the models of the game, their kaya and their occlusion (goban3d-model.js and the images named on the canvas, derived by
// tools/goban_model.py), lit as the splash of the game lights them (GobanRendererGPU::RenderSplash) : its key light, the
// light of the tea room around, the same shading, ACES tone mapping ; its shadow on the paper after GobanSplash, softer.
// A game played on Online-Go.com is replayed on it, move by move ; its light follows the hour of the visitor's computer :
// morning, day, late afternoon, night (?moment=dusk forces one, to compare).
// Still when the visitor asks for less motion ; the image beside it when WebGL 2 or the model is missing ; paused out of view.
(function () {
  "use strict";
  var canvas = document.querySelector("[data-goban3d]");
  var MODEL = window.GOBAN3D_MODEL;
  if (!canvas || !MODEL) return;
  var figure = canvas.closest("figure");
  var still = false;
  try { still = window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (error) { /* motion then */ }
  var gl = null;
  try { gl = canvas.getContext("webgl2", { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: "low-power" }); } catch (error) { gl = null; }
  if (!gl) return;            // the image stays

  // The scales of the game (GobanRendererGPU.h) : the board stretched on its three axes, the stones larger ; its top at height 0
  var SCALE_BOARD = [4.545, 4.213, 5.0], SCALE_STONE = 4.0;
  var GRID = { x0: MODEL.grid.x0 * SCALE_BOARD[0], dx: MODEL.grid.dx * SCALE_BOARD[0], z0: MODEL.grid.z0 * SCALE_BOARD[2], dz: MODEL.grid.dz * SCALE_BOARD[2] };
  var BOX = { x: MODEL.board.x * SCALE_BOARD[0], z: MODEL.board.z * SCALE_BOARD[2], floor: MODEL.floor * SCALE_BOARD[1] };
  var STONE_HEIGHT = MODEL.stone.height * SCALE_STONE;
  // splash-01.sgf of Goban : a game watched on Online-Go.com, kept with its moves only (no player, no link)
  var MOVES = ("pd dp cd qp oq lq po pp op oo qm np nq no qr rr pr rq qo ro rn mq so nr or mr rp qq rs sr cn os qs ec de dn dm en cp cq " +
               "co dq dj qc pc qd pe qe qf rf hc qk fd pf qg rg qh of qb rb ob qa oh mc nd mf md nh ni mh pk pj pl oj oi qi rh nk mi kh " +
               "ng og mg lh nf ph pg pi sg re sp ns lj jj ll kk mk nl km im om nm ko io lo mo kq kr jq jr iq gp fc ch dh dg eh ci cj eg fg " +
               "ff fh ee ed hf fe bj bk ef gf cf be di ej ei fi gg ge fj hg gh gi hh hi ih gk fk hk el bi bh aj bf").split(" ");
  var START = 46, SECONDS_MOVE = 1.8, SECONDS_DROP = 0.45, SECONDS_FADE = 0.5, SECONDS_REST = 6;

  // ---- Shaders ----------------------------------------------------------------------------------------------------
  // The shading of the game (ShaderModule_Lighting) : Burley diffuse and GGX for the key light, an omni light without
  // attenuation nor shadow ; the room around as an environment, its diffuse taken by the occlusion, its specular by the
  // split-sum fit ; exposure 0.85, ACES, sRGB
  var COMMON = [
    "precision highp float;",
    "uniform vec3 uKeyPos; uniform vec3 uKeyColor; uniform vec3 uEnvUp; uniform vec3 uEnvSide; uniform vec3 uEnvDown; uniform vec3 uCam;",
    "const float PI = 3.14159265;",
    "vec3 envAt(vec3 d) { return d.y > 0.0 ? mix(uEnvSide, uEnvUp, d.y) : mix(uEnvSide, uEnvDown, -d.y); }",
    "vec3 aces(vec3 x) { return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }",
    "vec3 encodeSRGB(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }",
    "vec4 toScreen(vec3 c, float a) { return vec4(encodeSRGB(aces(max(c * 0.85, 0.0))) * a, a); }",
    "vec3 shade(vec3 albedo, vec3 p, vec3 n, float roughness, float ao) {",
    "  vec3 v = normalize(uCam - p); vec3 l = normalize(uKeyPos - p); vec3 h = normalize(l + v);",
    "  float ndl = max(dot(n, l), 0.0), ndv = max(dot(n, v), 1e-4), ndh = max(dot(n, h), 0.0), vdh = max(dot(v, h), 0.0), ldh = max(dot(l, h), 0.0);",
    "  float a = max(roughness * roughness, 0.002), a2 = a * a;",
    "  float d = ndh * ndh * (a2 - 1.0) + 1.0, D = a2 / (PI * d * d);",
    "  float vis = 0.5 / max(ndl * sqrt(ndv * ndv * (1.0 - a2) + a2) + ndv * sqrt(ndl * ndl * (1.0 - a2) + a2), 1e-5);",
    "  float F = 0.04 + 0.96 * pow(1.0 - vdh, 5.0);",
    "  float fd90 = 0.5 + 2.0 * roughness * ldh * ldh;",
    "  float Fd = (1.0 + (fd90 - 1.0) * pow(1.0 - ndl, 5.0)) * (1.0 + (fd90 - 1.0) * pow(1.0 - ndv, 5.0)) / PI;",
    "  vec3 direct = ((1.0 - F) * Fd * albedo + D * vis * F) * uKeyColor * ndl * PI;",
    "  float Fr = 0.04 + (max(1.0 - roughness, 0.04) - 0.04) * pow(1.0 - ndv, 5.0);",
    "  vec4 r = roughness * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);",
    "  float a004 = min(r.x * r.x, exp2(-9.28 * ndv)) * r.x + r.y; vec2 ab = vec2(-1.04, 1.04) * a004 + r.zw;",
    "  float occlusion = clamp(pow(ndv + ao, exp2(-16.0 * roughness - 1.0)) - 1.0 + ao, 0.0, 1.0);",
    "  vec3 ambient = (1.0 - Fr) * albedo * envAt(n) * ao + (0.04 * ab.x + ab.y) * envAt(reflect(-v, n)) * occlusion;",
    "  return direct + ambient;",
    "}"
  ].join("\n");

  // The meshes of the game, quantized : a position in the box of the mesh, a normal, the UV of the wood, the UV of the occlusion ;
  // scaled as the game scales them, a stone moved to its intersection
  var VS_MODEL = "#version 300 es\n" +
    "layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNrm; layout(location=2) in vec2 aUv; layout(location=3) in vec2 aUvAo;\n" +
    "layout(location=4) in vec4 aInstance; layout(location=5) in float aAlpha;\n" +
    "uniform mat4 uViewProj; uniform vec3 uMin; uniform vec3 uSize; uniform vec3 uScale; uniform float uInstanced;\n" +
    "out vec3 vPos; out vec3 vNrm; out vec2 vUv; out vec2 vUvAo; out float vWhite; out float vAlpha;\n" +
    "void main() { vec4 inst = mix(vec4(0.0), aInstance, uInstanced); vec3 p = (uMin + aPos * uSize) * uScale + inst.xyz;\n" +
    "  vPos = p; vNrm = aNrm / uScale; vUv = aUv; vUvAo = aUvAo; vWhite = inst.w; vAlpha = mix(1.0, aAlpha, uInstanced);\n" +
    "  gl_Position = uViewProj * vec4(p, 1.0); }";

  // The board and the legs : the kaya of the game, its occlusion ; on the top, the contact of the stones (OcclusionGridFactor)
  var FS_WOOD = "#version 300 es\n" + COMMON + "\n" + [
    "in vec3 vPos; in vec3 vNrm; in vec2 vUv; in vec2 vUvAo; in float vWhite; in float vAlpha; out vec4 outColor;",
    "uniform sampler2D uKaya; uniform sampler2D uAo; uniform highp sampler2D uStones; uniform float uRoughness; uniform float uContact;",
    "const vec2 ORIGIN = vec2(" + GRID.x0 + ", " + GRID.z0 + "); const vec2 SPACING = vec2(" + GRID.dx + ", " + GRID.dz + ");",
    "const float CENTER = " + (0.5 * STONE_HEIGHT) + "; const float RADIUS = " + (0.47 * Math.min(GRID.dx, GRID.dz)) + ";",
    "float contact(vec3 p) {",
    "  if (p.y < -0.5 * CENTER || p.y > 2.0 * CENTER) return 1.0;",
    "  ivec2 c0 = ivec2(floor((p.xz - ORIGIN) / SPACING + 0.5)); float sum = 0.0;",
    "  for (int dz = -1; dz <= 1; dz++) for (int dx = -1; dx <= 1; dx++) {",
    "    ivec2 c = c0 + ivec2(dx, dz); if (c.x < 0 || c.y < 0 || c.x > 18 || c.y > 18) continue;",
    "    float occ = texelFetch(uStones, c, 0).r; if (occ <= 0.0) continue;",
    "    vec2 xz = ORIGIN + vec2(c) * SPACING; vec3 to = vec3(xz.x, CENTER, xz.y) - p;",
    "    float d2 = max(dot(to, to), RADIUS * RADIUS); sum += occ * (RADIUS * RADIUS / d2) * max(to.y * inversesqrt(d2), 0.0); }",
    "  return 1.0 - 0.8 * clamp(sum, 0.0, 1.0); }",
    "void main() {",
    "  vec3 n = normalize(vNrm); vec3 albedo = texture(uKaya, vUv).rgb; float ao = texture(uAo, vUvAo).r;",
    "  if (uContact > 0.5) ao *= contact(vPos);",
    "  outColor = toScreen(shade(albedo, vPos, n, uRoughness, ao), 1.0); }"
  ].join("\n");

  // The stones : the constant albedo of each colour, the roughness and the occlusion of the stone of the game
  var FS_STONE = "#version 300 es\n" + COMMON + "\n" + [
    "in vec3 vPos; in vec3 vNrm; in vec2 vUv; in vec2 vUvAo; in float vWhite; in float vAlpha; out vec4 outColor;",
    "uniform sampler2D uAo;",
    "void main() {",
    "  vec3 albedo = mix(vec3(0.012, 0.014, 0.018), vec3(0.82, 0.79, 0.70), vWhite);",
    "  outColor = toScreen(shade(albedo, vPos, normalize(vNrm), 0.24, texture(uAo, vUvAo).r), vAlpha); }"
  ].join("\n");

  // The shadow on the paper, after the splash : the ink of the page under the footprint of the feet seen by the eye, a little
  // below its centre ; soft, no edge : it fades as a gaussian, to nothing well before the edges of the canvas, dithered
  var VS_PAPER = "#version 300 es\nvoid main() { vec2 p = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0); gl_Position = vec4(p, 0.0, 1.0); }";
  var FS_PAPER = "#version 300 es\nprecision highp float;\nuniform vec2 uCenter; uniform vec2 uRadius; out vec4 outColor;\n" +
    "void main() { float d = length((gl_FragCoord.xy - uCenter) / uRadius);\n" +
    "  float a = 0.42 * exp(-d * d / 0.5) * (1.0 - smoothstep(1.2, 1.6, d));\n" +
    "  a = max(a + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0, 0.0);\n" +
    "  outColor = vec4(vec3(36.0, 33.0, 29.0) / 255.0 * a, a); }";

  function compile(type, source) {
    var shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    return shader;
  }
  function program(vs, fs) {
    var p = gl.createProgram();
    gl.attachShader(p, compile(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    var uniforms = {};
    for (var i = 0, count = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < count; i++) {
      var name = gl.getActiveUniform(p, i).name;
      uniforms[name] = gl.getUniformLocation(p, name);
    }
    return { id: p, u: uniforms };
  }

  // ---- Geometry ---------------------------------------------------------------------------------------------------
  function bytes(text) {
    var raw = window.atob(text), out = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
    return out;
  }
  // A mesh of goban3d-model.js : vertices of 24 bytes (position u16 x3, normal i16 x3, UV u16 x2, UV of the occlusion u16 x2)
  function modelMesh(m, scale) {
    var vao = gl.createVertexArray(), vertices = gl.createBuffer(), indices = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vertices);
    gl.bufferData(gl.ARRAY_BUFFER, bytes(m.vertices), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 24, 0);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.SHORT, true, 24, 8);
    gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.UNSIGNED_SHORT, true, 24, 16);
    gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_SHORT, true, 24, 20);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indices);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, bytes(m.indices), gl.STATIC_DRAW);
    gl.vertexAttrib4f(4, 0, 0, 0, 0); gl.vertexAttrib1f(5, 1);
    return { vao: vao, count: m.count, min: m.min, size: m.size, scale: scale };
  }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }

  var woodProgram, stoneProgram, paperProgram;
  try {
    woodProgram = program(VS_MODEL, FS_WOOD);
    stoneProgram = program(VS_MODEL, FS_STONE);
    paperProgram = program(VS_PAPER, FS_PAPER);
  } catch (error) {
    return;                     // the image stays
  }
  var boardMesh = modelMesh(MODEL.meshes.board, SCALE_BOARD), legsMesh = modelMesh(MODEL.meshes.legs, SCALE_BOARD);
  var stoneMesh = modelMesh(MODEL.meshes.stone, [SCALE_STONE, SCALE_STONE, SCALE_STONE]);
  var instances = gl.createBuffer();
  gl.bindVertexArray(stoneMesh.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, instances);
  gl.bufferData(gl.ARRAY_BUFFER, 400 * 20, gl.DYNAMIC_DRAW);
  gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 4, gl.FLOAT, false, 20, 0); gl.vertexAttribDivisor(4, 1);
  gl.enableVertexAttribArray(5); gl.vertexAttribPointer(5, 1, gl.FLOAT, false, 20, 16); gl.vertexAttribDivisor(5, 1);
  var paperVao = gl.createVertexArray();
  gl.bindVertexArray(null);

  // The stones on the board, for their contact : one texel per intersection, its coverage in red
  var stonesTexture = gl.createTexture(), stonesPixels = new Uint8Array(19 * 19 * 4);
  gl.bindTexture(gl.TEXTURE_2D, stonesTexture);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 19, 19, 0, gl.RGBA, gl.UNSIGNED_BYTE, stonesPixels);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);

  // The images : the kaya (sRGB, the larger one on a large canvas), the occlusion (linear)
  var anisotropy = gl.getExtension("EXT_texture_filter_anisotropic");
  function texture(url, srgb, mipmaps, done) {
    var image = new Image(), id = gl.createTexture();
    image.decoding = "async";
    image.onload = function () {
      gl.bindTexture(gl.TEXTURE_2D, id);
      gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, image);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      if (mipmaps) {
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        if (anisotropy) gl.texParameterf(gl.TEXTURE_2D, anisotropy.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(anisotropy.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
      } else {
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      }
      done();
    };
    image.src = url;
    return id;
  }

  // ---- The game : moves, captures --------------------------------------------------------------------------------
  var grid = [], stones = [], moveNext = 0, clockMove = 0, restUntil = -1;
  function reset() { grid = []; for (var i = 0; i < 361; i++) grid.push(null); stones = []; }
  function group(index, color, seen) {
    var stack = [index], members = [], liberties = 0;
    seen[index] = true;
    while (stack.length) {
      var at = stack.pop(); members.push(at);
      var x = at % 19, y = (at - x) / 19;
      [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]].forEach(function (p) {
        if (p[0] < 0 || p[1] < 0 || p[0] > 18 || p[1] > 18) return;
        var other = p[1] * 19 + p[0], stoneThere = grid[other];
        if (!stoneThere) { liberties++; return; }
        if (stoneThere.color === color && !seen[other]) { seen[other] = true; stack.push(other); }
      });
    }
    return { members: members, liberties: liberties };
  }
  function play(index, now, animated) {
    var move = MOVES[index];
    var x = move.charCodeAt(0) - 97, y = move.charCodeAt(1) - 97, color = index % 2 ? 1 : 0;
    var at = y * 19 + x;
    if (x < 0 || y < 0 || x > 18 || y > 18 || grid[at]) return;
    var s = { x: x, y: y, color: color, born: animated ? now : -1e9, gone: -1 };
    grid[at] = s; stones.push(s);
    [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]].forEach(function (p) {
      if (p[0] < 0 || p[1] < 0 || p[0] > 18 || p[1] > 18) return;
      var other = p[1] * 19 + p[0];
      if (!grid[other] || grid[other].color === color) return;
      var g = group(other, grid[other].color, {});
      if (g.liberties === 0) g.members.forEach(function (m) { grid[m].gone = animated ? now : -1e9; grid[m] = null; });
    });
  }
  function start(now) {
    reset();
    for (var i = 0; i < START; i++) play(i, now, false);
    moveNext = START;
    clockMove = now + (still ? 1e9 : 1.2);
  }

  // ---- Light from the hour of the visitor ---------------------------------------------------------------------------
  // The day is the splash : its key light in front of the window of the room (GobanSettings : (1, .90, .78) x 0.71), the light
  // of the room around, darker from its ceiling than from its walls and its tatami. The other hours move and tint them.
  var hour = new Date().getHours() + new Date().getMinutes() / 60;
  var moment = hour >= 5.5 && hour < 11 ? "morning" : hour >= 11 && hour < 16 ? "day" : hour >= 16 && hour < 19.5 ? "dusk" : "night";
  var asked = /[?&]moment=(morning|day|dusk|night)\b/.exec(window.location.search);
  if (asked) moment = asked[1];
  var ROOM = { up: [0.36, 0.22, 0.1], side: [0.8, 0.64, 0.36], down: [0.6, 0.46, 0.24] };
  var LIGHTS = {
    morning: { key: [-10.9, 5.3, -1.2], color: [1.0, 0.95, 0.88], intensity: 0.68, room: [0.92, 0.95, 1.0] },
    day:     { key: [-10.9, 5.3, -1.2], color: [1.0, 0.9, 0.78],  intensity: 0.71, room: [1.0, 1.0, 1.0] },
    dusk:    { key: [-9.0, 2.6, 4.5],   color: [1.0, 0.72, 0.46], intensity: 0.85, room: [0.85, 0.68, 0.55] },
    night:   { key: [3.0, 4.0, 3.5],    color: [1.0, 0.74, 0.42], intensity: 0.9,  room: [0.32, 0.3, 0.36] }
  };
  var light = LIGHTS[moment];
  function tint(a, b) { return [a[0] * b[0], a[1] * b[1], a[2] * b[2]]; }
  var keyColor = light.color.map(function (c) { return c * light.intensity; });
  var envUp = tint(ROOM.up, light.room), envSide = tint(ROOM.side, light.room), envDown = tint(ROOM.down, light.room);
  if (figure) figure.setAttribute("data-moment", moment);

  // ---- Camera and frame ---------------------------------------------------------------------------------------------
  // As the splash : 30 degrees of field, 33 degrees above the board, the whole board seen within 1.22 of its radius
  var FOV = 30 * Math.PI / 180, PITCH = 33 * Math.PI / 180, FIT = 1.22, YAW = -40 * Math.PI / 180;
  var CENTER = [0, BOX.floor / 2, 0];
  var RADIUS = 0.5 * Math.hypot(2 * BOX.x, -BOX.floor, 2 * BOX.z), DISTANCE = FIT * RADIUS / Math.sin(FOV / 2);
  var FEET = [[-BOX.x, BOX.floor, -BOX.z], [BOX.x, BOX.floor, -BOX.z], [BOX.x, BOX.floor, BOX.z], [-BOX.x, BOX.floor, BOX.z]];
  function perspective(fov, aspect, near, far) {
    var f = 1 / Math.tan(fov / 2), nf = 1 / (near - far);
    return [f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0];
  }
  function lookAt(eye, target) {
    var z = norm(sub(eye, target)), x = norm(cross([0, 1, 0], z)), y = cross(z, x);
    return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1];
  }
  function multiply(a, b) {
    var out = [];
    for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) {
      out[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    }
    return out;
  }
  // A point of the scene in pixels of the canvas, from its bottom left
  function project(m, p) {
    var x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13];
    var w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    return [(x / w * 0.5 + 0.5) * canvas.width, (y / w * 0.5 + 0.5) * canvas.height];
  }

  // The pointer near the goban : over its figure, or less than NEAR pixels from it ; where, from -1 to 1 across the figure
  var NEAR = 48, near = false, pointer = [0, 0], client = null;
  function locate() {
    if (!client) { near = false; return; }
    var rect = figure.getBoundingClientRect(), x = client[0], y = client[1];
    near = x > rect.left - NEAR && x < rect.right + NEAR && y > rect.top - NEAR && y < rect.bottom + NEAR;
    pointer = near ? [Math.max(-1, Math.min(1, (x - rect.left) / rect.width * 2 - 1)), Math.max(-1, Math.min(1, (y - rect.top) / rect.height * 2 - 1))] : [0, 0];
    if (near) schedule();
  }
  if (!still && figure) {
    document.addEventListener("pointermove", function (event) { client = [event.clientX, event.clientY]; locate(); }, { passive: true });
    document.addEventListener("pointerout", function (event) { if (!event.relatedTarget) { client = null; locate(); } });
    document.addEventListener("pointerup", function (event) { if (event.pointerType !== "mouse") { client = null; locate(); } });
    document.addEventListener("pointercancel", function () { client = null; locate(); });
    window.addEventListener("scroll", locate, { passive: true });
  }

  function resize() {
    var ratio = Math.min(window.devicePixelRatio || 1, 1.75);
    var width = Math.round(canvas.clientWidth * ratio), height = Math.round(canvas.clientHeight * ratio);
    if (canvas.width !== width || canvas.height !== height) { canvas.width = width; canvas.height = height; }
  }

  var kayaTexture, aoTexture, ready = false;
  var visible = true, running = false, origin = performance.now() / 1000, last = -1;
  var turn = YAW, engaged = 0, pointerSmooth = [0, 0];
  function frame() {
    running = false;
    var now = performance.now() / 1000 - origin;
    var dt = last < 0 || still ? 0 : Math.min(Math.max(now - last, 0), 0.1);     // a pause out of view : no jump
    last = now;
    resize();
    if (!ready || !canvas.width || !canvas.height) return;

    // The game goes on : a move, its captures ; at its end a rest, the stones fade, then again
    if (!still) {
      if (restUntil < 0 && moveNext >= MOVES.length) { restUntil = now + SECONDS_REST; }
      if (restUntil >= 0 && now >= restUntil) {
        stones.forEach(function (s) { if (s.gone < 0) s.gone = now; });
        if (now >= restUntil + SECONDS_FADE * 2) { restUntil = -1; start(now); stones.forEach(function (s) { s.born = now - (SECONDS_DROP * 0.4); }); }
      } else if (restUntil < 0 && now >= clockMove) {
        play(moveNext++, now, true);
        clockMove = now + SECONDS_MOVE;
      }
    }

    // Camera : turning slowly around the board as the splash does (0.1 radian a second, from where it starts) ; the pointer
    // near the goban, the turn eases to a stop and the goban follows the pointer ; the pointer gone, it turns on from there
    engaged += ((near ? 1 : 0) - engaged) * (1 - Math.exp(-dt * 2.5));
    pointerSmooth[0] += (pointer[0] - pointerSmooth[0]) * (1 - Math.exp(-dt * 4));
    pointerSmooth[1] += (pointer[1] - pointerSmooth[1]) * (1 - Math.exp(-dt * 4));
    turn += 0.1 * dt * (1 - engaged);
    var yaw = turn + pointerSmooth[0] * 0.22;
    var pitch = PITCH - pointerSmooth[1] * 0.05;
    var eye = [CENTER[0] + DISTANCE * Math.cos(pitch) * Math.sin(yaw), CENTER[1] + DISTANCE * Math.sin(pitch), CENTER[2] + DISTANCE * Math.cos(pitch) * Math.cos(yaw)];
    var viewProj = multiply(perspective(FOV, canvas.width / canvas.height, 0.5, DISTANCE + 2 * RADIUS), lookAt(eye, CENTER));

    // Stones : their height while they drop, their opacity while they fade ; the texture of their contact
    var data = new Float32Array(400 * 5), count = 0;
    stonesPixels.fill(0);
    stones = stones.filter(function (s) { return s.gone < 0 || now - s.gone < SECONDS_FADE; });
    stones.forEach(function (s) {
      if (count >= 400) return;
      var age = Math.min((now - s.born) / SECONDS_DROP, 1), ease = 1 - Math.pow(1 - age, 3);
      var alpha = Math.min(age * 2.5, 1) * (s.gone < 0 ? 1 : Math.max(1 - (now - s.gone) / SECONDS_FADE, 0));
      var lift = (1 - ease) * 4 * STONE_HEIGHT;
      data.set([GRID.x0 + s.x * GRID.dx, lift, GRID.z0 + s.y * GRID.dz, s.color, alpha], count * 5);
      count++;
      var cover = Math.round(255 * alpha * (1 - Math.min(lift / (4 * STONE_HEIGHT), 1)));
      var p = (s.y * 19 + s.x) * 4;
      stonesPixels[p] = Math.max(stonesPixels[p], cover);
    });

    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

    // The shadow on the paper : the footprint of the feet seen by the eye, its centre lowered a little
    var low = [Infinity, Infinity], high = [-Infinity, -Infinity];
    FEET.forEach(function (foot) {
      var q = project(viewProj, foot);
      low = [Math.min(low[0], q[0]), Math.min(low[1], q[1])]; high = [Math.max(high[0], q[0]), Math.max(high[1], q[1])];
    });
    var radius = [(high[0] - low[0]) / 2, (high[1] - low[1]) / 2];
    gl.disable(gl.DEPTH_TEST);
    gl.useProgram(paperProgram.id);
    gl.uniform2f(paperProgram.u.uCenter, (low[0] + high[0]) / 2 + 0.03 * radius[0], (low[1] + high[1]) / 2 - 0.08 * radius[1]);
    gl.uniform2f(paperProgram.u.uRadius, radius[0], radius[1]);
    gl.bindVertexArray(paperVao);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    function lights(p) {
      gl.uniformMatrix4fv(p.u.uViewProj, false, viewProj);
      gl.uniform3fv(p.u.uKeyPos, light.key);
      gl.uniform3fv(p.u.uKeyColor, keyColor);
      gl.uniform3fv(p.u.uEnvUp, envUp);
      gl.uniform3fv(p.u.uEnvSide, envSide);
      gl.uniform3fv(p.u.uEnvDown, envDown);
      gl.uniform3fv(p.u.uCam, eye);
    }
    function draw(p, m, instanced) {
      gl.uniform3fv(p.u.uMin, m.min);
      gl.uniform3fv(p.u.uSize, m.size);
      gl.uniform3fv(p.u.uScale, m.scale);
      gl.uniform1f(p.u.uInstanced, instanced ? 1 : 0);
      gl.bindVertexArray(m.vao);
      if (instanced) gl.drawElementsInstanced(gl.TRIANGLES, m.count, gl.UNSIGNED_SHORT, 0, instanced);
      else gl.drawElements(gl.TRIANGLES, m.count, gl.UNSIGNED_SHORT, 0);
    }

    gl.enable(gl.DEPTH_TEST);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, stonesTexture);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 19, 19, gl.RGBA, gl.UNSIGNED_BYTE, stonesPixels);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, kayaTexture);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, aoTexture);
    gl.useProgram(woodProgram.id);
    lights(woodProgram);
    gl.uniform1i(woodProgram.u.uStones, 0); gl.uniform1i(woodProgram.u.uKaya, 1); gl.uniform1i(woodProgram.u.uAo, 2);
    gl.uniform1f(woodProgram.u.uRoughness, 0.38);   // MatBoard
    gl.uniform1f(woodProgram.u.uContact, 1);
    draw(woodProgram, boardMesh, 0);
    gl.uniform1f(woodProgram.u.uRoughness, 0.46);   // MatLegsLR
    gl.uniform1f(woodProgram.u.uContact, 0);
    draw(woodProgram, legsMesh, 0);

    if (count) {
      gl.useProgram(stoneProgram.id);
      lights(stoneProgram);
      gl.uniform1i(stoneProgram.u.uAo, 2);
      gl.bindBuffer(gl.ARRAY_BUFFER, instances);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, data.subarray(0, count * 5));
      draw(stoneProgram, stoneMesh, count);
    }
    gl.bindVertexArray(null);

    if (!still) schedule();
  }
  function schedule() {
    if (running || !visible || document.hidden) return;
    running = true;
    window.requestAnimationFrame(frame);
  }

  // Shown once its two images are there ; until then, the still image
  var waiting = 2;
  function loaded() {
    if (--waiting) return;
    ready = true;
    figure.classList.add("is-live");
    if (still) frame(); else schedule();
  }
  var large = (figure ? figure.clientWidth : 0) * Math.min(window.devicePixelRatio || 1, 1.75) > 760;
  kayaTexture = texture(canvas.getAttribute(large ? "data-kaya-large" : "data-kaya"), true, true, loaded);
  aoTexture = texture(canvas.getAttribute("data-ao"), false, false, loaded);

  start(0);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; schedule(); }).observe(canvas);
  }
  document.addEventListener("visibilitychange", schedule);
  window.addEventListener("resize", function () { if (still) frame(); else schedule(); });
})();
