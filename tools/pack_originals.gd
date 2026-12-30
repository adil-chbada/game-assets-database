extends SceneTree
## Packs the imported originals in one file that a build loads by itself when it is beside the program.
func _init() -> void:
	## -- <file> [kind ...]: only these kinds
	var only := OS.get_cmdline_user_args().slice(1)
	var p := PCKPacker.new()
	var out := OS.get_cmdline_user_args()[0]
	p.pck_start(out)
	var n := 0
	for path: String in JSON.parse_string(FileAccess.get_file_as_string("res://model_library/index.json")):
		var dir := "res://model_library/%s/original/" % path
		var kind := path.get_slice("/", 0)
		if not only.is_empty() and not (kind in only): continue
		var d := DirAccess.open(dir)
		if d == null:
			continue
		for f in d.get_files():
			if not f.ends_with(".import"):
				continue
			p.add_file(dir + f, dir + f)
			var c := ConfigFile.new()
			c.load(dir + f)
			for q: String in c.get_value("deps", "dest_files", []):
				p.add_file(q, q)
				n += 1
	p.flush()
	print("packed ", n)
	quit()
