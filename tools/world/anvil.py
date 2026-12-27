"""Writes blocks as Minecraft region files (Java 26.2). Light and height maps are left out: the game works them out when it loads a chunk."""
from __future__ import annotations
import math, struct, zlib

import numpy as np

DATA_VERSION = 4903                                            # 26.2
LOW, HIGH = -4, 20                                             # sections of the Overworld


class Num:                                                     # a number with its NBT type
    def __init__(self, tag, v): self.tag, self.v = tag, v
def byte(v): return Num(1, v)
def longs(a): return np.ascontiguousarray(a, dtype=">u8")


def nbt(v, out):
    """Appends the payload of a value to `out` and returns its tag number."""
    if isinstance(v, Num): out.append(struct.pack(">" + "bhiqfd"[v.tag - 1], v.v)); return v.tag
    if isinstance(v, bool): out.append(b"\1" if v else b"\0"); return 1
    if isinstance(v, int): out.append(struct.pack(">i", v)); return 3
    if isinstance(v, str): b = v.encode(); out.append(struct.pack(">H", len(b)) + b); return 8
    if isinstance(v, np.ndarray): out.append(struct.pack(">i", v.size) + v.tobytes()); return 12
    if isinstance(v, dict):
        for k, w in v.items(): body = []; t = nbt(w, body); n = k.encode(); out.append(struct.pack(">bH", t, len(n)) + n); out.extend(body)
        out.append(b"\0"); return 10
    body = []; tags = {nbt(w, body) for w in v}; assert len(tags) <= 1, tags; out.append(struct.pack(">bi", tags.pop() if tags else 0, len(v))); out.extend(body); return 9
def root(d): out = [b"\x0a\0\0"]; nbt(d, out); return b"".join(out)


def pack(idx, n, least):
    """Palette numbers as longs; none runs over the end of a long."""
    bits = max(least, math.ceil(math.log2(n))); per = 64 // bits; a = np.zeros(-(-idx.size // per) * per, np.uint64); a[: idx.size] = idx; a = a.reshape(-1, per); return longs(np.bitwise_or.reduce(a << (np.arange(per, dtype=np.uint64) * np.uint64(bits)), axis=1))


def state(s):
    """"minecraft:x[a=b]" as the palette wants it."""
    name, _, props = s.partition("["); d = {"Name": name}
    if props: d["Properties"] = dict(p.split("=") for p in props[:-1].split(","))
    return d


def chunk(cx, cz, blocks, y0, names, biomes, biome_names, entities, settle, under=None):
    """blocks: [y, z, x] numbers into `names`, 16 x 16, from height y0 (a multiple of 16) up; below it is solid rock. biomes: 4 x 4 [z, x].
    entities: what chests, signs and the like hold. settle: positions the game should join to their neighbours when it loads them (fences...)."""
    def air(q):
        u, inv = np.unique(q, return_inverse=True); b = {"palette": [biome_names[i] for i in u]}
        if len(u) > 1: b["data"] = pack(np.tile(inv.reshape(-1), 4), len(u), 1)
        return b
    b = air(biomes); cave = b if under is None else air(np.where(under[0] >= 0, under[0], biomes)); lid = 0 if under is None else under[1]          # `under`: (biomes, -1 for none; up to which height), for what lies under the ground
    S = []; bed = np.zeros((16, 16, 16), int); bed[0] = 1
    for y in range(LOW, HIGH):
        if y * 16 < y0: pal, idx = (["minecraft:deepslate[axis=y]", "minecraft:bedrock"], bed) if y == LOW else ([("minecraft:stone" if y >= 0 else "minecraft:deepslate[axis=y]")], None)
        elif y * 16 - y0 < blocks.shape[0]: u, idx = np.unique(blocks[y * 16 - y0: y * 16 - y0 + 16], return_inverse=True); pal = [names[i] for i in u]
        else: pal, idx = ["minecraft:air"], None
        s = {"palette": [state(p) for p in pal]}
        if len(pal) > 1: s["data"] = pack(idx.reshape(-1), len(pal), 4)
        S.append({"Y": byte(y), "block_states": s, "biomes": cave if y * 16 < lid else b})
    post = [[] for _ in range(HIGH - LOW)]
    for x, y, z in settle: post[(y >> 4) - LOW].append(Num(2, (x & 15) | (y & 15) << 4 | (z & 15) << 8))
    return root({"DataVersion": DATA_VERSION, "xPos": cx, "yPos": LOW, "zPos": cz, "Status": "minecraft:full", "LastUpdate": Num(4, 0), "InhabitedTime": Num(4, 0), "sections": S, "block_entities": entities, "PostProcessing": post, "block_ticks": [], "fluid_ticks": [], "structures": {"References": {}, "starts": {}}})


def packed(*a): c = zlib.compress(chunk(*a), 6); return struct.pack(">IB", len(c) + 1, 2) + c


def region(chunks):
    """{(cx, cz): what `packed` made} of one region as a .mca file."""
    head = bytearray(8192); body = []; at = 2
    for (cx, cz), c in sorted(chunks.items()):
        n = -(-len(c) // 4096); struct.pack_into(">I", head, 4 * ((cz & 31) * 32 + (cx & 31)), at << 8 | n); body.append(c.ljust(n * 4096, b"\0")); at += n
    return bytes(head) + b"".join(body)
