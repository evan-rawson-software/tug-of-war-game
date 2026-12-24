# A run's journal: every choice of a solo run in order, on run.journal, kept while Echoes are on. The same seed and the same choices always
# make the same run, so another copy of the game can play the run again and see for itself what an Echo from it had (echo_proof.gd).
#   run.journal = {v: the rules it began under, steps: [...]}, each step one of
#   [an action of run.gd by its name (Coop.OWN), its arguments ...]
#   ["go", stop]                      travels there
#   ["fight", acts]                   a battle against the enemy AI, with what the player did in it as the battle records it
#   ["met", won, resting]             a battle against an Echo. resting: the building worn out by it (difficulty tier Weary Champions), or null
#   ["left", resting]                 a battle the player left, which is a loss
# A run without one (co-op, or begun while Echoes were off) shares no Echoes.
extends RefCounted

static func begin(run: Dictionary, rules: String) -> void:
	run.journal = {"v": rules, "steps": []}

static func note(run: Dictionary, step: Array) -> void:
	if run.get("journal") == null: return
	while step.size() > 1 and step[-1] == null: step.pop_back()
	run.journal.steps.append(step)

# after a battle has been settled (Run.finishBattle). rec: its record; ended: it was played to its end
static func battle(run: Dictionary, node: Dictionary, rec, won: bool, ended: bool) -> void:
	if run.get("journal") == null: return
	if not ended: note(run, ["left", run.get("resting")])
	elif node.get("echo") != null: note(run, ["met", won, run.get("resting")])
	elif typeof(rec) == TYPE_DICTIONARY and rec.get("acts") != null: note(run, ["fight", rec.acts])
	else: run.erase("journal")   # nobody knows how it was fought

# what is shared of an Echo: the run up to its battle, then that battle. null when it can't be shown again: the run has no journal, or
# the foe was another player's Echo, which only that player's file can vouch for (one of the game's own training Echoes is fine)
static func file(run: Dictionary, node: Dictionary, rec, rules: String):
	var j = run.get("journal")
	if j == null or j.v != rules or node.get("echo") != null and not node.echo.get("training", false): return null
	var last := ["fight", rec.acts]
	if node.get("echo") != null: last.append(node.echo.id)
	return {"v": rules, "seed": int(run.seed), "tier": int(run.get("tier", 0)), "leader": run.get("commander"), "steps": j.steps.duplicate() + [last]}
