extends SceneTree
## Writes needs.json: what each model, kit or place uses from elsewhere in the library, so that take.py and the
## game's own export bring them too: godot --headless --path . -s tools/needs.gd
const ROOT := "res://model_library/"
var seen := {}

func _deps(f: String) -> Dictionary:
	if seen.has(f): return seen[f]
	var out := {}
	seen[f] = out
	for d in ResourceLoader.get_dependencies(f):
		var p := d.get_slice("::", 2) if d.contains("::") else d
		if p == "" and d.contains("::"): p = d.get_slice("::", 0)
		if not p.begins_with(ROOT): continue
		out[p] = true
		if p.get_extension() in ["tscn", "scn", "tres", "res", "gdshader", "gd", "material"]: out.merge(_deps(p))
	return out

func _init() -> void:
	var n := 0
	var out := {}
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
	var home := {}
	for p: String in idx: home[p] = true
	for p: String in idx:
		var id := p.get_file()
		var dir := ROOT + p + "/"
		var all := {}
		for f in DirAccess.get_files_at(dir):
			if f.get_extension() in ["tscn", "scn", "tres", "res"]: all.merge(_deps(dir + f))
		if p.begins_with("kits/"):
			for f in DirAccess.get_files_at(dir + "pieces"): all.merge(_deps(dir + "pieces/" + f))
		var need := {}
		for f: String in all:
			var r := f.trim_prefix(ROOT)
			if r.begins_with(p + "/") or r.begins_with("shared/"): continue
			var own := "/".join(r.split("/").slice(0, 2))
			if own.begins_with("kits/"): need[r] = true # only the pieces that are used
			else: need[own] = true # a whole model or a whole surface
		var l := need.keys()
		l.sort()
		if not l.is_empty(): out[p] = l
		n += int(not l.is_empty())
	var w := FileAccess.open(ROOT + "needs.json", FileAccess.WRITE)
	w.store_string(JSON.stringify(out))
	print("needs: ", n, " of ", idx.size())
	quit()
