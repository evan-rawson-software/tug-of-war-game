"""relic.py: the relics' icons, modelled in Ink Legend and drawn by the game's own ink shaders. Read docs/relic-icons.md.

  from relic import *
  R = Relic('r_bell', el='Fire')            # el: what the slots el, dark, glow and fly are made of; col: the colour of field and team
  T(lathe([...]), 'metal', 1.2) ...
  R.finish(yaw=25, pitch=18)                # how it is turned to the eye

A relic stands about 1 m tall round the origin: x and z from -.5 to .5, its front toward -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
import ink
OUT = os.environ.get('RELIC_OUT', '/tmp/relics')
# the factions' and elements' own colours, as the rest of the interface shows them (godot/ui/theme/palette.gd FCOL, ink.gd ECOL), made a little brighter: light, middle, dark
TAGS = {'Humans': ('#4a86dc', '#2b549c', '#16264f'), 'Dwarves': ('#d28f32', '#8c5620', '#3d2214'), 'Elves': ('#3aa869', '#22704a', '#103527'), 'Orcs': ('#a85a32', '#6d351f', '#301613'),
        'Undead': ('#8672ba', '#54437f', '#241c3c'), 'Demons': ('#c23a47', '#7d2030', '#360d1c'), 'Beastkin': ('#a5b03a', '#677225', '#2b3114'), 'Automata': ('#38a5aa', '#226b72', '#103338'),
        'Dragonkin': ('#e6bd30', '#97701a', '#3f280e'), 'Tidefolk': ('#3fb4dc', '#236f97', '#103148')}
# behind an element's relic: its own colour, nearly black
DARK = {'Fire': ('#4a1420', '#30101c', '#1c0c16'), 'Frost': ('#123a58', '#0f2844', '#0b1830'), 'Storm': ('#2c2268', '#1e184a', '#120f2e'), 'Earth': ('#33402a', '#232d20', '#141a16'), 'Shadow': ('#3c1558', '#280f3e', '#170a26'), 'Light': ('#7a4a12', '#54300f', '#2c190c')}
GOLD, STEEL, COPPER = 2, 1, 0

def plaque(r=.50, y=.24, c=(0, 0)):
    """What every relic that counts as one more of a faction or an element hangs on, like the round badges the interface has for them: a gold ring round the faction's
    colour, or round its darkest shade for an element. The relic itself stands in front of it: keep it inside a box from -.56 to .56, the main shape about .8 wide and high, one or
    two points of it past the ring. The ring has the same size and place in every one of these icons."""
    at = lambda q, yy: ring((c[0], y + yy, c[1]), q, q, 40, 2., (1, 0, 0), (0, 0, 1))
    n = len(F.new)
    T(loft([at(r * .90, .05), at(r * .90, -.02), at(r * .55, -.035), at(.001, -.045)], smooth=20), 'field', 0.)
    T(loft([at(r * .88, .06), at(r * .87, -.03), at(r * .94, -.065), at(r, -.03), at(r, .06)], closed=True, smooth=25), 'metal', 1.3)
    for o in F.new[n:]: o['still'] = 1

def crest(r=.575, y=.24):
    """What an Endless run's boons stand on (docs/relic-icons.md): a six-sided plate in a gold frame, so that no boon is taken for a relic. The boon's own thing stands in front, on a plate of a colour
    that no other boon has (col). The frame has the same size and place in all of them."""
    at = lambda q, yy: ring((0, y + yy, 0), q, q, 6, 2., (1, 0, 0), (0, 0, 1), pi / 2)
    n = len(F.new)
    T(loft([at(r * .90, .05), at(r * .90, -.02), at(r * .55, -.035), at(.001, -.045)], smooth=0), 'field', 0.)
    T(loft([at(r * .87, .06), at(r * .86, -.03), at(r * .94, -.075), at(r, -.03), at(r, .06)], closed=True, smooth=0), 'metal', 1.4)
    for o in F.new[n:]: o['still'] = 1

class Relic:
    def __init__(self, id, el='Light', col=None, tier=GOLD, seed=7, **pal):
        """col: a faction's or an element's name (what its plaque shows) or (light, middle, dark) for the slots field, team and lining. pal: this relic's own colours for slots 16 to 31 (strokes.py), like own=('#..', '#..', '#..')."""
        self.id, self.element, self.tier, self.slug = id, el, tier, id; self.col = TAGS.get(col) or DARK.get(col) or col or ('#2f72ea', '#1d3f9f', '#101d50'); self.pal = {k: list(v) for k, v in pal.items()}
        for k in self.pal: assert PAL[k] > 15, k
        self.F = Forge(seed); self.F.use('base', 'main')
    def finish(self, yaw=0., pitch=12., roll=0., zoom=1., rays=24):
        """yaw: turned round its axis (degrees; positive shows more of its left side, x > 0), pitch: how far the eye looks down on it, roll: leaning to the right (degrees; not its plaque), zoom: 1 fills the icon."""
        for o in F.groups['base']: assert o.data.uv_layers.get('UV'), 'a part without T(...)'
        M = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y'); P = Matrix.Rotation(math.radians(pitch), 4, 'X'); fam = 0
        for o in F.groups['base']: o.data.transform(P if o.get('still') else M); o.data.update(); fam |= o.get('still', 0)      # the plaque always looks straight at the eye
        F.bake(rays, .25); tris = F.tris(); os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, self.id + '.glb'); os.makedirs(os.path.join(OUT, 'meta'), exist_ok=True)
        os_ = F.groups['base']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]
        if len(os_) > 1: bpy.ops.object.join()
        j = bpy.context.active_object; j.name = j.data.name = 'base'
        for k in list(j.keys()): del j[k]
        ink.export([j], path, False); ink.pack(path)
        json.dump({'id': self.id, 'element': self.element, 'tier': self.tier, 'col': self.col, 'palette': self.pal, 'pitch': pitch, 'plaque': fam, 'zoom': zoom, 'tris': tris}, open(os.path.join(OUT, 'meta', self.id + '.json'), 'w'))
        print('RELIC', self.id, 'tris', tris, 'box', [round(q, 2) for q in (*map(min, zip(*[v.co for v in j.data.vertices])), *map(max, zip(*[v.co for v in j.data.vertices])))])
