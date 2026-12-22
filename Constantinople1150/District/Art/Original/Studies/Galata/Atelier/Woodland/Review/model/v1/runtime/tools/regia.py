"""Shared pieces of the woodland export: the bank frame, the .regia format and a small PNG writer. Numpy only."""
import hashlib, json, math, struct, zlib
import numpy as np
SEA = -34.2; DATUM = 57.47; TURN = -33.5; BANK = -38. - 33.5   # the constants in galata_site.py
def rot(x, y, a): a = math.radians(a); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
FORT = rot(-293.55, -1565.98, TURN)
def bank_to_game(u, v, h):
    x, y = rot(np.asarray(u, float), np.asarray(v, float), BANK); return FORT[0] + x, FORT[1] + y, SEA + np.asarray(h, float)
def game_to_local(x, y):
    u, v = rot(np.asarray(x, float) - FORT[0], np.asarray(y, float) - FORT[1], -BANK); return u - 201., -688.5 - v
def to_game(p): p = np.asarray(p, float); return np.stack(bank_to_game(p[..., 0] + 201., -688.5 - p[..., 1], p[..., 2] + DATUM), -1)
def yaw_game(deg): return (BANK - deg + 180.) % 360. - 180.
VERTEX = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'), ('detail', '<2f'), ('rgba', '4u1')])
def dec(v): v = np.clip(v, 0, 1); return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055)**2.4)
def enc(v): v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v**(1 / 2.4) - .055)
def tint_bytes(m):
    """Unreal's static mesh build stores sRGB_encode(byte / 255) and the shader reads that raw. Decode first so the shader sees m."""
    o = np.full((len(m), 4), 255, np.uint8); o[:, :3] = np.round(dec(m) * 255); return o
def pack(V, F, materials, **flags):
    meta = dict(materials=list(materials), nanite=False, collision=False, proxy=False, cast=True, df=False); meta.update(flags)
    meta.update(triangles=len(F), bbox=[np.round(V['pos'].min(0).astype(float), 4).tolist(), np.round(V['pos'].max(0).astype(float), 4).tolist()])
    payload = struct.pack('<4i', 115023, len(V), len(F), len(materials)) + V.tobytes() + F.astype('<i4').tobytes()
    meta['hash'] = hashlib.sha256(json.dumps(meta, sort_keys=True).encode() + payload).hexdigest(); return meta, payload
def load(path):
    b = path.read_bytes(); tok, n, m, s = struct.unpack('<4i', b[:16]); assert tok == 115023 and len(b) == 16 + 44 * n + 16 * m, path
    return np.frombuffer(b, VERTEX, n, 16), np.frombuffer(b, '<i4', m * 4, 16 + 44 * n).reshape(-1, 4), s, b
def png(path, a):
    """a: uint8 RGB, rows from the top."""
    h, w, c = a.shape; f = np.zeros((h, 1 + w * c), np.uint8); f[:, 0] = 1; r = a.reshape(h, w * c).astype(np.int16); q = r.copy(); q[:, c:] -= r[:, :-c]; f[:, 1:] = q & 255
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>2I5B', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + ch(b'IDAT', zlib.compress(f.tobytes(), 7)) + ch(b'IEND', b''))
