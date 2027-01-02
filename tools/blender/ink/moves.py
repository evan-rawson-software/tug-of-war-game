"""The units' own Ink Legend moves (docs/unit-moves.md). moves/<slug>.py holds a unit's act_idle, act_walk, act_attack, act_attack2,
act_ability, act_die (and any other clip); the ones it leaves out stay the old Warband script's.

  python moves.py <slug> [...]        builds those units' clips and puts them into the finished models (full and light), nothing else changes: ~6 s each
  python moves.py --check <slug> ...  what the clips measure, and what is wrong with them

A moves file runs with every name of the unit's old script (tools/blender/v2/units/<slug>.py: stance, keyr, legs, READY_R, CLOTH ...) and of
moves_kit.py, plus kit (moves_kit itself, for a name the old script has too: kit.ring, kit.play), U (the unit), H (where its bones are) and was (the clips it had: {name: fn}). It may set
MOVES (moves named like the battle events that call for them, for a hero with several: {'clap4': 12} or {'clap4': (12, .06)}: act_clap4's key frame, and how many seconds after its event that
moment comes; default .08; docs/unit-moves.md, "Heroes"), HIT, HIT2, ABILITY_HIT (the frames blows land on; default: as before, HIT2 = HIT) and STRIDE (how far one walk loop carries it, in the
model's metres; default: measured from its feet)."""
import os, sys, json, struct, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
UNITS = os.path.join(REPO, 'assets', 'ink', 'units')
ORDER = ['idle', 'walk', 'attack', 'attack2', 'ability']

def closed(fn):
    """A loop whose springs end where they began: what is left between the last frame and the first is spread over its last third."""
    def run(u):
        fn(u); import kit as K
        for c in K.fcurves_of(u.ao.animation_data.action):
            k = c.keyframe_points
            if len(k) < 6: continue
            a, b = k[0].co, k[-1].co; d = b[1] - a[1]; n = b[0] - a[0]
            if abs(d) < 1e-4 or 'euler' in c.data_path and abs(abs(d) - 2 * np.pi) < .3 or abs(d) > 1.5: continue
            for q in k:
                t = max(0., (q.co[0] - a[0] - n * .66) / (n * .34)); t = t * t * (3 - 2 * t); q.co[1] -= d * t; q.handle_left[1] -= d * t; q.handle_right[1] -= d * t
    return run

def own(U, actions, hit, ability_hit):
    say = {'hit': hit, 'abilityHit': ability_hit, 'hit2': None, 'stride': None, 'moves': {}}; p = os.path.join(HERE, 'moves', U.slug + '.py')
    if not os.path.exists(p): return actions, say
    import moves_kit
    was = {n: f for n, f, _ in actions}; g = {**{k: v for k, v in vars(moves_kit).items() if not k.startswith('__')}, **{k: v for k, v in U.old.items() if not k.startswith('__')}}
    g['kit'] = moves_kit; g.update({'__name__': 'moves_' + U.slug, '__file__': p, 'U': U, 'H': U.H, 'was': was}); old = {k: v for k, v in g.items() if k.startswith('act_')}
    for k in old: del g[k]
    exec(compile(open(p).read(), p, 'exec'), g); new = {k[4:]: v for k, v in g.items() if k.startswith('act_') and callable(v)}
    out = [(n, new.pop(n, f), l) for n, f, l in actions]; out += [(n, f, n in ('idle', 'walk')) for n, f in new.items()]; out = [(n, closed(f) if l else f, l) for n, f, l in out]
    out.sort(key=lambda a: ORDER.index(a[0]) if a[0] in ORDER else 99 if a[0] == 'die' else 50)
    say.update(hit=g.get('HIT', hit), abilityHit=g.get('ABILITY_HIT', ability_hit), stride=g.get('STRIDE'), moves={k: [v, .08] if isinstance(v, int) else list(v) for k, v in g.get('MOVES', {}).items()}); say['hit2'] = g.get('HIT2', say['hit']) if any(a[0] == 'attack2' for a in out) else None
    for k in say['moves']: assert any(a[0] == k for a in out), 'MOVES names %s, but there is no act_%s' % (k, k)
    return out, say

# ---------------------------------------------------------------- reading a .glb
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def read(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = NC[a['type']]; t = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride')
    if st and st != n * t.itemsize: return np.stack([np.frombuffer(b, t, n, o + k * st) for k in range(a['count'])])
    return np.frombuffer(b, t, a['count'] * n, o).reshape(a['count'], n)

def swap(src, dst):
    """Puts the clips of one .glb into another with the same skeleton; its meshes stay as they are, byte for byte."""
    a, ab = load(src); d, db = load(dst); name = {n['name']: i for i, n in enumerate(d['nodes']) if 'name' in n}; out = bytearray(); views, accs, moved = [], [], {}
    gone = {i for an in d.get('animations', []) for s in an['samplers'] for i in (s['input'], s['output'])}
    for i, x in enumerate(d['accessors']):          # everything but the old clips, in the same order
        if i in gone: continue
        v = dict(d['bufferViews'][x['bufferView']]); y = dict(x); raw = db[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        while len(out) % 4: out.append(0)
        v['byteOffset'] = len(out); out += raw; y['bufferView'] = len(views); views.append(v); moved[i] = len(accs); accs.append(y)
    for m in d.get('meshes', []):
        for p in m['primitives']: p['attributes'] = {k: moved[i] for k, i in p['attributes'].items()}; p['indices'] = moved[p['indices']]
    for s in d.get('skins', []):
        if 'inverseBindMatrices' in s: s['inverseBindMatrices'] = moved[s['inverseBindMatrices']]
    new = {}
    def put(i):
        if i not in new:
            y = np.ascontiguousarray(read(a, ab, i)); x = {k: v for k, v in a['accessors'][i].items() if k not in ('byteOffset', 'bufferView')}
            while len(out) % 4: out.append(0)
            views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': y.nbytes}); out.extend(y.tobytes()); x['bufferView'] = len(views) - 1; new[i] = len(accs); accs.append(x)
        return new[i]
    anims = []
    for an in a['animations']:
        S, C = [], []
        for c in an['channels']:
            nm = a['nodes'][c['target']['node']]['name']
            if nm not in name: continue
            s = dict(an['samplers'][c['sampler']]); s['input'] = put(s['input']); s['output'] = put(s['output']); S.append(s); C.append({'sampler': len(S) - 1, 'target': {'node': name[nm], 'path': c['target']['path']}})
        anims.append({'name': an['name'], 'channels': C, 'samplers': S})
    d['animations'] = anims; d['accessors'] = accs; d['bufferViews'] = views
    while len(out) % 4: out.append(0)
    d['buffers'] = [{'byteLength': len(out)}]; t = json.dumps(d, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + bytes(out))

def _turn(q):
    x, y, z, w = q.T; M = np.zeros((len(q), 3, 3))
    M[:, 0, 0] = 1 - 2 * (y * y + z * z); M[:, 0, 1] = 2 * (x * y - z * w); M[:, 0, 2] = 2 * (x * z + y * w); M[:, 1, 0] = 2 * (x * y + z * w); M[:, 1, 1] = 1 - 2 * (x * x + z * z)
    M[:, 1, 2] = 2 * (y * z - x * w); M[:, 2, 0] = 2 * (x * z - y * w); M[:, 2, 1] = 2 * (y * z + x * w); M[:, 2, 2] = 1 - 2 * (x * x + y * y); return M

def clips(p):
    """{clip: {bone: its place and turn on every frame, (frames, 4, 4)}}, in the game's axes: x aside, y up, z ahead."""
    g, B = load(p); N = g['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; order = []
    def add(i):
        if i in order: return
        if i in par: add(par[i])
        order.append(i)
    J = g['skins'][0]['joints']; [add(j) for j in J]; out = {}
    for an in g['animations']:
        T = {}; end = 0
        for c in an['channels']:
            s = an['samplers'][c['sampler']]; t = read(g, B, s['input'])[:, 0]; end = max(end, t[-1]); T[c['target']['node'], c['target']['path']] = (t, read(g, B, s['output']))
        F = int(round(end * 24)) + 1; tt = np.arange(F) / 24.0; W = {}
        for i in order:
            v = {}
            for k, z in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
                if (i, k) in T: t, o = T[i, k]; v[k] = np.stack([np.interp(tt, t, o[:, c]) for c in range(o.shape[1])], 1)
                else: v[k] = np.tile(np.array(N[i].get(k, z), float), (F, 1))
            M = np.tile(np.eye(4), (F, 1, 1)); M[:, :3, :3] = _turn(v['rotation'] / np.linalg.norm(v['rotation'], axis=1, keepdims=True)) * v['scale'][:, None, :]; M[:, :3, 3] = v['translation']
            W[i] = W[par[i]] @ M if i in par else M
        out[an['name']] = {N[i]['name']: W[i] for i in J}
    return out

def feet(C): return [b for b in C['walk'] if b in ('foot_L', 'foot_R', 'ffoot_L', 'ffoot_R', 'hfoot_L', 'hfoot_R', 'paw_L', 'paw_R', 'fpaw_L', 'fpaw_R')]
def planted(P):
    """How fast a foot slides back while it stands, in metres a frame, and how steady that is. P: its places in the walk."""
    y, z = P[:-1, 1], P[:, 2]; v = -(np.diff(z)); low = y < y.min() + .1 * max(np.ptp(y), .02) + .003; w = v[low]; w = w[w > 0] if (w > 0).any() else w
    if not len(w): return 0., 0.
    m = float(np.median(w)); return m, float(np.abs(w - m).mean() / max(m, 1e-6))
def stride(p, given=None, C=None):
    """How far one loop of the walk carries it, by its planted feet."""
    if given is not None: return round(float(given), 3)
    C = C or clips(p); f = feet(C); n = len(next(iter(C['walk'].values()))) - 1
    s = [planted(C['walk'][b][:, :3, 3])[0] * n for b in f]; s = [x for x in s if x > .02]
    return round(float(np.median(s)), 3) if s else None

# ---------------------------------------------------------------- checking
METRE = 1.2; SIZE = {'ironhide': .82, 'stone_titan': .9, 'the_ashen_warlord': 1.36, 'skeleton': 1.15, 'flung_goblin': 1.4, 'sleeping_giant': 2.75}      # battle_units.gd SIZE
HERO = {'kaelith_dragon'} | {b['unit']['name'].lower().replace(' ', '_') for b in json.load(open(os.path.join(HERE, 'heroes.json')))}      # battle_units.gd HERO: drawn 1.25 times as big
def rules(slug):
    D = json.load(open(os.path.join(REPO, 'godot', 'data', 'game_data.json'))); us = [b['unit'] for b in D['BUILDINGS'] + D['COMMANDER_BUILDINGS'] + D.get('UNIQUE_BUILDINGS', []) + D.get('HERO_BUILDINGS', []) + json.load(open(os.path.join(HERE, 'heroes.json'))) if b.get('unit')] + list(D['SUMMONS'].values()) + [b['unit'] for b in json.load(open(os.path.join(HERE, 'factions.json'))) if b.get('unit')]
    u = next((u for u in us if u['name'].lower().replace(' ', '_') == slug), {})
    return u if u.get('kind', 'flying') == 'flying' else {**u, 'spd': D['CFG']['walk']}      # everybody on foot walks at one speed (game_data.gd _walks)
def check(slug):
    C = clips(os.path.join(UNITS, slug + '.glb')); m = json.load(open(os.path.join(UNITS, 'meta', slug + '.json'))); u = rules(slug); top = m['top']; w = []; bones = list(C['walk'])
    body = next(b for b in ('chest', 'body', 'torso', 'spine', 'hips') if b in bones); head = next((b for b in ('head', 'rhead') if b in bones), body); fly = u.get('kind') == 'flying'; siege = u.get('kind') == 'siege'
    P = lambda c, b: C[c][b][:, :3, 3]
    far = lambda c, b: float(np.linalg.norm(np.ptp(P(c, b)[:, 1:], axis=0))) / top        # how far a bone travels, seen from the side, as a share of its height
    small = .8 * (.5 if slug in ('stone_titan', 'furnace_golem', 'the_ashen_warlord', 'rimehorn', 'bone_colossus', 'sleeping_giant') else 1)
    st = m.get('stride'); n = len(P('walk', body)) - 1; line = ['%s  %s spd %s ivl %s rng %s' % (slug, u.get('kind'), u.get('spd'), u.get('ivl'), u.get('rng'))]
    if st and u.get('spd'):
        rate = u['spd'] * .5 / (METRE * SIZE.get(slug, 1) * (1.25 if slug in HERO else 1)) / st * n / 24; line.append('walk %d frames, stride %.2f, plays at x%.2f, %.1f loops a second; body %.3f head %.3f' % (n, st, rate, rate * 24 / n, far('walk', body), far('walk', head)))
        if not .85 <= rate <= 1.2: w.append('the walk plays at x%.2f: its feet should cover %.2f m a loop (they cover %.2f), or the loop take %d frames' % (rate, st * rate, st, round(n / rate)))
        for f in feet(C):
            v, off = planted(P('walk', f)); s = v * n
            if v and abs(s / st - 1) > .15: w.append('%s covers %.2f m a loop, not %.2f' % (f, s, st))
            if off > .22: w.append('%s slides unevenly while it stands (%.0f%%)' % (f, off * 100))
            if P('walk', f)[:, 1].min() < P('idle', f)[:, 1].min() - .06: w.append('%s goes %.2f m under the ground in the walk' % (f, P('idle', f)[:, 1].min() - P('walk', f)[:, 1].min()))
    if far('walk', body) < .03 * small and not siege: w.append('the body hardly moves in the walk (%.3f of its height)' % far('walk', body))
    line.append('idle %d frames; body %.3f head %.3f' % (len(P('idle', body)) - 1, far('idle', body), far('idle', head)))
    if max(far('idle', body), far('idle', head)) < .02 * small and not siege: w.append('the idle hardly moves')
    for c in ('idle', 'walk'):
        q = max(np.abs(P(c, b)[0] - P(c, b)[-1]).max() for b in bones)
        if q > .02: w.append('%s does not close: %.2f m from its last frame to its first' % (c, q))
        for b in bones:
            v = np.diff(P(c, b), axis=0); acc = np.linalg.norm(np.diff(np.vstack([v, v[:1]]), axis=0), axis=1)
            if acc[-1] > .05 and acc[-1] > 1.5 * acc[:-1].max(): w.append('%s has a hitch where it starts over (%s, %.2f m a frame)' % (c, b, acc[-1]))
    for c, h in (('attack', m.get('hit')), ('attack2', m.get('hit2')), ('ability', m.get('abilityHit')), *((k, v[0]) for k, v in m.get('moves', {}).items())):
        if c not in C: continue
        k = len(P(c, body)) - 1; B = P(c, body); V = {b: np.linalg.norm(np.diff(P(c, b), axis=0), axis=1) for b in bones}; hands = [b for b in bones if b in ('hand_L', 'hand_R', 'head', 'weapon', 'sword', 'axe', 'hammer', 'staff', 'spear', 'pike', 'lance', 'cleaver', 'club', 'scythe', 'jaw')] or [body]
        q = max(hands, key=lambda b: V[b].max()); pk = int(V[q].argmax()) + 1
        line.append('%s %d frames, hit %s; body ahead %.2f back %.2f up-down %.2f; %s fastest %.2f m at frame %d' % (c, k, h, (B[:, 2].max() - B[0, 2]) / top, (B[0, 2] - B[:, 2].min()) / top, np.ptp(B[:, 1]) / top, q, V[q].max(), pk))
        if c in ('attack', 'attack2') and h and u.get('ivl') and u.get('kind') == 'melee' and not h - 4 <= pk <= h + 1: w.append('%s: %s is fastest at frame %d, the blow lands at %d' % (c, q, pk, h))
        g = max(np.linalg.norm(P(c, b)[-1] - P('idle', b)[0]) for b in bones)
        if g > .3 * max(1, top / 2.2): w.append('%s ends %.2f m from the idle stance' % (c, g))
        z = max(np.linalg.norm(P(c, b)[0] - P('idle', b)[0]) for b in bones)
        if z > .3 * max(1, top / 2.2): w.append('%s starts %.2f m from the idle stance' % (c, z))
    D = P('die', body); line.append('die %d frames, body ends at %.2f of its height; clips %s' % (len(D) - 1, D[-1, 1] / top, ' '.join(C)))
    print('\n   '.join(line)); [print('   WARN', q) for q in w]; return w

def build(slug):
    tmp = os.environ.get('MOVES_TMP', '/tmp/moves'); e = {**os.environ, 'INK_QUICK': '1', 'INK_OUT': tmp}
    r = subprocess.run([sys.executable, os.path.join(HERE, 'units', slug + '.py')], env=e, capture_output=True, text=True, cwd=HERE)
    q = os.path.join(tmp, 'units', slug + '.glb')
    if r.returncode or 'Traceback' in r.stderr + r.stdout or 'INK UNIT' not in r.stdout: print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit('the build of %s failed' % slug)
    for d in ('', 'lod'): swap(q, os.path.join(UNITS, d, slug + '.glb'))
    n = json.load(open(os.path.join(tmp, 'units', 'meta', slug + '.json'))); p = os.path.join(UNITS, 'meta', slug + '.json'); m = json.load(open(p))
    for k in ('hit2', 'stride', 'moves'): m.pop(k, None)
    m.update({k: n[k] for k in ('actions', 'hit', 'abilityHit', 'hit2', 'stride', 'moves') if k in n}); json.dump(m, open(p, 'w'), indent=1); print('MOVES', slug, m['actions'], 'hit', m['hit'], m.get('hit2'), m['abilityHit'], 'stride', m.get('stride'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--check': [check(s) for s in a[1:] or sorted(f[:-4] for f in os.listdir(UNITS) if f.endswith('.glb'))]
    else:
        for s in a: build(s); check(s)
