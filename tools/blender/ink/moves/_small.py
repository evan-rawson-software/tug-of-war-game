"""For the small ones who leap, spin and tumble (shade_imp, flung_goblin). Load it after _ik.py, _undead.py and _demon.py.
Beside _demon.py's marks a pose has two more: 'turn': Lo(rx, ry, rz), the whole figure turned about its middle, feet, hands and what it holds along with it,
and 'lift': Lo(aside, back, up), the whole of it moved. 'follow': Lo(1): the feet ride with the hips instead of keeping their own places."""
def turned(u, n, at, body, mid, loop=False, after=None):
    """Every frame of at (a function, or flow() keys), solved: {frame: pose}."""
    if isinstance(at, list): at = flow(at)
    hold(u, None); body.mem = {}; got = {}; mem = {}; mid = V(mid)
    for f in range(n if loop else n + 1):
        P = at(f); P = (after(f, P) or P) if after else P; P = dict(P); t = P.pop('turn')['l']; z = P.pop('lift')['l']; P = body.solve(u, P); M = Euler(t, 'XYZ').to_matrix(); P['root'] = {'r': t, 'l': tuple(mid - M @ mid + V(z))}; A = {}
        for b, a in P.get('aims', {}).items():
            q = (M @ Matrix.Rotation(a[2], 3, 'Z') @ Matrix.Rotation(a[1], 3, 'Y') @ Matrix.Rotation(a[0], 3, 'X')).to_euler('XYZ')
            if b in mem: q.make_compatible(mem[b])
            mem[b] = q.copy(); A[b] = tuple(q)
        P['aims'] = A; got[f] = P
    if loop: got[n] = got[0]
    return got
