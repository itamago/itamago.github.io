"""Derives the goban in 3D of the site from the models of Goban : its board, its legs and its stone, their kaya and shell.

    py -3 tools/goban_model.py [--ease <the Ease repository, by default the folder ease beside the site>]

Reads, never writes, in Ease :
  projects/Goban/assets/models/goban/goban/goban-src.glb   the 19x19 board (mesh goban) and its four legs (mesh LegsLR)
  projects/Goban/assets/models/goban/stone/stone-src.glb   a stone (mesh stone)
These are the authoring files : their textures are PNG, their vertices float.

Writes :
  assets/site/goban3d-model.js      the three meshes, quantized, in base 64 : the policy of the site forbids fetch, a script
                                    may be loaded ; the lines of the grid as measured on the texture of the top
  assets/goban/goban3d-kaya-<w>.jpg the wood of the board and the legs (TexBase), 2048 and 1024 wide
  assets/goban/goban3d-ao.jpg       their ambient occlusion side by side, grey : the board, the legs, the stone (512 each)
The stones have no image : the game gives each colour a constant albedo. goban3d.js draws them, with the scales of the game. The board's top is at height 0 there, the floor below it. Needs Pillow and NumPy.
"""
import argparse
import base64
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT         = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_EASE = os.path.join(os.path.dirname(ROOT), "ease")
MODELS       = os.path.join("projects", "Goban", "assets", "models", "goban")
MODEL_JS     = os.path.join(ROOT, "assets", "site", "goban3d-model.js")
IMAGES_OUT   = os.path.join(ROOT, "assets", "goban")
KAYA_WIDTHS  = (2048, 1024)
AO_SIZE      = 512                      # One square per mesh in goban3d-ao.jpg, in this order :
AO_SLOTS     = ("goban", "LegsLR", "stone")
LINES        = 19

COMPONENTS = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS     = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def log(message):
    print(message, flush=True)


class Glb:
    """A binary glTF : its JSON, its buffer, its accessors as arrays, its images as Pillow images."""

    def __init__(self, path):
        data = open(path, "rb").read()
        magic, _, length = struct.unpack_from("<III", data, 0)
        if magic != 0x46546C67:
            sys.exit("%s : not a glb" % path)
        offset, chunks = 12, {}
        while offset < length:
            size, kind = struct.unpack_from("<II", data, offset)
            chunks[kind] = data[offset + 8: offset + 8 + size]
            offset += 8 + size
        self.json, self.binary = json.loads(chunks[0x4E4F534A]), chunks[0x004E4942]

    def view(self, index):
        view = self.json["bufferViews"][index]
        start = view.get("byteOffset", 0)
        return self.binary[start: start + view["byteLength"]], view.get("byteStride", 0)

    def accessor(self, index):
        a = self.json["accessors"][index]
        data, stride = self.view(a["bufferView"])
        kind, width = np.dtype(COMPONENTS[a["componentType"]]), WIDTHS[a["type"]]
        stride = stride or kind.itemsize * width
        rows = [np.frombuffer(data, dtype=kind, count=width, offset=a.get("byteOffset", 0) + i * stride) for i in range(a["count"])]
        values = np.array(rows, dtype=np.float64)
        if a.get("normalized"):
            values /= np.iinfo(kind).max
        return values

    def mesh(self, name):
        """Positions in the scene (the translation of its node applied), normals, both UV sets, triangles."""
        for node in self.json["nodes"]:
            if "mesh" in node and self.json["meshes"][node["mesh"]]["name"] == name:
                if "rotation" in node or "scale" in node:
                    sys.exit("%s : only a translation is expected on its node" % name)
                primitive = self.json["meshes"][node["mesh"]]["primitives"][0]
                attributes = primitive["attributes"]
                return {"position": self.accessor(attributes["POSITION"]) + np.array(node.get("translation", [0, 0, 0])),
                        "normal": self.accessor(attributes["NORMAL"]),
                        "uv0": self.accessor(attributes["TEXCOORD_0"]),
                        "uv1": self.accessor(attributes["TEXCOORD_1"]),
                        "indices": self.accessor(primitive["indices"]).astype(np.int64).ravel()}
        sys.exit("no mesh %s" % name)

    def image(self, name):
        for image in self.json["images"]:
            if image.get("name") == name:
                import io
                data, _ = self.view(image["bufferView"])
                return Image.open(io.BytesIO(data))
        sys.exit("no image %s" % name)


def quantize(mesh, slot, top):
    """Vertices of 24 bytes : position u16 x3 (in the box of the mesh) and a pad, normal i16 x3 and a pad, UV u16 x2, UV of
    the occlusion u16 x2 (moved into its square of goban3d-ao.jpg). Heights put the top of the board at 0."""
    position = mesh["position"] - np.array([0.0, top, 0.0])
    low, size = position.min(0), np.maximum(position.max(0) - position.min(0), 1e-9)
    normal = mesh["normal"] / np.linalg.norm(mesh["normal"], axis=1, keepdims=True)
    uv1 = np.clip(mesh["uv1"], 0.0, 1.0)
    uv1[:, 0] = (slot + uv1[:, 0]) / len(AO_SLOTS)
    count = len(position)
    vertices = np.zeros(count, dtype=[("p", "<u2", 3), ("pp", "<u2"), ("n", "<i2", 3), ("np", "<i2"), ("t", "<u2", 2), ("o", "<u2", 2)])
    vertices["p"] = np.round((position - low) / size * 65535)
    vertices["n"] = np.round(normal * 32767)
    vertices["t"] = np.round(np.clip(mesh["uv0"], 0.0, 1.0) * 65535)
    vertices["o"] = np.round(uv1 * 65535)
    if count > 65535:
        sys.exit("too many vertices for 16-bit indices")
    return {"min": [round(float(v), 7) for v in low], "size": [round(float(v), 7) for v in size],
            "vertices": base64.b64encode(vertices.tobytes()).decode("ascii"),
            "indices": base64.b64encode(mesh["indices"].astype("<u2").tobytes()).decode("ascii"),
            "count": int(len(mesh["indices"]))}


def line_centres(profile):
    """The centres of the 19 lines along a profile of darkness (one value per texel) : the darkest dips, their weighted centre."""
    base = np.convolve(profile, np.ones(41) / 41.0, mode="same")
    dark = np.clip(base - profile, 0.0, None)
    groups = []
    for i in np.where(dark > dark.max() * 0.25)[0]:
        if groups and i - groups[-1][-1] <= 2:
            groups[-1].append(i)
        else:
            groups.append([i])
    groups.sort(key=lambda g: -dark[g].sum())
    centres = []
    for g in sorted(groups[:LINES]):
        index = np.arange(g[0] - 4, g[-1] + 5)
        weight = dark[index]
        centres.append(float((weight * (index + 0.5)).sum() / weight.sum()))
    if len(centres) != LINES:
        sys.exit("found %d lines on the top, not %d" % (len(centres), LINES))
    return np.array(centres)


def measure_grid(board, kaya):
    """The lines of the grid in the scene : the top face maps x to u and z to v linearly ; the lines are read on the texture."""
    position, uv = board["position"], board["uv0"]
    top = position[:, 1] > position[:, 1].max() - 2e-4
    face = top & (uv[:, 0] > 0.5)                       # the top face, on the right half of the texture
    x, z, u, v = position[face, 0], position[face, 2], uv[face, 0], uv[face, 1]
    ax, bx = np.polyfit(x, u, 1)
    az, bz = np.polyfit(z, v, 1)
    width, height = kaya.size
    grey = np.asarray(kaya.convert("L"), dtype=np.float64)
    u0, u1 = int(u.min() * width) + 8, int(u.max() * width) - 8
    v0, v1 = max(int(v.min() * height), 0) + 8, min(int(v.max() * height), height) - 8
    region = grey[v0:v1, u0:u1]
    columns = line_centres(region.mean(axis=0)) + u0
    rows = line_centres(region.mean(axis=1)) + v0
    xs = (columns / width - bx) / ax
    zs = (rows / height - bz) / az
    spacing_x, spacing_z = np.diff(xs).mean(), np.diff(zs).mean()
    log("grid : x %.5f .. %.5f, %.3f mm apart (deviation %.3f mm) ; z %.5f .. %.5f, %.3f mm apart (deviation %.3f mm)"
        % (xs[0], xs[-1], spacing_x * 1000, np.abs(np.diff(xs) - spacing_x).max() * 1000,
           zs[0], zs[-1], spacing_z * 1000, np.abs(np.diff(zs) - spacing_z).max() * 1000))
    return {"x0": round(float(xs[0]), 6), "dx": round(float(spacing_x), 6), "z0": round(float(zs[0]), 6), "dz": round(float(spacing_z), 6)}


def leg_centres(position):
    """The centre of each leg on the floor, one per quarter of the board, for the shadows on the floor."""
    centres = []
    for sz in (-1, 1):
        for sx in (-1, 1):
            quarter = position[(np.sign(position[:, 0]) == sx) & (np.sign(position[:, 2]) == sz)]
            middle = (quarter.min(0) + quarter.max(0)) / 2
            centres.append([round(float(middle[0]), 5), round(float(middle[2]), 5)])
    return centres


def save_jpeg(image, path, quality):
    image.save(path, quality=quality, optimize=True, progressive=True)
    log("%s : %dx%d, %d KB" % (os.path.relpath(path, ROOT).replace(os.sep, "/"), image.size[0], image.size[1], os.path.getsize(path) // 1024))


def main():
    parser = argparse.ArgumentParser(description="Derives the goban in 3D of the site from the models of Goban.")
    parser.add_argument("--ease", default=DEFAULT_EASE, help="the Ease repository")
    args = parser.parse_args()
    folder = os.path.join(args.ease, MODELS)
    goban, stone_glb = Glb(os.path.join(folder, "goban", "goban-src.glb")), Glb(os.path.join(folder, "stone", "stone-src.glb"))

    board, legs, stone = goban.mesh("goban"), goban.mesh("LegsLR"), stone_glb.mesh("stone")
    top = float(board["position"][:, 1].max())
    floor = float(min(board["position"][:, 1].min(), legs["position"][:, 1].min()))
    kaya = goban.image("TexBase").convert("RGB")
    grid = measure_grid(board, kaya)

    model = {"floor": round(floor - top, 6),
             "board": {"x": round(float(np.abs(board["position"][:, 0]).max()), 6), "z": round(float(np.abs(board["position"][:, 2]).max()), 6),
                       "y": round(float(board["position"][:, 1].min() - top), 6)},
             "legs": leg_centres(legs["position"]),
             "stone": {"radius": round(float(np.hypot(stone["position"][:, 0], stone["position"][:, 2]).max()), 6),
                       "height": round(float(stone["position"][:, 1].max()), 6)},
             "grid": grid,
             "meshes": {"board": quantize(board, AO_SLOTS.index("goban"), top),
                        "legs": quantize(legs, AO_SLOTS.index("LegsLR"), top),
                        "stone": quantize(stone, AO_SLOTS.index("stone"), 0.0)}}
    text = ("// Generated by tools/goban_model.py from the models of Goban : the board, its legs and a stone. Do not edit.\n"
            "window.GOBAN3D_MODEL = %s;\n" % json.dumps(model, separators=(",", ":")))
    with open(MODEL_JS, "w", encoding="utf-8", newline="\n") as out:
        out.write(text)
    log("assets/site/goban3d-model.js : %d KB ; %d + %d + %d vertices" % (len(text) // 1024, len(board["position"]), len(legs["position"]), len(stone["position"])))

    for width in KAYA_WIDTHS:
        save_jpeg(kaya.resize((width, width // 2), Image.LANCZOS), os.path.join(IMAGES_OUT, "goban3d-kaya-%d.jpg" % width), 80)
    ao = Image.new("L", (AO_SIZE * len(AO_SLOTS), AO_SIZE))
    for slot, (glb, name) in enumerate([(goban, "TexBoardAO"), (goban, "TexLegsAO_LR"), (stone_glb, "StoneAO")]):
        # The noise of the bake softened : the occlusion varies slowly, and the image is half as heavy
        square = glb.image(name).convert("L").resize((AO_SIZE, AO_SIZE), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0))
        ao.paste(square, (slot * AO_SIZE, 0))
    save_jpeg(ao, os.path.join(IMAGES_OUT, "goban3d-ao.jpg"), 82)


if __name__ == "__main__":
    main()
