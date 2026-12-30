extends SceneTree
## Loads every model that take.py brought into this project, plays every clip, and says what is wrong.
## Copy it in the project, then: godot --headless --path <project> -s check.gd
func _init() -> void:
	var bad := 0
	var clips := 0
	var pieces := 0
	var list: Array = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/index.json"))
	for p: String in list:
		var id := p.get_file()
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/%s/model.json" % p))
		var ps := load("res://model_library/%s/%s.tscn" % [p, id]) as PackedScene
		if ps == null:
			print("BAD ", id, ": does not load")
			bad += 1
			continue
		var n := ps.instantiate()
		root.add_child(n)
		if d.kind in ["kits", "places"]:
			# every piece must open, and everything drawn must have its surface
			var all: Array = [n]
			if d.kind == "kits":
				for f in DirAccess.get_files_at("res://model_library/%s/pieces" % p):
					var one := load("res://model_library/%s/pieces/%s" % [p, f.trim_suffix(".remap")]) as PackedScene
					if one == null:
						print("BAD ", id, ": piece does not load: ", f)
						bad += 1
						continue
					var m := one.instantiate()
					root.add_child(m)
					all.append(m)
					pieces += 1
			var shown := 0
			for x: Node in all:
				for mi: MeshInstance3D in x.find_children("*", "MeshInstance3D", true, false):
					shown += 1
					if mi.mesh == null:
						print("BAD ", id, ": something has no shape: ", mi.name)
						bad += 1
						continue
					for s in mi.mesh.get_surface_count():
						if mi.get_active_material(s) == null:
							print("BAD ", id, ": something has no surface: ", mi.name)
							bad += 1
				if x != n: x.free()
			if shown == 0 and id != "effects":
				print("BAD ", id, ": empty")
				bad += 1
			n.free()
			continue
		var tris := 0
		for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				tris += (mi.mesh as ArrayMesh).surface_get_array_index_len(s) / 3
				var m := mi.get_active_material(s)
				if m == null or (m is ShaderMaterial and m.shader == null) or (m is BaseMaterial3D and m.albedo_texture == null and m.albedo_color == Color.WHITE and not m.emission_enabled):
					print("BAD ", id, ": a surface has no picture")
					bad += 1
		if absi(tris - int(d.versions[-1].tris)) > 40:
			print("BAD ", id, ": %d triangles, the data says %d" % [tris, d.versions[-1].tris])
			bad += 1
		var aps := n.find_children("*", "AnimationPlayer", true, false)
		for c: String in d.clips:
			clips += 1
			if aps.is_empty() or not aps[0].has_animation(c):
				print("BAD ", id, ": no clip ", c)
				bad += 1
				continue
			aps[0].play(c)
			aps[0].advance(0.1)
			if (aps[0].get_animation(c).loop_mode != Animation.LOOP_NONE) != d.clips[c].loop:
				print("BAD ", id, ": loop is wrong in ", c)
				bad += 1
		n.free()
	print("checked %d models, %d clips, %d pieces, %d problems" % [list.size(), clips, pieces, bad])
	quit(1 if bad else 0)
