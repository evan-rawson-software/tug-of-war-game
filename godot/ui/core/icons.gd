# The interface's icons, drawn from SVG glyphs, rasterised once by Godot's SVG reader and cached.
# icon(name, px) for plain icons; faction(f), element(e), brass(glyph) for the round card badges; badge(type) for the
# painted map-stop badges.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")

const GLY := {
	"flame": "M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-2.500 1.200-4.200 3-6 .5 1.800 1.200 2.500 2.500 3C12.500 8.500 11 6.500 12 3",
	"Humans": "M12 3v18M6 9h12M8 20h8", "Dwarves": "M5 5h11v5H5zM10.5 10v11", "Elves": "M12 3C5 9 6 16 12 21C18 16 19 9 12 3M12 7v13", "Orcs": "M7 4c-3 6-1 12 4 15M17 4c3 6 1 12-4 15",
	"Undead": "M6 11a6 6 0 1 1 12 0v4H6zM9 15v4M12 15v4M15 15v4M9.5 10h.1M14.5 10h.1", "Demons": "M5 3c0 6 3 8 7 8s7-2 7-8M7 21l5-8 5 8",
	"Beastkin": "M12 12.5c3 0 4.8 2.6 4.8 4.8S15 20 12 20s-4.8-.5-4.8-2.7S9 12.5 12 12.5M5 9.5V11M9.3 5v1.8M14.7 5v1.8M19 9.5V11", "Automata": "M8 4h8l4.5 8L16 20H8L3.5 12zM12 9a3 3 0 1 1 0 6a3 3 0 1 1 0-6",
	"Dragonkin": "M2.500 9.500L8 8.500 6.500 3 12.500 6.500 21.500 9.500 20 13H13L17.500 16 14 19 9.500 18 8 21H3L4.500 14.500zM13.500 10h.1", "Tidefolk": "M3 9c3-4 6-4 9 0s6 4 9 0M3 16c3-4 6-4 9 0s6 4 9 0",
	"Fire": "M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6c1 2 1 3 3 4c0-3-1-6 0-9", "Frost": "M12 3v18M4 7.5l16 9M4 16.5l16-9", "Storm": "M14 2L6 13h6l-2 9 8-12h-6z",
	"Earth": "M3 20L10 8l4 6 2-3 5 9z", "Shadow": "M15 3a9 9 0 1 0 6 13A7 7 0 0 1 15 3", "Light": "M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2",
	"aura": "M12 9a3 3 0 1 1 0 6a3 3 0 1 1 0-6M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4",
	"relic": "M12 2L20 9 12 22 4 9z M4 9h16M12 2L9 9l3 13 3-13z", "walls": "M3 21V8h4v3h3V8h4v3h3V8h4v13z", "arrows": "M4 20L20 4M20 4h-6M20 4v6M4 14l3 3M8 18l-2 2",
	"back": "M15 5l-7 7 7 7", "next": "M9 5l7 7-7 7", "close": "M6 6l12 12M18 6L6 18", "reroll": "M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7",
	"grid": "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z", "deck": "M8 3h12v14H8zM4 7v14h12", "menu": "M4 7h16M4 12h16M4 17h16", "bonuses": "M5 11l7-6 7 6M5 19l7-6 7 6", "banner": "M6 21V3M6 4h13l-4 4.500 4 4.500H6",
	"tower": "M7.500 21V10.500L5.500 9V4h2.800v2.200h2.300V4h2.800v2.200h2.300V4h2.800v5l-2 1.500V21zM10.500 21v-4a1.500 1.500 0 0 1 3 0v4", "lock": "M7 11V8a5 5 0 0 1 10 0v3M5 11h14v10H5z",
}

# Aether, the rare seventh element: a four-point star with a thin orbit round it, on a night sky, so its shape can't be taken for
# Light's sun or Magic's five-point star. The same drawing is in godot/battle_ui/icons/e_Aether.svg
const AETHER_SKY := "<linearGradient id=\"n\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#1c1048\"/><stop offset=\".5\" stop-color=\"#1b2458\"/><stop offset=\"1\" stop-color=\"#0d5560\"/></linearGradient>"
const AETHER_STAR := "<g fill=\"#ffffff\"><circle cx=\"5.2\" cy=\"5.4\" r=\".8\"/><circle cx=\"19\" cy=\"19\" r=\".8\"/><circle cx=\"5.600\" cy=\"19.200\" r=\".55\" fill-opacity=\".8\"/></g><g transform=\"rotate(-32 12 12)\" fill=\"none\" stroke-linecap=\"round\"><path d=\"M2 12C2 9.800 6.500 8 12 8S22 9.800 22 12\" stroke=\"#eafff8\" stroke-width=\"1.2\"/></g><path d=\"M12 .8C12.900 7.900 16.100 11.100 23.200 12C16.100 12.900 12.900 16.100 12 23.200C11.100 16.100 7.900 12.900 .8 12C7.900 11.100 11.100 7.900 12 .8z\" fill=\"#8DF5D0\" stroke=\"#8DF5D0\" stroke-width=\".5\" stroke-linejoin=\"round\"/><g transform=\"rotate(-32 12 12)\" fill=\"none\" stroke-linecap=\"round\"><path d=\"M2 12C2 14.200 6.500 16 12 16S22 14.200 22 12\" stroke=\"#141036\" stroke-width=\"2.500\"/><path d=\"M2 12C2 14.200 6.500 16 12 16S22 14.200 22 12\" stroke=\"#eafff8\" stroke-width=\"1.2\"/></g>"

# the difficulty tiers' numbers and marks (RUN.TIERS by id), viewBox 0 0 24 24
const ROMAN := ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
const TIER := {
	"normal": ["#3f6b3a", "M5 19L17 6M15 4l4-.5-.5 4M6.5 14.5l3 3M19 19L7 6M9 4L5 3.5l.5 4M17.5 14.5l-3 3"],
	"spoils": ["#5a3f96", "M12 3l7 6-7 12L5 9zM5 9h14M12 3L9.500 9 12 21l2.500-12z"],
	"weight": ["#6b5a48", "M3 19l2-5 4-1 2 6zM12 19l1.500-6 4.500-.5L21 19zM8 11l2-5 4.500 .5L16 10.500l-4 1z"],
	"sight": ["#8a5a14", "M2.500 12C5 7.500 8.300 5.500 12 5.500s7 2 9.500 6.500c-2.500 4.500-5.800 6.500-9.500 6.500S5 16.500 2.500 12M12 9a3 3 0 1 1 0 6a3 3 0 1 1 0-6"],
	# two pines, for its two twists. Never two bolts side by side, on any icon: they read as the SS runes
	"wild": ["#1d6a66", "M8 3L3.500 10H6L2.500 16h11L10 10h2.500zM8 16v4M17 9l-3 5h1.500l-1 3H21l-2.500-4H20zM17.500 17v3"],
	"twin": ["#7a1f22", "M3 11L2.500 5l3 2.500L8 4l2.500 3.500 3-2.500L13 11zM11 19.500l-.5-6 3 2.500 2.500-3.500 2.500 3.500 3-2.500-.5 6z"],
}

const LOOP := "M12 12C10 9 8.500 7.500 6.500 7.500a4.500 4.500 0 0 0 0 9C8.500 16.500 10 15 12 12S15.500 7.500 17.500 7.500a4.500 4.500 0 0 1 0 9C15.500 16.500 14 15 12 12z"

# the run screens' own icons, viewBox 0 0 32 32 unless the string brings its own svg
const RUN := {
	"battle": "<g stroke=\"#fff6dc\" stroke-width=\"3\" stroke-linecap=\"round\" fill=\"none\"><path d=\"M6 6 L22 22M26 6 L10 22\"/><path d=\"M18 26 L26 18M6 18 L14 26\"/></g>",
	"heart_lost": "<svg viewBox=\"0 0 24 24\"><path d=\"M12 21.6C6.2 17.6 1.6 13.6 1.6 8.7C1.6 5.3 4.2 2.8 7.3 2.8C9.2 2.8 10.9 3.7 12 5.3C13.1 3.7 14.8 2.8 16.7 2.8C19.8 2.8 22.4 5.3 22.4 8.7C22.4 13.6 17.8 17.6 12 21.6Z\" fill=\"#2a2230\" stroke=\"#6b6470\" stroke-width=\"1.5\"/><path d=\"M12 5.5L10 9.5L13.5 12L11 16.5\" stroke=\"#6b6470\" stroke-width=\"1.6\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>",
	"crown": "<svg viewBox=\"0 0 20 20\"><circle cx=\"10\" cy=\"10\" r=\"8\" fill=\"#D9A441\" stroke=\"#F0CF85\"/><circle cx=\"10\" cy=\"10\" r=\"6.6\" fill=\"none\" stroke=\"#8a6420\" stroke-width=\".6\"/><path d=\"M5.5 13 L6.3 7.5 L8.5 10 L10 6.5 L11.5 10 L13.7 7.5 L14.5 13Z\" fill=\"#6B4A12\"/></svg>",
	"relic": "<svg viewBox=\"0 0 20 20\"><path d=\"M10 2 L17 8 L10 18 L3 8Z\" fill=\"#7E5BC2\" stroke=\"#D9C8FF\"/><path d=\"M3 8h14M10 2 7 8l3 10 3-10z\" stroke=\"#D9C8FF\" stroke-width=\".8\" fill=\"none\"/></svg>",
	"pool": "<svg viewBox=\"0 0 20 20\"><rect x=\"6\" y=\"2\" width=\"11\" height=\"14\" rx=\"2\" fill=\"#3A3440\" stroke=\"#A9A294\"/><rect x=\"3\" y=\"4.5\" width=\"11\" height=\"14\" rx=\"2\" fill=\"#26232C\" stroke=\"#D9A441\"/><path d=\"M6 9h5M6 12h5M6 15h3\" stroke=\"#D9A441\" stroke-width=\".9\"/></svg>",
	"gear": "<svg viewBox=\"0 0 24 24\"><path fill=\"#D9A441\" stroke=\"#5a3a0c\" stroke-width=\".6\" d=\"M10.3 2h3.4l.5 2.6c.7.2 1.4.5 2 .8l2.2-1.5 2.4 2.4-1.5 2.2c.3.6.6 1.3.8 2l2.6.5v3.4l-2.6.5c-.2.7-.5 1.4-.8 2l1.5 2.2-2.4 2.4-2.2-1.5c-.6.3-1.3.6-2 .8l-.5 2.6h-3.4l-.5-2.6c-.7-.2-1.4-.5-2-.8l-2.2 1.5-2.4-2.4 1.5-2.2c-.3-.6-.6-1.3-.8-2L2 13.7v-3.4l2.6-.5c.2-.7.5-1.4.8-2L3.9 5.6l2.4-2.4 2.2 1.5c.6-.3 1.3-.6 2-.8z\"/><circle cx=\"12\" cy=\"12\" r=\"3.3\" fill=\"#1C1A21\"/></svg>",
	"floor": "<svg viewBox=\"0 0 20 20\"><path d=\"M3 17h14M5 17V9l5-5 5 5v8\" fill=\"#3a3440\" stroke=\"#D9A441\" stroke-width=\"1.4\" stroke-linejoin=\"round\"/><path d=\"M8.5 17v-4h3v4\" fill=\"none\" stroke=\"#D9A441\" stroke-width=\"1.2\"/></svg>",
}

# the dares met at events and the Alchemist's Vat have their own marks, viewBox 0 0 20 20
const RULE_ICON := {
	"laststand": "<path d=\"M4 18V8h2.500v2H9V8h2v2h2.500V8H16v10z\" fill=\"#8a2a22\" stroke=\"#ffcfa8\" stroke-width=\"1\"/><path d=\"M11 9 8.500 12.500l2.500 1.500-2 4\" stroke=\"#1f0c0a\" stroke-width=\"1.400\" fill=\"none\"/><path d=\"M10 1v5M7.800 3.200 10 1l2.200 2.200\" stroke=\"#ffd66b\" stroke-width=\"1.600\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/>",
	"swarm": "<g fill=\"#b8431a\" stroke=\"#ffcfa8\" stroke-width=\".9\"><circle cx=\"10\" cy=\"5\" r=\"2.700\"/><path d=\"M6 13c0-3 1.600-4.700 4-4.700s4 1.700 4 4.700z\"/><circle cx=\"4.800\" cy=\"10\" r=\"2.200\"/><path d=\"M1.500 17c0-2.600 1.300-4 3.300-4s3.300 1.400 3.300 4z\"/><circle cx=\"15.200\" cy=\"10\" r=\"2.200\"/><path d=\"M11.900 17c0-2.600 1.300-4 3.300-4s3.300 1.400 3.300 4z\"/></g>",
	"oath": "<path d=\"M10 1.800 17 4.500v5.200c0 4.200-3 7-7 8.500-4-1.500-7-4.300-7-8.500V4.500z\" fill=\"#2F5E7A\" stroke=\"#BFE3F5\" stroke-width=\"1.100\"/><circle cx=\"10\" cy=\"6.800\" r=\"1.900\" fill=\"#F0CF85\"/><circle cx=\"7\" cy=\"11.300\" r=\"1.900\" fill=\"#F0CF85\"/><circle cx=\"13\" cy=\"11.300\" r=\"1.900\" fill=\"#F0CF85\"/>",
	"duel": "<ellipse cx=\"10\" cy=\"8\" rx=\"5.200\" ry=\"6.300\" fill=\"#BFE3F5\" stroke=\"#D9A441\" stroke-width=\"1.700\"/><path d=\"M7 9.500l4.500-5M8.500 11.500l4.500-5\" stroke=\"#fff\" stroke-width=\"1.200\"/><path d=\"M10 14.500v4M7.500 18.500h5\" stroke=\"#D9A441\" stroke-width=\"1.900\" stroke-linecap=\"round\"/>",
	"headsman": "<path d=\"M13.500 2.500 6 18\" stroke=\"#8a5a2c\" stroke-width=\"2\" stroke-linecap=\"round\"/><path d=\"M12.800 3.500C9 1.500 5 3 3.500 6.500c2 .3 3.700 1.600 4.500 3.800 1.800.300 3.200-.700 3.800-2.300z\" fill=\"#c9d3dc\" stroke=\"#20242a\" stroke-width=\".8\"/><path d=\"M3.500 6.500c2 .3 3.700 1.600 4.500 3.800\" stroke=\"#d6483c\" stroke-width=\"1.300\" fill=\"none\"/>",
	"hourglass": "<path d=\"M5 2.500h10M5 17.500h10\" stroke=\"#D9A441\" stroke-width=\"2\" stroke-linecap=\"round\"/><path d=\"M6 3.500h8c0 3.500-3 4.500-3 6.500s3 3 3 6.500H6c0-3.500 3-4.500 3-6.500s-3-3-3-6.500z\" fill=\"#efe6d0\" stroke=\"#5a4a2c\" stroke-width=\".8\"/><path d=\"M10 11c.8 1.500 2.800 2 2.800 5H7.200c0-3 2-3.500 2.800-5z\" fill=\"#ff7a2a\"/><path d=\"M7.500 5.500h5L10 8.500z\" fill=\"#d6483c\"/>",
	"sundered": "<path d=\"M1.500 5.500 7.500 3l1 4-1.500 2.500 1.500 3-1.500 4.500-5.500-2z\" fill=\"#8a9a5a\" stroke=\"#20242a\" stroke-width=\".8\"/><path d=\"M18.500 5.500 12.500 3l-1 4 1.500 2.500-1.500 3 1.500 4.500 5.500-2z\" fill=\"#8a9a5a\" stroke=\"#20242a\" stroke-width=\".8\"/><path d=\"M10 2.500l-.600 4.500 1 2.500-1 3.500.600 4.500\" stroke=\"#ff7a2a\" stroke-width=\"1.300\" fill=\"none\"/>",
	"vat": "<path d=\"M4 8.500c-1.200 3.500-.600 7.500 3 9h6c3.600-1.500 4.200-5.500 3-9z\" fill=\"#4a4f5c\" stroke=\"#20242a\" stroke-width=\".8\"/><ellipse cx=\"10\" cy=\"8.300\" rx=\"7.300\" ry=\"2.200\" fill=\"#7fe08a\" stroke=\"#D9A441\" stroke-width=\"1.300\"/><circle cx=\"7.500\" cy=\"5.200\" r=\"1.300\" fill=\"#7fe08a\"/><circle cx=\"12\" cy=\"3.200\" r=\"1.700\" fill=\"#7fe08a\"/><circle cx=\"13.200\" cy=\"6.300\" r=\".8\" fill=\"#c8ffd0\"/>",
	"gauntlet": "<path d=\"M5 17.500v-5L3.500 8.500 5.500 7.500 7 10V3.800a1.200 1.200 0 0 1 2.400 0V8 3a1.200 1.200 0 0 1 2.400 0v5-4.200a1.200 1.200 0 0 1 2.400 0V9l.3-2.200a1.100 1.100 0 0 1 2.200.3L16 12.500l-1.500 2v3z\" fill=\"#8b929c\" stroke=\"#20242a\" stroke-width=\".8\"/><path d=\"M5 14.500h9.500\" stroke=\"#D9A441\" stroke-width=\"1.500\"/>",
}

# the painted map-stop badges: face colour and glyph on a 24 grid
const BADGE := {
	"battle": ["#9c2f26", "M5 19L17 6M15 4l4-.5-.5 4M6.5 14.5l3 3M19 19L7 6M9 4L5 3.5l.5 4M17.5 14.5l-3 3"],
	"elite": ["#4d2346", "M6 11a6 6 0 1 1 12 0v4H6zM9 15v4M12 15v4M15 15v4M9.5 10h.1M14.5 10h.1M4 6l2 3M20 6l-2 3"],
	"boss": ["#2e1114", "M4 18h16M4.5 18L3 8l5 4 4-7 4 7 5-4-1.5 10M12 13.5v.2"],
	"shop": ["#8a5a14", "M9.5 4h5l-1.5 3h-2zM12 7c-5 0-7 5-7 8a4.5 4 0 0 0 4.5 4h5a4.5 4 0 0 0 4.5-4c0-3-2-8-7-8M14 11.2h-2.6a1.3 1.3 0 0 0 0 2.6h1.2a1.3 1.3 0 0 1 0 2.6H10M12 10v1.2M12 16.4v1.2"],
	"echo": ["#2f6f78", "M12 10.4a1.6 1.6 0 1 0 .01 0M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.3 5.3a9.6 9.6 0 0 0 0 13.4M18.7 5.3a9.6 9.6 0 0 1 0 13.4"],
	"event": ["#4b3c7a", "M8.8 8.8a3.3 3.3 0 1 1 4.8 2.9c-1 .6-1.6 1.2-1.6 2.6M12 17.6v.4"],
	"proving": ["#1f2430", "M12 3.500v11.500M8.500 14.500h7M12 15v4.500M6.200 5c-3.600 4-3.600 10 0 14M17.800 5c3.600 4 3.600 10 0 14"],
	"upgrade": ["#a24a1c", "M3.5 8h11c.4 2.6 2.4 4 6 4v1.2h-6.3l.9 3.3h2v2.2H6.9v-2.2h2l.9-3.3H8.5C5 13.2 3.5 11.2 3.5 8z"],
	# the mid-run boss (Evan, 2026-12-19: "Both"); on the map both bosses have marks of their own (SEAL)
	"midboss": ["#7A2836", "M5 20V8h3v2.5h2.5V8h3v2.5H16V8h3v12zM10.5 20v-4.5a1.5 1.5 0 0 1 3 0V20"],
}

# the battle twists' marks (sim/twists.gd), on a 24 grid
const TWIST := {
	"tight": "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5M9.500 9.500h5v5h-5z",
	"ley": "M2.500 12h19M7 7l2 2M17 7l-2 2M7 17l2-2M17 17l-2-2M12 5v3M12 16v3",
	"fog": "M4 8c2-2 4-2 6 0s4 2 6 0 3-1.500 4-1M4 13c2-2 4-2 6 0s4 2 6 0 3-1.500 4-1M4 18c2-2 4-2 6 0s4 2 6 0 3-1.500 4-1",
	"scorch": "M12 3c3 4 5 6 5 9.500a5 5 0 0 1-10 0c0-2 1-3.500 2.500-5 .5 1.500 1 2 2.200 2.500C12 8 11 6 12 3M3 21h18",
	"strike": "M5 8h9l3 3h-3v2H5zM8 13v8M11 13v8M19 4l2 2M16 3v2",
	"veins": "M4 20V11a8 8 0 0 1 16 0v9M8 20l8-9M8 11l8 9",
	"rust": "M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM12 3l-2 6 4 3-3 4 1 5",
	"restless": "M6 11a6 6 0 1 1 12 0v3H6zM9 14v3M12 14v3M15 14v3M9.500 10h.1M14.500 10h.1M4 21c2-2 4-2 8-2s6 0 8 2",
	"banners": "M5 3v18M5 4h7l-2 3 2 3H5M14 9v12M14 10h7l-2 3 2 3h-7",
	"blade": "M20.500 3.500l-.7 4.300L10 17.600 6.400 14 16.200 4.200zM3.800 12.800l7.400 7.400M6.800 17.200L3 21M17.500 6.500l-7 7",
	"outpost": "M7 21l2-9M17 21l-2-9M6 12h12M12 12V2.500M12 3h7l-2 2.300 2 2.300h-7M8 16.500h8",
	"riven": "M3 5h18M3 19h18M2.500 12l4-2 3 4 4-4.500 3.500 4 4.500-2",
	"cart": "M3 15h18M4 9l8-5 8 5zM6 9v6M18 9v6M1.500 12h21M7 18.500a2 2 0 1 0 .1 0M17 18.500a2 2 0 1 0 .1 0",
	"giant": "M2.500 20h19M4 20c0-5 3-8 7-8s7 3 7 8M8 16c.8.8 2 .8 2.800 0M12.500 16c.8.8 2 .8 2.800 0M14 3h3l-3 3.500h3M19 7.500h2.200L19 10h2.200",
	"crumble": "M4 21V9h3v3h3V9h3l-2 5 3 3-2 4zM16 21l4-1-1-4M17 13l3-2M15 6l2-2",
}

static var _cache := {}

static func from_svg(key: String, svg: String, px: int) -> Texture2D:
	var k := "%s@%d" % [key, px]
	if _cache.has(k):
		return _cache[k]
	var img := Image.new()
	# the SVG is drawn at the size asked for: find its viewBox width to scale it
	var vb := 24.0
	var at := svg.find("viewBox=\"")
	if at >= 0:
		var parts := svg.substr(at + 9, 40).get_slice("\"", 0).split(" ")
		if parts.size() == 4:
			vb = maxf(float(parts[2]), float(parts[3]))
	var err := img.load_svg_from_string(svg, float(px) / vb)
	var t: Texture2D = null
	if err == OK:
		img.generate_mipmaps()
		t = ImageTexture.create_from_image(img)
	else:
		var blank := Image.create(px, px, false, Image.FORMAT_RGBA8)
		t = ImageTexture.create_from_image(blank)
	_cache[k] = t
	return t

static func _hex(c: Color) -> String:
	return "#" + c.to_html(false)

# ---------- the stat icons (docs/cards.md): one painted picture each, the same on parchment and on dark panels. The art is
# godot/battle_ui/icons/s_hp, s_dmg, s_haste, s_range and s_speed.svg (96 px with mipmaps), which the battle's rich text names
# directly (ui_skin.gd img("s_hp")), so the run screens and the battle can't drift apart. ----------
const STATS := ["hp", "dmg", "haste", "range", "speed"]

static func stat(name: String) -> Texture2D:
	return load("res://godot/battle_ui/icons/s_%s.svg" % name)

static func heart() -> Texture2D: return stat("hp")        # health: a filled red heart
static func sword() -> Texture2D: return stat("dmg")       # damage: one sword
static func stopwatch() -> Texture2D: return stat("haste")   # attack speed: a stopwatch
static func target() -> Texture2D: return stat("range")    # range: an archery target with an arrow in it
static func gust() -> Texture2D: return stat("speed")      # speed: a gust of wind

static func glyph(name: String, col := Color.WHITE, px := 32, w := 2.2) -> Texture2D:
	if name in STATS: return stat(name)   # a stat has its own colours, whatever the caller asks for
	var d: String = GLY.get(name, "")
	return from_svg("g/%s/%s/%s" % [name, col.to_html(), w], "<svg viewBox=\"0 0 24 24\"><path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"%s\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>" % [d, _hex(col), w], px)

# a building's footprint from its tiles (card_text.gd cells_of): little gold tiles in one dark outline, whatever the
# shape. cell: the size of a tile in pixels; the picture is drawn at twice that. One picture for parchment and dark
# panels. footprint_size() is the size to show it at, footprint_bb() the same picture inside a rich text line.
static func footprint(cells: Array, cell := 16) -> Texture2D:
	var sz := footprint_size(cells, 10)
	var edge := ""
	var face := ""
	var grid := ""
	for c in cells:
		var x: int = c.x * 10 + 2
		var y: int = c.y * 10 + 2
		edge += "<rect x=\"%s\" y=\"%s\" width=\"13.4\" height=\"13.4\" rx=\"2.6\"/>" % [x - 1.7, y - 1.7]
		face += "<rect x=\"%d\" y=\"%d\" width=\"10\" height=\"10\"/>" % [x, y]
		grid += "<path d=\"M%s %sh6.4\"/>" % [x + 1.8, y + 1.7]
		if Vector2i(c.x + 1, c.y) in cells: grid += "<path d=\"M%d %sv7.6\" stroke=\"#6e4a16\"/>" % [x + 10, y + 1.2]
		if Vector2i(c.x, c.y + 1) in cells: grid += "<path d=\"M%s %dh7.6\" stroke=\"#6e4a16\"/>" % [x + 1.2, y + 10]
	var svg := "<svg viewBox=\"0 0 %d %d\"><g fill=\"#2a1806\">%s</g><g fill=\"#e2b45a\">%s</g><g fill=\"none\" stroke=\"#fff0c0\" stroke-width=\"1.1\" stroke-linecap=\"round\">%s</g></svg>" % [sz.x, sz.y, edge, face, grid]
	return from_svg("foot/" + str(cells), svg, int(maxf(sz.x, sz.y) * cell / 10.0 * 2.0))

# an aura's reach before Lattice Compass and with it: the building in the middle and the tiles it reaches, in green
static func reach(n: int, cell := 24) -> Texture2D:
	var side := (2 * n + 1) * 10
	var svg := ""
	for far in [false, true]:
		var left := side + 14 if far else 0
		svg += "<rect x=\"%d\" width=\"%d\" height=\"%d\" rx=\"3\" fill=\"#2a1806\"/>" % [left, side + 4, side + 4]
		for y in 2 * n + 1:
			for x in 2 * n + 1:
				var away := absi(x - n) + absi(y - n)
				svg += "<rect x=\"%s\" y=\"%s\" width=\"9\" height=\"9\" rx=\"1.4\" fill=\"%s\"/>" % [left + x * 10 + 2.5, y * 10 + 2.5, "#f2c14e" if away == 0 else "#7fc24a" if far or away == 1 else "#8b7a5e"]
	var m := side / 2 + 2
	svg += "<path d=\"M%d %dh3.5v-3l5 5-5 5v-3h-3.5z\" fill=\"#2a1806\"/>" % [side + 5, m - 2]
	var w := side * 2 + 18
	return from_svg("reach/%d" % n, "<svg viewBox=\"0 0 %d %d\">%s</svg>" % [w, side + 4, svg], int(w * cell / 10.0 * 2.0))

# a piece of land: the same tiles as green turf
static func plot(cells: Array, cell := 16) -> Texture2D:
	var sz := footprint_size(cells, 10)
	var edge := ""; var face := ""; var grass := ""
	for c in cells:
		var x: int = c.x * 10 + 2; var y: int = c.y * 10 + 2
		edge += "<rect x=\"%s\" y=\"%s\" width=\"13.4\" height=\"13.4\" rx=\"2.6\"/>" % [x - 1.7, y - 1.7]
		face += "<rect x=\"%s\" y=\"%s\" width=\"9.2\" height=\"9.2\" rx=\"1\"/>" % [x + 0.4, y + 0.4]
		grass += "<path d=\"M%s %sh6.4\"/>" % [x + 1.8, y + 1.8]
	return from_svg("plot/" + str(cells), "<svg viewBox=\"0 0 %d %d\"><g fill=\"#16240f\">%s</g><g fill=\"#7fb04c\">%s</g><g fill=\"none\" stroke=\"#d3ee9a\" stroke-width=\"1.1\" stroke-linecap=\"round\">%s</g></svg>" % [sz.x, sz.y, edge, face, grass], int(maxf(sz.x, sz.y) * cell / 10.0 * 2.0))

static func footprint_size(cells: Array, cell := 16) -> Vector2:
	var hi := Vector2i.ZERO
	for c in cells: hi = Vector2i(maxi(hi.x, c.x), maxi(hi.y, c.y))
	return (Vector2(hi + Vector2i.ONE) * 10.0 + Vector2(4, 4)) * cell / 10.0

# a RichTextLabel finds a picture by its path, so the drawn picture is given one (it stays in this file's cache)
static func footprint_bb(cells: Array, cell := 8) -> String:
	var t := footprint(cells, 16)
	if t.resource_path == "": t.take_over_path("res://drawn/footprint_%d.tex" % str(cells).hash())
	var sz := footprint_size(cells, cell)
	return "[img=%dx%d]%s[/img]" % [roundi(sz.x), roundi(sz.y), t.resource_path]

# a round badge: a brass rim, a face colour, and a glyph (or drawn: a picture on the glyph's 24 grid)
static func _disc(key: String, face: String, rim: bool, glyph_d: String, gcol: String, px: int, drawn := "") -> Texture2D:
	var svg := "<svg viewBox=\"0 0 32 32\"><defs><linearGradient id=\"m\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#fff0b8\"/><stop offset=\".5\" stop-color=\"#d9a441\"/><stop offset=\"1\" stop-color=\"#6b4a16\"/></linearGradient>" + (AETHER_SKY if drawn != "" else "") + "</defs>"
	svg += "<circle cx=\"16\" cy=\"16.6\" r=\"15\" fill=\"#000\" opacity=\".35\"/><circle cx=\"16\" cy=\"16\" r=\"15\" fill=\"%s\"/>" % ("url(#m)" if rim else "#2a1806")
	svg += "<circle cx=\"16\" cy=\"16\" r=\"12.4\" fill=\"%s\" stroke=\"#1a0e04\" stroke-width=\".8\"/>" % face
	if drawn != "": return from_svg(key, svg + "<g transform=\"translate(4.6 4.6) scale(.95)\">" + drawn + "</g></svg>", px)
	svg += "<g transform=\"translate(4.6 4.6) scale(.95)\"><path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2.4\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></g></svg>" % [glyph_d, gcol]
	return from_svg(key, svg, px)

static func faction(f: String, px := 40) -> Texture2D:
	return _disc("f/" + f, _hex(Pal.FCOL.get(f, Color.GRAY)), true, GLY.get(f, ""), "#ffffff", px)

static func element(e: String, px := 40) -> Texture2D:
	if e == "Aether": return _disc("e/" + e, "url(#n)", true, "", "", px, AETHER_STAR)
	return _disc("e/" + e, "#231c26", true, GLY.get(e, ""), _hex(Pal.ECOL.get(e, Color.WHITE)), px)

# a battle twist's round badge: gold rim, violet face
static func twist(id: String, px := 40) -> Texture2D:
	return _disc("tw/" + id, "#4a2f7a", true, TWIST.get(id, ""), "#fff6dc", px)

# a dare's round badge: gold rim, red face, the mark it has on its event
static func dare(id: String, px := 40) -> Texture2D:
	return from_svg("dare/" + id, "<svg viewBox=\"0 0 20 20\"><circle cx=\"10\" cy=\"10\" r=\"9.4\" fill=\"#d9a441\"/><circle cx=\"10\" cy=\"10\" r=\"8\" fill=\"#6e1c1c\" stroke=\"#1a0e04\" stroke-width=\".5\"/><g transform=\"translate(3.9 3.9) scale(.61)\">" + RULE_ICON.get(id, "") + "</g></svg>", px)

# the aura mark: a brass disc with a dark glyph
static func brass(g: String, px := 40) -> Texture2D:
	return _disc("k/" + g, "#e3b24f", false, GLY.get(g, ""), "#3a2508", px)

# a damage type (a square) or an armor type (a shield), the battle's own pictures: godot/battle_ui/tools/type_icons.py
static func type(t: String) -> Texture2D:
	return load("res://godot/battle_ui/icons/k_%s.svg" % t)

# what a unit is good for (card_text.gd ROLES), drawn by godot/battle_ui/tools/role_icons.py
static func role(r: String) -> Texture2D:
	return load("res://godot/battle_ui/icons/%s.svg" % role_file(r))

static func role_file(r: String) -> String: return "role_" + r.replace(" ", "_")

# a difficulty tier's mark by its rule's id ("normal" for none)
static func tier(id: String, px := 40) -> Texture2D:
	var t: Array = TIER.get(id, TIER.normal)
	return _disc("t/" + id, t[0], true, t[1], "#fff6dc", px)

# the six elements in a ring, for changing one into another
static func elements_ring(px := 40) -> Texture2D:
	var svg := "<svg viewBox=\"0 0 64 64\"><circle cx=\"32\" cy=\"32\" r=\"21\" fill=\"none\" stroke=\"#8a5a14\" stroke-width=\"2.5\" stroke-dasharray=\"5 4\"/>"
	var i := 0
	for e in GD.ELEMENTS:
		var at := Vector2(32, 32) + Vector2.UP.rotated(i * TAU / 6.0) * 21.0
		svg += "<circle cx=\"%.2f\" cy=\"%.2f\" r=\"9.5\" fill=\"#231c26\" stroke=\"#d9a441\" stroke-width=\"1.6\"/><g transform=\"translate(%.2f %.2f) scale(.5)\" fill=\"none\" stroke=\"%s\" stroke-width=\"2.6\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"%s\"/></g>" % [at.x, at.y, at.x - 6, at.y - 6, _hex(Pal.ECOL[e]), GLY[e]]
		i += 1
	return from_svg("ering", svg + "</svg>", px)

static func rarity(r: String, px := 32) -> Texture2D:
	var c := _hex(Pal.RCOL.get(r, Pal.RCOL.Bronze))
	return from_svg("r/" + r, "<svg viewBox=\"0 0 24 24\"><path d=\"M12 3l8 7-8 11-8-11z\" fill=\"%s\" stroke=\"#2a1806\" stroke-width=\"1.5\" stroke-linejoin=\"round\"/><path d=\"M4 10h16M12 3l-3 7 3 11 3-11z\" fill=\"none\" stroke=\"#ffffff\" stroke-opacity=\".55\" stroke-width=\"1\"/></svg>" % c, px)

static func run_icon(name: String, px := 40) -> Texture2D:
	if name == "heart": return heart()
	var s: String = RUN.get(name, "")
	if not s.begins_with("<svg"):
		s = "<svg viewBox=\"0 0 32 32\">" + s + "</svg>"
	return from_svg("run/" + name, s, px)

# a relic: a picture of its Ink Legend model (docs/relic-icons.md). The one for small sizes (px, twice what shows, up to 96) has a heavier pen.
# An event's dare has a drawn mark instead (RULE_ICON)
const RELICS := "res://godot/ui/relics/"
static func relic(id: String, px := 40) -> Texture2D:
	var p := RELICS + ("small/" if px <= 96 else "") + id + ".png"
	if ResourceLoader.exists(p): return load(p)
	if RULE_ICON.has(id):
		return from_svg("rel/" + id, "<svg viewBox=\"0 0 20 20\">" + RULE_ICON[id] + "</svg>", px)
	return run_icon("relic", px)

# an Endless run's boon (RUN.BOONS): made as the relics' are, on a six-sided plate
static func boon(id: String, px := 40) -> Texture2D: return relic("boon_" + id, px)

# an achievement's picture, as Steam has it too; not earned yet: the same in grey (tools/achievement_icons.py)
static func achievement(id: String, earned := true) -> Texture2D:
	return load("res://godot/ui/achievements/%s%s.png" % [id, "" if earned else "_locked"])

# the mark of a loop of an Endless run, and of Endless itself
static func loop(px := 40) -> Texture2D: return _disc("loop", "#1f3f63", true, LOOP, "#fff6dc", px)

# a painted map-stop badge: gold rim, the kind's colour, a cream glyph; lit adds a warm halo; past fades it
static func badge(type: String, px := 128, lit := false) -> Texture2D:
	var b: Array = BADGE.get(type, BADGE.battle)
	var svg := "<svg viewBox=\"0 0 128 128\"><defs><linearGradient id=\"rim\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#fff0b8\"/><stop offset=\".45\" stop-color=\"#e3b24f\"/><stop offset=\"1\" stop-color=\"#7a4f12\"/></linearGradient>"
	svg += "<radialGradient id=\"h\"><stop offset=\".45\" stop-color=\"#ffdc78\" stop-opacity=\".9\"/><stop offset=\"1\" stop-color=\"#ffc850\" stop-opacity=\"0\"/></radialGradient>"
	svg += "<radialGradient id=\"f\" cx=\".42\" cy=\".38\" r=\".6\"><stop offset=\"0\" stop-color=\"#ffffff\" stop-opacity=\".22\"/><stop offset=\"1\" stop-color=\"#000000\" stop-opacity=\".2\"/></radialGradient></defs>"
	if lit:
		svg += "<circle cx=\"64\" cy=\"64\" r=\"64\" fill=\"url(#h)\"/>"
	svg += "<circle cx=\"64\" cy=\"68\" r=\"46\" fill=\"#140a08\" opacity=\".45\"/><circle cx=\"64\" cy=\"64\" r=\"46\" fill=\"url(#rim)\"/>"
	svg += "<circle cx=\"64\" cy=\"64\" r=\"38\" fill=\"%s\"/><circle cx=\"64\" cy=\"64\" r=\"38\" fill=\"url(#f)\"/>" % b[0]
	svg += "<g transform=\"translate(34 34) scale(2.5)\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"><path d=\"%s\" stroke=\"#000\" stroke-opacity=\".45\" stroke-width=\"3.6\" transform=\"translate(.3 .5)\"/><path d=\"%s\" stroke=\"#fff6dc\" stroke-width=\"2.3\"/></g></svg>" % [b[1], b[1]]
	return from_svg("badge/%s/%s" % [type, lit], svg, px)

# a map stop's mark on its own, cream with a dark edge, for the War Map's inked badges (war_map.gd)
static func map_glyph(type: String, px := 128) -> Texture2D:
	var d: String = BADGE.get(type, BADGE.battle)[1]
	return from_svg("mapg/" + type, "<svg viewBox=\"0 0 24 24\"><g fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"%s\" stroke=\"#1a0d06\" stroke-opacity=\".5\" stroke-width=\"3.6\"/><path d=\"%s\" stroke=\"#fff6dc\" stroke-width=\"2.3\"/></g></svg>" % [d, d], px)

# the two bosses' seals on the War Map: the same inked badge as every other stop, bigger, in a ring of iron teeth or of flames. Each reaches the picture's edge;
# its face is as wide as 0.63 of it. past: beaten, faded like the other stops you have passed
const SEAL := {
	"midboss": {"face": "#6d1c2e", "rim": ["#c4c0b6", "#8b8a8c"], "glyph": "M7.5 11.500L5 4l5.800 3.800L16 2l5.200 5.800L27 4l-2.500 7.500zM8 15h16v6.500c0 4.200-3.800 6.800-8 8.500-4.200-1.700-8-4.300-8-8.500zM16 18v7.500M11 19.500h1.800M19.200 19.500h1.800"},
	"boss": {"face": "#1d1218", "rim": ["#f0702a", "#ffc04a"], "glyph": "M8.500 13.500C4.800 10 7 6.500 6 2.500c3.300 1.300 5 3.200 5.600 5.500C12.300 5.200 13.800 3 16 .8c2.200 2.200 3.700 4.400 4.400 7.200.6-2.300 2.300-4.200 5.600-5.500-1 4 1.200 7.500-2.500 11M8 13.500h16c1.200 4.300.6 7.600-2.500 9.700V29h-11v-5.800C7.400 21.100 6.800 17.800 8 13.500zM11.300 17.300l3 1.700M20.700 17.300l-3 1.700M14 25.500V29M18 25.500V29"}}

static func boss_seal(type: String, past := false, px := 384) -> Texture2D:
	var S: Dictionary = SEAL[type]
	var fade := func(c: String) -> String: return "#" + (Color(c).lerp(Color("#8d7a5c"), 0.45).to_html(false) if past else Color(c).to_html(false))
	# the ring round it: n teeth from a to b wide, each a straight spike or a flame that bends
	var ring := func(a: float, b: float, grow: float) -> String:
		var n := 12 if type == "midboss" else 14
		var d := ""
		for i in n:
			var at := func(k: float, r: float) -> String: return "%.2f %.2f" % [64 + sin((i + k) / n * TAU) * r, 64 - cos((i + k) / n * TAU) * r]
			var tip: float = b - (0.0 if i % 2 == 0 else (5.0 if type == "midboss" else 8.0))
			if type == "midboss": d += "M%sL%sL%sL%sz" % [at.call(-0.42 - grow, a), at.call(-0.13 - grow * 0.6, tip - 5), at.call(0.0, tip), at.call(0.42 + grow, a)]
			else: d += "M%sQ%s %sQ%s %sz" % [at.call(-0.55 - grow, a), at.call(-0.34 - grow, lerpf(a, tip, 0.75)), at.call(0.30, tip), at.call(0.20 + grow, lerpf(a, tip, 0.45)), at.call(0.62 + grow, a)]
		return d
	var svg := "<svg viewBox=\"0 0 128 128\"><circle cx=\"64\" cy=\"67\" r=\"50\" fill=\"#0d0705\" opacity=\".35\"/>"
	svg += "<path d=\"%s\" fill=\"#1f130b\" stroke=\"#1f130b\" stroke-width=\"4.500\" stroke-linejoin=\"round\"/>" % ring.call(40.0, 60.0, 0.0)
	svg += "<path d=\"%s\" fill=\"%s\"/>" % [ring.call(40.0, 60.0, 0.0), fade.call(S.rim[0])]
	svg += "<path d=\"%s\" fill=\"%s\"/>" % [ring.call(40.0, 53.0, -0.16), fade.call(S.rim[1])]
	svg += "<circle cx=\"64\" cy=\"64\" r=\"47\" fill=\"#3a2414\"/><circle cx=\"64\" cy=\"64\" r=\"44.500\" fill=\"#f3e3b8\"/><circle cx=\"64\" cy=\"64\" r=\"41\" fill=\"%s\"/>" % fade.call(S.face)
	svg += "<circle cx=\"64\" cy=\"64\" r=\"37.500\" fill=\"none\" stroke=\"#f3e3b8\" stroke-opacity=\".35\" stroke-width=\"1.200\"/>"
	svg += "<g transform=\"translate(35.200 34) scale(1.800)\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"%s\" stroke=\"#1a0d06\" stroke-opacity=\".5\" stroke-width=\"3.600\"/><path d=\"%s\" stroke=\"#fff6dc\" stroke-width=\"2.100\"/></g></svg>" % [S.glyph, S.glyph]
	return from_svg("seal/%s/%s" % [type, past], svg, px)

# a controller button glyph (Xbox and Steam Deck letters; docs/controls.md)
static func pad_glyph(action: String, px := 34) -> Texture2D:
	var spec := {"main": ["#3a3440", "☰"], "back": ["#b8392b", "B"], "alt": ["#d9a52a", "Y"], "info": ["#2f6fc2", "X"],
		"accept": ["#3d9a46", "A"], "prev": ["#3a3440", "LB"], "next": ["#3a3440", "RB"], "settings": ["#3a3440", "⧉"]}
	var s: Array = spec.get(action, ["#3a3440", "?"])
	# Godot's SVG reader draws no text, so the letter is a drawn path for the common ones
	var paths := {"A": "M10 22l6-13 6 13M12.5 17h7", "B": "M11 9h6a3 3 0 0 1 0 6h-6zM11 15h7a3.5 3.5 0 0 1 0 7h-7zM11 9v13", "X": "M11 9l10 13M21 9L11 22",
		"Y": "M11 9l5 7 5-7M16 16v6", "☰": "M10 11h12M10 16h12M10 21h12", "⧉": "M9 9h9v9H9zM14 14h9v9h-9z", "LB": "M6 10v11h5M14 10h4a2.5 2.5 0 0 1 0 5h-4zM14 15h5a3 3 0 0 1 0 6h-5zM14 10v11",
		"RB": "M6 21V10h4a3 3 0 0 1 0 6H6M9 16l3 5M14 10h4a2.5 2.5 0 0 1 0 5h-4zM14 15h5a3 3 0 0 1 0 6h-5zM14 10v11"}
	var d: String = paths.get(s[1], "")
	var svg := "<svg viewBox=\"0 0 32 32\"><circle cx=\"16\" cy=\"16.8\" r=\"14\" fill=\"#000\" opacity=\".4\"/><circle cx=\"16\" cy=\"16\" r=\"14\" fill=\"%s\" stroke=\"#f0e6d0\" stroke-width=\"1.6\"/><path d=\"%s\" fill=\"none\" stroke=\"#ffffff\" stroke-width=\"2.4\" stroke-linecap=\"round\" stroke-linejoin=\"round\" transform=\"translate(0 -.5)\"/></svg>" % [s[0], d]
	return from_svg("pad/" + action, svg, px)
