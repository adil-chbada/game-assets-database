extends SceneTree
## Writes how much room each piece takes in its model.json: godot --headless --path . -s tools/sizes.gd
func _init() -> void:
	var n := 0
	for path: String in JSON.parse_string(FileAccess.get_file_as_string("res://model_library/index.json")):
		var f := "res://model_library/%s/model.json" % path
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		if not d.kind in ["props", "buildings", "vehicles"]:
			continue
		var s: Node = load("res://model_library/%s/%s.tscn" % [path, d.id]).instantiate()
		var b := AABB()
		for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			var t := m.transform
			var q := m.get_parent()
			while q != s and q is Node3D:
				t = q.transform * t
				q = q.get_parent()
			var o := (s as Node3D).transform * t * m.mesh.get_aabb()
			b = o if b.size == Vector3.ZERO else b.merge(o)
		d["size"] = [snappedf(b.size.x, 0.01), snappedf(b.size.y, 0.01), snappedf(b.size.z, 0.01)]
		var w := FileAccess.open(f, FileAccess.WRITE)
		w.store_string(JSON.stringify(d, " ", false))
		w.close()
		s.free()
		n += 1
	print("sizes: ", n)
	quit()
