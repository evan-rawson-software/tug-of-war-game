"""Mixed Ranks Pennant: one long pennant in five bold chevrons, a rank for each colour. +4% damage for each unit type you have."""
from relic import *
R = Relic('r_pennant', el='Light', flesh=('#f0432f', '#a81f2e', '#4a0e22'), hair=('#ffc21f', '#c97a1c', '#553014'), leaf=('#21a39a', '#176c72', '#0d3440'), cloth=('#2c4a9e', '#1c2f6c', '#101a40'), bone=('#fff6e0', '#c3b2c0', '#54475c'), wood=('#b5733f', '#7a4527', '#33191a'))
T(tube([(-.42, 0, -.62), (-.42, 0, .50)], [.040, .040], 8, 2), 'wood', 1.4)
leaf([(-.42, 0, .47), (-.42, 0, .57), (-.42, 0, .78)], [.03, .095, 0], .6, (0, -1, 0), 0, 'steel', 1.3)
for z in (.47, -.27): T(loft([ring((-.42, 0, z + h), r, r, 8) for h, r in ((-.03, .055), (-.015, .072), (.015, .072), (.03, .055))], smooth=20), 'metal', 1.)
E_ = (0, .16, .33, .52, .74, 1.)
def cloth(u, v): h = .42 * (1 - .95 * u) + .008; return V((-.41 + 1.22 * u, -.10 * S(u * 7) * (.3 + u), .10 - .24 * u + .10 * S(u * 6.6) + h * (1 - 2 * v)))
def edge(i, v): return E_[i] if i in (0, 5) else E_[i] - .05 + .15 * (1 - abs(2 * v - 1)) * (1 - .5 * E_[i])
for i, c in enumerate(('cloth', 'hair', 'flesh', 'bone', 'leaf')): sheet(lambda u, v, a=i, b=i + 1: cloth(mix(edge(a, v), edge(b, v), u), v), 4, 6, .022, c, c, 1.5, 50, ref=(0, 5, 0))
R.finish(yaw=-8, pitch=6, roll=-24)
