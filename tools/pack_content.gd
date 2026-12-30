extends SceneTree
## A part of the library in a file of its own, loaded beside the program: -- <file.pck> <kind> ...
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var p := PCKPacker.new()
	p.pck_start(a[0])
	var n := 0
	for kind in a.slice(1): n += _dir(p, "res://model_library/" + kind)
	p.flush()
	print("packed ", n)
	quit()

func _dir(p: PCKPacker, d: String) -> int:
	var n := 0
	for s in DirAccess.get_directories_at(d):
		if s != "original": n += _dir(p, d + "/" + s)
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".import"):
			p.add_file(d + "/" + f, d + "/" + f)
			var c := ConfigFile.new()
			c.load(d + "/" + f)
			for q: String in c.get_value("deps", "dest_files", []):
				if ".etc2." in q or ".astc." in q: continue
				p.add_file(q, q)
				n += 1
		elif not FileAccess.file_exists(d + "/" + f + ".import") and not f.ends_with(".uid"):
			p.add_file(d + "/" + f, d + "/" + f)
			n += 1
	return n
