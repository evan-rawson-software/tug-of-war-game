"""Read an uncompressed, interleaved OpenEXR file into a dict of channels."""
import struct
import numpy as np
def read_exr(p):
    b = open(p, 'rb').read(); i = 8; h = {}
    def s(i): j = b.index(b'\0', i); return b[i:j].decode(), j + 1
    while b[i]:
        n, i = s(i); t, i = s(i); L = struct.unpack_from('<i', b, i)[0]; h[n] = (t, b[i + 4:i + 4 + L]); i += 4 + L
    i += 1; x0, y0, x1, y1 = struct.unpack('<4i', h['dataWindow'][1]); W, H = x1 - x0 + 1, y1 - y0 + 1
    ch = []; d = h['channels'][1]; j = 0
    while d[j]:
        k = d.index(b'\0', j); ch.append((d[j:k].decode(), struct.unpack_from('<i', d, k + 1)[0])); j = k + 17
    assert h['compression'][1][0] == 0, 'want uncompressed'
    sz = sum({1: 2, 2: 4, 0: 4}[t] for _, t in ch) * W; off = np.frombuffer(b, '<u8', H, i); out = {n: np.empty((H, W), 'f4') for n, _ in ch}
    for y in range(H):
        o = int(off[y]); yy = struct.unpack_from('<i', b, o)[0] - y0; o += 8
        for n, t in ch: dt = {1: '<f2', 2: '<f4', 0: '<u4'}[t]; out[n][yy] = np.frombuffer(b, dt, W, o); o += W * (2 if t == 1 else 4)
    return out
