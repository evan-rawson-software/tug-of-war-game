# Template for a Warband building (copy to <id>.py). Run from tools/blender/v2:
#   KIT_OUT=../../../assets/buildings/v2 BL_THREADS=1 BLEND_WORK=/tmp/bw/<you> timeout 2400 /home/claude/bl/bin/python buildings/<id>.py
# Origin: the middle of the plinth's top. Blender X right, -Y the front (toward the camera), Z up; 1 m = 1 tile.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge

ID = '_template'
W, D = 0.82, 0.82            # the plinth's inner top: footprint w x h tiles -> (w * 0.9 - 0.08) x (h * 0.9 - 0.08)
PAINT = {
    'stone': ('#b8ab94', 'stone'), 'stoneD': ('#7f7464', 'stone'), 'roof': ('#3f5f9a', 'stone'),
    'wood': ('#7a5234', 'wood'), 'team': ('#e9e5df', 'cloth'), 'glow': ('#ffe6a8', 'glow'), 'gold': ('#d8a243', 'gold'),
}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (0.3, 0.2, 0.9))}

def build(u):
    u.box('stoneD', 'body', (W, D, 0.08), (0, 0, 0.04), bevel=0.02)                       # a footing
    u.box('stone', 'body', (0.5, 0.45, 0.5), (0, 0.05, 0.33), bevel=0.03)                  # walls
    u.box('roof', 'body', (0.6, 0.55, 0.12), (0, 0.05, 0.64), taper=(0.5, 0.6), bevel=0.02)  # roof
    u.box('wood', 'body', (0.14, 0.03, 0.22), (0, -0.19, 0.19), bevel=0.01)                # door at the front (-Y)
    u.box('glow', 'body', (0.08, 0.02, 0.08), (0.14, -0.19, 0.42))                         # a lit window
    u.limb('wood', 'body', (0.3, 0.2, 0.08), (0.3, 0.2, 0.95), 0.012)                       # flag pole
    u.plate('team', 'flag', [(0, 0), (0.22, -0.03), (0.16, -0.08), (0.22, -0.13), (0, -0.15)], (0.3, 0.2, 0.93))

def act_idle(u):
    for f, a in ((0, 0.0), (24, 0.25), (48, 0.0)): u.key(f, {'flag': R(0, 0, a)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
