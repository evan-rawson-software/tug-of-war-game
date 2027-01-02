# The battle's objects (sim.gd): units, shots, buildings, the position index and a side. Only what each holds, and the few steps that need nothing else.
# sim.gd names them too (Sim.Unit and so on).
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")

class Unit:
	var id: int
	var side: int
	var owner: int
	var strip: int = 0       # which strip of a split lane it is on, for good (see stripAt)
	var pos: float
	var lat: float
	var rad: float
	var name: String
	var kind: String
	var flying: bool
	var hp: float
	var maxHp: float
	var shield: float = 0.0
	var dmg: float
	var ivl: float
	var rng: float
	# a flyer's: where its army's front unit on the ground is (-1: none now), whether only flyers are left of its army, and where it goes
	# with nobody to fight (see flyerGoal())
	var line: float = -1.0
	var alone: bool = false
	var goal: float = 0.0
	var sight: float = 9.0   # how far up and down the lane it looks for an enemy to go for, if it doesn't strike further
	var spd: float
	var tank: bool = false   # it takes the blows for the others (Sim.tanky()): it comes onto the lane ahead of the others (arrivesAt())
	var dt  # damage type String, or null
	var at: String
	var traits: Dictionary
	var src: int = 0
	var level: int = 0         # the building's as it sent this one (it may have been upgraded since): for Fenja's cages
	var sup = null
	var sf = null
	var se = null
	var cd: float = 0.0
	var first: bool = true
	var hasHit: bool = false   # one of its hits has landed
	var atk: int = 0
	var growth: float = 0.0
	var slowT: float = 0.0
	var slowP: float = 0.0
	var chill: int = 0
	var frozenT: float = 0.0
	var stunT: float = 0.0
	var markT: float = 0.0
	var vulnT: float = 0.0
	var depth: float = 0.0           # Crushing Depths (Tidefolk): how much more damage it takes for good, and whether the Abyss has had it
	var drowned: bool = false
	var weakT: float = 0.0
	var burnT: float = 0.0
	var burnDps: float = 0.0
	var burnBy = null
	var invT: float = 0.0
	var divine: bool = false
	var ambush: bool = false
	var cloaked: bool = false
	var summon: bool = false
	var extra: bool = false    # one more than its building sends by itself: a bonus, a relic, an aura or a unique building sent it too. Only the drawing asks
	var bounty: int = 0        # the gold the other team earns when it falls (bountyOf). 0: nobody paid for it (a Skeleton, a free spawn)
	var ramp: int = 0
	var hero: bool = false     # a hero building's one unit (Sim.isHero)
	var star: float = 1.0      # how much of its health and damage is Starlight's (Sim.shine)
	var vet: float = 1.0       # what Veterans have added to it, which a hero keeps as it is renewed (renew)
	var hammerCd: float = 0.0
	# the heroes' own (hero_abilities.gd): when each timed ability is due again (st.time), whether a dodge has readied Riposte, the round
	# it last got up again by itself or raised an ally, how many it raised then, and the round it last was Too angry to die
	var ready: Dictionary = {}
	var riposte: bool = false
	var upRound: int = 0
	var upN: int = 0
	var angryRound: int = 0
	var dead: bool = false
	var hit: float = 0.0
	var blindT: float = 0.0
	var blindP: float = 0.0
	var riteT: float = 0.0
	var riteP: float = 0.0
	var avengeT: float = 0.0
	var vanishT: float = 0.0
	var dotT: float = 0.0
	var dotDps: float = 0.0
	var dotBy = null
	var nh: int = 0
	# set later in the battle
	var champion: bool = false   # one for a whole group (Champion's Dais): drawn bigger
	var piece: bool = false      # a small copy of one with Splitting (split): drawn small
	var nth: int = 0             # which of the Cradle's Titans it is, from 1: each is drawn a little bigger
	var kills: int = 0
	var tg = null      # current target (a Unit) or null
	var tt: float = 0.0
	# with nobody to fight: the enemy near it that can't be aimed at for a moment (vanishT, dugT). It stays with that one instead of marching on
	var wait: Unit = null
	var leash := INF              # Siege Cart: with nobody to fight it goes no further than this, level with the cart (cart.gd)
	var walks: bool = false      # whether it took a step this tick. One that stands and fights isn't shoved along by who walks into it (pushApart)
	var foeBy: Unit = null       # who last shot it from range, and how many seconds more it remembers (see answer())
	var foeT: float = 0.0
	var struck := Vector3.ZERO   # where its last attack went, for what draws the battle: (pos, lat, 0 on the ground, 1 a flyer or 2 the tower)
	# unit abilities: statuses (Challenge taunt, Howl, Bristle spikes, consecrated ground) and each ability's timers and counts
	var tauntT: float = 0.0
	var tauntBy = null
	var howlT: float = 0.0
	var howlP: float = 0.0
	var bristleT: float = 0.0
	var consT: float = 0.0
	var consP: float = 0.0
	var chalCd: float = 0.0
	var howlCd: float = 0.0
	var bristleCd: float = 0.0
	var consCd: float = 0.0
	var stompCd: float = 0.0
	var spearOn: bool = true
	var spearT: float = 0.0
	var harpN: int = 0
	var breachN: int = 0
	var snared: int = 0          # the round it last laid a snare in
	var towerHit: bool = false
	var dived: bool = false      # Dive: it has gone for somebody in the back line
	# Beastkin and Automata: patches of fire, tunnelling, enemies already pounced on or trampled,
	# Trample's and Lure's timers, Lock on's target and count, Meltdown, risen from two (Reassemble)
	var trailD: float = 0.0
	var dugT: float = 0.0
	var digA: float = 0.0
	var digB: float = 0.0
	var dug: bool = false
	var met: Dictionary = {}   # unit id -> true
	var blinkCd: float = 0.0   # Shadowstep: seconds until it can dodge a hit again
	var sneakOn: bool = true   # whether this round's step to the enemy back line is still to come
	var behind: bool = false   # it is there now
	var trampT: float = 0.0
	var lureT: float = 0.0
	var lockId: int = 0
	var lockN: int = 0
	var lockRow: int = 0         # shots in a row at it, which go on past the bonus's cap (Frost rounds)
	var melt: bool = false
	var reborn: bool = false
	# Chain hook. The Lancer: whether he has it in hand and whom he is pulling. Who is
	# pulled: by whom, seconds until it stands before him, whether the chain has reached it, from where, and the round it last was
	var hookOn: bool = true
	var pull: Unit = null
	var dragBy: Unit = null
	var dragT: float = 0.0
	var dragOn: bool = false
	var dragA: float = 0.0
	var dragB: float = 0.0
	var dragged: int = 0
	var tamed: bool = false    # Fenja: an enemy she paid for (comeTamed)
	var kin = null             # tamed: the building it came from, for its look and its card: {"def", "level", "path"}, or null
	var giant: bool = false    # the Sleeping Giant, awake (Sim.wakeGiant): of no faction or element
	var riseT: float = 0.0     # he is getting up: he neither acts nor can be hurt
	var wall: float = -1.0     # while the giant sleeps ahead of it: how far it can walk, and where it strikes him (Sim.walled). -1: the way is free
	var lord: bool = false     # the last boss himself, out of his tower (see gateBreaks), and the damage he has dealt
	var dmgDone: float = 0.0
	# for speed only: the unit's place in st.units this tick (see indexUnits()), and its position when the tick's
	# position index was built (see PosIndex)
	var ix: int = 0
	var p0: float = 0.0
	# for speed only: whether the traits read every tick are set, worked out once by setTraits() (always set traits with it)
	var trRegen: bool = false
	var trUnstoppable: bool = false
	var trAbility: bool = false      # challenge, consecrate, howl or bristle
	var trConsecrate: bool = false
	var trBackline: bool = false
	var trPasses: bool = false   # walks by without a fight: only in the scenes of the unit stage (ui/core/stage_plays)
	var trRideThrough: bool = false
	var trHook: bool = false
	var trSkyScreen: bool = false
	var trGuard: bool = false
	var trAir: bool = false          # reach or flak
	var trFightsAir: bool = false    # fightsAir(), worked out once
	var trSlow: bool = false         # a trait that quick() doesn't cover: this unit always takes tick()'s full path
	var trExt: bool = false          # may look further than its range for a target (see pickTarget)
	var trLure: bool = false
	var trTrample: bool = false
	var trBlink: bool = false
	var trSneak: bool = false
	var trHeroic: bool = false       # an ability of hero_abilities.gd
	var trPace: bool = false         # Rage or Fire dance: how long until its next attack changes
	# Dragonkin and Tidefolk (dragon_tide.gd): attacks faster by quickP for quickT seconds; a flyer brought down for downT seconds (flying is
	# false meanwhile, kind stays); the round its once-a-round first hit, its shield below half health and its Dragon form were in; a Dragon since
	# Dragon form (6 Dragonkin); where Nereza's tentacles drag it (-1: a Lancer's chain has it)
	var quickT: float = 0.0
	var quickP: float = 0.0
	var downT: float = 0.0
	var sparked: int = 0
	var guardRound: int = 0
	var formRound: int = 0
	var dragon: bool = false
	var dragonK: float = 1.0      # what its health and damage were multiplied by as it became one
	var dragTo: float = -1.0
	var trStruck: bool = false       # DragonTide.STRUCK
	var trCornered: bool = false     # DragonTide.CORNERED
	var trFury: bool = false         # DragonTide.FURY
	var trBeast: bool = false        # tunnel, trail, trample, leap or meltdown: the tick's extra steps for Beastkin and Automata

	# The countdowns every tick runs, as a method because a method reads and writes its own unit's fields much faster
	# than u.field does from outside. Same order and arithmetic as the code it replaced in tick().
	func countDown(dt: float) -> void:
		walks = false
		if foeT > 0: foeT -= dt
		if hit > 0: hit -= dt
		elif hit < 0: hit = minf(0, hit + dt)
		if markT > 0: markT -= dt
		if vulnT > 0: vulnT -= dt
		if weakT > 0: weakT -= dt
		if invT > 0: invT -= dt
		if slowT > 0: slowT -= dt
		if blindT > 0: blindT -= dt
		if riteT > 0: riteT -= dt
		if avengeT > 0: avengeT -= dt
		if vanishT > 0: vanishT -= dt
		# unit abilities: statuses run out, cooldowns count down, Set spears comes back (Bristling line)
		if tauntT > 0: tauntT -= dt
		if howlT > 0: howlT -= dt
		if bristleT > 0: bristleT -= dt
		if consT > 0: consT -= dt
		if chalCd > 0: chalCd -= dt
		if howlCd > 0: howlCd -= dt
		if bristleCd > 0: bristleCd -= dt
		if consCd > 0: consCd -= dt
		if stompCd > 0: stompCd -= dt
		if hammerCd > 0: hammerCd -= dt
		if trampT > 0: trampT -= dt
		if lureT > 0: lureT -= dt
		if blinkCd > 0: blinkCd -= dt
		if quickT > 0: quickT -= dt
		if downT > 0:
			downT -= dt
			if downT <= 0: flying = true
		if spearT > 0:
			spearT -= dt
			if spearT <= 0: spearOn = true

	# For speed only: a unit's turn in steps, as methods for the same reason as countDown(). Together they are tick()'s full path
	# with the parts that can't apply to this unit now left out, in the same order and arithmetic. lo and hi are the ends of
	# the enemy team on the lane (PosIndex), so a unit with no enemy anywhere near skips its abilities and the target search.
	# They return what tick() has to do: 0 the full path (only the countdowns are done), 1 nothing, 2 attack tg, 3 attack the
	# tower, 4 pick a target and then call act(), 5 call abilities() and then aim().
	func quick(dt: float, near: float, elves: int, swift: float, lo: float, hi: float, L: float) -> int:
		countDown(dt)
		if trSlow or dragT > 0 or (trHook and (hookOn or pull != null)) or (trSneak and sneakOn) or burnT > 0 or dotT > 0 or frozenT > 0 or stunT > 0 or (trRegen and hp < maxHp):
			return 0
		if trAbility and pos + (rng + near) >= lo and pos - (rng + near) <= hi:
			return 5
		return aim(dt, elves, swift, lo, hi, L)

	func aim(dt: float, elves: int, swift: float, lo: float, hi: float, L: float) -> int:
		tt = tt - dt
		if tg == null or tg.dead or tg.cloaked or tt <= 0:
			var acq := maxf(rng + 10 if trExt else rng, sight)
			if (pos + acq >= lo and pos - acq <= hi) or tauntT > 0 or foeT > 0:
				return 4
			tg = null; wait = null
			tt = 0.15
		return act(dt, elves, swift, L)

	# How near it has to be to strike this one. Range is measured between middles, and bodies are pushed apart till they only touch: two
	# big ones (a Titan and the Warlord) would stand chest to chest out of each other's reach, so whoever touches its target can hit it
	# whether the sleeping giant lies between it and this enemy: it can shoot over him, but not walk to it
	func over(e: Unit) -> bool:
		return wall >= 0 and not flying and (e.pos > wall if side == 0 else e.pos < wall)

	func reachOf(e: Unit) -> float:
		var touch := rad + e.rad + 0.1
		return rng if rng > touch else touch

	# whether this enemy can't fight back: it doesn't reach flyers, or the unit is still cloaked
	func safeFrom(e: Unit) -> bool:
		return cloaked or (flying and not e.trFightsAir)

	# whether it leaves this enemy be rather than turn round for it: one that can't fight back and is behind it. It strikes it while it is
	# in reach, but never goes back down the lane after it, except to where its own front line fights, or when only flyers are left of its
	# army and nobody else will stop it. Diving flyers do turn for a siege unit (the enemy's back line is what they dive for), and whoever is
	# challenged goes for the Knight
	func letsGo(e: Unit) -> bool:
		return tauntT <= 0 and (e.pos < pos if side == 0 else e.pos > pos) and safeFrom(e) and not (trBackline and e.kind != "melee") and not (flying and (alone or (line >= 0 and absf(e.pos - line) <= 5)))

	# a step with nobody to fight: up to an enemy that is out of sight for a moment, till it could strike it, and there it stands (Evan,
	# 2026-12-28: "the units were attacking each other but also moving towards the enemy tower"). Else on to the enemy tower, or to where
	# a flyer waits
	func onward(step: float) -> void:
		walks = true
		if wait != null and not wait.dead:
			var dx: float = wait.pos - pos
			var dy: float = wait.lat - lat
			var d := sqrt(dx * dx + dy * dy)
			var k := minf(step, d - reachOf(wait)) / maxf(d, 1e-6)
			walks = k > 0
			if walks:
				pos += dx * k
				lat += dy * k
		elif wall >= 0: pos = move_toward(pos, wall, step)
		elif leash != INF:   # (only units on the ground have one)
			pos = maxf(pos, minf(leash, pos + step)) if side == 0 else minf(pos, maxf(leash, pos - step))
		elif not flying: pos += step if side == 0 else -step
		else: pos = move_toward(pos, goal, step)

	func act(dt: float, elves: int, swift: float, L: float) -> int:
		var f := 1 - slowP if slowT > 0 else 1.0
		cd -= dt * f * (swift if elves >= 3 or (elves >= 2 and (sf == "Elves" or se == "Elves")) else 1.0)
		if tg != null:
			var dx: float = tg.pos - pos
			var dy: float = tg.lat - lat
			var d := sqrt(dx * dx + dy * dy)
			if d <= rng or d <= reachOf(tg):
				return 2 if cd <= 0 else 1
			if (flying or cloaked) and letsGo(tg):
				tg = null
				onward(spd * f * dt)
			else:
				var k := spd * f * dt / d
				walks = true
				pos += dx * k
				lat += dy * k
		elif absf((wall if wall >= 0 else L if side == 0 else 0.0) - pos) <= rng:   # the tower, or the giant asleep before it
			return 3 if cd <= 0 else 1
		else:
			onward(spd * f * dt)
		if pos < 0: pos = 0
		if pos > L: pos = L
		return 1

# a shot in the air (see loose())
class Shot:
	var by: Unit = null        # who shot it, or null for a tower
	var owner: int             # whose it is
	var tgt: Unit = null       # what it flies at, or null for the enemy tower
	var dur: float             # seconds in the air, and those left
	var t: float
	var stun: float = 0.0      # Hammer throw: it stuns whom it hits
	var blows: Array = []      # what it strikes with: a blow() or towerBlow(); two for an Elf's double shot, none when its shooter missed
	var dmg: float = 0.0       # an Opening volley's
	var goblin: bool = false   # a Doomflinger's stone with a goblin on it
	var gun: int = -1          # co-op: the player (their side) whose shot of the shared tower this is; -1: the tower's own, or a Spiresinger's
	var whose: int             # a tower's: the side whose levels and element it carries
	var landed: bool = false
	var giant: bool = false    # it flies at the sleeping giant, not at the tower
	func missed() -> bool: return by != null and blows.is_empty() and dmg == 0   # its shooter was blinded
	var at := Vector2.ZERO     # where it landed (pos, lat), for what draws the battle

class Building:
	var uid: int
	var def: Dictionary
	var x: int
	var y: int
	var w: int
	var h: int
	var rot: int = 0   # quarter turns clockwise, 0 to turns(def) - 1
	var strip: int = -1      # a split lane: the strip its units go to (-1: its side's, see stripAt)
	var ahead: int = 0       # the Outpost: its units come from there while its team holds it (0: no; else which pick it was, the latest the highest)
	var held: bool = false   # picked up (lift): in its side's `stored`, not in the base; x, y and rot say where it stood
	var level: int = 1
	var placedRound: int = 1
	var stood: int = 1       # the round it came to stand where it is (the relic Deeproot Acorn)
	var liftRound: int = 0   # the round it was last picked up in
	var home := []           # where it stood when it was first picked up in that round: [x, y, rot, stood]
	var spent: float = 0.0
	var price: float = 0.0   # the part of it paid to place it
	var aged: float = 0.0    # Twin Seal: the part of `spent` a copy from an earlier round left it (sell): it gives back what that copy's gold did
	var harvest: int = 0
	var dmgDone: float = 0.0
	var supDone: float = 0.0
	var kills: int = 0
	# For what the player is shown (the live damage list, the battle report). over: how much of dmgDone and
	# supDone went past what its targets had left. taken: damage its units took, their shields' share too. healed: life its units gave back
	var over: float = 0.0
	var gate: float = 0.0   # what its units took off the other team's tower ("What beat you")
	var taken: float = 0.0
	var healed: float = 0.0
	var was: Array = [0.0, 0.0, 0.0, 0]   # its counts() as this round began
	# what it has done in the whole battle: [damage that struck home, damage taken, life healed, kills]. An aura's damage is what
	# the units it helps dealt more
	func counts() -> Array:
		return [maxf(0.0, dmgDone + supDone - over), taken, healed, kills]
	# the same in this round of combat, or in the last one while building
	func round_counts() -> Array:
		var c := counts()
		for i in 4: c[i] -= was[i]
		return c
	var path = null    # null, "A" or "B"
	var both: bool = false   # the relic Master's Blueprint: no pick, it gets both paths at level pathLevel
	var loneRound: int = -1
	var drumRound: int = -1
	var hallRound: int = -1
	var phoenixRound: int = -1
	var shellRound: int = -1

# For speed only: target search (pickTarget) in a big fight looks at enemies near the unit instead of all of them.
# Built at the start of tick()'s unit loop: each team's living units grouped by lane position into buckets BW wide
# (flat[team], bucket b being flat[team][start[team][b] .. start[team][b + 1]]), with every unit's position then in
# u.p0. Units move during the loop, so drift tracks the furthest any unit has moved from its p0 since (each unit's
# own move at the end of its turn, Set spears' knockback, a Chain hook's pull); a unit within acq of the searcher now
# was within acq + drift then, so the buckets covering that wider span hold every candidate. Units added during the
# loop (n0 on in st.bySide) are checked one by one. The candidates come in a different order than st.units, so
# pickTarget breaks distance ties by place in st.units (u.ix): the same unit the one-by-one scan picks.
class PosIndex:
	const BW := 4.0
	const EPS := 1e-6
	var active := false      # whether the buckets are in use this tick
	var drift := 0.0
	# the ends of each team on the lane: no living unit of team s is below lo[s] or above hi[s]. Set at the start of a
	# tick with room for one tick's walk (step), so only a unit moved some other way has to call moved()
	var lo: Array[float] = [1e9, 1e9]
	var hi: Array[float] = [-1e9, -1e9]
	var top := 0.0           # the fastest unit's speed so far
	# each team's front unit on the ground (+-1e9: none). known: how many units lo, hi and front were worked out for at
	# the end of the last tick, or -1 when they have to be worked out again
	var front: Array[float] = [-1e9, 1e9]
	var known := -1
	var holy := false        # some unit has Consecrate: only then st.pal needs working out every tick
	# the numbers tick() reads, so it doesn't look them up every time; read again at the start of every round
	var laneLen := 0.0
	var meetGap := 0.0
	var towerRng := 0.0
	var towerIvl := 0.0
	var roundTime := 0.0
	var swift: Array[float] = []  # each side's Swiftness (it can't change mid-round, like the levels below)
	var sideStep := 1.0      # what a metre across the lane counts for against one along it, when a unit looks whom to go for
	var abReach := 0.0       # how near an enemy has to be, past a unit's range, for its abilities
	var splashCap := 0
	var elves: Array[int] = []    # each side's level of Elves (3: at 2, for every unit), and of Storm (they can't change mid-round)
	var storm: Array[int] = []

	func load(st: Dictionary) -> void:
		var G: Dictionary = GD.CFG
		laneLen = st.laneLen; meetGap = G.meetGap; towerRng = G.towerRng; towerIvl = G.towerIvl; roundTime = G.roundTime; sideStep = G.sideStep
		splashCap = int(G.splashCap)
		abReach = maxf(G.abNear, maxf(G.stompR, G.challengeR))
		elves.clear(); storm.clear(); swift.clear()
		for s: SideState in st.sides:
			swift.append(G.swiftness4 if s.lv("Elves") >= 4 else G.swiftness)
			elves.append(3 if s.lv("Elves") == 2 and s.uniq.has("q_parley") else s.lv("Elves")); storm.append(s.lv("Storm"))   # as wide()
	var nb := 0
	var flat: Array = [[], []]
	var start: Array = [PackedInt32Array(), PackedInt32Array()]
	var n0: Array[int] = [0, 0]

	func build(by: Array, lane: float, step: float) -> void:
		nb = int(lane / BW) + 1
		drift = step
		for s in 2:
			var list: Array = by[s]
			var n := list.size()
			n0[s] = n
			var cnt := PackedInt32Array()
			cnt.resize(nb + 1)
			cnt.fill(0)
			var bk := PackedInt32Array()
			bk.resize(n)
			for i in n:
				var u = list[i]
				if u.dead:
					bk[i] = -1
					continue
				var p: float = u.pos
				u.p0 = p
				var b := clampi(floori(p / BW), 0, nb - 1)
				bk[i] = b
				cnt[b + 1] += 1
			for b in nb:
				cnt[b + 1] += cnt[b]
			var at := cnt.duplicate()
			var fl: Array = []
			fl.resize(cnt[nb])
			for i in n:
				var b := bk[i]
				if b >= 0:
					fl[at[b]] = list[i]
					at[b] += 1
			flat[s] = fl
			start[s] = cnt
		active = true

	# the enemies of a unit at upos that could be within acq of it (a superset; pickTarget checks each)
	func near(by: Array, s: int, upos: float, acq: float) -> Array:
		var w := acq + drift + EPS
		var lo := clampi(floori((upos - w) / BW), 0, nb - 1)
		var hi := clampi(floori((upos + w) / BW), 0, nb - 1)
		var bounds: PackedInt32Array = start[s]
		var out: Array = flat[s].slice(bounds[lo], bounds[hi + 1])
		var list: Array = by[s]
		if list.size() > n0[s]:
			out.append_array(list.slice(n0[s]))
		return out

	func moved(u) -> void:
		var p: float = u.pos
		if active: drift = maxf(drift, absf(p - u.p0))
		widen(u.side, p)

	# a unit joins the battle: room for its walk this tick too (step in tick())
	func join(u) -> void:
		widen(u.side, u.pos - u.spd * 0.2)
		widen(u.side, u.pos + u.spd * 0.2)
		if u.spd > top: top = u.spd
		if u.trConsecrate: holy = true

	func widen(s: int, p: float) -> void:
		if p < lo[s]: lo[s] = p
		if p > hi[s]: hi[s] = p

	# whether a unit of team s, or a point, at p can have an enemy within r of it
	func inReach(s: int, p: float, r: float) -> bool:
		return p + r >= lo[1 - s] and p - r <= hi[1 - s]

class SideState:
	var idx: int
	var team: int
	var strip: int = -1      # the strip of a split lane its units go to, where their building has none of its own (-1: any, by chance)
	var lean: int = 0        # Split Lane: the road the enemy leans on now (pickRoads)
	var gold: float
	var mine: int = 0
	# co-op: every player upgrades the shared tower for themselves (Evan, 2026-12-28: "each player should be able to upgrade the tower to give themselves an
	# element / faction bonus"), so its levels, picks and damage are each side's own. Its life is the team's, on their first side
	var towerLvl: int = 0
	var towerEl: String = ""   # the element picked for the tower at level towerElementAt ("": none yet)
	var towerFa: String = ""   # the faction picked for the tower at level towerFactionAt, the same way
	var built: int = 0         # a team's first side: the levels bought in this battle, by everyone together,
	var raised: float = 0.0    # the life they added to the tower,
	var crew: int = 1          # and how many players share it
	var towerHp: float
	var towerMaxHp: float
	var towerBase: float      # the life a plain tower begins with here: CFG.towerHp, more for a co-op team's
	var towerCd: float = 0.0   # co-op: each player's own shots of the shared tower wait on their side's
	var gunRest: bool = true   # co-op: nobody was in reach, so the first shot at the next one comes a moment later (towerFires)
	var aim: int = 0           # the enemy (Unit.id) this player has the tower shoot at; 0: the nearest (aimTower)
	var siegeT: Array[float] = [-1.0, -1.0, -1.0, -1.0]   # for each lane it can have units in (strip k of a split lane, 0 a whole one), until when (st.time) a unit of its on the ground there has just struck the enemy tower
	var cells = {}       # Vector2i -> uid
	var unlocked = {}    # Vector2i -> true
	var land = null      # the tiles it added to its base (Vector2i), the run's and this battle's; null: there is no land for this side (land.gd)
	var landN: int = 0       # the pieces of land it bought in this battle
	var landSeed: int = 0    # which pieces it is offered
	var placed: Array = []   # of Building
	var loadout: Array = []  # of definitions
	var towerCount := Building.new()   # what its tower has done, counted as a building's is (its def is empty)
	var restCount := Building.new()    # what no building of its has done: a Bone Colossus, a Greater Demon, whom a twist raised
	var tagCount := {"Storm": Building.new()}   # and what a bonus did by itself: Thunderhead's bolts
	var sold: Array = []               # the buildings it sold that had fought: what their units did and still do is counted on them. For the lists the player is shown, no rule reads it
	var champCount := Building.new()   # what the last boss himself, or the Headsman, has done
	var giantCount := Building.new()   # what the giant has done since he joined it
	var tameCount := Building.new()    # what the enemies Fenja tamed have done
	var catches: Array = []  # Fenja: the enemies killed this round that she could tame (Unit),
	var cages: Array = []    # the ones on offer now, after the round (cagesOf),
	var pet: int = -1        # and which of them she has paid for (tame)
	var petWas := ""         # the kind she tamed for the last round, which costs more now (tameFactor)
	var counts = {}
	var levels = {}
	var stored: Array = []   # its buildings back in the inventory (lift): paid for, but not in the base
	var uniq = {}        # its unique buildings in the base: id -> the Building
	var cmd = null       # the commander who leads this side (GD.RUN.COMMANDERS), or null
	var dealt: Dictionary
	var taken: Dictionary
	var towerDmgTotal: float = 0.0
	var deathsRound: int = 0      # its units that died since this round of combat began,
	var deathsLast: int = 0       # in the last round (Paupers' Grave),
	var deathsAll: int = 0        # and in the whole battle (Ysolt's tower)
	var tollRound: float = 0.0    # Ysolt: the gold they brought since this round of combat began
	var spawnTally = null
	var lastIncome: Array = []
	var bounty: float = 0.0       # gold from bounties in the whole battle (pay)
	var bountyRound: float = 0.0  # and since this round of combat began
	var thunderT: float = 0.0
	var waveRound: int = 0        # Oren: the round he last sent his wave in
	var shotN: int = 0            # Oren: how often his tower has shot
	var thunderDmg: float = 0.0
	# Only for the screen (battle_ui/bonus_signs.gd), nothing here reads it: what its big bonuses did since this round of combat began. A faction's
	# or element's bonus at 6, or a building's id -> units it sent, how often it struck, or its damage up to what its targets had left
	var big := {}
	var colossus: int = 0
	var nextUid: int = 1
	var towerDmgBonus: float = 0.0
	var spawnLog = {}
	var sent: int = 0        # units it sent in the whole battle, and how many of them could fight flyers (for the report)
	var sentAir: int = 0
	var raw: float = 0.0     # its units' damage before armor, and how much of each type hit armor that resists it (for the report)
	var resisted = {}
	var rules = {}
	var twists = {}      # the battle's twists (twists.gd): id -> its numbers
	var head = {}
	var dare = null       # the dare this player took on this battle (GD.RUN.EVENTS)
	var flock: Unit = null   # Lead the flock: the hero who leads its flyers
	var trophies: int = 0
	var masterwork: bool = false   # 6 Dwarves: this round's free upgrade is there to take
	var hornAt: int = 0      # the relic Last Horn: the round it blew (0: not yet)
	var rung := {}           # the relic Homecoming Bell: the ids of the buildings it has rung for
	var now: int = 1         # the round, for Deeproot Acorn
	var tagBonus = null
	var bonusIncome: float = 0.0
	var edge: float = 1.0   # co-op: its units' health and damage, against the usual
	var grow: float = 1.0     # an Endless run: how many times as strong as the normal run's enemies these are. Both towers and the last boss himself grow by it too (edge has it for the enemy's units)
	var hpUp: float = 1.0     # boons: health, damage and attack speed of all units
	var dmgUp: float = 1.0
	var haste: float = 1.0
	var startLevel: int = 1
	var peak = null
	var foe = null

	func lv(tag: String) -> int:
		return levels.get(tag, 0)

	# all that counts what something other than a building of its did
	func others() -> Array: return [towerCount, restCount, champCount, tameCount, giantCount] + tagCount.values()

	func did(k: String, n: float) -> void:
		if n > 0: big[k] = big.get(k, 0.0) + n
