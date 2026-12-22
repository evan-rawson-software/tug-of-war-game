// Tug of War battle demo: reading the Blender unit models (assets/units/lod/<slug>.glb, and the Warband set in
// assets/units/v2/, see docs/art-sets.md) for the battles.
// Plain JavaScript with no three.js, so node can check every model (tests/unit-models.js); unit-models.js turns the
// result into instanced meshes.
// A model is one mesh whose every vertex follows exactly one bone (rigid binding), so it is drawn without skinning:
// each vertex carries its bone's number, and the bones' matrices for every frame of the four actions (and the fifth,
// `ability`, when the model has one: the Warband models do) are baked here into one table (a "flip-book" of poses, 24 a second) that the GPU reads. A unit on screen then costs a few numbers
// a frame (which frames, how far between them), and a whole crowd of one unit is one draw call.
(function (root) {
  'use strict';
  const FPS = 24;
  const ACTIONS = ['idle', 'walk', 'attack', 'die'];
  // actions a model may have; baked when it has them. `ability`: the unit's signature move, played once when it uses
  // its ability (unit-models.js); a model without one plays its attack instead
  const OPTIONAL = ['ability'];
  // the frame of the attack (24 a second) on which the blow lands, the arrow is loosed or the shot leaves, from each
  // unit's act_attack in tools/blender/units/<slug>.py; the game lines this frame up with the moment the battle
  // deals the damage. This table is the Classic set's only: a Warband model brings its own in its meta json
  // (assets/units/v2/meta/<slug>.json, written by tools/blender/v2/kit.py), passed to build() as meta
  const HIT = {
    winterguard_knight: 10, pikeman: 10, frostbreaker: 11, nightblade: 9, grunt: 10, cinder_ghoul: 10, wight: 11,
    fallen_lancer: 10, skeleton: 11, flung_goblin: 10, ironhide: 12, greater_demon: 11, bone_colossus: 13,
    ember_archer: 12, stormbow: 12, headhunter: 12, rimefiend: 12, runecaster: 10, flame_adept: 10, pale_priest: 10,
    storm_tyrant: 10, frostwing: 10, wyvern_rider: 10, wraith: 10, gargoyle: 10, dawn_cannon: 9, doomflinger: 11,
    bonehurler: 11, thunder_rider: 10, paladin: 10, firebrand: 10, earthshaker: 13, frost_wolf: 10, shade_imp: 10,
  };
  // the bone a shot leaves from: an archer's arrow, a catapult's load, the cannon's muzzle flash
  const LAUNCH = ['arrow', 'load', 'flash', 'barrel', 'tip'];
  // units whose own models aren't made yet stand in with one that moves alike; a unit leaves this list when its slug joins HIT
  const STAND_IN = {
    cinderfox: 'frost_wolf', duskpanther: 'frost_wolf', burrowback: 'frost_wolf', rimehorn: 'ironhide', stormcrow: 'frostwing',
    furnace_golem: 'earthshaker', coldsteel_sentry: 'headhunter', spark_drone: 'gargoyle', cobblekin: 'frostbreaker', decoy: 'wight',
  };
  const slugOf = name => String(name || '').toLowerCase().trim().replace(/\s+/g, '_');

  // ---------- GLB container ----------
  function parseGlb(data) {
    const u8 = data instanceof Uint8Array ? data : new Uint8Array(data);
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
    if (u8.byteLength < 20 || dv.getUint32(0, true) !== 0x46546C67) throw new Error('not a GLB file');
    if (dv.getUint32(4, true) !== 2) throw new Error('GLB version ' + dv.getUint32(4, true));
    let off = 12, json = null, bin = null;
    while (off + 8 <= u8.byteLength) {
      const len = dv.getUint32(off, true), type = dv.getUint32(off + 4, true), body = u8.subarray(off + 8, off + 8 + len);
      if (type === 0x4E4F534A) json = JSON.parse(new TextDecoder().decode(body));
      else if (type === 0x004E4942) bin = body;
      off += 8 + len;
    }
    if (!json || !bin) throw new Error('GLB without its JSON or binary chunk');
    return { json, bin };
  }
  const NCOMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const CTYPE = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
  // an accessor's values as plain numbers (normalized integers are scaled to 0..1 or -1..1)
  function accessor(g, i, asFloat = true) {
    const a = g.json.accessors[i]; if (!a) throw new Error('missing accessor ' + i);
    if (a.sparse) throw new Error('sparse accessors are not supported');
    const n = NCOMP[a.type], C = CTYPE[a.componentType], bv = g.json.bufferViews[a.bufferView];
    const size = C.BYTES_PER_ELEMENT, stride = (bv && bv.byteStride) || n * size, base = (bv.byteOffset || 0) + (a.byteOffset || 0);
    const dv = new DataView(g.bin.buffer, g.bin.byteOffset, g.bin.byteLength);
    const out = asFloat || a.normalized ? new Float32Array(a.count * n) : new C(a.count * n);
    const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
    const k = a.normalized ? 1 / NORM[a.componentType] : 1;
    for (let v = 0; v < a.count; v++) for (let c = 0; c < n; c++) {
      let x = dv[get](base + v * stride + c * size, true); if (a.normalized) x = Math.max(-1, x * k); out[v * n + c] = x;
    }
    return out;
  }

  // ---------- 4x4 matrices, column-major like glTF and three.js ----------
  function compose(t, q, s, o) {
    const [x, y, z, w] = q, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
    o[0] = (1 - (yy + zz)) * s[0]; o[1] = (xy + wz) * s[0]; o[2] = (xz - wy) * s[0]; o[3] = 0;
    o[4] = (xy - wz) * s[1]; o[5] = (1 - (xx + zz)) * s[1]; o[6] = (yz + wx) * s[1]; o[7] = 0;
    o[8] = (xz + wy) * s[2]; o[9] = (yz - wx) * s[2]; o[10] = (1 - (xx + yy)) * s[2]; o[11] = 0;
    o[12] = t[0]; o[13] = t[1]; o[14] = t[2]; o[15] = 1; return o;
  }
  function mul(a, b, o) {
    const r = new Float64Array(16);
    for (let c = 0; c < 4; c++) for (let rr = 0; rr < 4; rr++) r[c * 4 + rr] = a[rr] * b[c * 4] + a[4 + rr] * b[c * 4 + 1] + a[8 + rr] * b[c * 4 + 2] + a[12 + rr] * b[c * 4 + 3];
    o.set(r); return o;
  }
  const apply = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
  function slerp(a, b, k) {
    let [bx, by, bz, bw] = b, d = a[0] * bx + a[1] * by + a[2] * bz + a[3] * bw;
    if (d < 0) { d = -d; bx = -bx; by = -by; bz = -bz; bw = -bw; }
    let k0 = 1 - k, k1 = k;
    if (d < 0.9995) { const th = Math.acos(d), s = Math.sin(th); k0 = Math.sin((1 - k) * th) / s; k1 = Math.sin(k * th) / s; }
    const o = [a[0] * k0 + bx * k1, a[1] * k0 + by * k1, a[2] * k0 + bz * k1, a[3] * k0 + bw * k1], L = Math.hypot(...o) || 1;
    return o.map(v => v / L);
  }

  // one animation channel's value at time t
  function sampleChannel(ch, t) {
    const T = ch.times, V = ch.values, n = ch.n, last = T.length - 1, cubic = ch.interp === 'CUBICSPLINE';
    const at = i => { const o = cubic ? (i * 3 + 1) * n : i * n; return Array.from(V.subarray(o, o + n)); };
    if (t <= T[0]) return at(0);
    if (t >= T[last]) return at(last);
    let i = 0; while (i < last - 1 && T[i + 1] <= t) i++;
    if (ch.interp === 'STEP') return at(i);
    const k = (t - T[i]) / Math.max(1e-9, T[i + 1] - T[i]), a = at(i), b = at(i + 1);
    if (ch.path === 'rotation') return slerp(a, b, k);
    return a.map((v, j) => v + (b[j] - v) * k);
  }

  // ---------- a model: merged geometry, the baked pose table and what the game needs to know about it ----------
  // meta: a Warband model's meta json ({ hit, abilityHit, ... }, frames at 24 a second); left out for a Classic model,
  // whose hit frame is in HIT. Without either, the blow lands 40% of the way through the attack.
  function build(data, slug, meta) {
    const g = data.json ? data : parseGlb(data), J = g.json;
    const nodes = J.nodes || [];
    const mi = nodes.findIndex(n => n.mesh != null && n.skin != null);
    if (mi < 0) throw new Error('no skinned mesh');
    const skin = J.skins[nodes[mi].skin], joints = skin.joints, nB = joints.length;
    const boneNames = joints.map(j => nodes[j].name || 'bone' + j);
    const ibm = accessor(g, skin.inverseBindMatrices);
    const parent = nodes.map(() => -1); nodes.forEach((n, i) => (n.children || []).forEach(c => { parent[c] = i; }));
    // the nodes in an order where every parent comes before its children
    const order = [], seen = new Set();
    const visit = i => { if (seen.has(i)) return; if (parent[i] >= 0) visit(parent[i]); seen.add(i); order.push(i); };
    nodes.forEach((_, i) => visit(i));
    const rest = nodes.map(n => {
      if (n.matrix) { const m = n.matrix; return { M: Float64Array.from(m) }; }
      return { t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1] };
    });

    // geometry: every primitive merged, each vertex with its bone and its material (0 painted, 1 team cloth, 2 glow)
    const prims = J.meshes[nodes[mi].mesh].primitives;
    const parts = []; let nv = 0, ni = 0;
    for (const p of prims) {
      if (p.mode != null && p.mode !== 4) throw new Error('only triangle meshes are supported');
      const A = p.attributes;
      if (A.POSITION == null || A.JOINTS_0 == null || A.WEIGHTS_0 == null) throw new Error('a primitive without position or skin');
      const pos = accessor(g, A.POSITION), cnt = pos.length / 3;
      const mat = J.materials && p.material != null ? J.materials[p.material] : null, mname = (mat && mat.name) || '';
      const kind = /^team/i.test(mname) ? 1 : /^glow/i.test(mname) ? 2 : 0;
      const idx = p.indices != null ? accessor(g, p.indices, false) : Uint32Array.from({ length: cnt }, (_, i) => i);
      parts.push({ pos, nor: A.NORMAL != null ? accessor(g, A.NORMAL) : null, uv: A.TEXCOORD_0 != null ? accessor(g, A.TEXCOORD_0) : null, jo: accessor(g, A.JOINTS_0, false), we: accessor(g, A.WEIGHTS_0), kind, idx, cnt, mat });
      nv += cnt; ni += idx.length;
    }
    const position = new Float32Array(nv * 3), normal = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), bone = new Float32Array(nv), mat = new Float32Array(nv);
    const index = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let vo = 0, io = 0, mixed = 0;
    for (const q of parts) {
      position.set(q.pos, vo * 3); if (q.nor) normal.set(q.nor, vo * 3); else normal.fill(0, vo * 3, (vo + q.cnt) * 3);
      if (q.uv) uv.set(q.uv, vo * 2);
      for (let v = 0; v < q.cnt; v++) {
        let best = 0; for (let c = 1; c < 4; c++) if (q.we[v * 4 + c] > q.we[v * 4 + best]) best = c;
        if (q.we[v * 4 + best] < 0.99) mixed++;
        bone[vo + v] = q.jo[v * 4 + best]; mat[vo + v] = q.kind;
      }
      for (let i = 0; i < q.idx.length; i++) index[io + i] = q.idx[i] + vo;
      vo += q.cnt; io += q.idx.length;
    }

    // the painted texture (all three materials share it)
    let image = null;
    const m0 = parts.map(q => q.mat).find(m => m && m.pbrMetallicRoughness && m.pbrMetallicRoughness.baseColorTexture);
    if (m0) {
      const tex = J.textures[m0.pbrMetallicRoughness.baseColorTexture.index], img = J.images[tex.source];
      if (img && img.bufferView != null) { const bv = J.bufferViews[img.bufferView]; image = { bytes: g.bin.slice(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength), mime: img.mimeType || 'image/jpeg' }; }
    }

    // the actions, sampled on every frame (24 a second): for each frame and bone, the matrix that takes a vertex from
    // the model's rest place to where that bone carries it, kept as its top three rows (12 numbers)
    const anims = {};
    for (const a of J.animations || []) {
      const chans = [];
      let dur = 0;
      for (const ch of a.channels) {
        if (ch.target.node == null || !['translation', 'rotation', 'scale'].includes(ch.target.path)) continue;
        const s = a.samplers[ch.sampler], times = accessor(g, s.input), values = accessor(g, s.output);
        dur = Math.max(dur, times[times.length - 1]);
        chans.push({ node: ch.target.node, path: ch.target.path, times, values, n: ch.target.path === 'rotation' ? 4 : 3, interp: s.interpolation || 'LINEAR' });
      }
      anims[a.name] = { chans, dur };
    }
    for (const nm of ACTIONS) if (!anims[nm]) throw new Error('the model has no "' + nm + '" action');
    const baked = ACTIONS.concat(OPTIONAL.filter(nm => anims[nm]));
    const clips = {}; let rows = 0;
    for (const nm of baked) { const d = anims[nm].dur, n = Math.max(2, Math.round(d * FPS) + 1); clips[nm] = { off: rows, n, dur: (n - 1) / FPS }; rows += n; }
    const frames = new Float32Array(rows * nB * 12), origin = new Float32Array(rows * nB * 3);
    const world = nodes.map(() => new Float64Array(16)), loc = new Float64Array(16), sk = new Float64Array(16), IB = new Float64Array(16);
    for (const nm of baked) {
      const A = anims[nm], C = clips[nm];
      for (let f = 0; f < C.n; f++) {
        const t = Math.min(f / FPS, A.dur);
        const trs = rest.map(r => r.M ? null : { t: r.t, r: r.r, s: r.s });
        for (const ch of A.chans) { if (!trs[ch.node]) continue; const v = sampleChannel(ch, t); trs[ch.node] = Object.assign({}, trs[ch.node], { [ch.path[0]]: v }); }
        for (const i of order) {
          const L = trs[i] ? compose(trs[i].t, trs[i].r, trs[i].s, loc) : (loc.set(rest[i].M), loc);
          if (parent[i] >= 0) mul(world[parent[i]], L, world[i]); else world[i].set(L);
        }
        const row = C.off + f;
        for (let b = 0; b < nB; b++) {
          IB.set(ibm.subarray(b * 16, b * 16 + 16)); mul(world[joints[b]], IB, sk);
          const o = (row * nB + b) * 12;
          for (let r = 0; r < 3; r++) { frames[o + r * 4] = sk[r]; frames[o + r * 4 + 1] = sk[4 + r]; frames[o + r * 4 + 2] = sk[8 + r]; frames[o + r * 4 + 3] = sk[12 + r]; }
          const w = world[joints[b]], p = (row * nB + b) * 3; origin[p] = w[12]; origin[p + 1] = w[13]; origin[p + 2] = w[14];
        }
      }
    }

    const model = { slug, nB, boneNames, clips, rows, frames, origin, position, normal, uv, bone, mat, index, image, mixed, tris: ni / 3 };
    // where the vertices are on a frame (for sizes)
    const bounds = (row, only) => {
      let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (let v = 0; v < nv; v++) {
        const b = bone[v]; if (only != null && b !== only) continue;
        const o = (row * nB + b) * 12, x = position[v * 3], y = position[v * 3 + 1], z = position[v * 3 + 2];
        const p = [frames[o] * x + frames[o + 1] * y + frames[o + 2] * z + frames[o + 3], frames[o + 4] * x + frames[o + 5] * y + frames[o + 6] * z + frames[o + 7], frames[o + 8] * x + frames[o + 9] * y + frames[o + 10] * z + frames[o + 11]];
        for (let c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], p[c]); hi[c] = Math.max(hi[c], p[c]); }
      }
      return { lo, hi };
    };
    model.bounds = bounds;
    const head = boneNames.indexOf('head'), idle0 = clips.idle.off;
    model.box = bounds(idle0);
    // the top of the head standing at rest (for health bars), else the top of the whole model
    model.top = head >= 0 ? bounds(idle0, head).hi[1] : model.box.hi[1];
    // how far one walk cycle carries a two-legged unit: the walk is in place, so a planted foot slides back by one
    // step while the other swings; one cycle is two steps
    const fL = boneNames.indexOf('foot_L'), fR = boneNames.indexOf('foot_R');
    model.stride = 0;
    if (fL >= 0 && fR >= 0) {
      let r = 0;
      for (const fb of [fL, fR]) { let lo = 1e9, hi = -1e9; for (let f = 0; f < clips.walk.n; f++) { const z = origin[((clips.walk.off + f) * nB + fb) * 3 + 2]; lo = Math.min(lo, z); hi = Math.max(hi, z); } r = Math.max(r, hi - lo); }
      model.stride = 2 * r;
    }
    // the hit frame, in seconds into the clip: the meta json's for a Warband model, the HIT table's for a Classic one
    const num = v => typeof v === 'number' && isFinite(v) && v >= 0;
    const hitF = meta ? (num(meta.hit) ? meta.hit : null) : HIT[slug];
    model.hit = Math.min(clips.attack.n - 1, hitF != null ? Math.round(hitF) : Math.round((clips.attack.n - 1) * 0.4)) / FPS;
    // the ability: the clip to play (its own, else the attack) and its key frame (the moment the spell leaves, the
    // ground is struck, the roar peaks), in seconds into that clip
    model.warband = !!meta;
    model.abilityClip = clips.ability ? 'ability' : 'attack';
    model.abilityHit = clips.ability
      ? Math.min(clips.ability.n - 1, meta && num(meta.abilityHit) ? Math.round(meta.abilityHit) : Math.round((clips.ability.n - 1) * 0.4)) / FPS
      : model.hit;
    model.launch = -1; for (const nm of LAUNCH) { const i = boneNames.indexOf(nm); if (i >= 0) { model.launch = i; break; } }
    return model;
  }

  // ---------- timing ----------
  // a frame of a clip at time t (seconds): the two baked rows around it and how far between them
  function frameAt(m, clip, t, loop, out, o = 0) {
    const C = m.clips[clip]; let f = t * FPS; const last = C.n - 1;
    if (loop) { f %= last; if (f < 0) f += last; } else f = Math.max(0, Math.min(last, f));
    const a = Math.min(last, Math.floor(f)), b = Math.min(last, a + 1);
    out[o] = C.off + a; out[o + 1] = C.off + b; out[o + 2] = f - a; return out;
  }
  // where the attack clip is, in seconds into it, or -1 when the unit is not attacking. The battle deals the damage
  // the moment cd runs out (and then restarts cd at ivl, which sets atkT back to 0): the clip is placed so its hit
  // frame falls on that moment. A unit that attacks faster than its clip plays the clip faster to fit.
  function attackTime(m, cd, atkT, ivl, inRange) {
    const D = m.clips.attack.dur, H = m.hit, sp = Math.max(1, D / Math.max(0.2, (ivl || D) * 0.8));
    if (atkT >= 0 && atkT * sp < D - H) return H + atkT * sp;
    if (inRange && cd > 0 && cd * sp <= H) return H - cd * sp;
    return -1;
  }
  // how fast the walk clip plays (1 = as made) for a unit moving at speed (metres of the model per second)
  function walkRate(m, speed) {
    if (!(m.stride > 0.15)) return 1;
    const r = speed / m.stride * m.clips.walk.dur;
    return Math.max(0.65, Math.min(1.8, r));
  }

  const API = { FPS, ACTIONS, OPTIONAL, HIT, STAND_IN, slugOf, parseGlb, accessor, build, frameAt, attackTime, walkRate, apply };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.UnitModelsCore = API;
})(typeof window !== 'undefined' ? window : globalThis);
