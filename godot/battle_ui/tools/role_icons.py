# Draws the unit role icons (godot/battle_ui/icons/role_*.svg, docs/roles.md); run it from the repo's root.
# Every role is a cream mark on the same dark banner with a gold edge: a shape of its own beside the round badges (faction, element),
# the square plates (damage), the shields (armor), the gem (rarity) and the six-sided badge (trait).
INK = "#1c1428"
CREAM = "#fffaf0"
BANNER = "M3 1.200H21V19.200L12 23L3 19.200Z"

def svg(name, body):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 24 24"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4776"/><stop offset="1" stop-color="#2c2040"/></linearGradient></defs>%s</svg>\n' % body
    open("godot/battle_ui/icons/role_%s.svg" % name.replace(" ", "_"), "w").write(s)

def role(name, mark):
    svg(name, '<path d="%s" fill="url(#g)" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/>' % (BANNER, INK)
        + '<path d="%s" fill="none" stroke="#f0c860" stroke-width="1.3" stroke-linejoin="round"/>' % BANNER + mark)

def line(d, w, col=CREAM):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, col, w)

def solid(d, col=CREAM):
    return '<path d="%s" fill="%s"/>' % (d, col)

# crossed swords
sword = '<g transform="translate(0 1.600) rotate(%s 12 8.800)">' + solid("M12 0.800L13.400 2.900V13.200H10.600V2.900Z") + line("M9.700 14H14.300", 1.8) + line("M12 14.500V17.600", 1.9) + '</g>'
role("Fighter", sword % 40 + sword % -40)
# a great shield
role("Tank", solid("M12 4L18.200 5.800V10.800C18.200 14.600 15.700 17.200 12 18.700C8.300 17.200 5.800 14.600 5.800 10.800V5.800Z") + line("M12 6.900V15.400M8.700 10H15.300", 1.9, "#4a3a64"))
# a dagger, point down
role("Assassin", '<g transform="rotate(35 12 11)">' + solid("M9.700 8.600H14.300L13.600 15.400L12 19.600L10.400 15.400Z") + line("M8 7.600H16", 2) + line("M12 3V6.600", 2.3) + '</g>')
# cross hairs
role("Glass cannon", '<circle cx="12" cy="11" r="4.900" fill="none" stroke="%s" stroke-width="1.900"/><circle cx="12" cy="11" r="1.500" fill="%s"/>' % (CREAM, CREAM) + line("M12 3.700V7M12 15V18.300M4.900 11H8M16 11H19.100", 1.9))
# a burst
role("Splash", solid("M12 3.300L13.500 7.300L17.300 5.200L16.300 9.200L19.700 11L16.300 12.700L17.300 16.800L13.500 14.700L12 18.800L10.500 14.700L6.700 16.800L7.700 12.700L4.300 11L7.700 9.200L6.700 5.200L10.500 7.300Z") + '<circle cx="12" cy="11" r="2" fill="#4a3a64"/>')
# a tower, cracked
role("Siege", solid("M6.300 4H9V5.900H10.700V4H13.300V5.900H15V4H17.700V8.700L16.400 9.900V18H7.600V9.900L6.300 8.700Z") + line("M13 8L10.700 11L13.300 13L11.300 16.500", 1.500, "#4a3a64"))
# three heads and shoulders
def head(x, y, k): return '<g transform="translate(%s %s) scale(%s)"><circle cx="0" cy="-3.100" r="2.300" fill="%s"/><path d="M-3.700 4C-3.700 0.800 -2.200 0 0 0C2.200 0 3.700 0.800 3.700 4Z" fill="%s"/></g>' % (x, y, k, CREAM, CREAM)
role("Swarm", head(12, 8, 0.86) + head(7.9, 14.200, 0.86) + head(16.1, 14.200, 0.86))
# a plus
role("Support", solid("M9.900 4.600H14.100V8.900H18.400V13.100H14.100V17.400H9.900V13.100H5.600V8.900H9.900Z"))
# a swirl
role("Control", line("M12.200 11.400C11.300 12.300 10.200 11.200 10.700 10C11.500 8.200 14.300 8.500 15 10.700C15.700 13.500 13.200 15.700 10.500 15.200C7.200 14.500 5.900 11 7.300 8C8.900 4.900 13 4.200 16 5.900C17.600 6.900 18.500 8.300 18.700 9.900", 2.1))
# an arrow up to a bird
role("Anti-air", line("M4.900 6.800C7.200 4.300 10 4.600 12 7.300C14 4.600 16.800 4.300 19.100 6.800", 2.1) + solid("M12 9.300L16 13.700H13.200V18.500H10.800V13.700H8Z"))
# steps going up
role("Scaling", solid("M5.700 13.300H9V17.300H5.700Z") + solid("M10.350 9.300H13.650V17.300H10.350Z") + solid("M15 4.700H18.300V17.300H15Z"))
