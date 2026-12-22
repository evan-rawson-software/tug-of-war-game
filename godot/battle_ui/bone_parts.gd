# A Warband model whose bones say when each part shows (tools/blender/v2/buildings: gold_mine.py's levels, base_wild.py's
# kinds of uncleared tile). mesh() gives the still mesh of the wanted bones only, as building_models.gd draws a building:
# one surface each for the paint, the team cloth and the glow.
extends RefCounted

const BM := preload("res://godot/battle_ui/building_models.gd")

static var _files := {}      # path -> [{kind, tex, v, n, uv, tris: {bone name: PackedInt32Array}}]
static var _made := {}

# the parts bound to the bones that want(name) picks; key names that choice (meshes are kept). null if the file won't load
static func parts(path: String, key: String, want: Callable) -> Array:
	var k := path + "|" + key
	if _made.has(k): return _made[k]
	var out := []
	for s in _file(path):
		var ind := PackedInt32Array()
		for b in s.tris: if want.call(b): ind.append_array(s.tris[b])
		if ind.is_empty(): continue
		# only the corners these triangles use
		var at := {}; var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
		for i in ind:
			if not at.has(i): at[i] = v.size(); v.append(s.v[i]); n.append(s.n[i]); uv.append(s.uv[i])
			ix.append(at[i])
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		out.append({"mesh": m, "kind": s.kind, "tex": s.tex})
	_made[k] = out
	return out

static func mesh(path: String, key: String, want: Callable, team_hex: String, glow_hex: String) -> Mesh:
	var k := "%s|%s|%s|%s" % [path, key, team_hex, glow_hex]
	if not _made.has(k):
		var l := []
		BM._wb_parts(l, {"parts": parts(path, key, want)}, Transform3D.IDENTITY, team_hex, glow_hex)
		_made[k] = BM._bake(l) if l.size() else null
	return _made[k]

static func _file(path: String) -> Array:
	if _files.has(path): return _files[path]
	var out := []
	var ps = load(path) if ResourceLoader.exists(path) else null
	if ps is PackedScene:
		var root: Node = (ps as PackedScene).instantiate()
		for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			var sk := mi.get_node_or_null(mi.skeleton) as Skeleton3D
			var xf: Transform3D = BM._rel(mi, root)
			var names := {}      # what the mesh calls a bone -> its name
			if mi.skin and sk:
				for b in mi.skin.get_bind_count():
					var nm := str(mi.skin.get_bind_name(b))
					names[b] = nm if nm != "" else sk.get_bone_name(mi.skin.get_bind_bone(b))
			for si in mi.mesh.get_surface_count():
				var a := mi.mesh.surface_get_arrays(si)
				var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
				for i in v.size(): v[i] = xf * v[i]; n[i] = (xf.basis * n[i]).normalized()
				var bones = a[Mesh.ARRAY_BONES]; var per: int = bones.size() / v.size() if bones != null else 0
				var w = a[Mesh.ARRAY_WEIGHTS]
				var tris := {}
				var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				for t in range(0, ix.size(), 3):
					var nm := "body"
					if per:
						var c := ix[t]; var best := 0
						for j in per: if w[c * per + j] > w[c * per + best]: best = j
						nm = names.get(bones[c * per + best], "body")
					if not tris.has(nm): tris[nm] = PackedInt32Array()
					tris[nm].append_array([ix[t], ix[t + 1], ix[t + 2]])
				var mat := mi.mesh.surface_get_material(si)
				var mn := mat.resource_name.to_lower() if mat else ""
				var tex: Texture2D = (mat as BaseMaterial3D).albedo_texture if mat is BaseMaterial3D else null
				var tk := "t%d" % (tex.get_instance_id() if tex else 0)
				if not BM._wb_tex.has(tk): BM._wb_tex[tk] = tex if tex else BM._white()
				out.append({"kind": 1 if mn.begins_with("team") else (2 if mn.begins_with("glow") else 0), "tex": tk, "v": v, "n": n, "uv": a[Mesh.ARRAY_TEX_UV], "tris": tris})
		root.free()
	else: BM.failed[path] = "missing" if not ResourceLoader.exists(path) else "did not load"
	_files[path] = out
	return out
