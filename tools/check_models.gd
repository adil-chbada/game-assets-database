extends SceneTree
## Checks every model against its own data file: godot --headless --path . -s tools/check_models.gd
const ROOT := "res://model_library/"
const MUST := ["id", "name_ar", "name_en", "kind", "style", "era", "origin", "author", "source", "licence", "clips", "versions", "height", "scene", "verdict", "downloaded"]
var bad := 0

func _say(id: String, t: String) -> void:
	bad += 1
	print("BAD ", id, ": ", t)

func _init() -> void:
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
	var seen := {}
	for path: String in idx:
		var id := path.get_file()
		if seen.has(id): _say(id, "twice in the index")
		if path.begins_with("kits/") or path.begins_with("places/"): continue # check_sets.gd looks at these
		seen[id] = true
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOT + path + "/model.json"))
		for k: String in MUST:
			if not d.has(k) or str(d[k]) == "": _say(id, "no " + k)
		if d.origin != "made":
			for k: String in ["source_page", "licence_url", "source_file"]:
				if str(d.get(k, "")) == "": _say(id, "no " + k)
			if d.versions.size() < 2 and d.origin != "assembled": _say(id, "no original")
		if d.get("commercial") != true: _say(id, "not for commercial games")
		if d.credit_required and str(d.credit_text) == "": _say(id, "credit line missing")
		for i in d.versions.size():
			var v: Dictionary = d.versions[i]
			var last: bool = i == d.versions.size() - 1
			var p: String = ROOT + path + ("/%s.tscn" % id if last else "/" + v.file)
			if not last and not FileAccess.file_exists(p) and not FileAccess.file_exists(p + ".import"): # the untouched files are not in every copy of the project
				continue
			var ps := load(p) as PackedScene
			if ps == null:
				_say(id, "cannot load v%d" % v.v)
				continue
			if v.changes.is_empty(): _say(id, "v%d has no story" % v.v)
			if not v.has("vram"): _say(id, "v%d has no VRAM figure" % v.v)
			var n := ps.instantiate()
			get_root().add_child(n)
			var t := 0
			var s := 0
			var low := INF
			var high := -INF
			var bones := 0
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				for k in mi.mesh.get_surface_count():
					t += (mi.mesh as ArrayMesh).surface_get_array_index_len(k) / 3
					s += 1
				var where := mi.transform
				var up := mi.get_parent()
				while up is Node3D: # not in the tree, so step by step
					where = (up as Node3D).transform * where
					up = up.get_parent()
				var b := where * mi.get_aabb()
				low = minf(low, b.position.y)
				high = maxf(high, b.end.y)
			for sk: Skeleton3D in n.find_children("*", "Skeleton3D", true, false): bones += sk.get_bone_count()
			if (i == 0 or last) and absf(t - v.tris) > maxf(4.0, v.tris * 0.01): _say(id, "v%d says %d triangles, has %d" % [v.v, v.tris, t])
			if (i == 0 or last) and s != v.surfaces: _say(id, "v%d says %d surfaces, has %d" % [v.v, v.surfaces, s])
			if last and bones != v.bones: _say(id, "v%d says %d bones, has %d" % [v.v, v.bones, bones])
			if last and not d.get("flies", false) and not d.has("floats") and absf(low) > (0.25 if d.kind == "nature" else maxf(0.06, d.height * 0.09)): _say(id, "v%d stands at %.2f m" % [v.v, low])
			if last and d.get("group", "") != "hands" and absf(high - d.height) > d.height * 0.12: _say(id, "v%d is %.2f m high, data says %.2f" % [v.v, high, d.height])
			var aps := n.find_children("*", "AnimationPlayer", true, false)
			if last and not d.clips.is_empty():
				if aps.is_empty(): _say(id, "no player for its clips")
				else:
					var ap: AnimationPlayer = aps[0]
					for c: String in d.clips:
						if not ap.has_animation(c): _say(id, "clip missing: " + c)
						else:
							var a := ap.get_animation(c)
							if (a.loop_mode != 0) != d.clips[c].loop: _say(id, "loop differs: " + c)
							if absf(a.length - d.clips[c].seconds) > 0.08: _say(id, "%s lasts %.2f, data says %.2f" % [c, a.length, d.clips[c].seconds])
					for c in ap.get_animation_list():
						if not d.clips.has(c) and c != "RESET": _say(id, "clip not in data: " + c)
					for c: String in ["idle"]:
						if not ap.has_animation(c): _say(id, "no " + c)
			n.free()
	print("checked ", idx.size(), " models, ", bad, " problems")
	quit()
