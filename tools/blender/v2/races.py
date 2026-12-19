# Shared race parts for the unit models, so every unit of a faction speaks the same race language at a glance:
#   elves   long swept leaf ears that always show, fine faces with glowing eyes, long flowing hair, leaf-cut armour
#   dwarves broad faces under huge braided beards and big noses, horned or crested helms, rune-cut heavy metal
#   orcs    green skin, heavy jaws with upturned tusks, low brows, mohawks, crude spiked iron
#   undead  skulls with deep sockets and ghost-glow eyes, bare ribs and finger bones, grave rags
#   demons  curling horns, clawed hands, hoofed digitigrade legs, barbed tails
# and a small crew rig (crew_bones, build_crew, crew poses) for the people who work the siege engines.
# Every function adds parts to a kit.Unit; paints are passed by name and must be in the unit's PAINT.
import math
from mathutils import Vector, Matrix
from kit import R, Lo, Sc, merge

V = Vector


# ---------- generic shapes ----------
def frame(dirv, upv):
    """An orthonormal frame: X along dirv, Y toward upv (made perpendicular), Z = X x Y."""
    X = V(dirv).normalized()
    Y = V(upv); Y = (Y - X * X.dot(Y)).normalized()
    return X, Y, X.cross(Y)


def flat(u, mat, bone, root, dirv, upv, outline, thick=0.025, bevel=0.0, smooth=False):
    """A flat shape: outline points (a, b) go to root + a * X + b * Y in the frame (dirv, upv); its faces look along
    +-Z of that frame. Leaves, ears, blades, horns seen side on, fins."""
    X, Y, Z = frame(dirv, upv)
    pts = [tuple(V(root) + X * a + Y * b) for a, b in outline]
    return u.poly(mat, bone, pts, [list(range(len(pts)))], solid=thick, bevel=bevel, smooth=smooth)


def leaf(L, W, tipw=0.0, base=0.18):
    """A leaf outline, base at 0 and tip at L, widest about 40% along."""
    return [(0, 0), (L * 0.12, W * 0.42), (L * 0.4, W * 0.5), (L * 0.75, W * 0.3), (L, tipw),
            (L * 0.75, -W * 0.3), (L * 0.4, -W * 0.5), (L * 0.12, -W * 0.42)]


def curve(u, mat, bone, pts, r0, r1, n=6, smooth=True):
    """A tapering tube along a list of points (horns, tails, tendrils): radius r0 at the first point to r1 at the last."""
    k = len(pts) - 1
    for i in range(k):
        a, b = V(pts[i]), V(pts[i + 1])
        ra = r0 + (r1 - r0) * i / k; rb = r0 + (r1 - r0) * (i + 1) / k
        u.limb(mat, bone, a, b, max(ra, 0.004), max(rb, 0.0), n=n, smooth=smooth)
        if i < k - 1: u.ball(mat, bone, rb * 1.02, b, seg=n, rings=max(3, n // 2))


def bez(p0, p1, p2, k=5):
    p0, p1, p2 = V(p0), V(p1), V(p2)
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in (i / k for i in range(k + 1))]


# ---------- elves ----------
def elf_ears(u, bone, hc, r, mat='skin', inner=None, L=None, sx_only=None):
    """Long swept leaf ears, out, back and up, flat sides to the camera on the side. The single strongest elf mark,
    so they are big: about twice the head's radius."""
    L = L or r * 2.1
    for sx in (sx_only,) if sx_only else (-1, 1):
        root = V(hc) + V((0.86 * r * sx, 0.06 * r, -0.05 * r))
        d = V((0.78 * sx, 0.55, 0.36)); up = V((0.0, -0.2, 1.0))
        out = [(0, -0.22 * r), (0.1 * L, 0.36 * r), (0.45 * L, 0.3 * r), (0.8 * L, 0.12 * r), (L, 0.0),
               (0.8 * L, -0.02 * r), (0.45 * L, -0.08 * r), (0.15 * L, -0.26 * r)]
        flat(u, mat, bone, root, d, up, out, thick=0.03, smooth=True)
        u.limb(mat, bone, root + V((0, 0, 0.0)), root + d.normalized() * L * 0.55, r * 0.17, r * 0.06, n=6)  # a little volume
        if inner:
            _, _, Z = frame(d, up)
            flat(u, inner, bone, root + d.normalized() * 0.08 * L + Z * 0.02 * (1 if Z.x * sx > 0 else -1), d, up,
                 [(0, 0.0), (0.12 * L, 0.2 * r), (0.5 * L, 0.14 * r), (0.72 * L, 0.04 * r), (0.45 * L, -0.04 * r), (0.1 * L, -0.1 * r)], thick=0.012)


def elf_face(u, bone, hc, r, skin='skin', eye='eye', brow='hair', ink='ink', glow_eyes=True, lips=None):
    """A fine, narrow elf face facing -Y: a high cranium, a pointed chin, slanted glowing eyes, swept brows."""
    hc = V(hc)
    u.ball(skin, bone, r, hc, scale=(0.88, 0.98, 1.08), seg=12, rings=8)
    u.ball(skin, bone, r * 0.58, hc + V((0, -0.42 * r, -0.58 * r)), scale=(0.8, 0.85, 0.9), seg=8, rings=5)    # narrow jaw
    u.spike(skin, bone, hc + V((0, -0.6 * r, -0.82 * r)), hc + V((0, -0.68 * r, -1.08 * r)), r * 0.2, n=5)    # pointed chin
    u.spike(skin, bone, hc + V((0, -0.82 * r, 0.0)), hc + V((0, -1.08 * r, -0.32 * r)), r * 0.16, n=5)      # fine nose
    u.cyl(skin, bone, r * 0.36, r * 0.42, r * 0.8, hc + V((0, 0.05 * r, -1.05 * r)), n=6)                    # long neck
    for sx in (-1, 1):
        e = hc + V((0.37 * r * sx, -0.86 * r, 0.1 * r))
        u.box(ink, bone, (0.36 * r, 0.12 * r, 0.12 * r), e, rot=(0, 0.45 * sx, 0.25 * sx), bevel=0.004, seg=1)
        if glow_eyes:
            u.box(eye, bone, (0.24 * r, 0.12 * r, 0.06 * r), e + V((0.02 * r * sx, -0.035 * r, 0.01 * r)), rot=(0, 0.45 * sx, 0.25 * sx), bevel=0.002, seg=1)
        u.box(brow, bone, (0.42 * r, 0.1 * r, 0.06 * r), hc + V((0.4 * r * sx, -0.88 * r, 0.33 * r)), rot=(0, -0.5 * sx, 0.2 * sx), bevel=0.003, seg=1)
    if lips: u.box(lips, bone, (0.2 * r, 0.05 * r, 0.04 * r), hc + V((0, -0.8 * r, -0.62 * r)), bevel=0.003, seg=1)


def elf_hair(u, bone, hc, r, mat='hair', back=None, length=0.55, fringe=True, locks=True, tail=False, top=None):
    """Long flowing hair: a cap that leaves the ears bare, locks framing the face, and a long fall down the back on
    its own bone (back) so it can sway. tail=True ties the fall into a high tail."""
    hc = V(hc)
    u.ball(mat, bone, r * 1.06, hc + V((0, 0.16 * r, 0.18 * r)), scale=(0.94, 1.0, 0.95), seg=12, rings=7)
    if fringe:  # swept parting: two wings of hair over the brow
        for sx in (-1, 1):
            u.box(mat, bone, (0.62 * r, 0.3 * r, 0.24 * r), hc + V((0.34 * r * sx, -0.66 * r, 0.62 * r)), rot=(0.5, 0.35 * sx, -0.25 * sx), bevel=0.02, seg=1)
    if locks:  # locks in front of the ears, down past the jaw
        for sx in (-1, 1):
            u.limb(mat, bone, hc + V((0.72 * r * sx, -0.42 * r, 0.3 * r)), hc + V((0.8 * r * sx, -0.5 * r, -0.7 * r)), 0.24 * r, 0.12 * r, n=6)
            u.limb(mat, bone, hc + V((0.8 * r * sx, -0.5 * r, -0.7 * r)), hc + V((0.7 * r * sx, -0.6 * r, -1.5 * r)), 0.12 * r, 0.03 * r, n=5)
    b = back or bone
    if tail:
        k = hc + V((0, 0.7 * r, 0.7 * r))
        u.ball(mat, b, 0.36 * r, k, seg=7, rings=5)
        u.cyl('gold' if 'gold' in u.PAINT else mat, b, 0.2 * r, 0.2 * r, 0.25 * r, k + V((0, 0.2 * r, -0.05 * r)), rot=(1.2, 0, 0), n=8)
        curve(u, mat, b, bez(k + V((0, 0.25 * r, 0)), k + V((0, 1.4 * r, -0.4 * r)), k + V((0, 1.0 * r, -length)), 3), 0.3 * r, 0.05 * r, n=6)
    else:  # a broad fall of hair down the back, cut in long points
        w = 0.95 * r
        sheet = [(-w, 0.0), (w, 0.0), (w * 1.1, -length * 0.55), (w * 0.6, -length * 0.9), (w * 0.2, -length * 0.8),
                 (0.0, -length), (-w * 0.25, -length * 0.82), (-w * 0.65, -length * 0.92), (-w * 1.1, -length * 0.55)]
        u.poly(mat, b, [(x, 0, z) for x, z in sheet], loc=hc + V((0, 0.82 * r, 0.25 * r)), rot=(0.16, 0, 0), solid=0.07 * r / 0.15, bevel=0.015, smooth=True)
        for sx in (-1, 1):  # two front tresses over the shoulders
            curve(u, mat, b, bez(hc + V((0.6 * r * sx, 0.5 * r, 0.0)), hc + V((0.95 * r * sx, 0.55 * r, -length * 0.4)), hc + V((0.9 * r * sx, 0.3 * r, -length * 0.75)), 3), 0.22 * r, 0.05 * r, n=5)


def elf_circlet(u, bone, hc, r, mat='gold', gem='glow'):
    """A thin moon-silver or gold circlet with a leaf at the brow."""
    hc = V(hc)
    u.torus(mat, bone, r * 0.98, r * 0.07, hc + V((0, 0.0, 0.42 * r)), rot=(-0.18, 0, 0), seg=14, rseg=3)
    flat(u, mat, bone, hc + V((0, -0.98 * r, 0.32 * r)), (0, -0.25, 1), (1, 0, 0), leaf(r * 0.7, r * 0.42), thick=0.016)
    u.ball(gem, bone, r * 0.14, hc + V((0, -1.02 * r, 0.52 * r)), scale=(1, 0.6, 1.4), seg=6, rings=4)


def leaf_pauldron(u, mat, bone, sh, sx, s=1.0, trim=None, layers=3):
    """A shoulder cap with long narrow leaf plates fanned out over it, tips sweeping up, out and back: elven armour."""
    sh = V(sh)
    u.ball(mat, bone, 0.12 * s, sh + V((0.02 * sx * s, 0, 0.03 * s)), scale=(1.15, 1.1, 0.7), seg=10, rings=6)
    fan = ((0.55, 0.1, 0.85), (0.85, 0.35, 0.45), (0.95, 0.2, -0.05))[:layers]
    for i, (dx, dy, dz) in enumerate(fan):
        root = sh + V((0.03 * sx * s, -0.02 * s + 0.03 * i * s, 0.08 * s - 0.04 * i * s))
        d = V((dx * sx, dy, dz)); up = V((0, -1, 0.15))
        flat(u, mat if (i % 2 == 0 or not trim) else trim, bone, root, d, up, leaf(0.3 * s * (1 - 0.1 * i), 0.21 * s, tipw=0.0), thick=0.03, bevel=0.008, smooth=True)


# ---------- undead ----------
def skull_head(u, bone, hc, r, mat='bone', matD=None, ink='ink', glow='glow', jaw=True, teeth=True, eye_r=0.32, lo=False):
    """A skull facing -Y: a domed cranium, a heavy brow, deep sockets with big ghost-glow eyes, a nose hole, cheek
    bones, a toothy jaw. Big sockets and bright eyes read as undead at any size."""
    hc = V(hc); matD = matD or mat
    sg, rg = (8, 6) if lo else (12, 8)
    u.ball(mat, bone, r, hc + V((0, 0.05 * r, 0.1 * r)), scale=(0.92, 1.08, 0.98), seg=sg, rings=rg)
    u.box(mat, bone, (1.25 * r, 0.6 * r, 0.42 * r), hc + V((0, -0.5 * r, -0.42 * r)), taper=(1.1, 1.0), bevel=0.15 * r, seg=1)  # cheekbones
    if not lo: u.box(mat, bone, (1.3 * r, 0.3 * r, 0.22 * r), hc + V((0, -0.78 * r, 0.22 * r)), rot=(0.2, 0, 0), bevel=0.08 * r, seg=1)   # brow ridge
    for sx in (-1, 1):
        u.ball(ink, bone, r * 0.3, hc + V((0.36 * r * sx, -0.78 * r, -0.04 * r)), scale=(1, 0.6, 1.05), seg=6 if lo else 8, rings=4 if lo else 5)
        u.ball(glow, bone, r * eye_r * 0.55, hc + V((0.36 * r * sx, -0.93 * r, -0.04 * r)), scale=(1, 0.5, 1.0), seg=5 if lo else 6, rings=3 if lo else 4)
    u.box(ink, bone, (0.2 * r, 0.12 * r, 0.28 * r), hc + V((0, -0.98 * r, -0.34 * r)), rot=(0.2, 0, 0), bevel=0.04 * r, seg=1)        # nose hole
    if teeth:
        u.box(mat, bone, (0.72 * r, 0.12 * r, 0.16 * r), hc + V((0, -0.84 * r, -0.66 * r)), bevel=0.03 * r, seg=1)
        for i in range(0 if lo else 5): u.box(ink, bone, (0.02 * r, 0.14 * r, 0.16 * r), hc + V(((-0.28 + 0.14 * i) * r, -0.86 * r, -0.66 * r)), bevel=0)
    if jaw:
        jb = jaw if isinstance(jaw, str) else bone
        u.box(matD, jb, (0.82 * r, 0.75 * r, 0.24 * r), hc + V((0, -0.5 * r, -0.92 * r)), taper=(1.15, 1.05), bevel=0.08 * r, seg=1)
        if teeth: u.box(mat, jb, (0.66 * r, 0.1 * r, 0.12 * r), hc + V((0, -0.86 * r, -0.8 * r)), bevel=0.02 * r, seg=1)


def bone_hand(u, bone, w, mat='bone', open_=True, s=1.0, down=V((0, 0, -1)), fwd=V((0, -1, 0))):
    """A skeletal hand at wrist w: a small palm and four long finger bones and a thumb (open) or curled (closed)."""
    w = V(w); D = V(down).normalized(); F = V(fwd).normalized(); S = D.cross(F)
    u.box(mat, bone, (0.07 * s, 0.05 * s, 0.07 * s), w + D * 0.04 * s, bevel=0.012 * s)
    for i in range(4):
        x = (-0.027 + 0.018 * i) * s
        base = w + D * 0.075 * s + S * x
        if open_:
            mid = base + D * 0.05 * s + F * 0.012 * s
            tip = mid + D * 0.045 * s + F * 0.02 * s
        else:
            mid = base + D * 0.035 * s + F * 0.035 * s
            tip = mid + F * 0.02 * s - D * 0.015 * s
        u.limb(mat, bone, base, mid, 0.01 * s, 0.009 * s, n=4)
        u.limb(mat, bone, mid, tip, 0.009 * s, 0.005 * s, n=4)
    u.limb(mat, bone, w + D * 0.04 * s + S * -0.04 * s, w + D * 0.07 * s + S * -0.06 * s + F * 0.04 * s, 0.01 * s, 0.006 * s, n=4)


def ribcage(u, bone, c, w, h, mat='bone', n=4, spine=True):
    """Rib hoops round the front of c (front at -Y), sloping down to a breastbone: bare ribs seen through torn cloth."""
    c = V(c)
    for i in range(n):
        z = c.z + h / 2 - i * h / max(1, n - 1)
        k = 1.0 - 0.1 * abs(i - (n - 1) * 0.35)
        u.torus(mat, bone, w * k, 0.016 + 0.004 * (i < 2), V((c.x, c.y + w * 0.25, z)), rot=(-0.3, 0, math.pi), arc=0.5, seg=10, rseg=4)
    if spine: u.limb(mat, bone, c + V((0, w * 0.4, -h / 2 - 0.05)), c + V((0, w * 0.4, h / 2 + 0.05)), 0.025, n=6)
    u.limb(mat, bone, c + V((0, -w * 0.72, -h * 0.35)), c + V((0, -w * 0.78, h * 0.55)), 0.02, n=5)   # breastbone


# ---------- demons ----------
def horn(u, mat, bone, base, d1, d2, r, n=6, k=5):
    """A curling horn: from base, out along d1 then curling toward d2; tapers to a point. k: segments."""
    base = V(base)
    curve(u, mat, bone, bez(base, base + V(d1), base + V(d1) + V(d2), k), r, r * 0.08, n=n)


def claws(u, mat, bone, w, n=4, s=1.0, down=V((0, 0, -1)), fwd=V((0, -1, 0)), L=0.09):
    """Hooked claws from a fist or paw at w."""
    w = V(w); D = V(down).normalized(); F = V(fwd).normalized(); S = D.cross(F)
    for i in range(n):
        x = (-0.045 + 0.09 * i / max(1, n - 1)) * s
        b = w + S * x + F * 0.03 * s + D * 0.04 * s
        u.spike(mat, bone, b, b + D * L * 0.6 * s + F * L * 0.7 * s, 0.018 * s, n=4)


def hoof_leg(u, bone_th, bone_sh, bone_ft, hip, s, skin, skinD, hoof, fur=None, armour=None):
    """A digitigrade demon leg in rest pose from the hip: thigh down and forward to the knee, the long shin back down
    to a high hock, the cannon bone down to a cloven hoof. Parts follow thigh, shin and foot."""
    hip = V(hip)
    knee = hip + V((0, -0.14 * s, -0.38 * s))
    hock = V((hip.x, 0.12 * s, 0.26 * s))
    ank = V((hip.x, -0.02 * s, 0.08 * s))
    u.limb(skin, bone_th, hip, knee, 0.12 * s, 0.09 * s, n=9)
    u.ball(skin, bone_th, 0.125 * s, hip, seg=9, rings=6)
    u.ball(skinD, bone_sh, 0.085 * s, knee, seg=8, rings=5)
    u.limb(skin, bone_sh, knee, hock, 0.085 * s, 0.06 * s, n=8)
    u.ball(skinD, bone_sh, 0.06 * s, hock, seg=7, rings=5)
    u.limb(skinD, bone_sh, hock, ank, 0.055 * s, 0.05 * s, n=7)
    if fur:
        for k in range(3):
            p = hock.lerp(ank, 0.25 + 0.25 * k)
            u.spike(fur, bone_sh, p + V((0, 0.02, 0)), p + V((0, 0.1 * s, -0.08 * s)), 0.05 * s, n=5)
        u.ball(fur, bone_ft, 0.08 * s, ank + V((0, 0.0, 0.04 * s)), scale=(1.1, 1.2, 0.7), seg=8, rings=5)
    for sx in (-1, 1):  # cloven hoof
        u.box(hoof, bone_ft, (0.075 * s, 0.17 * s, 0.1 * s), ank + V((0.04 * s * sx, -0.05 * s, -0.035 * s)), taper=(0.8, 0.6), rot=(0, 0, 0.08 * sx), bevel=0.02 * s)
    if armour:
        u.box(armour, bone_th, (0.22 * s, 0.24 * s, 0.26 * s), hip.lerp(knee, 0.45) + V((0, -0.03 * s, 0)), rot=(-0.35, 0, 0), taper=(0.85, 0.9), bevel=0.04 * s)
        u.box(armour, bone_sh, (0.15 * s, 0.13 * s, 0.24 * s), knee.lerp(hock, 0.45) + V((0, -0.04 * s, 0)), rot=(0.9, 0, 0), taper=(0.8, 0.9), bevel=0.03 * s)
        u.spike(armour, bone_sh, knee + V((0, -0.05 * s, 0)), knee + V((0, -0.2 * s, 0.08 * s)), 0.045 * s, n=5)
    return knee, hock, ank


def tail(u, bones, pts, r0, mat, tipmat=None, spade=True):
    """A tail along pts, each segment on the next bone in bones, ending in a barbed spade."""
    k = len(pts) - 1
    for i in range(k):
        b = bones[min(i * len(bones) // k, len(bones) - 1)]
        ra = r0 * (1 - 0.8 * i / k); rb = r0 * (1 - 0.8 * (i + 1) / k)
        u.limb(mat, b, pts[i], pts[i + 1], ra, rb, n=7)
        u.ball(mat, b, rb, pts[i + 1], seg=7, rings=4)
    if spade:
        a, b = V(pts[-2]), V(pts[-1])
        d = (b - a).normalized()
        flat(u, tipmat or mat, bones[-1], b - d * 0.02, d, V((0, 0, 1)) - d * d.z,
             [(0, 0.0), (0.06, 0.09), (0.05, 0.03), (0.2, 0.0), (0.05, -0.03), (0.06, -0.09)], thick=0.03, bevel=0.006)


# ---------- dwarves ----------
def dwarf_head(u, bone, hc, r, skin='skin', beard='beard', beardD=None, helm='steel', helmD=None, trim='gold',
               eye='ink', horns='horn', ring='gold', crest=None, braids=2, beard_bone=None, lo=False, beard_fwd=0.0):
    """A dwarf's head facing -Y: broad face, a bulbous nose, bushy brows, a great beard falling to the belly in
    braids with metal rings, a round helm with a nasal and either horns or a crest."""
    hc = V(hc); beardD = beardD or beard; helmD = helmD or helm; bb = beard_bone or bone
    sg, rg, n = (9, 6, 5) if lo else (12, 8, 7)
    bs = 1 if lo else 2
    u.ball(skin, bone, r, hc, scale=(1.05, 1.0, 0.98), seg=sg, rings=rg)
    u.ball(skin, bone, r * 0.36, hc + V((0, -0.95 * r, -0.12 * r)), scale=(0.9, 0.9, 1.05), seg=6 if lo else 8, rings=4 if lo else 6)     # big nose
    for sx in (-1, 1):
        u.ball(eye, bone, r * 0.12, hc + V((0.34 * r * sx, -0.86 * r, 0.12 * r)), seg=5, rings=3)
        u.box(beard, bone, (0.5 * r, 0.24 * r, 0.18 * r), hc + V((0.36 * r * sx, -0.86 * r, 0.3 * r)), rot=(0, -0.25 * sx, -0.12 * sx), bevel=0.05 * r, seg=1)  # brows
        if not lo: u.ball(skin, bone, r * 0.22, hc + V((0.98 * r * sx, 0.0, 0.0)), scale=(0.5, 0.9, 1.1), seg=6, rings=4)  # ears
    # moustache and the beard: a broad wedge in layers, then braids
    for sx in (-1, 1):
        u.limb(beard, bone, hc + V((0.08 * r * sx, -0.95 * r, -0.4 * r)), hc + V((0.62 * r * sx, -0.85 * r, -0.62 * r)), 0.2 * r, 0.08 * r, n=n - 1)
    u.box(beard, bone, (1.75 * r, 1.0 * r, 0.95 * r), hc + V((0, -0.55 * r, -0.62 * r)), taper=(0.95, 1.0), bevel=0.3 * r, seg=bs)
    F = V((0, -beard_fwd, 0))
    u.box(beard, bb, (1.7 * r, 0.75 * r + beard_fwd, 1.05 * r), hc + V((0, -0.78 * r, -1.38 * r)) + F * 0.5, taper=(1.15, 1.1), bevel=0.25 * r, seg=bs)
    u.box(beardD, bb, (1.3 * r, 0.6 * r, 0.85 * r), hc + V((0, -0.86 * r, -2.05 * r)) + F, taper=(1.3, 1.1), bevel=0.2 * r, seg=bs)
    for i in range(braids):
        x = (i - (braids - 1) / 2) * 0.6 * r
        top = hc + V((x, -0.9 * r, -2.2 * r)) + F; bot = top + V((x * 0.15, -0.05 * r, -0.9 * r))
        u.limb(beard, bb, top, bot, 0.2 * r, 0.1 * r, n=n - 1)
        u.cyl(ring, bb, 0.16 * r, 0.16 * r, 0.16 * r, top.lerp(bot, 0.6), n=n)
    # helm: a dome, a rim band with studs, a nasal guard; horns or a crest
    hn = 10 if lo else 14
    u.lathe(helm, bone, [(0.0, 0.92 * r), (0.55 * r, 0.82 * r), (0.95 * r, 0.5 * r), (1.12 * r, 0.12 * r), (1.12 * r, 0.0)], hc + V((0, 0.04 * r, 0.12 * r)), n=hn)
    u.cyl(helmD, bone, 1.16 * r, 1.16 * r, 0.22 * r, hc + V((0, 0.04 * r, 0.16 * r)), n=hn, bevel=0 if lo else 0.01)
    u.box(helmD, bone, (0.2 * r, 0.12 * r, 0.55 * r), hc + V((0, -1.1 * r, 0.05 * r)), taper=(0.6, 1.0), bevel=0.03 * r, seg=1)
    for i in range(3 if lo else 6):
        a = math.pi * (0.25 + 0.5 * i / (2 if lo else 5))
        u.ball(trim, bone, 0.07 * r, hc + V((1.17 * r * math.cos(a + math.pi), -1.17 * r * math.sin(a), 0.16 * r)), seg=4 if lo else 5, rings=3)
    if horns:
        for sx in (-1, 1):
            horn(u, horns, bone, hc + V((0.95 * r * sx, 0.0, 0.4 * r)), (0.7 * r * sx, -0.1 * r, 0.25 * r), (0.15 * r * sx, -0.25 * r, 0.75 * r), 0.24 * r, n=n, k=3 if lo else 5)
    if crest:
        flat(u, crest, bone, hc + V((0, 0.7 * r, 0.92 * r)), (0, -1, 0.25), (0, 0, 1),
             [(0, 0), (0.2 * r, 0.42 * r), (1.0 * r, 0.62 * r), (1.5 * r, 0.3 * r), (1.5 * r, 0.0)], thick=0.04, bevel=0.01)


# ---------- orcs ----------
def orc_head(u, bone, hc, r, skin='orc', skinD='orcD', tusk='horn', eye='eye', ink='black', hair='hair', ring='gold', mohawk=True):
    """An orc's head facing -Y: a heavy underslung jaw with upturned tusks, a low brow, small fierce eyes, swept ears,
    a mohawk."""
    hc = V(hc)
    u.ball(skin, bone, r, hc + V((0, 0.05 * r, 0.25 * r)), scale=(1.0, 1.0, 0.95), seg=12, rings=8)
    u.box(skin, bone, (1.55 * r, 1.0 * r, 0.8 * r), hc + V((0, -0.42 * r, -0.35 * r)), taper=(0.85, 0.9), bevel=0.3 * r, seg=2)   # jaw
    u.box(skinD, bone, (1.5 * r, 0.42 * r, 0.3 * r), hc + V((0, -0.82 * r, 0.36 * r)), rot=(0.35, 0, 0), bevel=0.12 * r)           # brow
    u.ball(skinD, bone, r * 0.25, hc + V((0, -1.0 * r, 0.05 * r)), scale=(1.2, 0.8, 0.9), seg=7, rings=5)                         # flat nose
    for sx in (-1, 1):
        u.ball(ink, bone, r * 0.15, hc + V((0.34 * r * sx, -0.9 * r, 0.22 * r)), seg=6, rings=4)
        u.ball(eye, bone, r * 0.09, hc + V((0.34 * r * sx, -1.0 * r, 0.22 * r)), seg=6, rings=4)
        u.spike(tusk, bone, hc + V((0.42 * r * sx, -0.88 * r, -0.45 * r)), hc + V((0.55 * r * sx, -1.0 * r, 0.12 * r)), 0.13 * r, n=6)
        flat(u, skin, bone, hc + V((0.85 * r * sx, 0.0, 0.25 * r)), (sx, 0.45, 0.25), (0, 0, 1),
             [(0, -0.2 * r), (0.2 * r, 0.25 * r), (0.85 * r, 0.05 * r), (0.2 * r, -0.25 * r)], thick=0.03, bevel=0.006)
        if ring: u.torus(ring, bone, 0.11 * r, 0.035 * r, hc + V((1.15 * r * sx, 0.18 * r, 0.12 * r)), rot=(0, math.pi / 2, 0), seg=8, rseg=4)
    if mohawk:
        for i in range(6):
            p = hc + V((0, -0.5 * r + i * 0.32 * r, 1.05 * r - 0.06 * r * abs(i - 2)))
            u.spike(hair, bone, p + V((0, 0, -0.15 * r)), p + V((0, 0.35 * r + 0.08 * r * i, 0.65 * r - 0.08 * r * i)), 0.26 * r, n=5)


# ---------- siege crews ----------
# A crew member is a small humanoid on bones named prefix + part. Proportions per race (feet at z = 0, facing -Y):
CREW = {
    'dwarf':    dict(hip=0.6, chest=0.82, head=1.02, sh=(0.3, 0.98), elb=0.74, wri=0.53, legx=0.14, knee=0.33, ank=0.09, hr=0.17),
    'skeleton': dict(hip=0.9, chest=1.18, head=1.43, sh=(0.24, 1.36), elb=1.08, wri=0.84, legx=0.11, knee=0.48, ank=0.08, hr=0.14),
    'orc':      dict(hip=0.92, chest=1.24, head=1.52, sh=(0.42, 1.45), elb=1.13, wri=0.85, legx=0.17, knee=0.5, ank=0.1, hr=0.17),
}


def crew_bones(p, race, base, parent='root', yaw=0.0):
    """Bones for one crew member standing at base (feet), facing -Y turned by yaw about Z."""
    P = CREW[race]; b = V(base)
    M = Matrix.Rotation(yaw, 3, 'Z')
    def at(x, y, z): return tuple(b + M @ V((x, y, z)))
    sx_, sz = P['sh']
    hy = -0.08 if race == 'orc' else 0.0
    out = {
        p + 'hips':  (parent,      at(0, 0, P['hip'])),
        p + 'chest': (p + 'hips',  at(0, 0, P['chest'])),
        p + 'head':  (p + 'chest', at(0, hy, P['head'])),
    }
    for sx, s in ((-1, '_R'), (1, '_L')):
        out[p + 'arm' + s] = (p + 'chest', at(sx_ * sx, 0, sz))
        out[p + 'fore' + s] = (p + 'arm' + s, at((sx_ + 0.03) * sx, 0, P['elb']))
        out[p + 'hand' + s] = (p + 'fore' + s, at((sx_ + 0.04) * sx, -0.01, P['wri']))
        out[p + 'thigh' + s] = (p + 'hips', at(P['legx'] * sx, 0, P['hip'] - 0.03))
        out[p + 'shin' + s] = (p + 'thigh' + s, at(P['legx'] * sx, 0, P['knee']))
        out[p + 'ft' + s] = (p + 'shin' + s, at(P['legx'] * sx, 0.01, P['ank']))
    return out


def _xform(u, n0, M, piv):
    for o in u.parts[n0:]:
        for v in o.data.vertices: v.co = piv + M @ (v.co - piv)


def build_crew(u, p, race, base, yaw=0.0, tool=None, look=None):
    """Build a crew member on the bones from crew_bones (same p, race, base, yaw). It is modelled facing -Y at base,
    then turned by yaw. tool: None, 'rammer', 'linstock', 'mallet' or 'lever' in the right hand. look: paint names,
    which must be in the unit's PAINT (see the defaults below)."""
    P = CREW[race]; b = V(base)
    L = dict({'dwarf': dict(skin='skin', beard='beard', beardD='beardD', helm='steel', helmD='steelD', trim='gold', body='team',
                            mail='steelD', leather='leather', leatherD='leatherD', boot='leatherD', horn='horn', rune='glow'),
              'skeleton': dict(bone='bone', boneD='boneD', ink='ink', glow='glow', rag='team', ragD='teamD', leather='leatherD', iron='iron'),
              'orc': dict(skin='orc', skinD='orcD', tusk='horn', eye='eye', ink='black', hair='hair', ring='gold', body='team',
                          leather='leather', leatherD='leatherD', iron='iron', ironD='ironD', steel='steel')}[race], **(look or {}))
    n0 = len(u.parts)
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)       # crews stay light: one bevel segment everywhere
    def J(name): return V(crew_bones(p, race, (0, 0, 0))[p + name][1]) + b   # rest positions before the turn
    hips, chest, head = J('hips'), J('chest'), J('head')
    hr = P['hr']
    if race == 'dwarf':
        for sx, s in ((-1, '_R'), (1, '_L')):
            th, sh, ft = J('thigh' + s), J('shin' + s), J('ft' + s)
            u.limb(L['leather'], p + 'thigh' + s, th, sh, 0.1, 0.085, n=6)
            u.limb(L['leather'], p + 'shin' + s, sh, ft + V((0, 0, 0.04)), 0.085, 0.09, n=6)
            u.box(L['boot'], p + 'shin' + s, (0.17, 0.18, 0.16), ft + V((0, 0, 0.1)), bevel=0.04)          # boot cuff
            u.box(L['boot'], p + 'ft' + s, (0.17, 0.27, 0.1), ft + V((0, -0.06, -0.04)), taper=(0.9, 0.85), bevel=0.04)
            u.box(L['helmD'], p + 'shin' + s, (0.14, 0.06, 0.12), sh + V((0, -0.08, 0.0)), bevel=0.02)    # knee cop
        # a barrel body: mail under a team tabard, a thick belt with a rune buckle
        u.box(L['mail'], p + 'hips', (0.48, 0.38, 0.24), hips + V((0, 0, 0.0)), taper=(1.05, 1.05), bevel=0.08)
        u.box(L['body'], p + 'hips', (0.3, 0.05, 0.3), hips + V((0, -0.2, -0.1)), bevel=0.02)
        u.box(L['leatherD'], p + 'hips', (0.54, 0.42, 0.09), hips + V((0, 0, 0.12)), bevel=0.03)
        u.box(L['trim'], p + 'hips', (0.13, 0.05, 0.11), hips + V((0, -0.22, 0.12)), bevel=0.02)
        u.box(L['rune'], p + 'hips', (0.05, 0.02, 0.06), hips + V((0, -0.25, 0.12)), bevel=0.005)
        u.box(L['body'], p + 'chest', (0.56, 0.44, 0.34), chest + V((0, 0, 0.06)), taper=(1.1, 1.05), bevel=0.12, seg=2)
        u.box(L['helmD'], p + 'chest', (0.4, 0.06, 0.26), chest + V((0, -0.22, 0.06)), bevel=0.03)          # breastplate
        for sx, s in ((-1, '_R'), (1, '_L')):
            a, f, h = J('arm' + s), J('fore' + s), J('hand' + s)
            u.ball(L['helm'], p + 'arm' + s, 0.14, a + V((0.02 * sx, 0, 0.03)), scale=(1.1, 1.05, 0.8), seg=8, rings=5)  # pauldron
            u.ball(L['trim'], p + 'arm' + s, 0.145, a + V((0.02 * sx, 0, 0.0)), scale=(1.1, 1.05, 0.25), seg=10, rings=4)
            u.limb(L['mail'], p + 'arm' + s, a, f, 0.085, 0.08, n=6)
            u.limb(L['skin'], p + 'fore' + s, f, h, 0.075, 0.07, n=6)
            u.cyl(L['leatherD'], p + 'fore' + s, 0.09, 0.095, 0.12, f.lerp(h, 0.6), n=6)
            u.ball(L['skin'], p + 'hand' + s, 0.07, h + V((0, -0.01, -0.06)), scale=(0.95, 1.05, 1.1), seg=7, rings=4)
        dwarf_head(u, p + 'head', head + V((0, -0.02, hr * 0.75)), hr, skin=L['skin'], beard=L['beard'], beardD=L['beardD'],
                   helm=L['helm'], helmD=L['helmD'], trim=L['trim'], horns=L['horn'], ring=L['trim'], braids=2, beard_bone=p + 'chest', lo=True, beard_fwd=0.13)
    elif race == 'skeleton':
        for sx, s in ((-1, '_R'), (1, '_L')):
            th, sh, ft = J('thigh' + s), J('shin' + s), J('ft' + s)
            u.limb(L['bone'], p + 'thigh' + s, th, sh, 0.035, 0.03, n=6)
            u.ball(L['bone'], p + 'shin' + s, 0.05, sh, seg=6, rings=4)
            u.limb(L['bone'], p + 'shin' + s, sh, ft, 0.03, 0.025, n=6)
            u.limb(L['boneD'], p + 'shin' + s, sh + V((0.03 * sx, 0, -0.02)), ft + V((0.03 * sx, 0, 0.03)), 0.015, n=4)
            u.box(L['bone'], p + 'ft' + s, (0.08, 0.2, 0.05), ft + V((0, -0.06, -0.05)), taper=(1.0, 0.7), bevel=0.015)
        u.ball(L['boneD'], p + 'hips', 0.13, hips + V((0, 0.02, 0.0)), scale=(1.3, 0.8, 0.6), seg=8, rings=5)  # pelvis
        rag = [(-0.17, 0.0), (0.17, 0.0), (0.15, -0.24), (0.07, -0.18), (0.02, -0.32), (-0.05, -0.2), (-0.15, -0.28)]
        u.plate(L['rag'], p + 'hips', rag, hips + V((0, -0.11, 0.02)), thick=0.015, bevel=0)
        u.plate(L['ragD'], p + 'hips', rag, hips + V((0, 0.11, 0.02)), thick=0.015, bevel=0)
        u.box(L['leather'], p + 'hips', (0.36, 0.26, 0.05), hips + V((0, 0, 0.04)), bevel=0.015)
        u.limb(L['bone'], p + 'chest', hips + V((0, 0.06, 0.0)), chest + V((0, 0.06, 0.0)), 0.025, n=6)
        ribcage(u, p + 'chest', chest + V((0, 0.0, 0.03)), 0.14, 0.2, mat=L['bone'], n=4, spine=False)
        u.limb(L['bone'], p + 'chest', chest + V((-0.22, 0.02, 0.18)), chest + V((0.22, 0.02, 0.18)), 0.02, n=5)  # collarbones
        u.limb(L['bone'], p + 'head', chest + V((0, 0.03, 0.15)), head + V((0, 0.0, 0.04)), 0.025, n=5)
        skull_head(u, p + 'head', head + V((0, -0.02, hr * 0.85)), hr, mat=L['bone'], matD=L['boneD'], ink=L['ink'], glow=L['glow'], eye_r=0.45, lo=True)
        for sx, s in ((-1, '_R'), (1, '_L')):
            a, f, h = J('arm' + s), J('fore' + s), J('hand' + s)
            u.ball(L['bone'], p + 'arm' + s, 0.045, a, seg=6, rings=4)
            u.limb(L['bone'], p + 'arm' + s, a, f, 0.028, 0.024, n=5)
            u.ball(L['bone'], p + 'fore' + s, 0.035, f, seg=6, rings=4)
            u.limb(L['bone'], p + 'fore' + s, f, h, 0.022, 0.02, n=5)
            u.limb(L['boneD'], p + 'fore' + s, f + V((0, -0.02, -0.02)), h + V((0, -0.02, 0.02)), 0.012, n=4)
            u.box(L['bone'], p + 'hand' + s, (0.07, 0.06, 0.09), h + V((0, -0.01, -0.05)), bevel=0.015)   # a bony fist
        # a rag cowl over the shoulders so the crew carries the team colour too
        u.plate(L['rag'], p + 'chest', [(-0.22, 0.0), (0.22, 0.0), (0.18, -0.16), (0.06, -0.1), (0.0, -0.22), (-0.07, -0.11), (-0.18, -0.18)],
                chest + V((0, 0.1, 0.22)), rot=(-0.5, 0, 0), thick=0.015, bevel=0)
    elif race == 'orc':
        for sx, s in ((-1, '_R'), (1, '_L')):
            th, sh, ft = J('thigh' + s), J('shin' + s), J('ft' + s)
            u.limb(L['leather'], p + 'thigh' + s, th, sh, 0.12, 0.1, n=6)
            u.limb(L['skin'], p + 'shin' + s, sh, ft + V((0, 0, 0.05)), 0.09, 0.08, n=6)
            u.cyl(L['leatherD'], p + 'shin' + s, 0.1, 0.11, 0.18, ft + V((0, 0, 0.16)), n=6)
            u.box(L['leatherD'], p + 'ft' + s, (0.17, 0.28, 0.1), ft + V((0, -0.06, -0.04)), taper=(0.9, 0.85), bevel=0.04)
            u.box(L['iron'], p + 'shin' + s, (0.15, 0.07, 0.14), sh + V((0, -0.09, 0.0)), bevel=0.03)
        u.box(L['leatherD'], p + 'hips', (0.5, 0.36, 0.2), hips, bevel=0.06)
        u.box(L['body'], p + 'hips', (0.32, 0.05, 0.36), hips + V((0, -0.19, -0.14)), bevel=0.015)       # team loincloth
        u.box(L['body'], p + 'hips', (0.3, 0.05, 0.32), hips + V((0, 0.19, -0.12)), bevel=0.015)
        u.box(L['skin'], p + 'chest', (0.62, 0.42, 0.42), chest + V((0, 0, 0.08)), taper=(1.2, 1.05), bevel=0.14, seg=2)  # bare chest
        u.box(L['skinD'], p + 'chest', (0.4, 0.06, 0.16), chest + V((0, -0.21, 0.14)), bevel=0.05)
        u.box(L['leatherD'], p + 'chest', (0.08, 0.44, 0.6), chest + V((0.0, 0, 0.08)), rot=(0, 0.6, 0), bevel=0.02)   # strap
        for sx, s in ((-1, '_R'), (1, '_L')):
            a, f, h = J('arm' + s), J('fore' + s), J('hand' + s)
            u.ball(L['skin'], p + 'arm' + s, 0.13, a, seg=7, rings=5)
            u.limb(L['skin'], p + 'arm' + s, a, f, 0.11, 0.09, n=6)
            if sx < 0:
                u.ball(L['iron'], p + 'arm' + s, 0.17, a + V((-0.03, 0, 0.05)), scale=(1.1, 1.1, 0.75), seg=8, rings=5)
                for dx, dz in ((-0.05, 0.2), (-0.17, 0.12)):
                    u.spike(L['steel'], p + 'arm' + s, a + V((dx, 0, 0.08)), a + V((dx * 1.7, 0, dz + 0.1)), 0.04, n=5)
            u.limb(L['skin'], p + 'fore' + s, f, h, 0.09, 0.08, n=6)
            u.cyl(L['leather'], p + 'fore' + s, 0.1, 0.105, 0.14, f.lerp(h, 0.6), n=6)
            u.ball(L['skinD'], p + 'hand' + s, 0.095, h + V((0, -0.01, -0.06)), scale=(0.95, 1.0, 1.05), seg=7, rings=4)
        orc_head(u, p + 'head', head + V((0, -0.04, hr * 0.7)), hr, skin=L['skin'], skinD=L['skinD'], tusk=L['tusk'], eye=L['eye'],
                 ink=L['ink'], hair=L['hair'], ring=L['ring'])
    # the tool in the right hand
    h = J('hand_R') + V((0, -0.02, -0.07))
    tb = p + 'hand_R'
    if tool == 'rammer':
        u.limb(L.get('wood', 'leather') if 'wood' in u.PAINT else L['leather'], tb, h + V((0, 0.6, -0.15)), h + V((0, -0.7, 0.2)), 0.025, n=6)
        u.cyl(L.get('ramhead', 'leatherD'), tb, 0.07, 0.07, 0.16, h + V((0, -0.75, 0.21)), rot=(math.pi / 2 - 0.27, 0, 0), n=6)
    elif tool == 'linstock':
        u.limb('wood' if 'wood' in u.PAINT else L['leather'], tb, h + V((0, 0, -0.35)), h + V((0, 0, 0.75)), 0.022, n=6)
        u.limb(L.get('trim', 'gold') if 'gold' in u.PAINT else L['leather'], tb, h + V((0, 0, 0.75)), h + V((0, -0.12, 0.88)), 0.015, n=5)
        u.ball('glow', tb, 0.045, h + V((0, -0.14, 0.9)), seg=6, rings=4)
    elif tool == 'mallet':
        u.limb('wood' if 'wood' in u.PAINT else L['leather'], tb, h + V((0, 0, -0.1)), h + V((0, 0, 0.55)), 0.025, n=6)
        u.box(L.get('iron', L.get('helmD', 'iron')) if 'iron' in u.PAINT else 'ironD', tb, (0.24, 0.14, 0.14), h + V((0, 0, 0.58)), bevel=0.03)
    u.box = _box
    # turn the whole crew member about its feet
    if yaw:
        _xform(u, n0, Matrix.Rotation(yaw, 3, 'Z'), b)


def crew_walk(p, t, amp=0.45, push=False, arms=0.25):
    """A walking stride in place for crew member p at phase t (radians)."""
    s, c = math.sin(t), math.cos(t)
    kR = max(0, 0.8 * math.sin(t + 1.4)) + 0.06; kL = max(0, 0.8 * math.sin(t + 1.4 + math.pi)) + 0.06
    P = {p + 'hips': {'l': (0, 0, -0.025 * abs(c) + 0.008), 'r': (0.12 if push else 0.03, 0, 0.07 * s)},
         p + 'chest': R(0.25 if push else 0.03, 0, -0.08 * s), p + 'head': R(-0.25 if push else 0.0, 0, 0.05 * s),
         p + 'thigh_R': R(-amp * s - (0.1 if push else 0)), p + 'shin_R': R(kR), p + 'ft_R': R(amp * s * 0.4 - kR * 0.5),
         p + 'thigh_L': R(amp * s - (0.1 if push else 0)), p + 'shin_L': R(kL), p + 'ft_L': R(-amp * s * 0.4 - kL * 0.5)}
    if push:
        P.update({p + 'arm_R': R(-1.25, 0.05, 0), p + 'fore_R': R(-0.25), p + 'arm_L': R(-1.25, -0.05, 0), p + 'fore_L': R(-0.25)})
    else:
        P.update({p + 'arm_R': R(arms * s, 0.08, 0), p + 'fore_R': R(-0.3), p + 'arm_L': R(-arms * s, -0.08, 0), p + 'fore_L': R(-0.3)})
    return P


def crew_idle(p, t, phase=0.0):
    b = math.sin(t + phase)
    return {p + 'chest': R(0.03 * b), p + 'head': R(0.03 * math.sin(t + phase + 0.7), 0, 0.12 * math.sin(0.5 * t + phase)),
            p + 'hips': Lo(0, 0, -0.006 * (1 - math.cos(t + phase))), p + 'arm_R': R(0.03 * b, 0.08, 0), p + 'arm_L': R(0.03 * b, -0.08, 0),
            p + 'fore_R': R(-0.2), p + 'fore_L': R(-0.2), p + 'thigh_R': R(0, 0.05, 0), p + 'thigh_L': R(0, -0.05, 0)}


def crew_fall(p, h, back=1.0, side=0.0):
    """Lying on the ground, fallen backward (back > 0) or forward (back < 0). h: hip height."""
    return {p + 'hips': {'r': (-1.45 * back, side, 0.0), 'l': (0, 0.0, -h * 0.82)},
            p + 'chest': R(0.1), p + 'head': R(-0.3 * back, 0, 0.4),
            p + 'arm_R': R(-0.4, 1.0, 0), p + 'fore_R': R(-0.3), p + 'arm_L': R(-0.6, -0.9, 0), p + 'fore_L': R(-0.4),
            p + 'thigh_R': R(0.2), p + 'shin_R': R(0.3), p + 'thigh_L': R(-0.4), p + 'shin_L': R(0.8)}


def crew_stagger(p):
    return {p + 'hips': {'r': (-0.25, 0, 0.2), 'l': (0, 0.05, -0.03)}, p + 'chest': R(-0.3), p + 'head': R(-0.4),
            p + 'arm_R': R(-0.6, 0.6, 0), p + 'arm_L': R(-0.8, -0.5, 0), p + 'thigh_R': R(0.2), p + 'thigh_L': R(-0.3), p + 'shin_L': R(0.3)}
