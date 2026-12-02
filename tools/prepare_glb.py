#!/usr/bin/env python3
"""
prepare_glb.py  -  bereitet das Blender-Export-GLB für den Web-Konfigurator vor.

  1. Texturen verkleinern / als JPEG neu kodieren  (18,5 MB -> ca. 4-6 MB, kürzere Ladezeit)
  2. Morph Targets ("Shape Keys") für die Korpusform hinzufügen:
        "Breite"  - unterer Korpus wird breiter
        "Tiefe"   - Zarge/Boden wird tiefer (Decke bleibt, Hals/Brücke bleiben passend)

Aufruf:  python3 tools/prepare_glb.py  <input.glb>  <output.glb>

Hinweis: Sauberer ist es, die Shape Keys direkt in Blender anzulegen (Objekt-Daten ->
Shape Keys, Namen "Breite" und "Tiefe"). Der Konfigurator sucht die Morph Targets nur
über ihren Namen - ein in Blender exportiertes GLB funktioniert also genauso.
"""
import sys, json, struct, io
import numpy as np
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
FULL_RES = {"Sounboard_color"}   # große sichtbare Hauptfläche: 2048 px, Rest 1024 px
MAX_SMALL = 1024

# ---------------------------------------------------------------- GLB lesen
data = open(SRC, "rb").read()
jlen = struct.unpack("<I", data[12:16])[0]
j = json.loads(data[20:20 + jlen])
off = 20 + jlen
blen = struct.unpack("<I", data[off:off + 4])[0]
bin_ = data[off + 8: off + 8 + blen]

# ---------------------------------------------------------------- Hilfsfunktionen
def quat_to_mat(q):
    x, y, z, w = q
    return np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - z*w),     2*(x*z + y*w)],
        [2*(x*y + z*w),     1 - 2*(x*x + z*z), 2*(y*z - x*w)],
        [2*(x*z - y*w),     2*(y*z + x*w),     1 - 2*(x*x + y*y)],
    ])

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def read_vec3(acc_i):
    a = j["accessors"][acc_i]
    bv = j["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bin_, dtype="<f4", count=a["count"] * 3, offset=o).reshape(-1, 3).astype(np.float64)

# ---------------------------------------------------------------- Körper-Koordinatensystem
# Alle Korpus-Teile (Backboard, Sideboards, Binding...) teilen sich Position + Rotation.
body_node = next(n for n in j["nodes"] if n.get("name") == "Backboard")
C = np.array(body_node["translation"])
R_BODY = quat_to_mat(body_node["rotation"])
R_BODY_INV = R_BODY.T

# Teile, die NICHT verformt werden (Ständer steht unabhängig vom Korpus)
SKIP = {"Bar", "Joint", "Legs", "Pading", "Pading.001", "Pading.002"}

# Breite/Tiefe in Metern (Weight 1.0)
K_WIDTH = 0.11    # relative Verbreiterung des unteren Korpus (+11 %)
K_DEPTH = 0.028   # Zarge/Boden rutscht um 2,8 cm nach hinten
Z_FRONT, Z_BACK = 0.046, -0.046   # Korpusdicke im Körper-System (siehe Auswertung)

def field(pb):
    """pb: Nx3 Punkte im Körper-System -> (d_breite, d_tiefe) je Nx3 Verschiebung."""
    x, y, z = pb[:, 0], pb[:, 1], pb[:, 2]
    w_width = 1.0 - smoothstep(-0.30, -0.03, y)         # unterer Korpus
    d_w = np.zeros_like(pb); d_w[:, 0] = x * K_WIDTH * w_width
    w_depth = 1.0 - smoothstep(-0.14, 0.00, y)          # bis zum Halsansatz
    t = np.clip((Z_FRONT - z) / (Z_FRONT - Z_BACK), 0, 1)
    t = t * t * (3 - 2 * t)
    d_d = np.zeros_like(pb); d_d[:, 2] = -K_DEPTH * t * w_depth
    return d_w, d_d

# ---------------------------------------------------------------- Morph Targets bauen
new_chunks = []          # (bytes) die an den BIN-Chunk angehängt werden
bin_cursor = len(bin_)
pad = lambda n: (4 - n % 4) % 4
bin_cursor += pad(bin_cursor)
extra_pad0 = pad(len(bin_))

def add_accessor(arr):
    global bin_cursor
    raw = arr.astype("<f4").tobytes()
    bv_i = len(j["bufferViews"])
    j["bufferViews"].append({"buffer": 0, "byteOffset": bin_cursor, "byteLength": len(raw), "target": 34962})
    acc_i = len(j["accessors"])
    j["accessors"].append({"bufferView": bv_i, "componentType": 5126, "count": int(arr.shape[0]), "type": "VEC3",
                           "min": arr.min(axis=0).tolist(), "max": arr.max(axis=0).tolist()})
    new_chunks.append(raw + b"\0" * pad(len(raw)))
    bin_cursor += len(raw) + pad(len(raw))
    return acc_i

morphed = 0
for node in j["nodes"]:
    if "mesh" not in node or node["name"] in SKIP:
        continue
    mesh = j["meshes"][node["mesh"]]
    R = quat_to_mat(node.get("rotation", [0, 0, 0, 1]))
    T = np.array(node.get("translation", [0, 0, 0]))
    S = np.array(node.get("scale", [1, 1, 1]))
    for prim in mesh["primitives"]:
        v = read_vec3(prim["attributes"]["POSITION"])
        world = (v * S) @ R.T + T
        pb = (world - C) @ R_BODY_INV.T
        d_w, d_d = field(pb)
        targets = []
        for d_b in (d_w, d_d):
            d_world = d_b @ R_BODY.T
            d_local = (d_world @ R) / S          # R^-1 = R^T  ->  (R^T d) = d @ R
            targets.append({"POSITION": add_accessor(d_local)})
        prim["targets"] = targets
    mesh["extras"] = {"targetNames": ["Breite", "Tiefe"]}
    mesh["weights"] = [0.0, 0.0]
    morphed += 1
print(f"Morph Targets für {morphed} Meshes erzeugt")

# ---------------------------------------------------------------- Texturen neu kodieren
img_blobs = {}
for i, im in enumerate(j["images"]):
    bv = j["bufferViews"][im["bufferView"]]
    raw = bin_[bv["byteOffset"]: bv["byteOffset"] + bv["byteLength"]]
    pil = Image.open(io.BytesIO(raw)).convert("RGB")
    limit = 2048 if im["name"] in FULL_RES else MAX_SMALL
    if max(pil.size) > limit:
        pil = pil.resize((limit, limit), Image.LANCZOS)
    out = io.BytesIO()
    pil.save(out, "JPEG", quality=82, optimize=True, subsampling=0)
    img_blobs[im["bufferView"]] = out.getvalue()
    im["mimeType"] = "image/jpeg"

# ---------------------------------------------------------------- BIN neu zusammensetzen
out_bin = bytearray()
N_ORIG = len(j["bufferViews"]) - sum(1 for _ in new_chunks)   # Anzahl Original-Views (vor den Morph-Views)
src_views = j["bufferViews"][:N_ORIG]
for idx, bv in enumerate(src_views):
    if idx in img_blobs:
        blob = img_blobs[idx]
    else:
        blob = bin_[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
    out_bin += b"\0" * pad(len(out_bin))
    bv["byteOffset"] = len(out_bin)
    bv["byteLength"] = len(blob)
    out_bin += blob
# Morph-Chunks (bereits mit eigenen Offsets relativ zur alten Größe) -> neu anhängen
morph_views = j["bufferViews"][N_ORIG:]
raw_all = b"".join(new_chunks)
base_old = len(bin_) + extra_pad0
out_bin += b"\0" * pad(len(out_bin))
base_new = len(out_bin)
for bv in morph_views:
    bv["byteOffset"] = base_new + (bv["byteOffset"] - base_old)
out_bin += raw_all
out_bin += b"\0" * pad(len(out_bin))
j["buffers"][0]["byteLength"] = len(out_bin)

# ---------------------------------------------------------------- GLB schreiben
jb = json.dumps(j, separators=(",", ":")).encode()
jb += b" " * pad(len(jb))
total = 12 + 8 + len(jb) + 8 + len(out_bin)
with open(DST, "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, total))
    f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
    f.write(struct.pack("<I4s", len(out_bin), b"BIN\0")); f.write(out_bin)
print(f"geschrieben: {DST}  ({total/1e6:.1f} MB)")
