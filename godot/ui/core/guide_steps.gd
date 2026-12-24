# The Guide's chapters and steps (plain data).
# chapters: in the order a new player meets them. A chapter starts the first time its `screen` shows (once every
# chapter in `after` has run, or an older chapter that one replaced, its `was`) and ends when that screen goes away.
# steps: target (an anchor: a control tagged with set_meta("tut", name) on the screen or the HUD; none = a centred
# note), title, text, advance ("next" or "tap": pressing the target moves on), doText (what to do), until (an anchor:
# the step moves on once it shows), when (an anchor: shown only if it is on screen).
# The battle chapters (build, combat, report) point at the battle screen: it names its controls and places on the
# field through tutorial_control(anchor) and tutorial_anchor(anchor) (godot/battle_ui/battle_screen.gd), and says
# which chapter is due through its guide_screen signal ("build", "combat", "report"), which the router passes on.
extends RefCounted

const VERSION := 1
const CHAPTERS := [
	{"id": "welcome", "title": "Welcome", "screen": "newRun", "doneLabel": "Let's go", "steps": [{"title": "Welcome to Tug of War", "text": "Place buildings in your base. They spawn units each round. Destroy the enemy tower to win."}, {"title": "Guide", "text": "Short tips show up the first time you see each screen. Replay them in Settings.", "target": "settings"}, {"title": "Start a run", "target": "newRun", "advance": "tap", "doText": "Tap New run.", "text": "Fight your way to the boss. You have 3 lives."}]},
	{"id": "commander", "title": "Commander", "screen": "commander", "steps": [{"target": "commanders", "text": "Each commander plays differently."}]},
	{"id": "startShop", "was": ["draft"], "title": "Starting shop", "screen": "startShop", "steps": [{"target": "startWares", "text": "Buy your first buildings."}, {"target": "startBegin", "title": "Begin run", "text": "You keep unspent crowns."}]},
	{"id": "map", "title": "The run map", "screen": "map", "after": ["startShop"], "steps": [{"target": "lives", "title": "Lives", "text": "Losing a battle costs 1 life. Losing to the last boss ends the run."}, {"target": "pool", "title": "Deck", "text": "Your buildings for every battle."}, {"target": "bossNode", "title": "The boss", "text": "Beat it to win the run. Tap it to see its special rules."}, {"target": "reachNode", "until": "scout", "doText": "Tap a glowing stop.", "title": "Where to go", "text": "You can go to any glowing stop."}, {"target": "travel", "advance": "tap", "doText": "Tap the gold button.", "text": "Elites are harder, but you win a relic."}]},
	{"id": "build", "title": "Build phase", "screen": "build", "steps": [{"target": "towers", "title": "Two towers", "text": "Yours is on the left. Bring the enemy tower to 0 health to win."}, {"target": "gold", "title": "Gold", "text": "You earn gold each round. It's only for this battle."}, {"target": "buildMenu", "title": "Build", "text": "Tap a building to place it. Each copy costs more."}, {"target": "grid", "until": "placed", "doText": "Tap a glowing tile.", "title": "Your base", "text": "You unlock more tiles each round."}, {"target": "grid", "title": "Upgrades", "text": "Tap a building in your base to upgrade, move or sell it. At Lv 4, it picks 1 of 2 paths."}, {"target": "mine", "title": "Gold mine", "text": "More gold every round. Upgrade it early."}, {"target": "tower", "title": "Tower upgrades", "text": "More max health and damage. It doesn't heal."}, {"target": "bonuses", "title": "Your bonuses", "text": "Place 2, 4 or 6 different buildings of a faction or element to get its bonus."}, {"target": "startRound", "advance": "tap", "doText": "Tap Start round.", "title": "Fight", "text": "No timer. Start when you're ready."}]},
	{"id": "combat", "title": "Combat", "screen": "combat", "steps": [{"target": "lane", "title": "The lane", "text": "Your units fight on their own. Tap one to see its stats."}, {"target": "roundTimer", "title": "Round timer", "text": "Build again after each round. From round 8, all units deal more damage every round."}]},
	{"id": "report", "title": "Battle report", "screen": "report", "steps": [{"target": "reportDamage", "text": "See which buildings did the most, and what beat you."}]},
	{"id": "reward", "title": "Rewards", "screen": "reward", "steps": [{"target": "rewardCards", "text": "Add 1 to your deck."}, {"target": "rewardSkip", "when": "rewardSkip", "text": "Or skip for crowns."}]},
	{"id": "shop", "title": "Market", "screen": "shop", "steps": [{"text": "Spend crowns here."}, {"target": "shopSell", "when": "shopSell", "title": "Deck", "text": "If it's full, sell a building to make room."}]},
	{"id": "event", "title": "Event", "screen": "event", "steps": [{"text": "Change a building, or take a harder battle for a better reward."}]},
	{"id": "upgradeNode", "title": "Upgrade", "screen": "upgradeNode", "steps": [{"text": "Upgrade 1 building for the rest of the run."}]},
]
