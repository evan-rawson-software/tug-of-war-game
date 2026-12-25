"""Homecoming Bell: a gold bell in full swing, its clapper out. Buildings spawn twice in the round you place them."""
from relic import *
R = Relic('r_bell', el='Light', wood=('#b5733f', '#7a4527', '#33191a'), own=('#7a2f1c', '#4d1a1a', '#230d14'))
B = Matrix.Rotation(.42, 4, 'Y')                        # the bell's swing, round its yoke
def on(M, *os_):
    for o in os_: o.data.transform(M); o.data.update()
out = [(.10, .36), (.20, .33), (.255, .24), (.275, .10), (.300, -.08), (.35, -.22), (.44, -.33), (.47, -.38), (.45, -.43)]
on(B, T(lathe(out + [(.40, -.42)], 28), 'metal', 1.6), T(lathe([(.41, -.425), (.36, -.33), (.27, -.12)], 28), 'own', .3))
on(B, T(lathe([(.35, -.205), (.385, -.215), (.405, -.265), (.375, -.275)], 28, smooth=20), 'metal', .8), T(lathe([(.255, .20), (.285, .19), (.29, .14), (.265, .13)], 28, smooth=20), 'metal', .8))
C2 = Matrix.Rotation(.80, 4, 'Y')
on(C2, T(tube([(0, 0, -.1), (0, 0, -.52)], [.035, .035], 8, 2), 'iron', .8), T(ball(.13, (0, 0, -.56), n=12, rings=8), 'iron', 1.3))
# the loop it hangs by
on(B, T(tube([(-.09, 0, .33), (-.10, 0, .46), (0, 0, .54), (.10, 0, .46), (.09, 0, .33)], [.045] * 5, 8), 'metal', 1.1))
R.finish(yaw=0, pitch=-14)
