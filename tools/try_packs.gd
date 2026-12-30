extends SceneTree
## Mounts the browser build's packs for one planet or place, as the browser does, and loads every scene in them.
## godot --headless --main-pack build/web/index.pck -s tools/try_packs.gd -- <web folder> <planet or place> [group]
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var man: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[0] + "/planets.json"))
	var what := a[1] if a.size() < 3 else "%s:%s" % [a[1], a[2]]
	var mine := []
	for w: String in ([a[1]] if a.size() < 3 else [a[1], what]):
		for k: String in man.use[w]:
			var path := "/tmp/try_%d_%d.pck" % [OS.get_process_id(), mine.size()]
			var f := FileAccess.open(path, FileAccess.WRITE)
			var tight := PackedByteArray()
			for p: Dictionary in man.packs[k]: tight.append_array(FileAccess.get_file_as_bytes(a[0] + "/" + p.file))
			f.store_buffer(tight.decompress(int(man.packs[k][0].raw), FileAccess.COMPRESSION_ZSTD))
			f.close()
			if not ProjectSettings.load_resource_pack(path): print("BAD pack ", k)
			mine.append(path)
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/index.json"))
	var ids: Array = man.groups[a[1]][int(a[2])] if a.size() > 2 else []
	var t: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://planets/%s.json" % a[1])) if FileAccess.file_exists("res://planets/%s.json" % a[1]) else null
	if ids.is_empty():
		if t: 
			ids = [t.start_as]
			for s: Dictionary in t.scatter: ids.append(s.id)
		else: ids = [a[1]]
	var n := 0
	for path: String in idx:
		var id := path.get_file()
		if not id in ids: continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/%s/model.json" % path))
		var l := []
		if d.kind == "kits" or d.kind == "places" and a[1] == "sets":
			l.append("card.jpg")
			for s: Dictionary in d.get("show", []): l.append("pieces/%s.scn" % s.id)
		else: l.append(id + ".tscn")
		for f: String in l:
			var r: Resource = load("res://model_library/%s/%s" % [path, f])
			if r == null: print("BAD ", path, "/", f)
			elif r is PackedScene:
				var x: Node = (r as PackedScene).instantiate()
				for m: MeshInstance3D in x.find_children("*", "MeshInstance3D", true, false):
					if m.mesh == null: print("BAD mesh ", path, " ", m.name)
				x.free()
			n += 1
	print("ok %s %d" % [what, n])
	for m: String in mine: DirAccess.remove_absolute(m)
	quit()
