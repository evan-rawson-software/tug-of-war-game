"""widen_base.py REPO MORE: moves everything in the Warband base's border (assets/buildings/v2/base_court.glb, base_court.py) MORE metres out from its middle on
every side, stretching only its walls between 1.2 and 3.4 m from it. It was made for 7 by 7 tiles; run once with 0.5 on 2026-12-26, for 8 by 8."""
import json, struct, sys
import numpy as np
p = sys.argv[1] + '/assets/buildings/v2/base_court.glb'; E = float(sys.argv[2])
b = bytearray(open(p, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o0 = 28 + n
for a in sorted({q['attributes']['POSITION'] for m in j['meshes'] for q in m['primitives']}):
    A = j['accessors'][a]; v = j['bufferViews'][A['bufferView']]; assert A['componentType'] == 5126 and v.get('byteStride', 12) == 12
    o = o0 + v.get('byteOffset', 0) + A.get('byteOffset', 0); X = np.frombuffer(bytes(b[o:o + 12 * A['count']]), '<f4').reshape(-1, 3).copy()
    for k in (0, 2): X[:, k] += np.sign(X[:, k]) * E * np.clip((np.abs(X[:, k]) - 1.2) / 2.2, 0, 1)
    b[o:o + 12 * A['count']] = X.astype('<f4').tobytes(); A['min'], A['max'] = X.min(0).tolist(), X.max(0).tolist()
t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); rest = bytes(b[20 + n:])
open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(t) + len(rest)) + struct.pack('<I4s', len(t), b'JSON') + t + rest)
print('widened', p)
