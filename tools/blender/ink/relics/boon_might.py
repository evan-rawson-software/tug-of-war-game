"""Might: a broad steel sword held up. All your units deal more damage."""
from relic import *
R = Relic('boon_might', el='Light', col=('#c8323c', '#8a1c30', '#3a0a1c'), iron=('#f2f6ff', '#8f9dba', '#33374e'), hide=('#7a4527', '#4d2a20', '#1f1014'))
crest()
B = lambda k, y, t=.0: [V((x * k, y, z)) for x, z in ((-.115, -.16), (.115, -.16), (.135, .34 - t), (0, .60 - t * 2), (-.135, .34 - t))]
T(loft([B(.55, .05, .02), B(1, .0), B(.10, -.075, .02)], smooth=0), 'iron', 1.8)
T(loft([ring((x, 0, -.19 + abs(x) * .16), w, w * 1.05, 8, 2.6, (0, 1, 0), (0, 0, 1)) for x, w in ((-.31, .035), (-.29, .062), (-.10, .052), (0, .075), (.10, .052), (.29, .062), (.31, .035))], smooth=20), 'metal', 1.5)
T(tube([(0, 0, -.22), (0, 0, -.44)], [.048, .042], 8, 2), 'hide', 1.2)
T(ball(.080, (0, 0, -.49), n=10, rings=7), 'metal', 1.3)
R.finish(yaw=0, pitch=6, roll=32)
