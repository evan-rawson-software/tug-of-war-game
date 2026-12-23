# Draws the damage type and armor type icons (godot/battle_ui/icons/k_*.svg); run it from the repo's root.
# Damage types are square plates with a cream mark, armor types are shields with one bar per step of armor, so the
# two kinds, and each type within them, tell apart by shape alone. Factions and elements are the round badges.
INK = "#24180f"
CREAM = "#fffaf0"

def svg(name, body, defs=""):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 24 24"><defs>%s</defs>%s</svg>\n' % (defs, body)
    open("godot/battle_ui/icons/k_%s.svg" % name, "w").write(s)

def grad(top, low):
    return '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (top, low)

def plate(name, top, low, mark):
    svg(name, '<rect x="1.2" y="1.2" width="21.6" height="21.6" rx="4.2" fill="url(#g)" stroke="%s" stroke-width="1.8"/>' % INK
        + '<path d="M3.2 6.4A3.2 3.2 0 0 1 6.4 3.2H17.6A3.2 3.2 0 0 1 20.8 6.4" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width="1"/>'
        + mark, grad(top, low))

def line(d, w, col=CREAM):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, col, w)

def solid(d, col=CREAM):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke"/>' % (d, col, INK)

# three claw cuts
plate("Slashing", "#8fa3bd", "#4e6079", "".join(solid(d) for d in [
    "M10.6 4.6C9.6 8.2 7.4 11.4 4.4 13.8C5.2 9.9 7.2 6.700 10.600 4.600Z",
    "M16.2 5C14.600 10.500 11.200 15.500 6.200 19.200C7.400 13.200 10.800 8.200 16.200 5Z",
    "M19.600 9.800C18.600 13.500 16.400 16.900 13.400 19.400C14.200 15.300 16.200 12 19.600 9.800Z"]))
# an arrow pointing up and right
plate("Piercing", "#86bd4e", "#3f7424",
      line("M5.400 18.600L15 9", 4.4, INK) + line("M5.400 18.600L15 9", 2.4) + solid("M19.600 4.400L17.700 13.200L10.800 6.300Z"))
# a four-pointed spark with a small one beside it
plate("Magic", "#a583e6", "#5b379c", solid("M10.400 4.400C11.200 9.300 12.700 10.800 17.600 11.600C12.700 12.400 11.200 13.900 10.400 18.800C9.600 13.900 8.100 12.400 3.200 11.600C8.100 10.800 9.600 9.300 10.400 4.400Z")
      + solid("M17.600 14.400C17.950 16.450 18.550 17.050 20.600 17.400C18.550 17.750 17.950 18.350 17.600 20.400C17.250 18.350 16.650 17.750 14.600 17.400C16.650 17.050 17.250 16.450 17.600 14.400Z"))
# a boulder coming down on a wall
plate("Siege", "#f0a04a", "#a9500f", '<circle cx="14.600" cy="8.800" r="4.300" fill="%s" stroke="%s" stroke-width="1.100"/>' % (CREAM, INK)
      + line("M4.200 4.600L7.600 6M4 9L7.400 9.200", 1.7) + solid("M4 20V15.400H7V17H10.400V15.400H13.600V17H17V15.400H20V20Z"))

SHIELD = "M12 1.300L21.400 4.300V11.200C21.400 16.800 17.600 20.700 12 22.900C6.400 20.700 2.600 16.800 2.600 11.200V4.300Z"
def shield(name, top, low, inner, edge=INK, bars=0):
    b = '<path d="%s" fill="url(#g)" stroke="%s" stroke-width="1.800" stroke-linejoin="round"/>' % (SHIELD, edge)
    ys = {0: [], 1: [11], 2: [8.600, 13.400], 3: [6.800, 11, 15.200]}[bars]
    hw = lambda y: 5 if y < 12 else (4.4 if y < 14 else 3.2)
    d = "".join("M%s %sH%s" % (12 - hw(y), y, 12 + hw(y)) for y in ys)
    if d: b += line(d, 3.9 if bars < 3 else 3.6, INK) + line(d, 2.3 if bars < 3 else 2.1)
    svg(name, b + inner, grad(top, low))

# no armor: a bare, hollow shield struck through
svg("Unarmored", '<path d="%s" fill="#efe3c8" fill-opacity=".28" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' % (SHIELD, INK)
    + '<path d="%s" fill="none" stroke="#efe0bd" stroke-width="1.500" stroke-linejoin="round"/>' % SHIELD
    + line("M6 18L18 6", 4.4, INK) + line("M6 18L18 6", 2.3, "#efe0bd"))
shield("Light", "#d79a5c", "#8f5426", "", bars=1)
shield("Medium", "#9fd0d6", "#3f7f8c", "", bars=2)
shield("Heavy", "#7f97e0", "#3a4a9e", line("M12 3.200L19.500 5.600V11.200C19.500 15.700 16.500 19 12 20.900C7.500 19 4.500 15.700 4.500 11.200V5.600Z", 1.100, "#f2cd6a"), bars=3)
