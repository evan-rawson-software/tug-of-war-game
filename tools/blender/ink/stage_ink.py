"""stage_ink.py: what stands at the stops of a run in Ink Legend (godot/ui/stage/place.gd, props.gd): the Forge's hearth and tools, the market's stalls, the camp's tents ...

  python stage_ink.py forge market ...       those sets into assets/ink/stage (<set>.glb, meta/<set>.json); none named: all of them
  INK_OUT=/tmp/x INK_QUICK=1 python stage_ink.py forge       somewhere else, without shading

A set is a file with a group for each prop: its foot at the origin, z = 0 the ground, front -Y, in metres of the scene. The sets are the stage_<set>.py beside this one: PROPS = {name: fn}, PAL_ = {slot: three tones}."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink_build import *
import ink, importlib
SETS = ['common', 'forge', 'market', 'stops', 'elite']

def make(nm, D):
    m = importlib.import_module('stage_' + nm); Forge(3)
    for p, fn in m.PROPS.items(): F.g = p; fn()
    F.bake(1 if ink.QUICK else 16, .001 if ink.QUICK else .35, {q: [q] for q in F.groups})
    t = {g: F.tris([g]) for g in F.groups}; out = []
    for g in list(F.groups):
        o_ = F.groups[g]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in o_]; bpy.context.view_layer.objects.active = o_[0]; bpy.ops.object.join() if len(o_) > 1 else None
        j = bpy.context.view_layer.objects.active; j.name = j.data.name = g; j.data.validate(clean_customdata=False); out.append(j)
    f = os.path.join(D, nm + '.glb'); export(out, f, False); pack(f)
    json.dump({'id': nm, 'tier': 2, 'element': 'Fire', 'groups': t, 'palette': m.PAL_}, open(os.path.join(D, 'meta', nm + '.json'), 'w'), indent=1)
    print('INK STAGE', nm, t, 'sum', sum(t.values()), 'bytes', os.path.getsize(f))

if __name__ == '__main__':
    D = os.path.join(OUT, 'stage'); os.makedirs(os.path.join(D, 'meta'), exist_ok=True)
    for nm in [a for a in sys.argv[1:] if not a.startswith('-')] or SETS: make(nm, D)
