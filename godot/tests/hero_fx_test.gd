# What the heroes do is seen and heard (docs/unit-abilities.md): each of their events is drawn from its start to its end on a real battle
# view, and has a sound; whoever is raised gets up; and a hero whose pace quickens (Rage, Fire dance) still swings whole blows.
#   godot --headless --path . -s godot/tests/hero_fx_test.gd
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
const DT := 0.05
# event: whose, how long, and which of battle_fx.gd's batches must hold something while it lives
const EVENTS := {
	"riposte": ["n_corvin", 0.3, "cut"], "vanish": ["n_corvin", 1.5, ""], "bark": ["n_linnea", 0.6, "leaf"], "rebirth": ["n_linnea", 0.8, "leaf"],
	"undying": ["n_drogath", 4.0, ""], "trophy": ["n_drogath", 0.6, "ice"], "blizzard": ["n_morthen", 4.0, "flake"], "inferno": ["n_ixara", 0.6, "cut"],
	"lance": ["n_saela", 0.3, "lance"], "sunburst": ["n_saela", 0.7, ""], "field": ["n_aurum", 0.8, ""], "rebuild": ["n_aurum", 0.8, "cog"],
}
var view
var st: Dictionary

func run() -> bool:
	await process_frame
	view = View.instantiate(); root.add_child(view); view.auto_draw = false
	await process_frame
	for calm in [false, true]:
		view.fx.calm = calm; view.power.set_calm(calm)
		for a in EVENTS: _seen(a)
	_pace("n_ixara", "fireDance", func(u): u.ramp = 10)
	_pace("n_drogath", "rage", func(u): u.hp = u.maxHp * 0.02)
	_throws("n_ixara", "loop")
	_throws("n_brunna", "hammer", "hammer")
	view.queue_free(); await process_frame
	return true

func _lane() -> void:
	st = Sim.newBattle(["h_earth"], Sim.rollEnemy(3))
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	for s in st.sides: s.towerCd = 1e9
	view.fx.clear(); view.units.clear()

func _put(id: String, side: int, pos: float, traits := {}) -> Sim.Unit:
	var def: Dictionary = GD.DEF[id]; var spec: Dictionary = def.unit.duplicate(true)
	if side == 0 and def.get("hero", false): spec.traits = traits
	return Sim.makeUnit(st, side, spec, pos, null, def.faction, def.element, false, 0.0)

# a hero who throws a weapon throws his own: her model's ring or hammer flies, not an arrow or a hammer of somebody else's, and is put away again
func _throws(id: String, bone: String, ability := "") -> void:
	_lane()
	var gives := {}
	for k in GD.DEF[id].abilities: if k.gives.has(ability): gives = k.gives.duplicate(true)
	var me := _put(id, 0, 45.0, gives); var foe := _put("h_earth", 1, 53.0); me.hero = true
	me.spd = 0.0; me.cd = 1e9; foe.spd = 0.0; foe.cd = 1e9; foe.hp = 1e7; foe.maxHp = 1e7
	view.show_battle(st); view.draw(DT); view.draw(DT)
	if ability == "": me.cd = 0.0
	var flew := 0; var other := 0; var small := true
	for i in 300:
		if flew > 0 and i > 60: me.cd = 1e9
		if ability != "" and flew > 0: me.traits.erase(ability)
		Sim.tick(st, DT); view.alpha = 1.0; view.draw(DT)
		flew = maxi(flew, view.units.weapons._out.size()); other = maxi(other, view.fx.arrows.n + view.fx.hammers.n)
		for q in view.units.weapons._out.values():
			var sk: Skeleton3D = q[1].find_child("Skeleton3D", true, false)
			small = small and sk.get_bone_global_pose(sk.find_bone("head")).basis.get_scale().x < 0.01 and is_equal_approx(sk.get_bone_global_pose(sk.find_bone(bone)).basis.get_scale().x, 1.0)
	ok(flew > 0 and other == 0, "%s throws her own %s (%d, %d)" % [me.name, bone, flew, other])
	ok(small, "with nothing else of her on it")
	var pool: Array = view.units.recs[me.id].kind.pool
	ok(view.units.weapons._out.is_empty() and pool.size() > 0 and pool.all(func(n): return is_equal_approx(n.find_child("Skeleton3D", true, false).get_bone_pose_scale(0).x, 1.0)), "and it is put away whole")

func _seen(a: String) -> void:
	var E: Array = EVENTS[a]; var x := {}
	_lane()
	var me := _put(E[0], 0, 45.0); me.hero = true
	var ally := _put("h_earth", 0, 48.0); var foe := _put("h_earth", 1, 53.0)
	for u in st.units: u.spd = 0.0; u.cd = 1e9
	view.show_battle(st); view.draw(DT); view.draw(DT)
	var at = me
	match a:
		"riposte": x = {"b": Sim.pt(foe)}
		"bark", "rebirth": at = ally; x = {"on": ally.id, "b": Sim.pt(me)}
		"rebuild": x = {"on": me.id, "b": Sim.pt(me)}
		"lance": x = {"b": Sim.pt(foe), "fly": false, "air": 0.2}
		"blizzard":
			at = foe; x = {"r": 4.0, "ids": [foe.id]}; foe.frozenT = 2.0
			st.zones.append({"by": me, "owner": 0, "foe": 1, "pos": foe.pos, "lat": foe.lat, "r": 4.0, "t": 4.0, "dps": 0.0, "poison": false, "fxT": 0.0, "n": 6, "slow": 0.3})
		"inferno": x = {"ids": [foe.id]}
		"sunburst": x = {"ids": [foe.id], "heals": [ally.id]}
		"field": x = {"r": 6.0}
	Sim.ab(st, a, me, at, E[1], x)
	var most := 0; var up := false; var drawn := 0
	for i in int(E[1] / DT) + 12:
		st.t += DT; view.draw(DT)
		if E[2] != "": most = maxi(most, view.fx.bits[E[2]].n)
		if a in ["rebirth", "rebuild"]: up = up or view.units.recs[at.id].come != null
		drawn = maxi(drawn, view.fx.glow.n + view.fx.streaks.n + view.fx.puff.n)
		for f in st.fx: f.t -= DT
		for z in st.zones: z.t -= DT
		foe.frozenT = maxf(0.0, foe.frozenT - DT)
		st.fx = st.fx.filter(func(f): return f.t > 0); st.zones = st.zones.filter(func(z): return z.t > 0)
	ok(drawn > 0, a + " lights up")
	ok(E[2] == "" or most > 0, a + " shows its " + E[2])
	ok(view.fx.bits.values().all(func(b): return b.n == 0), a + " leaves nothing behind")
	ok(not a in ["rebirth", "rebuild"] or up and view.units.recs[at.id].come == null, a + ": it gets up, and then stands")
	ok(Sounds.ABILITY.has(a), a + " has a sound")

# at its quickest, a blow is still a whole one: its clip starts at its beginning and runs on without a jump
func _pace(id: String, trait_: String, quick: Callable) -> void:
	_lane()
	var gives := {}
	for k in GD.DEF[id].abilities: if k.gives.has(trait_): gives = k.gives.duplicate(true)
	var me := _put(id, 0, 45.0, gives); var foe := _put("h_earth", 1, 47.0)
	foe.spd = 0.0; foe.cd = 1e9; foe.hp = 1e7; foe.maxHp = 1e7; me.spd = 0.0
	view.show_battle(st)
	var last := -1.0; var worst := 0.0; var blows := 0; var cd := 0.0
	for i in 200:
		quick.call(me); Sim.tick(st, DT); view.alpha = 1.0; view.draw(DT)
		var r = view.units.recs[me.id]
		if me.cd > cd + 0.05: blows += 1
		cd = me.cd
		if blows > 2:      # the 3rd is the first whose whole swing has the new pace
			ok(me.cd <= me.ivl / 1.3, id + " attacks faster")
			if r.ca_prev >= 0.0: worst = maxf(worst, r.ca_prev - last if last >= 0.0 and r.ca_prev >= last else r.ca_prev)
		last = r.ca_prev
	var k: Object = view.units.recs[me.id].kind
	var plays := maxf(1.0, maxf(k.attack_len, k.second_len) / (me.ivl / 1.85 * 0.8)) * DT
	ok(blows > 8, "%s strikes: %d" % [id, blows])
	ok(worst <= plays * 1.3 + 0.01, "%s: its swing runs on (%.3f s of the clip in a tick, it plays %.3f)" % [id, worst, plays])
